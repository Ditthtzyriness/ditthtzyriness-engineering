# Language-Specific Rules and Pitfalls

Load only the sections for the stack you are editing. Always verify against the locked versions in the project's manifest/lockfile first.

## TypeScript and JavaScript (Node.js, Next.js, React)

- Prefer `strict: true` and keep `strictNullChecks` on. Never silence with `any` — use `unknown` at boundaries and narrow with type guards or a schema validator (Zod/Valibot). Avoid non-null assertion `!` unless invariant is guaranteed locally and stated.
- Handle floating point money bug: never compute prices with `0.1 + 0.2` floats; convert to integer cents or use decimal library. Never parse money from client-supplied totals — compute server-side from catalog prices.
- Async correctness: never forget `await` on promises in route handlers, middleware, or `try/catch` blocks (`return await fn()` where catch must see rejection). Handle unhandled promise rejections; do not leave floating promises in event handlers.
- Node runtime vs Edge runtime: verify runtime constraints (Prisma, native crypto, `fs`, bcrypt do not run unchanged on Edge runtime).
- Common test runners: `vitest` non-watch mode is `vitest run` (bare `vitest` can enter watch mode and hang CI). Jest uses `--runInBand` only for debugging shared state issues; Jest `testEnvironment` matters for React Testing Library (`jsdom`).
- `package.json` scripts: run via `npm run <script>` / `pnpm <script>` / `bun run <script>` matching repo lockfile (`package-lock.json` -> npm ci, `pnpm-lock.yaml` -> pnpm, `bun.lockb`/`bun.lock` -> bun). Never mix lockfile formats.

## Python (FastAPI, Django, Flask, CLI tools)

- Never use mutable defaults (`def f(items=[])` or `data={}`) — use `None` and initialize inside. Avoid bare `except:`; catch specific exceptions (`except ValueError as exc:`) and chain with `raise ... from exc` when wrapping.
- Type annotations + checker: run project's configured tool (`mypy` or `pyright`) and formatter/linter (`ruff` / `black` — respect `pyproject.toml`, do not reformat untouched files).
- SQLAlchemy / Django ORM: prevent N+1 with `selectinload`/`joinedload` or `select_related`/`prefetch_related` after inspecting query counts. Never lazy-load outside session/request scope expecting silent success.
- Async Python: never call blocking `requests.get` or time-consuming sync I/O inside `async def` handlers — blocks the event loop; use `httpx.AsyncClient` or thread offload (`asyncio.to_thread`) for sync drivers. Always bound `asyncio.wait_for` timeouts.
- Environments: use `venv` or `pip install --target` in restricted mounts; do not assume global pip installs persist. Termux/shared storage mounted `noexec` requires explicit `python3 script.py`.
- Tests: `pytest -q` (or `python3 -m unittest`), avoid importing production global DB engine at module import time in unit tests.

## PHP / Laravel (PHP 8.x)

- Strict types where consistent with codebase (`declare(strict_types=1);` on new files if project adopts it). Type properties, parameters, and return types explicitly; avoid loose `==` on security-critical comparisons — use `===` and `hash_equals` for secrets/signatures.
- Eloquent N+1: use `with()` eager loading and check query count in tests (`DB::enableQueryLog` or clockwork/telescope only locally — never leave query log enabled in prod).
- Mass assignment: never `Model::create($request->all())`. Use validated DTOs/FormRequest `validated()` and explicit field lists; keep `$fillable` tight and `$guarded` safe.
- Database transactions: wrap multi-model writes in `DB::transaction(fn () => ...)`. Dispatch jobs *after* commit (`->afterCommit()` or `after_commit` config) so workers never read uncommitted rows.
- Middleware order matters (auth, tenant scope, role, throttle). Put authorization in Policies/gates checked on every route — not just sidebar menu visibility.
- Blade escaping: `{{ }}` escapes, `{!! !!}` is raw HTML — ban `{!! !!}` on user data. Never pass raw request input into `DB::raw`, `whereRaw`, or `orderByRaw` without binding and allowlists.
- Security checks: run `composer audit` when lockfile changes; keep `vendor/` out of manual edits and secret scans noise.

## Go

- Always check errors explicitly (`if err != nil`); never discard error returns with `_` on I/O, DB, or JSON calls. Wrap with context: `fmt.Errorf("load user %s: %w", id, err)`.
- Pass `context.Context` as first argument through call chains with deadlines for outbound calls and DB queries. Propagate cancellation.
- Close resources immediately via `defer rows.Close()` / `defer resp.Body.Close()` and check `rows.Err()` after iteration. Watch goroutine leaks on unbuffered channels when callers return early.
- Concurrency: protect shared maps (Go maps panic on concurrent read/write) and prefer worker ownership of state over mutex-everywhere designs. Run tests with `-race` on concurrency changes.
- Interfaces: define small interfaces at the consumer side (`Reader`, `Storer`), not giant interfaces exported by the producer.

## Rust

- Prefer `Result<T, E>` with `thiserror` for library domain errors and `anyhow` (if already in stack) for application boundaries. Avoid `.unwrap()` / `.expect()` on fallible I/O, parsing, or external input; allowed in tests and proven invariant setup with a comment.
- Never use blocking DB/network calls inside Tokio async context without `spawn_blocking` or async client. Keep lock guards across `.await` points minimal (avoid holding `std::sync::Mutex` guard over await).
- Validate before constructing domain types; use newtypes for IDs and money units to prevent mixing user ID with order ID at compile time.
- Checks: `cargo fmt --check`, `cargo clippy --all-targets -- -D warnings` (only if project baseline is clean; do not fix unrelated warnings), `cargo test`.
