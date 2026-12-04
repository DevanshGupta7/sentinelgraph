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

The following versions were verified in the Windows host development environment on 2026-12-03. Installed package metadata does not establish runtime compatibility. Native Locust execution subsequently failed during gevent initialization due to a Windows Application Control restriction. Container runtime versions must be recorded separately.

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

| Parameter | Configuration |
|---|---|
| Load generator | Locust |
| Entry point | `load_tests/locustfile.py` |
| Workload definitions | [workloads.md](workloads.md) |
| Implemented scenario classes | HealthUser, SearchUser, ExpensiveUser, MixedUser |
| User wait-time distribution | `between(0.1, 0.5)` |
| Expected mean wait time | 300 ms |
| Configured request timeout | 10 seconds (HTTP client timeout, not a total wall-clock deadline) |
| Target virtual users and spawn rate | Scenario-specific |
| Run duration and measurement window | Recorded per run |

The modular workload source and Docker class discovery were verified on 2026-12-04. ExpensiveUser recorded 43 requests and zero failures in the supplied smoke-test CSV. Runtime evidence for the other three scenarios has not been supplied. Historical k6 workloads must not be assumed to match current Locust workloads.

Hybrid smoke testing and fully containerized controlled benchmarking are distinct execution topologies. Both share physical host resources.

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

### 9.1 — Container Infrastructure

| Parameter | Value |
|---|---|
| Docker client version | 29.10.1 |
| Docker client build | c48360f |
| Docker Compose version | v5.8.1 |
| Docker engine availability | Verified operational on 2026-12-04; server version not recorded |
| Docker backend | WSL2, version 3.0.5.0 |
| Runtime OS and architecture | Linux, x86_64 |
| Docker kernel | 6.18.58.1-microsoft-standard-WSL2 |
| Custom `.wslconfig` | Configured (reported; file verification pending) |
| WSL configured memory limit | 10 GiB (verification pending) |
| WSL configured processors | 28 (verification pending) |
| WSL configured swap | 4 GiB (verification pending) |
| Docker VM reported CPU capacity | Previously 28 logical CPUs; re-verification pending |
| Docker VM reported memory capacity | Post-change measurement pending; previous: 8170573824 bytes (approximately 7.61 GiB) |
| Locust image | `locustio/locust:2.47.0` |
| Locust image digest | `sha256:90fdf5b9632e67bb556d17784095652871be68318c5074731d911d4caaa42cc3` |
| Locust container Python | 3.14.8 |
| Locust container dependencies | Locust 2.47.0; gevent 26.9.0; geventhttpclient 2.6.1; greenlet 3.5.6; psutil 7.2.2 |
| Benchmark Compose file | `compose.benchmark.yml` |
| Application image identity and resource limits | Record per benchmark run |

The reported Docker VM CPU and memory capacity represents the available virtualized environment, not dedicated per-container resource limits or current resource utilization. The configured WSL memory ceiling is not necessarily identical to Docker-reported usable memory. The new settings must be verified after restarting WSL and Docker Desktop.

### 9.2 — Task 2: Hybrid Smoke-Test Topology (Historical)

The initial verified Compose configuration used a hybrid environment in which the SentinelGraph API ran natively on Windows while Locust ran inside a Linux container, targeting `http://host.docker.internal:8000`.

The workload source mount was read-only, while the benchmark artifact output mount was read-write.

Native Windows Locust execution encountered an Application Control restriction while importing a gevent native extension. Containerized Linux execution avoided loading the affected Windows extension without requiring Windows security protections to be disabled.

This topology is retained as historical engineering context and is not the reference environment for formal Phase 0 performance benchmarks.

### 9.3 — Task 3: Fully Containerized Benchmark Topology

SentinelGraph's benchmark environment runs the API and Locust in separate Linux containers managed through `compose.benchmark.yml`.

| Parameter | Configuration |
|---|---|
| Compose project | `sentinelgraph-benchmark` |
| API service | `gateway` |
| API image | `sentinelgraph:benchmark` |
| API Python runtime | 3.14.10 |
| API runtime UID/GID | 10001:10001 |
| Load generator service | `locust` |
| Locust version | 2.47.0 |
| Locust Python runtime | 3.14.8 |
| Network driver | Bridge |
| Application target | `http://gateway:8000` |
| API host port publication | None |
| Locust UI binding | `127.0.0.1:8089` |
| Application workers | 1 by default |
| Automatic restart | Disabled |
| Application health check | Enabled |
| Base image references | Digest-pinned |
| Workload source mount | Read-only |
| Artifact storage | Read-write host bind mount |

The fully containerized topology is the intended reference environment for controlled Phase 0 benchmarks.

The load generator communicates with the gateway through Docker's internal Compose network using service-name resolution. Application requests do not require publication of the gateway port to the Windows host.

Application and load-generation containers continue to share physical host and Docker VM resources. Containerization provides environment isolation and improved reproducibility but does not eliminate resource contention.

#### Benchmark Worker and Resource Configuration

The benchmark Compose environment supports configurable Uvicorn workers and container resource limits.

| Variable | Default | Purpose |
|---|---|---|
| `SG_GATEWAY_WORKERS` | `1` | Gateway worker process count |
| `SG_GATEWAY_CPUS` | `8.0` | Gateway CPU limit |
| `SG_GATEWAY_MEMORY` | `3g` | Gateway memory limit |
| `SG_LOCUST_CPUS` | `4.0` | Load-generator CPU limit |
| `SG_LOCUST_MEMORY` | `2g` | Load-generator memory limit |

Supported worker configurations for initial scaling experiments are 1, 2, 4, and 8 workers. Resource limits must remain constant when worker count is the independent experimental variable.

CPU limits represent CPU-time quotas rather than dedicated physical cores. Memory limits represent maximum permitted container memory usage rather than reserved memory. The gateway limits apply to the entire container, including all Uvicorn workers, rather than to each worker individually.

The existing `/health` endpoint and Compose health checks provide basic application availability verification. They do not independently establish that every worker is ready, that the application is operating at its maximum capacity, or that performance targets have been met.

**Verification status:** G3.3.4 inspection output confirms the configured worker counts, observed worker processes, gateway health, CPU quota of 8 CPUs (8000000000 NanoCPUs), and memory limit of 3 GiB (3221225472 bytes) for the 1-, 2-, and 4-worker configurations. Internal health probes returned healthy responses for these configurations. The 8-worker container reached a healthy state, but its complete inspection and final verification summary have not been supplied. Locust limits of 4 CPUs and 2 GiB are configured values; effective container limits have not been independently verified in the supplied output. Compose defaults are documented as supplied and should be checked against the resolved Compose configuration.

These observations are configuration and startup verification evidence, not controlled worker-scaling measurements. Record the effective worker count and resource limits for each formal benchmark run.

### 9.4 — Benchmark Reproducibility and Measurement Controls

The following configuration and measurement controls must be established and recorded before formal performance benchmarks begin:

- Application image ID, digest where available, and source Git revision.
- Application dependency versions.
- Effective worker configuration and explicit CPU and memory resource limits (configurable; record and verify per run).
- Application and load-generator resource monitoring.
- Automated benchmark execution and artifact validation.
- Warm-up, measurement and cooldown window definitions.
- Final statistics collection and consistency verification.

Worker and resource configuration is documented in Section 9.3. Remaining verification and measurement controls will be finalized during subsequent Task 3 subtasks.

### 9.5 — Baseline Validity

Hybrid container-to-host networking, fully containerized bridge networking and native loopback networking represent distinct measurement environments. Results obtained from these environments must not be treated as directly equivalent without appropriate experimental controls.

Smoke-test observations constitute functional verification evidence only. They must not be represented as the official controlled performance baseline.

Formal Phase 0 performance claims must be supported by reproducible benchmark configurations, validated measurement artifacts and explicitly documented experimental conditions.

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
- Local host or container-network traffic rather than production network conditions.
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

### WSL and Docker Resource Allocation

```powershell
Get-Content "$env:USERPROFILE\.wslconfig"
wsl --version
docker info --format 'CPUs={{.NCPU}} MemoryBytes={{.MemTotal}}'
$memoryBytes = [long](docker info --format '{{.MemTotal}}')
[math]::Round($memoryBytes / 1GB, 2)
```

Record the actual Docker CPU count and memory capacity after applying the WSL configuration and restarting Docker Desktop. The `.wslconfig` contents establish configured values, not independently measured effective swap or memory capacity.

### Repository

```powershell
git branch --show-current
git rev-parse HEAD
git status --porcelain
```

## 13. Historical Environments

[SG-LOCAL-WIN-000](environments/SG-LOCAL-WIN-000/environment.md) records incomplete historical environment metadata. Its association with specific k6 artifacts must be verified independently. The Windows dependency snapshot for SG-LOCAL-WIN-001 is [available here](environments/SG-LOCAL-WIN-001/pip-freeze-2026-12-03.txt).

## 14. Environment Change Policy

Create a new environment identifier or record an environment revision when significant hardware, operating system, software dependency, deployment, power configuration, or resource allocation changes occur.

Performance comparisons across different environments must explicitly document relevant differences.

### Environment revision — WSL resource allocation (2026-12-04)

| Parameter | Previous configuration | New configuration |
|---|---|---|
| WSL memory limit | Default | 10 GiB (verification pending) |
| Docker-reported memory | 8170573824 bytes (approximately 7.61 GiB) | Actual output pending |
| Custom `.wslconfig` | Absent | Configured (reported; verification pending) |
| WSL processors | 28 logical CPUs reported by Docker | 28 configured (verification pending) |
| Configured swap | Default | 4 GiB (verification pending) |

This revision records the intended resource allocation change under SG-LOCAL-WIN-001. Preserve the previous environment values for historical smoke-test provenance. Do not attribute the new resource configuration to earlier runs. Record the post-change Docker inventory and verification date before using this revision for controlled benchmarks.

---

**Inventory verification status:** Hardware specifications and installed software versions verified on 2026-12-03. Docker runtime inventory, image digest, container dependency versions and workload discovery verified on 2026-12-04 at repository revision `574387c` (abbreviated). The WSL resource allocation revision dated 2026-12-04 is pending post-change verification. Benchmark-specific power, thermal and execution conditions remain subject to individual run verification.
