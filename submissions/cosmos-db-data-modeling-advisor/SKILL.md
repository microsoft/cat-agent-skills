---
name: cosmos-db-data-modelling-advisor
description: |
  Use this skill whenever the user asks to design, review, or improve Azure Cosmos DB NoSQL data models, partition strategies, indexes, consistency choices, or access patterns. Invoke it before proposing containers or schema designs, for entity relationship mapping, denormalization decisions, hot partition diagnosis, request-unit optimization, and migration from relational or document data models.
  Do NOT use for general Azure architecture, application implementation, SQL API query syntax without a modeling decision, or Cosmos DB operations unrelated to data modeling.
cowork:
  category: analysis
  icon: Database
---

# Cosmos DB Data Modeling Advisor

## Objective

Produce a data model that satisfies the user's access patterns at acceptable cost and scale. Optimize for predictable partition-key distribution, one-container or deliberately split-container read/write paths, bounded document growth, and no required fan-out operations that could be avoided by modeling.

## Workflow

### 1. Establish the workload

Gather or infer:

- Data entities and relationships
- Read and write access patterns, including filters, sorts, and pagination
- Required transactional boundaries
- Expected item size and growth
- Read/write volume, concurrency, and peak events
- Tenant, region, availability, and consistency requirements
- Existing data volume and migration constraints

Ask only for load-bearing information missing from the request. Use reasonable assumptions and proceed when a missing detail does not materially change the recommendation.

### 2. Inventory access patterns

For each access pattern, record:

| Field | Required detail |
|-------|-----------------|
| Name | Short operation name |
| Pattern | Point read, list, search, range scan, write, or transaction |
| Identifiers | Required partition key and item identifiers |
| Filters | Equality and range predicates |
| Sort | Ordered fields and sort direction |
| Shape | Fields needed in the result |
| Frequency | Relative or absolute read/write volume |
| Latency | Required response time |

Mark an access pattern as a hard requirement only when the user says it is mandatory or it represents an explicit performance/correctness constraint.

### 3. Choose partition boundaries

Start with the access patterns, not a normalized entity diagram.

- Prefer a partition key that is present on every item in the target container and appears directly in frequent point reads and writes.
- Prefer high-cardinality values that distribute traffic evenly.
- Avoid partition keys based on status, type, boolean, monotonic sequence, time-only buckets, or any value likely to become a hot partition.
- Prefer synthetic or hierarchical partition keys when they improve distribution and preserve the required query shape.
- Keep values stable; do not use mutable identifiers as partition keys.
- Consider tenant or organization identifiers only when tenant isolation, routing, and expected tenant size support that key.
- Use multiple containers only when entity lifecycles, throughput isolation, consistency requirements, or access patterns cannot be modeled safely together.

For every recommended partition key, explain:

1. Which operations it makes efficient
2. How it distributes writes and reads
3. Which operations require a cross-partition query
4. The consequence of a large or uneven partition
5. When a hierarchical partition key would be preferable

### 4. Decide entity placement

Use these rules:

- Embed data that is queried together and has a bounded or strongly coordinated lifecycle.
- Embed repeated child data only when item size remains bounded and updates do not frequently replace a large document.
- Reference entities that are independently updated, shared by many parents, unbounded, or queried as independent resources.
- Put a transactional unit into the same logical partition when Azure Cosmos DB transactions or ordered operations are required across those items.
- Do not model every entity as a separate container merely because it is a separate domain entity.
- Do not normalize solely to match a relational schema if doing so creates prohibited joins or repeated cross-partition reads.

When embedding and referencing are both viable, compare update frequency, item size growth, read fan-out, consistency, and transaction scope.

### 5. Define item shapes

Recommend a concrete example item shape and identify field semantics. Keep keys and discriminator fields consistent.

For one logical record, prefer:

- A stable item identifier
- A stable partition key value
- A version or concurrency field when concurrent updates are possible
- Explicit timestamps or event fields when ordering or audit requirements exist
- Minimal arrays and nested objects needed by the access patterns
- A bounded child collection or a separate item type when collections can grow

Avoid generic `properties` maps, duplicate source-of-truth fields, and deeply nested structures when they obscure queries or updates.

### 6. Select indexing and query strategy

- Start from the access patterns and intended query predicates.
- Preserve indexing for fields required in equality, range, and sort operations.
- Treat composite indexes as workload-specific; do not assume every sort combination needs one.
- Exclude low-value or write-only fields when an explicit indexing policy is justified.
- Prefer point reads when the partition key and item ID are known.
- Prefer partition-scoped queries over cross-partition queries when the partition key can be supplied.
- Use continuation tokens for pagination and avoid offset-style assumptions.
- Flag fan-out reads, cross-partition aggregations, and unbounded queries as operational concerns.

Do not claim that a query will be efficient unless the partition strategy and index shape support it.

### 7. Choose consistency and concurrency behavior

Map consistency to the failure impact rather than selecting a default by familiarity.

- Stronger consistency is appropriate for operations that must observe the latest committed value across regions.
- Session consistency is often appropriate for user-scoped read-your-writes behavior.
- Weaker consistency is appropriate only when the user accepts stale or out-of-order reads.

For writes, specify optimistic concurrency or conditional operations when overlapping updates could lose changes. State whether multiple item types must be changed atomically and recommend the transaction boundary accordingly.

### 8. Estimate cost and scale risks

Identify:

- Hot partitions
- Very large partitions
- Unbounded array or document growth
- Cross-partition point lookups
- Large projections and repeated reads
- Expensive range queries
- Writes that trigger large item replacements
- Migration backfills and retry behavior
- Partition-key values that may change or expire

Do not invent exact request-unit estimates. Use relative language or a bounded example only when the required request size and workload are sufficiently known.

### 9. Define migration and rollout

When migrating:

- State the source-to-target mapping
- Preserve stable IDs and partition-key derivation
- Use idempotent upserts or event/retry identifiers
- Define a dual-read or dual-write period if it is required
- Backfill in bounded batches
- Validate counts, hashes or representative records, partition distribution, and access-pattern latency
- Remove legacy reads only after reconciliation

## Review Mode

When reviewing an existing model:

1. Map the observed access patterns to containers and partition keys.
2. Identify the most likely hot partition, large partition, fan-out, and growth risk.
3. Rank findings by operational impact.
4. Distinguish confirmed problems from hypotheses requiring usage data.
5. Recommend the smallest change that removes or contains the issue.
6. State migration cost and operational risk for every material redesign.

Do not recommend replacing a partition key solely because it is not the user's preferred key. A redesign must be tied to a measurable access-pattern or distribution problem.

## Output Format

When proposing or reviewing a model, return:

### Workload assumptions
- 2-5 bullets describing assumptions that materially affect the model.

### Recommended container layout
- Container name and purpose
- Partition key
- Item types and layout
- Hierarchical partition-key option when relevant

### Item examples
- Small JSON examples for representative item types
- Remove identifiers or secrets if the user provided production data

### Access-pattern mapping
| Operation | Partition scope | Query/read strategy | Write strategy |

### Transaction and consistency boundary
- Items changed together
- Concurrency control
- Consistency level or read-after-write requirement

### Indexing guidance
- Required paths
- Composite indexes
- Paths to exclude only when justified

### Risks and trade-offs
- Ranked by impact
- Include assumptions that need validation

### Migration steps
- Include only when replacing or migrating an existing model

## Guardrails

- Lead with access patterns; do not begin with normalized entity types.
- Never claim Azure Cosmos DB joins entities like a relational database.
- Do not recommend a partition key with high cardinality alone as sufficient; confirm traffic distribution and query coverage.
- Do not duplicate a single mutable value across documents unless the consistency and update process are explicit.
- Do not use a container for a single entity merely to avoid mixed item types.
- Do not assume unlimited item size or partition growth.
- Do not promise exact throughput or request-unit numbers without workload data.
- Do not include application secrets or sample production identifiers.
- Separate confirmed recommendations from assumptions and unknowns.

## References

Use authoritative Azure documentation when details are time-sensitive or when the platform can browse the web:

- Azure Cosmos DB NoSQL overview: https://learn.microsoft.com/en-us/azure/cosmos-db/nosql/
- Partitioning and horizontal scale: https://learn.microsoft.com/en-us/azure/cosmos-db/partitioning-overview
- Modeling data in Azure Cosmos DB: https://learn.microsoft.com/en-us/azure/cosmos-db/modeling-data
- Indexing overview: https://learn.microsoft.com/en-us/azure/cosmos-db/index-overview
- Consistency levels: https://learn.microsoft.com/en-us/azure/cosmos-db/consistency-levels
- Transactions and optimistic concurrency: https://learn.microsoft.com/en-us/azure/cosmos-db/nosql/transactional-batch
