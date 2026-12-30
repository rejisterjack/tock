# Tock project status

2026-12-30 · dev · baseline `c6ef0ef`

## 1. Project overview

| Area | Implementation |
| --- | --- |
| Product | Self-hosted job heartbeat monitor with a scheduler, dashboard, JSON API and notification outbox |
| Runtime and dependencies | Go 1.27.4 minimum, pgx and PostgreSQL, Goose migrations, go-mail and Go HTML templates |
| Entry points | main.go → internal/httpapi and internal/app |

## 2. Folder map

- internal/check, model, config and auth define timing, records and access. internal/db and migrations initialize PostgreSQL.
- internal/store contains PostgreSQL and in-memory adapters. internal/app schedules checks and runs alert delivery. internal/notify contains email, Slack and webhook clients.
- internal/httpapi and web provide the API and dashboard. internal/demo simulates jobs. edge points the public site to the demo.
- scripts runs Compose verification. examples covers cron, one-off jobs and workers. .github/workflows gates the release image.

## 3. Product phases

### Core

- Initialize and persist the alert outbox
- Enforce authenticated writes and demo restrictions
- Serialize concurrent ping and tick delivery

### Workflow

- Protect webhook secrets on failed deliveries
- Verify job status, retention and channel lifecycle
- Keep long job names usable on narrow screens

### Release

- Gate release images on real service checks
- Restore the public site

## 4. Verification results

- Passed `go mod verify`, `go vet ./...`, `staticcheck ./...`, `actionlint`, `go test -race -tags integration -count=1 ./...`, `go build .`, `govulncheck ./...`. 48 top-level Go tests passed with no skips. No reachable vulnerabilities reported by govulncheck.
- Set DATABASE_URL to an isolated PostgreSQL 16 database. The integration tag ran migrations, down and recovery transitions, ping retention and demo seeding. TestPingDuringDelivery forced a ping while dispatch was blocked.
- `python3 scripts/smoke.py` passed against Docker Compose. The first module download ended with an unexpected EOF. The fallback vendored test passed, followed by the unmodified smoke command after priming the BuildKit cache with the verified local module files. A cold network fetch remains dependent on the Go proxy.
- Verified the dashboard, one Mailpit email and webhook per transition, pause, health check and readiness during PostgreSQL stop and restart. Slack used a local HTTP receiver.
- Chrome passed sign-in, long job creation, GET ping, pause, POST ping while paused, resume, history, edits, channel forms and sign-out at 1440×900, 360×720 and 320×720. No page overflow or uncaught errors remained.
- Anonymous HEAD https://github.com/rejisterjack/tock returned HTTP 200. This verifies repository visibility only.
- `curl -sS -D - -o /dev/null https://tock.rejisterjack.com/ → HTTP 402, x-vercel-error DEPLOYMENT_DISABLED`

## 5. Feature status

| Feature | Phase | Status | Evidence | What's missing |
| --- | --- | --- | --- | --- |
| Initialize and persist the alert outbox | Core | ✅ Done | `migrations/001_init.sql:2`, `migrations/002_alert_pending.sql:1`, `internal/store/pg/pg.go:200`, `internal/app/integration_test.go:33` | Local criteria passed |
| Enforce authenticated writes and demo restrictions | Core | ✅ Done | `internal/auth/auth.go:23`, `internal/config/config_test.go:8`, `internal/httpapi/qa_test.go:317` | Local criteria passed |
| Serialize concurrent ping and tick delivery | Core | ✅ Done | `internal/app/service.go:169`, `internal/store/pg/pg.go:262`, `internal/store/mem/mem.go:241`, `internal/app/service_test.go:509` | Local criteria passed |
| Protect webhook secrets on failed deliveries | Workflow | ✅ Done | `internal/notify/http.go:65`, `internal/notify/notify_test.go:164` | Local criteria passed |
| Verify job status, retention and channel lifecycle | Workflow | ✅ Done | `internal/httpapi/api.go:12`, `internal/httpapi/qa_test.go:207`, `internal/app/integration_test.go:21` | Local criteria passed |
| Keep long job names usable on narrow screens | Workflow | ✅ Done | `web/static/tock.css:1`, `internal/httpapi/dashboard.go:13`, `internal/httpapi/qa_test.go:70` | Local criteria passed |
| Gate release images on real service checks | Release | ✅ Done | `Dockerfile:1`, `scripts/smoke.py:82`, `scripts/smoke.override.yml:1`, `.github/workflows/ci.yml:44`, `.github/workflows/smoke.yml:1` | Local criteria passed |
| Restore the public site | Release | 🛑 Broken | `README.md:200`, `curl -sS -D - -o /dev/null https://tock.rejisterjack.com/ → HTTP 402, x-vercel-error DEPLOYMENT_DISABLED` | The public URL returned DEPLOYMENT_DISABLED. Restore hosting and deploy the reviewed revision, then repeat the public check. |

## 6. Completion summary

7 local acceptance groups passed. One public check failed. Counts cover the groups below and do not measure feature completeness by percentage.

## 7. Critical path

Initialize and persist the alert outbox → Enforce authenticated writes and demo restrictions → Serialize concurrent ping and tick delivery → Protect webhook secrets on failed deliveries → Verify job status, retention and channel lifecycle → Keep long job names usable on narrow screens → Gate release images on real service checks → Restore the public site

**Blocked** — The public URL returned DEPLOYMENT_DISABLED. Restore hosting and deploy the reviewed revision, then repeat the public check. Restore the read-only demo, verify readiness and rejection of mutations. Use an isolated self-hosted instance for a controlled live inbox and Slack down and recovery check.

## 8. Assumptions and limitations

- The delivery lock prevents concurrent dispatch of the same snapshot. Recovery queued during a busy dispatch can wait for the next tick. A crash after delivery and before settlement can cause a duplicate. Failed sends are recorded without automatic retry.
- Local tests use synthetic data. No public deployment, registry publication or live provider write was attempted.
- The README and product success criteria define scope. Core, Workflow and Release are dependency groups for this audit. They are not named milestones from the original vision.
