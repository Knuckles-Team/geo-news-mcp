# CONN-GEO-NEWS-MCP — Requirements quality checklist

## Content quality

- [x] No implementation detail leaks into the user stories
- [x] Every story states a user, an outcome and a reason
- [x] Every mandatory section is complete

## Requirement completeness

- [x] No `[NEEDS CLARIFICATION: ...]` marker remains
- [x] Each row is testable and unambiguous
- [x] Each `SC-` criterion is measurable and technology-agnostic
- [x] Acceptance scenarios cover each story
- [x] Edge cases are listed
- [x] Scope is bounded and dependencies are named by row ID
- [x] Assumptions are listed

## Readiness

- [x] Every row has a task line and a bound test or a test-spec entry
- [x] Each story can be delivered and proven on its own

## System design (constitution Article XXXIV)

- [x] Each new or changed served path states its peak request rate and latency budget. n/a: one export download per quarter hour, no rate budget of its own; the SDK client sets the timeout.
- [x] Servers keep no state between requests; files go to object storage. The connector keeps no state.
- [x] Each served read declares its consistency choice, and a caller reads its own write. n/a: the surface is read-only and serves the source as it is.
- [x] Every call has a timeout; retries cover retryable errors only, with backoff and jitter. The SDK client factory owns both.
- [x] Every write request carries an idempotency key; handlers are idempotent; repeated failures go to a dead-letter queue. n/a: the surface has no write path.
- [x] Each door rate-limits per principal and answers the exhausted code with a retry time. n/a: the platform door owns it.
- [x] A failing dependency is cut off by a circuit breaker, and low-priority work is shed first. n/a: the SDK client owns the breaker.
- [x] Each cache deletes on write, expires with jitter, refills through a single flight and reports its hit rate. n/a: the connector holds no cache.
- [x] Split data is placed by a stated key with consistent hashing. n/a: the connector holds no data.
