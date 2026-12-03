# SentinelGraph
### GraphRAG-Powered, Multi-Tenant AI Security Gateway

**Securing AI infrastructure through intelligent API protection, traffic intelligence, and graph-based security reasoning.**

[![SentinelGraph CI](https://github.com/DevanshGupta7/sentinelgraph/actions/workflows/ci.yml/badge.svg?branch=starting&event=push)](https://github.com/DevanshGupta7/sentinelgraph/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688.svg)](https://fastapi.tiangolo.com/)
[![Redis](https://img.shields.io/badge/Redis-Planned-red.svg)](https://redis.io/)
[![Neo4j](https://img.shields.io/badge/Neo4j-Planned-008CC1.svg)](https://neo4j.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 1. Project Overview

SentinelGraph is an intelligent API security gateway designed to protect modern AI-powered applications from abuse, suspicious traffic, unauthorized access, and resource exhaustion.

As organizations increasingly integrate Large Language Models (LLMs), AI agents, and external AI services into their applications, securing AI infrastructure becomes increasingly important.

Traditional API gateways primarily focus on request routing, authentication, and conventional rate limiting. SentinelGraph aims to extend these capabilities by combining API security, traffic analysis, machine learning, graph-based relationship detection, and Retrieval-Augmented Generation (RAG).

The system is being developed as a multi-tenant AI security gateway that can monitor API activity, identify suspicious behavioral patterns, and provide explainable security insights.

### Core Vision

Build an intelligent security layer between clients and AI-powered backend services that can:

- Authenticate and authorize API requests.
- Monitor and track incoming traffic.
- Enforce configurable rate limits and usage quotas.
- Detect suspicious traffic patterns using machine learning.
- Discover relationships between suspicious entities using graph databases.
- Generate contextual security explanations using GraphRAG.
- Support isolated environments for multiple organizations.

---

## 2. Problem Statement

AI-powered applications introduce new security and infrastructure challenges.

Some common problems include:

| Problem | Business Impact |
|---|---|
| API abuse | Unauthorized or excessive resource consumption |
| Uncontrolled API usage | Increased infrastructure and inference costs |
| Credential misuse | Unauthorized access to protected services |
| Traffic anomalies | Potential automated attacks or suspicious behavior |
| Distributed abuse | Difficulties identifying related malicious entities |
| Lack of explainability | Security teams struggle to understand why activity is suspicious |

For example, an organization operating an AI-powered customer support platform may experience:

1. A compromised API key generating excessive requests.
2. Multiple IP addresses accessing the same account.
3. Unexpected spikes in expensive LLM inference requests.
4. Repeated requests designed to exhaust API resources.
5. Difficulty connecting suspicious IP addresses, accounts, and API keys.

Traditional request-level monitoring may not provide enough contextual information to investigate these relationships.

### Proposed Solution

SentinelGraph aims to address these challenges through a layered architecture combining:

- API gateway security.
- Request monitoring and usage enforcement.
- Redis-backed distributed rate limiting.
- Machine learning-based anomaly detection.
- Neo4j-based relationship analysis.
- GraphRAG-powered security explanations.

---

## 3. Key Features

### Implemented

- FastAPI-based API gateway.
- API key authentication.
- Request tracking using unique request IDs.
- Request logging.
- Basic rate limiting.
- Health monitoring endpoint.
- Test endpoints for normal and expensive operations.
- Initial load-testing setup using k6.

### In Development

- Improved API gateway architecture.
- Automated request metrics collection.
- Structured security event tracking.
- Benchmarking and performance evaluation.

### Planned

- Redis-backed atomic sliding-window rate limiter.
- Multi-tenant organization management.
- Per-tenant API quotas and usage limits.
- Concurrency control.
- Machine learning-based anomaly detection.
- Neo4j-based entity relationship analysis.
- GraphRAG-powered security investigation.
- Context-aware security explanations.
- AI security analytics dashboard.

---

## 4. System Architecture

SentinelGraph follows a modular architecture designed to separate request handling, security enforcement, traffic analysis, and intelligence generation.

### High-Level Architecture

```text
                 CLIENT APPLICATIONS
                         |
                         v
              +----------------------+
              |   SENTINELGRAPH      |
              |    API GATEWAY       |
              +----------------------+
                         |
                         v
              +----------------------+
              | API KEY AUTHENTICATION|
              +----------------------+
                         |
                         v
              +----------------------+
              | REQUEST TRACKING     |
              | REQUEST VALIDATION   |
              +----------------------+
                         |
                         v
              +----------------------+
              | RATE LIMITING        |
              | QUOTA ENFORCEMENT    |
              +----------------------+
                         |
                         v
              +----------------------+
              | API ROUTING          |
              +----------------------+
                         |
             +-----------+-----------+
             |                       |
             v                       v
      NORMAL ENDPOINTS        EXPENSIVE ENDPOINTS
             |                       |
             +-----------+-----------+
                         |
                         v
              +----------------------+
              | LOGGING & METRICS    |
              +----------------------+
                         |
                         v
              +----------------------+
              | TRAFFIC INTELLIGENCE |
              | ML ANOMALY DETECTION |
              +----------------------+
                         |
                         v
              +----------------------+
              | GRAPH RELATIONSHIPS  |
              |       NEO4J          |
              +----------------------+
                         |
                         v
              +----------------------+
              | GRAPHRAG INTELLIGENCE|
              +----------------------+
                         |
                         v
              +----------------------+
              | SECURITY INSIGHTS    |
              +----------------------+
```

*Note: The architecture illustrates the intended system. Components not yet implemented are part of the development roadmap.*

### Architecture Components

| Component | Responsibility |
|---|---|
| FastAPI Gateway | Handles incoming API requests |
| Authentication | Validates API credentials |
| Request Tracking | Assigns and tracks request IDs |
| Rate Limiter | Controls request frequency |
| Redis | Planned distributed rate-limit storage |
| ML Engine | Planned anomaly detection |
| Neo4j | Planned relationship analysis |
| GraphRAG | Planned contextual security explanations |

---

## 5. Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python | Core development language | Implemented |
| FastAPI | Backend API framework | Implemented |
| Uvicorn | ASGI application server | Used for development |
| Pydantic | Request validation and schemas | Used by FastAPI |
| Redis | Distributed rate limiting | Planned |
| PostgreSQL | Persistent relational storage | Under consideration |
| Neo4j | Graph relationship storage | Planned |
| Scikit-learn | Machine learning | Planned |
| PyTorch | Advanced ML experimentation | Planned |
| LangChain / LlamaIndex | RAG orchestration | Under evaluation |
| Docker | Containerization | Planned |
| k6 | Load testing | Initial setup |
| Git & GitHub | Version control | Used |

---

## 6. Project Structure

The project follows a modular backend structure.

```text
sentinelgraph/
│
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   └── routes/
│   │       ├── health.py
│   │       └── expensive.py
│   │
│   ├── core/
│   │
│   ├── middleware/
│   │
│   └── services/
│
├── tests/
│
├── docs/
│
├── scripts/
│
├── benchmarks/
│
├── requirements.txt
│
├── README.md
│
└── .gitignore
```

*The directory structure will evolve as additional modules are implemented.*

---

## 7. Installation and Setup

### Prerequisites

- Python 3.12+
- Git
- Windows, Linux, or macOS
- VS Code or another code editor

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/SentinelGraph.git

cd SentinelGraph
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the environment

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use:

```cmd
venv\Scripts\activate.bat
```

### Step 4: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Start the application

```bash
python -m uvicorn app.main:app --reload
```

### Step 6: Access the application

| Resource | URL |
|---|---|
| Base API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Health Check | http://127.0.0.1:8000/health |

*The installation instructions assume the current development configuration. Production deployment instructions will be added as the infrastructure matures.*

---

## 8. API Documentation

SentinelGraph currently exposes the following development endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks application health |
| GET | `/api/search` | Search-related test endpoint |
| GET | `/api/expensive` | Simulates an expensive operation |

### Health Check

```http
GET /health
```

Checks whether the application is running.

### Search Endpoint

```http
GET /api/search
```

Used to test request handling and gateway behavior.

### Expensive Endpoint

```http
GET /api/expensive
```

Simulates a resource-intensive operation with an approximately three-second execution delay.

This endpoint helps evaluate the behavior of the gateway under concurrent requests and expensive API workloads.

For exact request parameters, authentication requirements, and response schemas, refer to the automatically generated Swagger documentation.

---

## 9. Usage Examples

### Start the application

```bash
python -m uvicorn app.main:app --reload
```

### Test application health

```bash
curl http://127.0.0.1:8000/health
```

### Test the search endpoint

```bash
curl http://127.0.0.1:8000/api/search
```

### Test the expensive endpoint

```bash
curl http://127.0.0.1:8000/api/expensive
```

### Load Testing with k6

SentinelGraph uses k6 to simulate concurrent API traffic.

Example command:

```bash
k6 run scripts/load_test.js
```

The initial benchmark configuration includes:

- 20 virtual users.
- 2-second ramp-up.
- Single application worker.

The benchmark setup will evolve to cover higher concurrency, sustained traffic, and resource-intensive workloads.

---

## 10. Security Design

Security is a central part of SentinelGraph.

The system is being designed around multiple layers of protection.

### 10.1 API Key Authentication

API keys provide an initial authentication mechanism for accessing protected gateway endpoints.

### 10.2 Request Tracking

Each incoming request receives a unique request identifier to support:

- Request tracing.
- Debugging.
- Log correlation.
- Security investigation.

### 10.3 Rate Limiting

Rate limiting prevents clients from making excessive requests within a configured time window.

The initial implementation uses basic rate limiting.

A future Redis-backed implementation will support atomic distributed rate limiting across multiple application workers and instances.

### 10.4 Usage Quotas

Planned tenant-level quotas will help organizations control API consumption and infrastructure costs.

### 10.5 Anomaly Detection

The planned machine learning engine will analyze traffic patterns to identify potentially suspicious behavior.

### 10.6 Graph-Based Security Analysis

Neo4j will be used to represent relationships between entities such as:

- IP addresses.
- User accounts.
- API keys.
- Devices.
- Organizations.

This will help investigate suspicious relationships that may not be apparent from individual requests.

---

## 11. Benchmarking and Performance Evaluation

SentinelGraph will be evaluated using measurable engineering and business metrics.

The objective is to demonstrate actual performance and security improvements through reproducible experiments rather than unsupported claims.

### Technical KPIs

| Metric | Measurement |
|---|---|
| Requests per second | Gateway throughput |
| Average latency | Mean request processing time |
| P95 latency | 95th percentile response time |
| P99 latency | 99th percentile response time |
| Error rate | Failed requests / total requests |
| CPU utilization | Application CPU consumption |
| Memory utilization | Application RAM consumption |
| Rate-limit accuracy | Correctly enforced requests |
| Concurrent requests | Supported simultaneous workload |

### Business KPIs

| KPI | Business Relevance |
|---|---|
| Unauthorized requests blocked | Security effectiveness |
| Excessive API usage prevented | Resource protection |
| Suspicious activity detected | Threat visibility |
| API consumption per tenant | Cost accountability |
| Investigation time | Security operations efficiency |

### Benchmarking Methodology

Performance will be measured across multiple configurations:

1. Baseline API without additional gateway enforcement.
2. Gateway with authentication and request tracking.
3. Gateway with distributed rate limiting.
4. Gateway with anomaly detection.
5. Complete system with graph-based security intelligence.

Each experiment will record:

- Test configuration.
- Virtual user count.
- Test duration.
- Requests per second.
- Latency percentiles.
- Error rate.
- CPU and memory usage.

Results will be documented in the `benchmarks/` directory.

**No performance improvement percentages will be claimed without reproducible benchmark evidence.**

---

## 12. Development Roadmap

SentinelGraph is being developed in the following stages.

### Stage 1 — API Security Gateway

- FastAPI gateway.
- API key authentication.
- Request tracking.
- Basic rate limiting.
- Request logging.

### Stage 2 — Distributed Rate Limiting and Multi-Tenancy

- Redis integration.
- Atomic sliding-window rate limiter.
- Tenant-specific API keys.
- Usage quotas.
- Concurrency control.
- Distributed rate limiting.
- k6 performance testing.

### Stage 3 — Machine Learning-Based Anomaly Detection

- Traffic dataset generation.
- Feature engineering.
- Behavioral analysis.
- Anomaly detection model.
- Suspicious traffic classification.
- Model evaluation.

### Stage 4 — Graph-Based Security Intelligence

- Neo4j integration.
- IP-to-account relationships.
- Account-to-API-key relationships.
- Device relationship tracking.
- Suspicious entity discovery.
- Graph-based threat analysis.

### Stage 5 — GraphRAG Security Intelligence

- Graph-based retrieval.
- Contextual security investigation.
- Retrieval-Augmented Generation.
- Explainable security insights.
- Grounded responses with supporting evidence.
- Security investigation interface.

### Long-Term Vision

Evolve SentinelGraph into a scalable, multi-tenant AI security infrastructure platform capable of protecting AI-powered applications through intelligent traffic monitoring, behavioral analysis, and contextual threat intelligence.

---

## 13. Contribution

SentinelGraph is currently an actively developed engineering project.

Potential contributions include:

- API security improvements.
- Performance optimization.
- Distributed systems architecture.
- Machine learning-based threat detection.
- Graph database integrations.
- AI security research.

For major changes, open an issue before submitting a pull request.

---

## 14. License

This project is intended to be released under the MIT License.

A `LICENSE` file should be added to the repository before describing the project as officially MIT-licensed.

---

## Author

**Devansh Gupta**

B.Tech Computer Science and Engineering — AI/ML

Interested in Artificial Intelligence, Backend Engineering, Distributed Systems, and AI Infrastructure.

---

<p align="center">
  <b>SentinelGraph</b><br/>
  Intelligent Security Infrastructure for the AI Era.
</p>
