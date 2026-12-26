# Architecture and Technical Decisions

## 1. Constraints before components

Do not propose technology before establishing constraints. Label every unknown as an assumption — never invent traffic numbers or SLAs.

- Functional requirements and explicit non-goals.
- Workload envelope (only if evidenced or stated): concurrent users, request rate, payload size, data growth per month.
- Latency, consistency, availability, and recovery objectives (`RPO`/`RTO`).
- Regulatory/privacy constraints: data residency, retention, PII handling, audit logging.
- Existing stack, team fluency, deployment platform limits (serverless timeouts, container memory, shared hosting, PHP-FPM workers, etc.), and monthly operating budget.
- Compatibility and migration constraints for running systems.

## 2. Design workflow

1. Map the current system: entry points, modules, background jobs, data stores, queues, external providers, and deployment units.
2. Identify domain entities, invariants, and which component is the **single source of truth** for each invariant. Business rules MUST NOT be independently re-implemented in UI, API handler, and DB trigger with drift.
3. Trace one critical request/event end-to-end, including the failure path.
4. Separate reversible decisions from expensive/irreversible ones (schema layout, public API contracts, money flow, data model ownership are expensive to reverse; internal module naming is cheap).
5. Choose the simplest design meeting the stated constraints. Prefer a modular monolith over distributed services unless independent scaling, security isolation, or separate team ownership justifies network boundaries.
6. Document failure modes and explicit fallback behavior for each external dependency.
7. Record trade-offs in an ADR (`templates/adr.md`) for consequential choices.

## 3. Mandatory design invariants

- **Boundaries:** domain logic MUST NOT depend directly on HTTP request objects, SQL drivers, or template engines. Adapters at the edges translate transport to domain commands/queries where complexity warrants it — without ceremonial layers for trivial CRUD.
- **Coupling:** communicate through explicit interfaces/events. No shared mutable global singletons holding request state.
- **Caching:** never introduce a cache without specifying key namespace, TTL, invalidation trigger, owner, stampede protection (single-flight/lock where hot), and acceptable staleness window.
- **State machines:** multi-step lifecycles (order status, payment state, subscription state, exam grading state) SHOULD be explicit finite state machines with allowed transitions — not scattered boolean flags (`is_paid && !is_cancelled && is_refunded` contradictions).
- **Distributed effects:** avoid distributed transactions; prefer transactional outbox + idempotent consumers for cross-service side effects. Never do an external payment API call and a DB write assuming atomic rollback of both.
- **Configuration:** feature flags are configuration, not untested branching forever. Give flags an owner and removal condition.

## 4. Dependency and platform gate

Before adding a new library/framework or infrastructure component, answer:
1. Why can standard library or existing dependencies not solve this within reasonable effort?
2. Is it actively maintained (recent releases, security policy, issue responsiveness) and compatible with locked runtime versions?
3. Does it require native compilation or external daemons (Redis, RabbitMQ, Elasticsearch)? Will that break local dev, CI, or Termux?
4. What is the exit cost if it is abandoned?

If answers are weak, do not add it.

## 5. Common traps to reject in design review

- Microservices for a small team with no independent scaling need.
- Generic repository/DAO wrapping an ORM that already abstracts persistence, leaking ORM semantics anyway.
- Event-driven architecture added for synchronous CRUD workflows where a function call suffices.
- Premature sharding or read replicas without measured query bottlenecks and an index/query plan analysis.
- "Clean architecture" folder hierarchies (`domain/`, `application/`, `infrastructure/` per endpoint) that add indirection with zero change isolation.
