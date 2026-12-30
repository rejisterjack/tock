# Tock feature verification

Local run on macOS arm64, 30 December 2026. Tested commit `3d19b8c51b0d017fba99639d04b26b3ee7c881e4`.

The matrix covers 8 historical features and 8 implementation tasks. 6 rows have local evidence, 0 need additional review and 2 need external verification.

Use the row IDs with [the JSON index](feature-test-matrix.json). Source pointers are zero-based JSON indices in [the audit](project-status.json). Each row links to a relevant suite, implementation check or manual inspection target. A shared suite can cover several rows. Passing it does not establish all feature acceptance criteria.

## Feature index

| ID | Feature | Task IDs | Implementation sample | Test or inspection | Review |
| --- | --- | --- | --- | --- | --- |
| tock-001 | Initialize and persist the alert outbox | tock-01 | [`migrations/001_init.sql`](../../migrations/001_init.sql), [`migrations/002_alert_pending.sql`](../../migrations/002_alert_pending.sql) | [`internal/app/integration_test.go`](../../internal/app/integration_test.go) | local evidence |
| tock-002 | Enforce authenticated writes and demo restrictions | tock-02 | [`internal/auth/auth.go`](../../internal/auth/auth.go) | [`internal/auth/auth_test.go`](../../internal/auth/auth_test.go), [`internal/httpapi/channel_lifecycle_test.go`](../../internal/httpapi/channel_lifecycle_test.go), [`internal/httpapi/qa_test.go`](../../internal/httpapi/qa_test.go) | local evidence |
| tock-003 | Serialize concurrent ping and tick delivery | tock-03 | [`internal/app/service.go`](../../internal/app/service.go), [`internal/store/pg/pg.go`](../../internal/store/pg/pg.go) | [`internal/app/service_test.go`](../../internal/app/service_test.go), [`internal/app/integration_test.go`](../../internal/app/integration_test.go), [`internal/check/deadline_test.go`](../../internal/check/deadline_test.go) | local evidence |
| tock-004 | Protect webhook secrets on failed deliveries | tock-04 | [`internal/notify/http.go`](../../internal/notify/http.go) | [`internal/notify/notify_test.go`](../../internal/notify/notify_test.go) | local evidence |
| tock-005 | Verify job status, retention and channel lifecycle | tock-05 | [`internal/httpapi/api.go`](../../internal/httpapi/api.go) | [`internal/app/integration_test.go`](../../internal/app/integration_test.go), [`internal/httpapi/channel_lifecycle_test.go`](../../internal/httpapi/channel_lifecycle_test.go), [`internal/app/service_test.go`](../../internal/app/service_test.go), [`internal/check/status_test.go`](../../internal/check/status_test.go) | local evidence |
| tock-006 | Keep long job names usable on narrow screens | tock-06 | [`web/static/tock.css`](../../web/static/tock.css), [`internal/httpapi/dashboard.go`](../../internal/httpapi/dashboard.go) | [`internal/httpapi/server_test.go`](../../internal/httpapi/server_test.go) | local evidence |
| tock-007 | Gate release images on real service checks | tock-07 | [`Dockerfile`](../../Dockerfile), [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) | [`scripts/smoke.py`](../../scripts/smoke.py) | external required |
| tock-008 | Restore the public site | tock-08 | [`README.md`](../../README.md) | [`scripts/smoke.py`](../../scripts/smoke.py) | external required |

## Task cross-reference

Use [the plan](IMPLEMENTATION_PLAN.md) for ordering and acceptance criteria. Inferred work is mapped to its affected features. For results, read [the verification notes](RELEASE_VERIFICATION.md) and [Production readiness](PRODUCTION_READINESS.md).

| Task | Deliverable | Related features |
| --- | --- | --- |
| tock-01 | Initialize and persist the alert outbox | tock-001 |
| tock-02 | Enforce authenticated writes and demo restrictions | tock-002 |
| tock-03 | Serialize concurrent ping and tick delivery | tock-003 |
| tock-04 | Protect webhook secrets on failed deliveries | tock-004 |
| tock-05 | Verify job status, retention and channel lifecycle | tock-005 |
| tock-06 | Keep long job names usable on narrow screens | tock-006 |
| tock-07 | Gate release images on real service checks | tock-007 |
| tock-08 | Restore the public site | tock-008 |
