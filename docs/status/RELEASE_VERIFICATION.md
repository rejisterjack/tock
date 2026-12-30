# Tock release verification

2026-12-30 · dev · baseline `c6ef0ef`

**Public release blocked.** The public URL returned DEPLOYMENT_DISABLED. Restore hosting and deploy the reviewed revision, then repeat the public check.

## Local checks and public probe

- Passed `go mod verify`, `go vet ./...`, `staticcheck ./...`, `actionlint`, `go test -race -tags integration -count=1 ./...`, `go build .`, `govulncheck ./...`. 48 top-level Go tests passed with no skips. No reachable vulnerabilities reported by govulncheck.
- Set DATABASE_URL to an isolated PostgreSQL 16 database. The integration tag ran migrations, down and recovery transitions, ping retention and demo seeding. TestPingDuringDelivery forced a ping while dispatch was blocked.
- `python3 scripts/smoke.py` passed against Docker Compose. The first module download ended with an unexpected EOF. The fallback vendored test passed, followed by the unmodified smoke command after priming the BuildKit cache with the verified local module files. A cold network fetch remains dependent on the Go proxy.
- Verified the dashboard, one Mailpit email and webhook per transition, pause, health check and readiness during PostgreSQL stop and restart. Slack used a local HTTP receiver.
- Chrome passed sign-in, long job creation, GET ping, pause, POST ping while paused, resume, history, edits, channel forms and sign-out at 1440×900, 360×720 and 320×720. No page overflow or uncaught errors remained.
- Anonymous HEAD https://github.com/rejisterjack/tock returned HTTP 200. This verifies repository visibility only.
- `curl -sS -D - -o /dev/null https://tock.rejisterjack.com/ → HTTP 402, x-vercel-error DEPLOYMENT_DISABLED`

## Outstanding acceptance

Restore the read-only demo, verify readiness and rejection of mutations. Use an isolated self-hosted instance for a controlled live inbox and Slack down and recovery check.

- The delivery lock prevents concurrent dispatch of the same snapshot. Recovery queued during a busy dispatch can wait for the next tick. A crash after delivery and before settlement can cause a duplicate. Failed sends are recorded without automatic retry.
- Local tests use synthetic data. No public deployment, registry publication or live provider write was attempted.
- The README and product success criteria define scope. Core, Workflow and Release are dependency groups for this audit. They are not named milestones from the original vision.

[Feature evidence](PROJECT_STATUS_REPORT.md) · [Task list](IMPLEMENTATION_PLAN.md)

## Latest release evidence

[Production readiness](PRODUCTION_READINESS.md) · [Feature matrix](FEATURE_TEST_MATRIX.md) · [Release checklist](RELEASE_CHECKLIST.md)
