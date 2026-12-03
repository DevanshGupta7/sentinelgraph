# SentinelGraph — Benchmark Environment

## 1. Environment Identification

| Parameter | Value |
|---|---|
| Environment ID | SG-LOCAL-WIN-001 |
| Environment type | Local development and benchmarking |
| Inventory verification date | 2026-12-03 |
| Repository branch at verification | `starting` |
| Repository commit at verification | `b8d1b44c345d6c1c504d6e4db317fbf4b21f42fa` |
| Working tree at verification | Clean |
| Benchmark methodology | [methodology.md](methodology.md) |

This document describes the verified local reference environment as of the inventory date.

Historical benchmarks must not be assumed to have used every configuration listed here. Individual benchmark runs must record their own execution environment, application revision, workload configuration, and relevant limitations.

## 2. Hardware Configuration

| Component | Verified specification |
|---|---|
| Manufacturer | Acer |
| System model | Predator PHN16-72 |
| Product family | Predator Helios Neo 16 |
| Processor | Intel Core i7-14700HX |
| Physical CPU cores | 20 |
| Logical processors | 28 |
| WMI-reported maximum clock speed | 2100 MHz |
| Installed physical memory | 16 GiB (17179869184 bytes) |
| System-reported physical memory | 16869548032 bytes |
| Reported memory speed | 5600 MT/s |
| Configured memory speed | 5600 MT/s |
| Integrated GPU | Intel UHD Graphics |
| Dedicated GPU | NVIDIA GeForce RTX 4050 Laptop GPU |
| NVIDIA-reported GPU memory | 6141 MiB |
| Storage model | NVMe HFS512GEJ9X125N |
| Storage type | SSD |
| Storage interface | NVMe |
| Storage capacity | 512110190592 bytes (approximately 512 GB) |
| Storage health | Healthy at inventory time |

The WMI-reported clock-speed value must not be interpreted as the processor's maximum turbo frequency or its actual operating frequency during benchmark execution.

The dedicated GPU is not expected to accelerate the current FastAPI request-handling workloads.

## 3. Graphics Drivers

| Component | Version |
|---|---|
| Intel graphics driver | 32.0.101.7092 |
| NVIDIA Windows driver | 32.0.16.2147 |
| NVIDIA driver version | 621.47 |
| NVIDIA-SMI version | 621.47 |
| CUDA UMD version reported by NVIDIA-SMI | 13.5 |
| NVIDIA driver model | WDDM |

The CUDA version reported by NVIDIA-SMI does not establish that the corresponding CUDA Toolkit is installed.

GPU utilization and temperature observed during hardware inventory are not benchmark measurements.

## 4. Operating System and Power Configuration

| Parameter | Verified value |
|---|---|
| Operating system | Microsoft Windows 11 Home Single Language |
| Operating system version | 10.0.26300 |
| Build number | 26300 |
| Architecture | 64-bit |
| Active power scheme | Acer |
| Power scheme GUID | `f55e1e9d-df86-49dd-bb44-b32fa7017ff8` |
| PredatorSense operating mode | Not recorded |
| Benchmark power source | Record per run |
| Thermal conditions | Record per run where available |

Power-plan and operating-mode settings must be recorded for controlled benchmark runs. The active power scheme alone does not establish actual CPU frequency, thermal behavior, or power consumption.

## 5. Software Environment

The following versions were verified on 2026-12-03.

| Software | Version |
|---|---|
| Python | 3.14.10 |
| pip | 26.3 |
| FastAPI | 0.162.0 |
| Uvicorn | 0.54.0 |
| Pydantic | 2.14.2 |
| Pydantic Settings | 2.16.2 |
| Starlette | 1.10.0 |
| python-dotenv | 1.2.4 |
| Locust | 2.47.0 |
| psutil | 7.2.2 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| Coverage.py | 7.17.1 |
| Ruff | 0.17.3 |
| httpx2 | 2.17.0 |
| Docker | 29.10.1 |
| Docker Compose | v5.8.1 |

Production and development dependency declarations are maintained in `requirements.txt` and `requirements-dev.txt`.

The local development environment uses an isolated Python virtual environment located at `.venv/`.

Complete installed dependency snapshots should be captured for controlled benchmark runs using:

```bash
python -m pip freeze
```

A local dependency snapshot is an environment record, not necessarily a portable dependency lock file.

## 6. Application Execution

| Parameter | Configuration |
|---|---|
| Application framework | FastAPI |
| ASGI server | Uvicorn |
| Execution mode | Recorded per run |
| Worker count | Recorded per run |
| Gateway replica count | Recorded per run |
| Application reload | Disabled for new controlled benchmarks |
| Host and port | Recorded per run |
| Logging configuration | Recorded per run |
| Application commit | Recorded per run |

Local Uvicorn worker processes must not be represented as independently deployed gateway replicas.

Host-based and container-based execution are separate benchmark configurations unless their equivalence is demonstrated.

## 7. Load-Generation Environment

| Parameter | Current configuration |
|---|---|
| Load-generation framework | Locust |
| Workload definition | `load_tests/locustfile.py` |
| User class | `HttpUser` |
| User wait-time distribution | `between(0.1, 0.5)` |
| Minimum wait time | 100 ms |
| Maximum wait time | 500 ms |
| Expected mean wait time | 300 ms |
| Active task | `expensive_request` |
| HTTP method | POST |
| Active endpoint | `/api/expensive` |
| Request payload | `{"query": "test"}` |
| Active workload distribution | 100% expensive endpoint requests |
| Health-check workload | Disabled in current script |
| Search workload | Not present in current script |
| Explicit request timeout | Not configured in current script |
| Target virtual users | Scenario-specific |
| User spawn rate | Scenario-specific |
| Run duration | Scenario-specific |
| Warm-up and measurement window | Recorded per run |

The current workload configuration was verified by inspecting the supplied Locust implementation.

Historical search endpoint measurements must not be assumed to have used the current workload definition.

The intended initial controlled benchmark topology uses local application execution and load generation on the same machine. This introduces shared-resource contention.

## 8. Resource Monitoring

| Parameter | Current configuration |
|---|---|
| Monitoring library | psutil 7.2.2 |
| Monitoring script | `scripts/monitor.py` |
| Configured sampling delay | 1 second |
| Actual sampling interval | Approximately one second plus processing overhead |
| Output file | `system_metrics.csv` |
| Timestamp format | Local date and time, second-level precision |
| CPU measurement | System-wide CPU utilization |
| Memory measurement | System-wide memory utilization |
| Used memory | Available |
| Available memory | Available |
| Process-specific CPU utilization | Not implemented |
| Process-specific memory utilization | Not implemented |
| GPU monitoring | Not implemented |
| Thermal monitoring | Not implemented |

### Current CSV Schema

| Column | Meaning |
|---|---|
| `Timestamp` | Local measurement timestamp |
| `CPU_Percent` | System-wide CPU utilization |
| `RAM_Percent` | System-wide memory utilization |
| `RAM_Used_MB` | Used memory, calculated in MiB despite the column name |
| `RAM_Available_MB` | Available memory, calculated in MiB despite the column name |

### Monitoring Limitations

- The monitoring script overwrites its output file when restarted.
- The first non-blocking CPU reading may not represent a valid measurement interval.
- The sampling interval is approximate.
- Measurements include operating system and unrelated process activity.
- Application workers and the load generator are not measured separately.
- Timestamps do not explicitly include timezone offsets.
- Thermal conditions and CPU frequency are not collected.
- Binary memory units are labeled as decimal units in the current CSV schema.

Existing historical measurements will be preserved without retroactively changing their raw values or schema.

Monitoring improvements will be introduced before new controlled benchmark runs where required.

## 9. Container Environment

| Parameter | Value |
|---|---|
| Docker version | 29.10.1 |
| Docker build | c48360f |
| Docker Compose version | v5.8.1 |
| Docker engine availability | Not verified by version commands |
| Docker backend | Not recorded |
| Available container CPU resources | Not recorded |
| Available container memory | Not recorded |
| Application image identifier | Recorded per run |
| Container resource limits | Recorded per run |
| Container count | Recorded per run |

Docker client and Compose versions have been verified. Runtime availability, backend configuration, and resource allocation must be separately verified before container-based benchmarks.

## 10. Environmental Controls

For controlled benchmark runs:

- Keep the machine connected to AC power.
- Record the active power plan and PredatorSense mode.
- Minimize unrelated CPU-intensive and memory-intensive applications.
- Maintain consistent application logging configuration.
- Record application worker and replica configurations.
- Use consistent dependency versions across comparative experiments.
- Record the exact workload configuration and application revision.
- Allow the machine to recover between repeated experiments.
- Record significant thermal or resource-related abnormalities where observable.
- Preserve raw resource measurements using unique run identifiers.

## 11. Known Limitations

The initial benchmark environment has the following limitations:

- Development-grade laptop hardware rather than dedicated server infrastructure.
- Potential resource contention between application and load-generation processes.
- Operating system scheduling and background activity.
- Variable CPU frequency, thermal behavior, and power limits.
- System-wide rather than application-specific resource monitoring.
- Local loopback traffic rather than production network conditions.
- Simulated application workloads rather than actual LLM inference.
- Local worker scaling rather than distributed replica scaling.
- Incomplete environment metadata for historical experiments.

Results obtained in this environment must be described as local development benchmarks, not production-capacity measurements.

## 12. Verification Commands

### Hardware and Operating System

```powershell
Get-CimInstance Win32_ComputerSystem |
    Select-Object Manufacturer, Model, TotalPhysicalMemory

Get-CimInstance Win32_Processor |
    Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed

Get-CimInstance Win32_PhysicalMemory |
    Select-Object Capacity, Speed, ConfiguredClockSpeed

Get-CimInstance Win32_VideoController |
    Select-Object Name, DriverVersion

Get-PhysicalDisk |
    Select-Object FriendlyName, MediaType, BusType, Size, HealthStatus

Get-CimInstance Win32_OperatingSystem |
    Select-Object Caption, Version, BuildNumber, OSArchitecture

powercfg /getactivescheme

nvidia-smi
```

### Software

```powershell
python --version
python -m pip --version
python -m pip show fastapi uvicorn locust psutil
python -m pip freeze

docker --version
docker compose version
```

### Repository

```powershell
git branch --show-current
git rev-parse HEAD
git status --porcelain
```

## 13. Environment Change Policy

Create a new environment identifier or record an environment revision when significant hardware, operating system, software dependency, deployment, power configuration, or resource allocation changes occur.

Performance comparisons across different environments must explicitly document relevant differences.

---

**Inventory verification status:** Hardware specifications and installed software versions verified on 2026-12-03. Benchmark-specific power, thermal, workload, container-runtime, and execution conditions remain subject to individual run verification.

## Containerized Load-Generation Environment

SentinelGraph uses the official Locust Docker image for local load generation.

| Parameter | Configuration |
|---|---|
| Load generator | Locust |
| Locust image | `locustio/locust:2.47.0` |
| Container operating system | Linux |
| Container runtime | Docker Desktop |
| Benchmark configuration | `compose.benchmark.yml` |
| Application execution | Native Windows for initial smoke tests |
| Load generator execution | Linux container |
| Application target | `http://host.docker.internal:8000` |
| Load-test source mount | Read-only |
| Artifact output mount | Read-write |
| Docker backend | Record after verification |
| Docker CPU allocation | Record after verification |
| Docker memory allocation | Record after verification |

### Engineering Rationale

Native Windows Locust execution encountered an Application Control restriction while importing the gevent native extension.

Containerized execution provides a Linux-native runtime without requiring modification or disabling of Windows security protections.

### Experimental Limitations

The hybrid Windows application and Linux load-generator topology introduces virtualization and container-to-host networking overhead.

The application and load generator continue to share the physical host's resources.

Measurements collected using this topology must not be treated as equivalent to native loopback benchmarks or independently provisioned production infrastructure.

The execution topology, image identifier, software versions, and resource allocation must be recorded for each controlled benchmark configuration.