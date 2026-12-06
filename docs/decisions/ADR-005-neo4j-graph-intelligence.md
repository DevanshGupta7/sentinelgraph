# ADR-005: Proposed Adoption of Neo4j for Graph Intelligence

- **Status:** Proposed
- **Decision Area:** Graph-Based Threat Intelligence
- **Planned Phase:** Phase 4

## 1. Context

API abuse and suspicious activity may involve relationships between multiple entities rather than isolated requests.

For example:
- Multiple API keys may originate from the same IP address.
- Different accounts may share a device.
- Several suspicious requests may be associated with related identities.
- A single entity may participate in multiple suspicious activity patterns.

Traditional relational queries can represent these relationships, but complex multi-hop relationship analysis can become difficult to express and investigate.

## 2. Proposed Decision

Evaluate Neo4j as the graph database for SentinelGraph's graph intelligence capabilities.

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

## 6. Outcome

Neo4j is the planned graph database for Phase 4.

This decision remains proposed until graph workloads and alternatives have been evaluated.
