# Frontend and UX Engineering Rules

## State and data fetching

- Model UI explicitly with finite states: `idle`, `loading`, `success` (with `empty` sub-state when list length is 0), `error` (with retry affordance where safe), and `partial`/`stale` when background refresh fails while old data is still shown. Never render a blank white screen or infinite spinner on request failure.
- Keep state in one clear owner. Prefer deriving values during render or memoization over syncing multiple `useEffect` chains that cause cascading renders and stale closures.
- Race safety: out-of-order responses MUST NOT overwrite newer state (abort superseded requests via `AbortController`, ignore stale request IDs, or use a query library's built-in cancellation).
- URL vs local state: put shareable state (filters, pagination cursor, selected tab) in URL search params where appropriate; keep ephemeral UI state (modal open, hover) local.
- Cache and mutations: define cache invalidation/optimistic update rollback explicitly on mutation. Disable or deduplicate double-submits on forms, while keeping server-side idempotency as the real guarantee.

## Rendering and XSS safety

- Escape by default. Never inject user-controlled or API-returned strings into `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, or template raw filters without a maintained sanitizer (e.g. DOMPurify) and an explicit justification comment.
- Never build URLs from untrusted input with `javascript:` or `data:` schemes. Validate redirect `next`/`returnUrl` query params against internal relative paths (start with `/` and not `//`) to prevent open redirects.
- Keep secrets server-only: in Next.js, never put secret keys in `NEXT_PUBLIC_*` env vars or client components; verify imports from `server-only` boundaries.

## Accessibility and semantics (non-negotiable baseline)

- Use semantic elements (`<button>`, `<a href>`, `<nav>`, `<main>`, `<label htmlFor>`) instead of clickable `<div>`s without keyboard handlers.
- Every input MUST have an accessible label and programmatically associated error/help text (`aria-describedby`, `aria-invalid`). Placeholders are not labels.
- Icon-only buttons MUST have an accessible name (`aria-label`). Images need meaningful `alt` (or `alt=""` if purely decorative).
- Full keyboard operability: visible focus indicators (never `outline: none` without a replacement), Escape closes dialogs, focus moves into opened modal and returns to trigger on close, no keyboard traps.
- Contrast: aim for WCAG AA (4.5:1 body text, 3:1 large text/UI components). Do not communicate error/success by color alone — pair with icon and text.
- Motion: respect `prefers-reduced-motion` for non-essential animations.

## Performance and resilience

- Avoid N+1 waterfalls on the client: parallelize independent fetches; prefer server-side composition for first paint on content-heavy pages.
- Debounce search inputs (150–400ms) and cancel in-flight stale queries; do not debounce direct form submission clicks (disable pending instead).
- Virtualize or paginate lists above a few hundred DOM-heavy rows. Lazy-load heavy below-the-fold media/components, not critical above-the-fold content.
- Handle hydration mismatches deliberately in SSR frameworks: no `Date.now()`/`Math.random()` raw output differences between server and first client render without suppression boundary or client-only rendering.

## Frontend testing

- Test at user-visible boundaries: roles, labels, visible text, URL changes, and form submission results. Avoid querying CSS class names or internal component state.
- Cover loading, empty, error + retry, and success paths for async views; test permission-gated UI states (while keeping server-side authorization tests).
- E2E selectors: prefer accessible locators (`getByRole`, `getByLabel`) over brittle nth-child CSS selectors or `waitForTimeout` sleeps.
