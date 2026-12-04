"""Run one Locust workload inside Linux; capture request completions by phase."""

import argparse
import csv
import json
import logging
import math
import time
from pathlib import Path

import gevent
from gevent.event import Event
from locust.env import Environment

from load_tests.locustfile import ExpensiveUser, HealthUser, MixedUser, SearchUser

SCENARIOS = {
    "health": HealthUser,
    "search": SearchUser,
    "expensive": ExpensiveUser,
    "mixed": MixedUser,
}
FIELDS = [
    "phase",
    "completed_epoch",
    "method",
    "endpoint",
    "latency_ms",
    "success",
    "error",
]


def run(args):
    """Measure completion events in a monotonic-clock observation window."""
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    environment = Environment(
        user_classes=[SCENARIOS[args.scenario]],
        host="http://gateway:8000",
        stop_timeout=15,
    )
    runner = environment.create_local_runner()
    spawned = Event()
    phase = "ramp"
    counts = dict.fromkeys(("ramp", "warmup", "measurement", "drain"), 0)
    failures = dict.fromkeys(counts, 0)
    errors = []
    window = {"complete": False}

    @environment.events.spawning_complete.add_listener
    def on_spawn(user_count, **_kwargs):
        if user_count == args.users:
            spawned.set()

    @environment.events.user_error.add_listener
    def on_user_error(exception, **_kwargs):
        errors.append(str(exception))

    with (output / "requests.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()

        @environment.events.request.add_listener
        def on_request(request_type, name, response_time, exception, **_kwargs):
            try:
                if (
                    response_time is None
                    or not math.isfinite(response_time)
                    or response_time < 0
                ):
                    raise ValueError("Invalid response time")
                writer.writerow(
                    {
                        "phase": phase,
                        "completed_epoch": time.time(),
                        "method": request_type,
                        "endpoint": name,
                        "latency_ms": response_time,
                        "success": int(exception is None),
                        "error": "" if exception is None else str(exception)[:500],
                    }
                )
                counts[phase] += 1
                failures[phase] += int(exception is not None)
                if sum(counts.values()) % 100 == 0:
                    file.flush()
            except Exception as exc:
                errors.append(f"Request recording: {exc}")

        def hold(seconds):
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline:
                if runner.user_count != args.users or errors:
                    raise RuntimeError("Target users not maintained or workload error")
                gevent.sleep(max(0, min(1, deadline - time.monotonic())))
            if runner.user_count != args.users or errors:
                raise RuntimeError("Target users not maintained or workload error")

        try:
            window["ramp_start_epoch"] = time.time()
            runner.start(args.users, spawn_rate=args.spawn_rate)
            spawn_timeout = max(60, math.ceil(args.users / args.spawn_rate) + 30)
            if not spawned.wait(timeout=spawn_timeout):
                raise RuntimeError("Timed out waiting for target users")
            window["spawned_epoch"] = time.time()
            phase = "warmup"
            logging.info("Warm-up started: %s users", runner.user_count)
            hold(args.warmup)
            file.flush()
            start = time.monotonic()
            window["start_epoch"] = time.time()
            phase = "measurement"
            logging.info("Measurement started")
            hold(args.duration)
            phase = "drain"
            window["end_epoch"] = time.time()
            window["duration_seconds"] = time.monotonic() - start
            window["complete"] = True
            logging.info("Measurement ended; draining")
        except Exception as exc:
            errors.append(str(exc))
            logging.exception("Workload did not complete")
        finally:
            phase = "drain"
            try:
                runner.quit()
            except Exception as exc:
                errors.append(f"Runner shutdown: {exc}")

    window["drain_end_epoch"] = time.time()
    total = environment.stats.total
    window.update(
        {
            "phase_counts": counts,
            "phase_failures": failures,
            "locust_requests": total.num_requests,
            "locust_failures": total.num_failures,
            "errors": errors,
            "user_exceptions": len(runner.exceptions),
            "locust_cpu_warning": bool(runner.cpu_warning_emitted),
        }
    )
    valid = (
        window["complete"]
        and not errors
        and not runner.exceptions
        and sum(counts.values()) == total.num_requests
        and sum(failures.values()) == total.num_failures
        and counts["measurement"] > 0
    )
    window["valid"] = bool(valid)
    window["passed"] = bool(valid and not sum(failures.values()))
    (output / "window.json").write_text(json.dumps(window, indent=2), encoding="utf-8")
    return 0 if window["passed"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=SCENARIOS, required=True)
    parser.add_argument("--users", type=int, required=True)
    parser.add_argument("--spawn-rate", type=float, required=True)
    parser.add_argument("--warmup", type=float, required=True)
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    values = (args.spawn_rate, args.warmup, args.duration)
    if (
        args.users < 1
        or not all(math.isfinite(value) for value in values)
        or args.spawn_rate <= 0
        or args.warmup < 0
        or args.duration <= 0
    ):
        parser.error("Invalid workload parameters")
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
