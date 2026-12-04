# Architecture and Technical Decisions

## Start with constraints

Before choosing a design, establish:
- Functional requirements and non-functional requirements.
- Expected users, traffic, data volume, and growth assumptions.
- Availability, latency, privacy, compliance, and recovery requirements.
- Existing stack, team familiarity, deployment model, and operational budget.
- Compatibility requirements and migration constraints.

Do not invent scale requirements. Label assumptions and validate them.

## Design workflow

1. Map the current system: entry points, modules, dependencies, data stores, external services, and deployment units.
2. Identify the domain concepts, invariants, and ownership boundaries.
3. Trace one important request or event end-to-end.
4. Locate coupling, duplicated rules, and sources of truth.
5. Propose the smallest design that satisfies the requirements.
6. Evaluate failure modes, security boundaries, operability, and migration.
7. Record the decision and its trade-offs.

## Decision criteria

Evaluate candidate designs against:
- Correctness and invariant enforcement.
- Change isolation and cohesion.
- Operational complexity and failure recovery.
- Security and privacy boundaries.
- Performance under evidenced workloads.
- Cost of implementation and long-term ownership.
- Reversibility and migration risk.

Prefer boring, well-understood technology unless a concrete requirement justifies complexity.

## Architecture decision record

For consequential decisions, record:
- Context and problem.
- Constraints and assumptions.
- Options considered.
- Decision.
- Consequences and risks.
- Revisit triggers.

## Common design traps

- Microservices without independent scaling or ownership needs.
- Generic abstractions built for hypothetical future requirements.
- Business rules duplicated across UI, API, and database layers.
- Hidden global state and implicit dependencies.
- Distributed transactions where a simpler consistency model is sufficient.
- Caches without invalidation, ownership, or staleness rules.
- “Clean architecture” layers that add indirection without protecting a real boundary.
