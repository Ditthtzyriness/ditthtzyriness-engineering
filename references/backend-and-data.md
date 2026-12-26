# Backend, API, and Data Engineering Rules

## API boundaries

- Validate request body, query, path params, and headers against a schema at the edge (Zod, Pydantic, FormRequest, JOI/Valibot — follow the project's existing validator).
- Distinguish error classes explicitly and use stable machine-readable error codes:
  - `400` malformed syntax / schema failure; `401` missing or invalid credentials; `403` authenticated but forbidden; `404` missing (or `404` for cross-tenant objects so existence is not leaked — pick one policy consistently).
  - `409` uniqueness/state conflict; `422` semantically invalid operation if project convention uses it; `429` rate limited (`Retry-After`); `500` unexpected internal error (generic client message, detailed internal log with correlation ID).
- Never leak stack traces, SQL text, table names, or absolute server paths in API error responses.
- Version or evolve contracts compatibly: additive fields optional with defaults; never rename/remove fields silently. Document deprecations with removal criteria.

## Pagination, filtering, and limits

- Every list endpoint MUST have bounded pagination (`limit` capped server-side, e.g. max 100) or bounded time/keyset windows. No unbounded `SELECT *` / `.all()` on user-facing tables.
- Prefer keyset/cursor pagination over deep `OFFSET` on large datasets.
- Whitelist sortable/filterable columns server-side; never pass raw sort column strings into SQL identifiers without an explicit allowlist.
- Enforce request body size limits and upload limits before buffering into memory.

## Database schema and migrations

- Encode invariants in the database itself where practical: `NOT NULL`, `CHECK` (amount >= 0, end_time > start_time), `UNIQUE` (natural keys, idempotency keys, scoped tenant+slug uniqueness), foreign keys with explicit `ON DELETE` policy (`RESTRICT` for audit/financial records, `CASCADE` only for true owned children).
- Indexes: add for proven access patterns (foreign keys, tenant_id + created_at, partial indexes for hot status filters). Avoid indexing low-cardinality flags alone. Use composite index order matching `WHERE` equality columns then range/order columns.
- Migration safety on large/live tables:
  - Never combine destructive rename + immediate drop in one deploy. Use expand-migrate-contract: add new column/table, dual-write or backfill in small batches with throttle, switch reads, verify, drop old column in a later release.
  - Avoid full-table locks and non-concurrent index builds on production Postgres/MySQL where concurrent modes exist (and run non-transactional `CONCURRENTLY` outside transaction wrappers when required).
  - Backfills MUST be batched, resumable, and idempotent — never one giant unbounded `UPDATE` that holds locks for minutes.
  - State rollback strategy per migration. Data-destructive down-migrations require backup/repair plan, not blind `DROP`.

## Transactions, concurrency, and money

- Wrap related multi-row changes in one transaction with the shortest reasonable scope (no external HTTP calls inside a DB transaction — they hold locks while waiting on a third party).
- Decide isolation level and write-skew behavior explicitly (inventory reservation, wallet transfer, seat booking). Use row locks (`SELECT ... FOR UPDATE`), atomic conditional updates (`UPDATE stock SET count = count - ? WHERE id = ? AND count >= ?` and check affected rows), or optimistic version columns.
- For money/credits: double-entry ledger or append-only immutable ledger entries + derived balance is strongly preferred over overwriting `balance` without audit trail. Ledger amounts use `BIGINT` minor units or `DECIMAL`; round with explicit documented mode.
- Outbox pattern for side effects that must happen after commit: write domain change + outbox row in the same transaction; relay worker publishes asynchronously with idempotent consumer keys.

## External integrations and webhooks

- Set connect and read timeouts on every HTTP client (defaults of "infinite" are bugs). Bound response size before parsing.
- Retries: only on connection errors/timeouts/5xx for **idempotent** operations; use exponential backoff with full jitter and a hard attempt/time budget. Non-idempotent POSTs require an idempotency key supplied to the provider or a local idempotency record keyed by client request ID.
- Circuit breaking / bulkheads: isolate failing upstreams so a slow provider cannot exhaust the app's worker pool/thread pool/event loop.
- Webhooks (Stripe/Midtrans/Xendit/GitHub/WhatsApp):
  - Verify signature over the **raw request body** before parsing JSON or trusting headers (framework body parsers that consume raw bytes must be bypassed on webhook routes).
  - Check timestamp tolerance against replay where supported; enforce idempotency on event ID and persist processed event IDs.
  - Return fast `2xx` only after durable persistence (or queue write); do slow downstream work asynchronously.
  - Never grant entitlements based solely on a client redirect query param — rely on verified webhook + server-to-server verification API when needed.
