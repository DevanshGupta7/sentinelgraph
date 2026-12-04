"""Host-side benchmark logic tests; no Docker or Locust runtime required."""

import csv
import json
from types import SimpleNamespace

import pytest

from scripts import run_benchmark as bench


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def sample_requests(tmp_path):
    path = tmp_path / "requests.csv"
    rows = [
        {
            "phase": phase,
            "endpoint": "POST /api/expensive",
            "latency_ms": latency,
            "success": success,
        }
        for phase, latency, success in [
            ("ramp", 9999, 1),
            ("warmup", 8000, 1),
            ("measurement", 3001, 1),
            ("measurement", 3011, 0),
            ("measurement", 3021, 1),
            ("drain", 7000, 1),
        ]
    ]
    write_csv(path, rows)
    window = {
        "valid": True,
        "complete": True,
        "duration_seconds": 10,
        "phase_counts": {"ramp": 1, "warmup": 1, "measurement": 3, "drain": 1},
        "phase_failures": {"ramp": 0, "warmup": 0, "measurement": 1, "drain": 0},
        "locust_requests": 6,
        "locust_failures": 1,
    }
    return path, window


def test_measurement_excludes_other_phases(tmp_path):
    path, window = sample_requests(tmp_path)
    result = bench.analyze_requests(path, window, "expensive")["aggregate"]
    assert result["requests"] == 3
    assert result["failures"] == 1
    assert result["rps"] == pytest.approx(0.3)
    assert result["goodput_rps"] == pytest.approx(0.2)
    assert result["mean_ms"] == 3011
    assert result["p50_ms"] == 3011
    assert result["p99_ms"] == 3021
    assert result["max_ms"] == 3021


def test_missing_records_are_rejected(tmp_path):
    path, window = sample_requests(tmp_path)
    window["locust_requests"] = 7
    with pytest.raises(ValueError, match="disagree"):
        bench.analyze_requests(path, window, "expensive")


def test_incomplete_window_is_rejected(tmp_path):
    path, window = sample_requests(tmp_path)
    window["complete"] = False
    with pytest.raises(ValueError, match="incomplete"):
        bench.analyze_requests(path, window, "expensive")


def test_missing_mixed_endpoints_are_rejected(tmp_path):
    path, window = sample_requests(tmp_path)
    with pytest.raises(ValueError, match="expected endpoints"):
        bench.analyze_requests(path, window, "mixed")


def test_nearest_rank_percentiles():
    assert bench.percentile([4, 1, 2, 3], 0.5) == 2
    assert bench.percentile([4, 1, 2, 3], 0.99) == 4
    assert bench.percentile([], 0.99) is None


@pytest.mark.parametrize(
    ("text", "expected"), [("2GiB", 2048), ("45.3MiB", 45.3), ("1024KiB", 1)]
)
def test_docker_memory_units(text, expected):
    assert bench.mib(text) == pytest.approx(expected)


def test_resource_window_uses_clock_offset_and_excludes_boundaries(tmp_path):
    path = tmp_path / "resources.csv"
    rows = [
        {
            "scope": scope,
            "start_epoch": start,
            "end_epoch": end,
            "cpu_percent": cpu,
            "memory_mib": 50,
        }
        for scope in ("host", "gateway", "locust")
        for start, end, cpu in [
            (99, 100.5, 99),
            (101, 102, 10),
            (103, 104, 20),
            (109, 111, 99),
        ]
    ]
    write_csv(path, rows)
    window = {"start_epoch": 105, "end_epoch": 115}
    clock = {"offset_seconds": 5, "uncertainty_seconds": 0.1}
    result = bench.resource_summary(path, window, clock)
    assert result["gateway"]["samples"] == 2
    assert result["gateway"]["mean_cpu_percent"] == 15
    assert result["gateway"]["max_cpu_percent"] == 20


def test_resource_window_requires_all_scopes(tmp_path):
    path = tmp_path / "resources.csv"
    write_csv(
        path,
        [
            {
                "scope": "host",
                "start_epoch": 1,
                "end_epoch": 2,
                "cpu_percent": 10,
                "memory_mib": 50,
            }
        ],
    )
    with pytest.raises(ValueError, match="gateway"):
        bench.resource_summary(
            path,
            {"start_epoch": 0, "end_epoch": 3},
            {"offset_seconds": 0, "uncertainty_seconds": 0},
        )


def test_aggregation_uses_median_and_range_of_valid_runs():
    def record(rps, valid=True):
        return {
            "valid": valid,
            "requests": {
                "aggregate": {
                    "rps": rps,
                    "goodput_rps": rps,
                    "p95_ms": 5,
                    "p99_ms": 8,
                    "error_rate_percent": 0,
                }
            },
            "resources": {
                scope: {"mean_cpu_percent": 10, "max_memory_mib": 50}
                for scope in ("host", "gateway", "locust")
            },
        }

    result = bench.aggregate([record(11), record(13), record(12), record(100, False)])
    assert result["valid_runs"] == 3
    assert result["metrics"]["rps"] == {"median": 12, "min": 11, "max": 13}


def test_short_protocol_requires_smoke_flag():
    args = [
        "--scenario",
        "expensive",
        "--workers",
        "1",
        "--users",
        "5",
        "--duration",
        "15",
    ]
    with pytest.raises(SystemExit):
        bench.parse_args(args)
    assert bench.parse_args([*args, "--smoke"]).smoke


def test_startup_failure_is_recorded_and_cleanup_attempted(tmp_path, monkeypatch):
    monkeypatch.setattr(bench, "TARGET", tmp_path)
    monkeypatch.setattr(bench, "revision", lambda: "abc")
    calls = []

    def fake_compose(_project, _env, *args, **_kwargs):
        calls.append(args[0])
        if args[0] == "up":
            raise RuntimeError("Startup failed")
        return SimpleNamespace(stdout="", stderr="", returncode=0)

    monkeypatch.setattr(bench, "compose", fake_compose)
    monkeypatch.setattr(
        bench,
        "docker",
        lambda *_args, **_kwargs: SimpleNamespace(stdout="", stderr="", returncode=0),
    )
    args = SimpleNamespace(workers=1)
    record, interrupted = bench.run_once(
        args, tmp_path, 1, "test-project", {}, {}, "abc"
    )
    assert not interrupted
    assert not record["valid"]
    assert not record["passed"]
    assert "Startup failed" in record["errors"]
    assert calls == ["up", "down"]
    assert json.loads((tmp_path / "run-01" / "result.json").read_text()) == record
