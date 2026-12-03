# SentinelGraph — Benchmark Environment

## 1. Environment Identification

| Parameter | Value |
|---|---|
| Environment ID | SG-LOCAL-WIN-001 |
| Environment type | Local development and benchmarking |
| Hardware verification date | Pending |
| Application revision | Recorded separately for each run |
| Benchmark methodology | [methodology.md](methodology.md) |

This document describes the intended local reference benchmark environment. Historical runs must not be assumed to have used every configuration listed here.

## 2. Hardware Configuration

| Component | Specification |
|---|---|
| Manufacturer | Acer |
| Laptop model | Predator Helios Neo 16 |
| Processor | Intel Core i7-14700HX |
| Physical CPU cores | 20, pending command verification |
| Logical processors | 28, pending command verification |
| Installed RAM | 16 GB, pending verification |
| RAM speed | Not recorded |
| GPU | NVIDIA GeForce RTX 4050 Laptop GPU |
| GPU driver version | Pending |
| Storage | 512 GB SSD, pending verification |
| Storage interface | Pending |

The GPU is not expected to accelerate the initial FastAPI request-handling benchmarks.

Hardware specifications must be updated after verification.

## 3. Operating System

| Parameter | Value |
|---|---|
| Operating system | Windows 11 |
| OS version | Pending |
| OS build | Pending |
| Architecture | Pending |
| Power plan | Pending |
| PredatorSense operating mode | Pending |
| Power source during benchmark | Recorded per run |

## 4. Software Environment

The following software versions were observed during the previous repository audit. Verify current versions before conducting new benchmarks.

| Software | Previously observed version |
|---|---|
| Python | 3.14.10 |
| FastAPI | 0.162.0 |
| Uvicorn | 0.54.0 |
| Pydantic | 2.14.2 |
| Pydantic Settings | 2.16.2 |
| Starlette | 1.10.0 |
| Locust | 2.47.0 |
| psutil | 7.2.2 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| Coverage.py | 7.17.1 |
| Ruff | 0.17.3 |
| pip | 26.3 |
| Docker | 29.10.1 |
| Docker Compose | v5.8.1 |
| NVIDIA driver | 621.47 |

Production and development dependency declarations are maintained in `requirements.txt` and `requirements-dev.txt`.

The actual installed dependency snapshot should be captured for each controlled benchmark configuration.

## 5. Application Execution

| Parameter | Configuration |
|---|---|
| Application framework | FastAPI |
| ASGI server | Uvicorn |
| Execution mode | Recorded per run |
| Worker count | Recorded per run |
| Gateway replica count | Recorded per run |
| Application reload | Disabled for controlled benchmarks |
| Host | Recorded per run |
| Port | Recorded per run |
| Logging configuration | Recorded per run |
| Application commit | Recorded per run |

Host-based and container-based execution must be treated as separate benchmark configurations unless their equivalence is established.

## 6. Load-Generation Environment

| Parameter | Configuration |
|---|---|
| Load-generation framework | Locust |
| Workload definition | `load_tests/locustfile.py` |
| Workload execution mode | Recorded per run |
| Load generator location | Recorded per run |
| Target virtual users | Scenario-specific |
| Spawn rate | Scenario-specific |
| Wait-time configuration | Scenario-specific |
| Task distribution | Scenario-specific |
| Measurement duration | Scenario-specific |

The intended initial controlled benchmark topology uses the same local machine for application execution and load generation.

This topology introduces shared-resource contention and is not representative of independently provisioned production infrastructure.

## 7. Resource Monitoring

| Parameter | Configuration |
|---|---|
| Monitoring library | psutil |
| Existing monitoring script | `scripts/monitor.py` |
| Target sampling interval | 1 second |
| System CPU utilization | Record where available |
| Application CPU utilization | Record where available |
| Load-generator CPU utilization | Record where available |
| System memory utilization | Record where available |
| Application memory utilization | Record where available |

The monitoring script must be inspected to establish which metrics it actually collects.

Unimplemented monitoring capabilities must not be reported as available measurements.

## 8. Container Environment

Complete this section for container-based benchmark runs.

| Parameter | Value |
|---|---|
| Container runtime version | Pending |
| Docker Compose version | Pending |
| Docker backend | Pending |
| Available container CPU resources | Pending |
| Available container memory | Pending |
| Application image identifier | Recorded per run |
| Container resource limits | Recorded per run |
| Number of containers | Recorded per run |

## 9. Environmental Controls

For controlled benchmark runs:

- Keep the machine connected to AC power.
- Record the active power plan and performance mode.
- Minimize unrelated background applications.
- Maintain consistent application logging settings.
- Record worker and replica configurations.
- Use consistent dependency versions for comparative experiments.
- Allow the machine to recover between runs.
- Record significant thermal or resource-related abnormalities where observable.

## 10. Known Limitations

- Initial measurements use development-grade laptop hardware.
- The application and load generator may compete for shared system resources.
- CPU turbo behavior and thermal conditions may vary.
- Windows and container execution environments may behave differently.
- Local loopback traffic does not represent production network latency.
- Simulated endpoints do not represent actual LLM inference.
- Local Uvicorn workers do not represent independent distributed gateway replicas.

## 11. Verification Commands

Hardware and operating system:

```powershell
Get-CimInstance Win32_ComputerSystem |
    Select-Object Manufacturer, Model, TotalPhysicalMemory

Get-CimInstance Win32_Processor |
    Select-Object Name, NumberOfCores, NumberOfLogicalProcessors

Get-CimInstance Win32_PhysicalMemory |
    Select-Object Capacity, Speed, ConfiguredClockSpeed

Get-CimInstance Win32_OperatingSystem |
    Select-Object Caption, Version, BuildNumber, OSArchitecture

Get-PhysicalDisk |
    Select-Object FriendlyName, MediaType, BusType, Size

powercfg /getactivescheme

nvidia-smi
```

Software:

```powershell
python --version
python -m pip --version
python -m pip freeze
docker --version
docker compose version
```

Repository:

```powershell
git branch --show-current
git rev-parse HEAD
git status --porcelain
```

## 12. Environment Change Policy

Create a new environment identifier or record an environment revision when significant hardware, operating system, Python, dependency, deployment, or resource allocation changes occur.

Performance comparisons across different environments must explicitly document their differences.

---

**Environment verification status:** Pending completion of the hardware and software inventory.
