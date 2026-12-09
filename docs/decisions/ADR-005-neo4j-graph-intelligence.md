# ADR-005: Adoption of Neo4j for Graph Intelligence

- **Status:** Accepted
- **Decision approval date:** 2026-12-08
- **Implementation status:** Planned; implementation and validation pending
- **Decision Area:** Graph-Based Threat Intelligence
- **Planned scope:** Graph intelligence and GraphRAG (see the [project roadmap](../../README.md#development-roadmap))

## 1. Context

API abuse and suspicious activity may involve relationships between multiple entities rather than isolated requests.

For example:
- Multiple API keys may originate from the same IP address.
- Different accounts may share a device.
- Several suspicious requests may be associated with related identities.
- A single entity may participate in multiple suspicious activity patterns.

Traditional relational queries can represent these relationships, but complex multi-hop relationship analysis can become difficult to express and investigate.

## 2. Decision

Adopt Neo4j as the graph database for SentinelGraph's graph intelligence capabilities.

The approved architectural direction includes graph-based security investigations and authorized, read-only GraphRAG access. PostgreSQL remains the authoritative identity persistence layer; Neo4j serves graph intelligence rather than replacing that layer.

Graph ingestion and query access must respect tenant isolation and authorization requirements. GraphRAG must not be granted unrestricted graph write access. The detailed ingestion pipeline, graph schema, query constraints and retention policies remain implementation decisions to be documented and validated.

Potential graph entities include:

- IP addresses.
- User accounts.
- API keys.
- Devices.
- Requests.
- Security events.

Potential relationships include:

- `USED_BY`
- `ACCESSED_FROM`
- `ASSOCIATED_WITH`
- `GENERATED`
- `CONNECTED_TO`

The final graph schema will be determined by actual threat-analysis requirements.

## 3. Alternatives Considered

| Alternative | Consideration |
|---|---|
| Relational database | Suitable for structured records, but complex multi-hop relationships may require increasingly complicated queries |
| In-memory graph processing | Useful for specific analytical workloads, but requires additional implementation and storage decisions |
| Neo4j | Provides graph-native storage, relationship traversal and Cypher queries |

## 4. Expected Consequences

### Potential benefits
- Explicit representation of relationships between entities.
- Multi-hop relationship traversal.
- Better support for investigating coordinated suspicious activity.
- Foundation for graph-based threat intelligence.

### Trade-offs
- Additional database infrastructure.
- Graph schema design and maintenance.
- Data synchronization requirements.
- Query performance must be evaluated against realistic graph sizes.

## 5. Validation Requirements

Evaluate:

- Graph ingestion throughput.
- Query latency.
- Multi-hop traversal performance.
- Memory consumption.
- Ability to identify known relationships in test datasets.
- Tenant isolation and authorization of graph queries and traversals.
- Rejection of unauthorized GraphRAG access and write operations through the investigation interface.
- Traceability of investigation findings to supporting graph evidence.

Use applicable phase acceptance criteria and the [KPI specification](../kpis.md). These requirements remain pending until implementation and evaluation evidence is available.

## 6. Outcome

Neo4j is the accepted graph database for SentinelGraph's graph intelligence capabilities. The selection was approved on December 8, 2026.

The original proposal assigned graph intelligence to Phase 4. The project roadmap has since evolved; the current high-level README places Neo4j graph intelligence and GraphRAG in Phase 7. The detailed implementation sequence must follow the applicable finalized phase roadmap.

Graph workload implementation, comparative evaluation, security validation and performance acceptance remain pending. Technology selection alone does not establish detection quality, investigation efficiency or production readiness.

## 7. Decision History

- Original record: proposed Neo4j evaluation for graph intelligence, originally assigned to Phase 4.
- 2026-12-08: Neo4j selection and authorized read-only GraphRAG direction approved; detailed graph implementation and validation remain pending.
- Phase 0 historical implementation and benchmark evidence remain unchanged.
