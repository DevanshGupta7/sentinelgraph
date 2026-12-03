# SentinelGraph — Historical Benchmark Environment

## Environment Identification

| Parameter | Value |
|---|---|
| Environment ID | SG-LOCAL-WIN-000 |
| Environment type | Historical local development environment |
| Associated experiment date | 2026-11-01 |
| Evidence source | Historical project discussions |
| Verification status | Partial |

## Hardware

| Component | Recorded information |
|---|---|
| Processor | Intel Core i5-8300H |
| Installed memory | Not recorded |
| GPU | NVIDIA GeForce GTX 1050 |
| GPU acceleration | Not used in the recorded benchmark workload |
| Storage | Not recorded |
| Laptop model | Not recorded |

## Software Environment

| Parameter | Recorded information |
|---|---|
| Operating system | Windows |
| Operating system build | Not recorded |
| Python version | Not verified |
| FastAPI version | Not verified |
| Uvicorn version | Not verified |
| Locust version | Not verified |
| Dependency snapshot | Not available in current evidence |

## Execution Topology

The historical experiments used the same local machine for FastAPI application execution and Locust workload generation.

Multiple Uvicorn worker configurations were evaluated.

The recorded workers represent local application processes rather than independently deployed distributed gateway replicas.

## Environmental Controls

The following conditions have not been established from the currently recovered historical evidence:

- Active power plan.
- CPU operating frequency.
- Thermal conditions.
- Background process activity.
- Exact dependency versions.
- Application commit hash.
- Resource allocation.
- Consistency of workload configurations.
- Warm-up and steady-state measurement windows.

## Limitations

Historical measurements from this environment must not be directly compared with measurements collected on SG-LOCAL-WIN-001 as though the hardware and execution conditions were identical.

Results associated with this environment are exploratory until their original supporting artifacts and experimental configurations have been inspected.

Missing metadata must remain unknown rather than being reconstructed using the current development environment.

## Evidence Policy

Additional historical information may be added when supported by original benchmark artifacts, repository history, screenshots, or contemporaneous experimental records.

Do not infer historical dependency versions or system configurations from the current machine.
