# Tock implementation plan

2026-12-30 · dev · baseline `c6ef0ef`

8 tasks · Core 3, Workflow 3, Release 2 · M 6, L 1, S 1

Store 1, Access 1, Scheduler 1, Notify 1, API 1, Dashboard 1, Compose 1, Hosting 1

Every local task shares this verification gate. Pass `go mod verify`, `go vet ./...`, `staticcheck ./...`, `actionlint`, `go test -race -tags integration -count=1 ./...`, `go build .`, `govulncheck ./...`.


## Core

### tock-01 · Initialize and persist the alert outbox

Store · feature · M · Dependencies none

`migrations/001_init.sql`, `migrations/002_alert_pending.sql`, `internal/store/pg/pg.go`, `internal/app/integration_test.go`

- [x] Apply migrations to a new database and check that overdue alerts persist with the status transition.

### tock-02 · Enforce authenticated writes and demo restrictions

Access · test · M · Dependencies none

`internal/auth/auth.go`, `internal/config/config_test.go`, `internal/httpapi/qa_test.go`

- [x] Exercise session and bearer access, read-only demo and ping URL redaction.

### tock-03 · Serialize concurrent ping and tick delivery

Scheduler · fix · L · Dependencies tock-01

`internal/app/service.go`, `internal/store/pg/pg.go`, `internal/store/mem/mem.go`, `internal/app/service_test.go`

- [x] Finish an in-flight send after a concurrent recovery, record both outcomes and avoid repeat delivery across ticks.

## Workflow

### tock-04 · Protect webhook secrets on failed deliveries

Notify · fix · M · Dependencies tock-03

`internal/notify/http.go`, `internal/notify/notify_test.go`

- [x] Keep endpoint tokens out of errors and refuse redirect forwarding. Check Slack payloads and webhook headers.

### tock-05 · Verify job status, retention and channel lifecycle

API · test · M · Dependencies tock-02, tock-03

`internal/httpapi/api.go`, `internal/httpapi/qa_test.go`, `internal/app/integration_test.go`

- [x] Test create, ping, pause and resume with status and persisted history. Verify retention in PostgreSQL.

### tock-06 · Keep long job names usable on narrow screens

Dashboard · fix · S · Dependencies tock-05

`web/static/tock.css`, `internal/httpapi/dashboard.go`, `internal/httpapi/qa_test.go`

- [x] Use a 70-character name on 320px screens and check history, edits, channel forms and sign-out.

## Release

### tock-07 · Gate release images on real service checks

Compose · infra · M · Dependencies tock-04, tock-05, tock-06

`Dockerfile`, `scripts/smoke.py`, `scripts/smoke.override.yml`, `.github/workflows/ci.yml`, `.github/workflows/smoke.yml`

- [x] Pass the isolated Compose test including email, webhook, database outage and recovery before publishing an image.

### tock-08 · Restore the public site

Hosting · infra · M · Dependencies tock-01, tock-02, tock-03, tock-04, tock-05, tock-06, tock-07

`README.md`

- [ ] Restore the read-only demo, verify readiness and rejection of mutations. Use an isolated self-hosted instance for a controlled live inbox and Slack down and recovery check.

## Master ordered task list

1. Store · Initialize and persist the alert outbox · `migrations/001_init.sql`, `migrations/002_alert_pending.sql`, `internal/store/pg/pg.go`, `internal/app/integration_test.go` · Depends on none · Apply migrations to a new database and check that overdue alerts persist with the status transition.
2. Access · Enforce authenticated writes and demo restrictions · `internal/auth/auth.go`, `internal/config/config_test.go`, `internal/httpapi/qa_test.go` · Depends on none · Exercise session and bearer access, read-only demo and ping URL redaction.
3. Scheduler · Serialize concurrent ping and tick delivery · `internal/app/service.go`, `internal/store/pg/pg.go`, `internal/store/mem/mem.go`, `internal/app/service_test.go` · Depends on tock-01 · Finish an in-flight send after a concurrent recovery, record both outcomes and avoid repeat delivery across ticks.
4. Notify · Protect webhook secrets on failed deliveries · `internal/notify/http.go`, `internal/notify/notify_test.go` · Depends on tock-03 · Keep endpoint tokens out of errors and refuse redirect forwarding. Check Slack payloads and webhook headers.
5. API · Verify job status, retention and channel lifecycle · `internal/httpapi/api.go`, `internal/httpapi/qa_test.go`, `internal/app/integration_test.go` · Depends on tock-02, tock-03 · Test create, ping, pause and resume with status and persisted history. Verify retention in PostgreSQL.
6. Dashboard · Keep long job names usable on narrow screens · `web/static/tock.css`, `internal/httpapi/dashboard.go`, `internal/httpapi/qa_test.go` · Depends on tock-05 · Use a 70-character name on 320px screens and check history, edits, channel forms and sign-out.
7. Compose · Gate release images on real service checks · `Dockerfile`, `scripts/smoke.py`, `scripts/smoke.override.yml`, `.github/workflows/ci.yml`, `.github/workflows/smoke.yml` · Depends on tock-04, tock-05, tock-06 · Pass the isolated Compose test including email, webhook, database outage and recovery before publishing an image.
8. Hosting · Restore the public site · `README.md` · Depends on tock-01, tock-02, tock-03, tock-04, tock-05, tock-06, tock-07 · Restore the read-only demo, verify readiness and rejection of mutations. Use an isolated self-hosted instance for a controlled live inbox and Slack down and recovery check.

## Parallel work

Dashboard layout tests and notifier fixtures can proceed independently after migrations. Compose acceptance follows both.

## Assumptions and risks

- The delivery lock prevents concurrent dispatch of the same snapshot. Recovery queued during a busy dispatch can wait for the next tick. A crash after delivery and before settlement can cause a duplicate. Failed sends are recorded without automatic retry.
- Local tests use synthetic data. No public deployment, registry publication or live provider write was attempted.
- The README and product success criteria define scope. Core, Workflow and Release are dependency groups for this audit. They are not named milestones from the original vision.
