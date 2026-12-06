"""Run reproducible, local SentinelGraph benchmarks from the Windows host."""

import argparse
import csv
import json
import math
import os
import platform
import re
import statistics
import subprocess
import sys
import time
import uuid
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "artifacts" / "benchmarks"
EXPECTED = {
    "health": {"GET /health"},
    "search": {"POST /api/search"},
    "expensive": {"POST /api/expensive"},
    "mixed": {"GET /health", "POST /api/search", "POST /api/expensive"},
}
LIMITS = {
    "gateway": (8_000_000_000, 3 * 1024**3),
    "locust": (4_000_000_000, 2 * 1024**3),
}
RESOURCE_FIELDS = [
    "scope",
    "start_epoch",
    "end_epoch",
    "cpu_percent",
    "memory_mib",
    "memory_limit_mib",
    "memory_percent",
    "pids",
    "net_io",
    "block_io",
]


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")


def command(*args, env=None, timeout=30, check=True):
    result = subprocess.run(
        list(args),
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )
    if check and result.returncode:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(args)}\n"
            f"{result.stdout}\n{result.stderr}"
        )
    return result


def docker(*args, **kwargs):
    return command("docker", *args, **kwargs)


def compose(project, env, *args, **kwargs):
    return docker(
        "compose",
        "-p",
        project,
        "-f",
        "compose.benchmark.yml",
        *args,
        env=env,
        **kwargs,
    )


def inspect(*containers):
    return json.loads(docker("inspect", *containers).stdout)


def revision():
    if command("git", "status", "--porcelain").stdout.strip():
        raise RuntimeError("Commit or stash changes before benchmarking.")
    return command("git", "rev-parse", "HEAD").stdout.strip()


def percentile(values, fraction):
    """Nearest-rank percentile on actual recorded response times."""
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, math.ceil(fraction * len(ordered)) - 1)]


def request_metrics(rows, duration):
    latencies = [float(row["latency_ms"]) for row in rows]
    failures = sum(row["success"] == "0" for row in rows)
    return {
        "requests": len(rows),
        "failures": failures,
        "error_rate_percent": 100 * failures / len(rows) if rows else None,
        "rps": len(rows) / duration,
        "goodput_rps": (len(rows) - failures) / duration,
        "mean_ms": statistics.mean(latencies) if latencies else None,
        "min_ms": min(latencies, default=None),
        "p50_ms": percentile(latencies, 0.50),
        "p90_ms": percentile(latencies, 0.90),
        "p95_ms": percentile(latencies, 0.95),
        "p99_ms": percentile(latencies, 0.99),
        "max_ms": max(latencies, default=None),
    }


def analyze_requests(path, window, scenario):
    if not window["valid"] or not window["complete"]:
        raise ValueError("Locust measurement is incomplete or invalid")
    duration = float(window["duration_seconds"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid measurement duration")
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    counts = Counter(row["phase"] for row in rows)
    failures = Counter(row["phase"] for row in rows if row["success"] == "0")
    if (
        counts != Counter(window["phase_counts"])
        or failures != Counter(window["phase_failures"])
        or len(rows) != window["locust_requests"]
        or sum(failures.values()) != window["locust_failures"]
    ):
        raise ValueError("Request records disagree with Locust counters")
    for row in rows:
        latency = float(row["latency_ms"])
        if (
            row["success"] not in {"0", "1"}
            or not math.isfinite(latency)
            or latency < 0
        ):
            raise ValueError("Invalid request record")
    measured = [row for row in rows if row["phase"] == "measurement"]
    by_endpoint = defaultdict(list)
    for row in measured:
        by_endpoint[row["endpoint"]].append(row)
    if set(by_endpoint) != EXPECTED[scenario]:
        raise ValueError("Measurement did not exercise the expected endpoints")
    return {
        "aggregate": request_metrics(measured, duration),
        "endpoints": {
            name: request_metrics(group, duration)
            for name, group in sorted(by_endpoint.items())
        },
    }


def mib(value):
    """Convert Docker's rounded, human-readable memory units to MiB."""
    match = re.fullmatch(r"([\d.]+)\s*(B|KiB|MiB|GiB|TiB|kB|MB|GB|TB)", value.strip())
    if not match:
        raise ValueError(f"Unknown Docker memory value: {value}")
    number, unit = match.groups()
    factors = {
        "B": 1,
        "KiB": 1024,
        "MiB": 1024**2,
        "GiB": 1024**3,
        "TiB": 1024**4,
        "kB": 1000,
        "MB": 1000**2,
        "GB": 1000**3,
        "TB": 1000**4,
    }
    return float(number) * factors[unit] / 1024**2


def resource_summary(path, window, clock):
    # Conservative selection: sample interval must fit inside the window,
    # allowing for the uncertainty of the host/VM clock comparison.
    start = (
        window["start_epoch"] - clock["offset_seconds"] + clock["uncertainty_seconds"]
    )
    end = window["end_epoch"] - clock["offset_seconds"] - clock["uncertainty_seconds"]
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if float(row["start_epoch"]) >= start and float(row["end_epoch"]) <= end:
                groups[row["scope"]].append(row)
    summary = {}
    for scope in ("host", "gateway", "locust"):
        samples = groups[scope]
        if not samples:
            raise ValueError(f"No measurement-window resource samples for {scope}")
        cpu = [float(row["cpu_percent"]) for row in samples]
        memory = [float(row["memory_mib"]) for row in samples]
        summary[scope] = {
            "samples": len(samples),
            "mean_cpu_percent": statistics.mean(cpu),
            "max_cpu_percent": max(cpu),
            "mean_memory_mib": statistics.mean(memory),
            "max_memory_mib": max(memory),
        }
    return summary


def clock_probe(gateway):
    before = time.time()
    remote = float(
        docker(
            "exec", gateway, "python", "-c", "import time; print(time.time())"
        ).stdout
    )
    after = time.time()
    if after < before:
        raise RuntimeError("Host clock changed during clock probe")
    return {
        "offset_seconds": remote - (before + after) / 2,
        "uncertainty_seconds": (after - before) / 2,
    }


def verify_container(container, role, image, workers):
    host = container["HostConfig"]
    if (host["NanoCpus"], host["Memory"]) != LIMITS[role]:
        raise RuntimeError(f"Unexpected {role} resource limits")
    if container["Image"] != image:
        raise RuntimeError(f"Unexpected {role} image ID")
    if host["RestartPolicy"]["Name"] not in {"", "no"}:
        raise RuntimeError(f"Unexpected {role} restart policy")
    if role == "gateway":
        cmd = container["Config"]["Cmd"]
        if int(cmd[cmd.index("--workers") + 1]) != workers:
            raise RuntimeError("Unexpected worker count")
        if container["State"]["Health"]["Status"] != "healthy":
            raise RuntimeError("Gateway is not healthy")
        if host["PortBindings"]:
            raise RuntimeError("Gateway unexpectedly publishes a host port")


def capture_resources(writer, gateway, locust, previous_host, output):
    now = time.time()
    cpu = psutil.cpu_percent(interval=None)
    memory = psutil.virtual_memory()
    writer.writerow(
        {
            "scope": "host",
            "start_epoch": previous_host,
            "end_epoch": now,
            "cpu_percent": cpu,
            "memory_mib": (memory.total - memory.available) / 1024**2,
            "memory_limit_mib": memory.total / 1024**2,
            "memory_percent": memory.percent,
        }
    )
    start = time.time()
    result = docker(
        "stats",
        "--no-stream",
        "--format",
        "{{json .}}",
        gateway,
        locust,
        timeout=15,
        check=False,
    )
    end = time.time()
    if result.returncode:
        # A stopped Locust container at the final sample is a normal race.
        if inspect(locust)[0]["State"]["Running"]:
            raise RuntimeError(f"Docker statistics failed: {result.stderr}")
        return now
    raw_rows = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    with (output / "docker-stats.jsonl").open("a", encoding="utf-8") as file:
        for row in raw_rows:
            file.write(
                json.dumps({"start_epoch": start, "end_epoch": end, **row}) + "\n"
            )
    for row in raw_rows:
        if gateway.startswith(row["ID"]):
            role = "gateway"
        elif locust.startswith(row["ID"]):
            role = "locust"
        else:
            raise RuntimeError("Unexpected container in Docker statistics")
        if row["CPUPerc"] == "--" or row["MemUsage"] == "--":
            continue
        used, limit = row["MemUsage"].split("/")
        writer.writerow(
            {
                "scope": role,
                "start_epoch": start,
                "end_epoch": end,
                "cpu_percent": float(row["CPUPerc"].rstrip("%")),
                "memory_mib": mib(used),
                "memory_limit_mib": mib(limit),
                "memory_percent": float(row["MemPerc"].rstrip("%")),
                "pids": row["PIDs"],
                "net_io": row["NetIO"],
                "block_io": row["BlockIO"],
            }
        )
    return now


def save_logs(path, result):
    path.write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")


def run_once(args, suite, index, project, env, images, commit):
    output = suite / f"run-{index:02d}"
    output.mkdir()
    relative = output.relative_to(TARGET).as_posix()
    locust_name = f"{project}-load-{index:02d}"
    record = {"run": index, "valid": False, "passed": False, "errors": []}
    gateway = None
    locust = None
    interrupted = False
    try:
        if revision() != commit:
            raise RuntimeError("Repository changed during benchmark suite")
        compose(
            project,
            env,
            "up",
            "-d",
            "--no-build",
            "--pull",
            "never",
            "--wait",
            "--wait-timeout",
            "90",
            "gateway",
            timeout=120,
        )
        gateway = compose(project, env, "ps", "-q", "gateway").stdout.strip()
        if not gateway:
            raise RuntimeError("Gateway container not found")
        initial = inspect(gateway)[0]
        verify_container(initial, "gateway", images["gateway"], args.workers)
        deadline = time.monotonic() + 30
        while True:
            startup_logs = docker("logs", gateway)
            logs = startup_logs.stdout + startup_logs.stderr
            if len(re.findall(r"Started server process \[\d+\]", logs)) >= args.workers:
                break
            if time.monotonic() >= deadline:
                raise RuntimeError("Not all gateway workers reported startup")
            time.sleep(1)
        record["clock"] = clock_probe(gateway)
        compose(
            project,
            env,
            "run",
            "-d",
            "--no-deps",
            "-T",
            "--name",
            locust_name,
            "--pull",
            "never",
            "--entrypoint",
            "python",
            "locust",
            "-m",
            "load_tests.benchmark_worker",
            "--scenario",
            args.scenario,
            "--users",
            str(args.users),
            "--spawn-rate",
            str(args.spawn_rate),
            "--warmup",
            str(args.warmup),
            "--duration",
            str(args.duration),
            "--output",
            f"/workspace/artifacts/{relative}",
            timeout=60,
        )
        locust_info = inspect(locust_name)[0]
        locust = locust_info["Id"]
        verify_container(locust_info, "locust", images["locust"], args.workers)
        record["containers"] = {"gateway": gateway, "locust": locust}
        record["image_ids"] = images
        timeout = max(60, math.ceil(args.users / args.spawn_rate) + 30)
        deadline = time.monotonic() + timeout + args.warmup + args.duration + 60
        psutil.cpu_percent(interval=None)
        previous_host = time.time()
        with (output / "resources.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=RESOURCE_FIELDS)
            writer.writeheader()
            while True:
                gateway_info, locust_info = inspect(gateway, locust)
                if not gateway_info["State"]["Running"]:
                    raise RuntimeError("Gateway stopped during benchmark")

                health_state = gateway_info["State"].get("Health", {})

                if health_state.get("Status") != "healthy":
                    (output / "gateway-health-failure.json").write_text(
                        json.dumps(
                            gateway_info["State"],
                            indent=2,
                        ),
                        encoding="utf-8",
                    )

                    raise RuntimeError("Gateway became unhealthy")

                if not locust_info["State"]["Running"]:
                    break
                if time.monotonic() > deadline:
                    raise RuntimeError("Benchmark exceeded its execution deadline")
                tick = time.monotonic()
                previous_host = capture_resources(
                    writer, gateway, locust, previous_host, output
                )
                file.flush()
                time.sleep(max(0, 1 - (time.monotonic() - tick)))
        record["locust_exit_code"] = locust_info["State"]["ExitCode"]
        window = json.loads((output / "window.json").read_text(encoding="utf-8"))
        record["window"] = window
        if (
            abs(
                window["end_epoch"] - window["start_epoch"] - window["duration_seconds"]
            )
            > 1
        ):
            raise RuntimeError("Wall clock changed during measurement")
        if window["duration_seconds"] < args.duration:
            raise RuntimeError("Measurement ended early")
        record["requests"] = analyze_requests(
            output / "requests.csv", window, args.scenario
        )
        record["resources"] = resource_summary(
            output / "resources.csv", window, record["clock"]
        )
        final_gateway = inspect(gateway)[0]
        logs = docker("logs", gateway)
        server_starts = len(
            re.findall(r"Started server process \[\d+\]", logs.stdout + logs.stderr)
        )
        if (
            not final_gateway["State"]["Running"]
            or final_gateway["State"]["Health"]["Status"] != "healthy"
            or final_gateway["RestartCount"]
            or final_gateway["State"].get("OOMKilled")
            or server_starts != args.workers
        ):
            raise RuntimeError("Gateway restarted or worker startup count changed")
        if locust_info["RestartCount"] or locust_info["State"].get("OOMKilled"):
            raise RuntimeError("Locust restarted or was OOM-killed")
        if revision() != commit:
            raise RuntimeError("Repository changed during experiment")
        record["valid"] = True
        record["passed"] = bool(window["passed"] and record["locust_exit_code"] == 0)
        if not record["passed"]:
            record["errors"].append(
                "Unexpected request failures or nonzero Locust exit"
            )
    except KeyboardInterrupt:
        record["errors"].append("Interrupted by user")
        interrupted = True
    except Exception as exc:
        record["errors"].append(str(exc))
    finally:
        # Explicit removal of this run's named one-off container; never prune globally.
        for role, target in (("gateway", gateway), ("locust", locust)):
            if target:
                try:
                    save_logs(output / f"{role}.log", docker("logs", target))
                except Exception as exc:
                    record["errors"].append(f"{role} log capture: {exc}")
                    record["valid"] = False
                    record["passed"] = False
        try:
            docker("rm", "-f", locust or locust_name, check=False)
            compose(project, env, "down", "--remove-orphans", timeout=90)
            leftovers = docker(
                "ps", "-aq", "--filter", f"label=com.docker.compose.project={project}"
            ).stdout.strip()
            networks = docker(
                "network",
                "ls",
                "-q",
                "--filter",
                f"label=com.docker.compose.project={project}",
            ).stdout.strip()
            if leftovers or networks:
                raise RuntimeError("Benchmark project resources remain")
        except Exception as exc:
            record["errors"].append(f"Cleanup: {exc}")
            record["valid"] = False
            record["passed"] = False
        save_json(output / "result.json", record)
    return record, interrupted


def aggregate(records):
    valid = [record for record in records if record["valid"]]
    fields = ("rps", "goodput_rps", "p95_ms", "p99_ms", "error_rate_percent")
    summary = {}
    for field in fields:
        values = [record["requests"]["aggregate"][field] for record in valid]
        if values:
            summary[field] = {
                "median": statistics.median(values),
                "min": min(values),
                "max": max(values),
            }
    resources = {}
    for scope in ("host", "gateway", "locust"):
        resources[scope] = {}
        for field in ("mean_cpu_percent", "max_memory_mib"):
            values = [record["resources"][scope][field] for record in valid]
            if values:
                resources[scope][field] = {
                    "median": statistics.median(values),
                    "min": min(values),
                    "max": max(values),
                }
    return {"valid_runs": len(valid), "metrics": summary, "resources": resources}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=EXPECTED, required=True)
    parser.add_argument("--workers", type=int, choices=(1, 2, 4, 8), required=True)
    parser.add_argument("--users", type=int, required=True)
    parser.add_argument("--spawn-rate", type=float, default=10)
    parser.add_argument("--warmup", type=float, default=30)
    parser.add_argument("--duration", type=float, default=180)
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--cooldown", type=float, default=60)
    parser.add_argument(
        "--smoke", action="store_true", help="Label a non-baseline trial"
    )
    parser.add_argument("--environment-id", default="SG-LOCAL-WIN-001")
    parser.add_argument("--power-mode", default="not recorded")
    parser.add_argument(
        "--power-source", choices=("ac", "battery", "unknown"), default="unknown"
    )
    args = parser.parse_args(argv)
    numbers = (args.spawn_rate, args.warmup, args.duration, args.cooldown)
    if (
        args.users < 1
        or args.repetitions < 1
        or not all(math.isfinite(number) for number in numbers)
        or args.spawn_rate <= 0
        or args.warmup < 0
        or args.duration <= 0
        or args.cooldown < 0
    ):
        parser.error("Invalid benchmark parameters")
    if not args.smoke and (
        args.warmup < 30
        or args.duration < 180
        or args.repetitions < 3
        or args.cooldown < 60
    ):
        parser.error("Shortened protocol requires --smoke; not a controlled baseline")
    return args


def main(argv=None):
    args = parse_args(argv)
    suite_id = datetime.now(UTC).strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
    suite = TARGET / f"{args.scenario}-w{args.workers}-u{args.users}-{suite_id}"
    suite.mkdir(parents=True)
    project = f"sg-bench-{suite_id}"
    summary = {
        "suite": suite.name,
        "project": project,
        "parameters": vars(args),
        "runs": [],
        "errors": [],
    }
    interrupted = False
    print(f"Artifacts: {suite}", flush=True)
    try:
        commit = revision()
        env = os.environ.copy()
        env.update(
            {
                "SG_GIT_REVISION": commit,
                "SG_GATEWAY_WORKERS": str(args.workers),
                "SG_GATEWAY_CPUS": "8.0",
                "SG_GATEWAY_MEMORY": "3g",
                "SG_LOCUST_CPUS": "4.0",
                "SG_LOCUST_MEMORY": "2g",
            }
        )
        summary["git_revision"] = commit
        summary["limits"] = LIMITS
        summary["host"] = {
            "platform": platform.platform(),
            "python": sys.version,
            "psutil": psutil.__version__,
            "logical_cpus": psutil.cpu_count(),
            "memory_bytes": psutil.virtual_memory().total,
        }
        save_json(suite / "summary.json", summary)
        save_logs(suite / "docker-version.txt", docker("version"))
        save_logs(suite / "compose-version.txt", docker("compose", "version"))
        save_logs(
            suite / "docker-info.txt",
            docker(
                "info",
                "--format",
                "OS={{.OperatingSystem}} CPUs={{.NCPU}} MemoryBytes={{.MemTotal}} Kernel={{.KernelVersion}}",
            ),
        )
        if os.name == "nt":
            save_logs(suite / "power-plan.txt", command("powercfg", "/getactivescheme"))
        save_logs(suite / "running-containers-before.txt", docker("ps"))
        config = compose(project, env, "config", "--format", "json")
        resolved = json.loads(config.stdout)
        save_json(suite / "compose-resolved.json", resolved)
        # The existing gateway tag is shared: do not run two suites concurrently.
        save_logs(
            suite / "build.log", compose(project, env, "build", "gateway", timeout=900)
        )
        save_logs(
            suite / "pull.log", compose(project, env, "pull", "locust", timeout=300)
        )
        images = {}
        for role in LIMITS:
            image = resolved["services"][role]["image"]
            details = json.loads(docker("image", "inspect", image).stdout)[0]
            images[role] = details["Id"]
            save_json(suite / f"{role}-image.json", details)
            save_logs(
                suite / f"{role}-runtime.txt",
                docker(
                    "run",
                    "--rm",
                    "--entrypoint",
                    "python",
                    images[role],
                    "--version",
                    timeout=60,
                ),
            )
            save_logs(
                suite / f"{role}-pip-freeze.txt",
                docker(
                    "run",
                    "--rm",
                    "--entrypoint",
                    "python",
                    images[role],
                    "-m",
                    "pip",
                    "freeze",
                    timeout=60,
                ),
            )
            if (
                role == "gateway"
                and details["Config"]["Labels"].get("org.opencontainers.image.revision")
                != commit
            ):
                raise RuntimeError("Gateway image revision does not match Git HEAD")
        summary["image_ids"] = images
        for index in range(1, args.repetitions + 1):
            print(f"Repetition {index}/{args.repetitions}", flush=True)
            record, stopped = run_once(args, suite, index, project, env, images, commit)
            summary["runs"].append(record)
            print(f"  valid={record['valid']} passed={record['passed']}", flush=True)
            save_json(suite / "summary.json", summary)
            if stopped:
                interrupted = True
                break
            if not record["valid"]:
                # Infrastructure failures invalidate comparability; stop and investigate.
                break
            if index < args.repetitions:
                time.sleep(args.cooldown)
    except KeyboardInterrupt:
        interrupted = True
        summary["errors"].append("Interrupted by user")
    except Exception as exc:
        summary["errors"].append(str(exc))
    finally:
        summary["aggregation"] = aggregate(summary["runs"])
        summary["passed"] = (
            not interrupted
            and not summary["errors"]
            and len(summary["runs"]) == args.repetitions
            and all(record["passed"] for record in summary["runs"])
        )
        save_json(suite / "summary.json", summary)
    print(f"Suite passed: {summary['passed']} | {suite / 'summary.json'}", flush=True)
    return 130 if interrupted else int(not summary["passed"])


if __name__ == "__main__":
    raise SystemExit(main())
