# Tock production readiness

**Local suite passed. Public release on hold.** Local run on macOS arm64, 30 December 2026. Tested commit `3d19b8c51b0d017fba99639d04b26b3ee7c881e4`.

The homepage returned HTTP 402 with DEPLOYMENT_DISABLED. Verify the project restriction with the hosting provider before promotion.

[Feature matrix](FEATURE_TEST_MATRIX.md) · [Performance](PERFORMANCE_REPORT.md) · [Release checklist](RELEASE_CHECKLIST.md) · [Machine-readable evidence](release-readiness.json)

## Scope

The matrix covers 8 historical features and 8 implementation tasks. 6 rows have local evidence, 0 need additional review and 2 need external verification.

53 Go top-level tests passed under the race detector, with zero test skips. PostgreSQL integration, channel changes, full-body validation and an isolated Compose outage and recovery with mail and webhook receivers. PostgreSQL tests reload edited schedules by token and check deletion and disabled-channel filtering.

## Reproduce locally

Go 1.27.5, staticcheck, govulncheck, Docker Compose, Python 3 and shasum. Reserve ports 18080 and 18025. Install Git, Bash, Python 3 and actionlint. Ensure the required loopback ports are free and provision disposable services only.

Run `scripts/verify-release.sh all` from the repository root at the intended commit. The runner uses committed sources. Check the printed result location, confirm the commit, require a zero exit and inspect each step for skipped cases. Keep raw logs private and redact credentials before sharing evidence.

Run `python3 scripts/check-release-evidence.py` to check references and summary counts. The workflow runs this consistency check after checkout. It does not retest the product or authorize publication.

Use `quick` for rapid feedback, `full` for integration, `release` for packaging or publication checks, `performance` for measurements and `all` for the combined run. See [`scripts/verify-release.sh`](../../scripts/verify-release.sh) for the exact selection. Keep toolchain caches separate from test data and avoid overlapping runs sharing fixed ports.

## Recorded results

Statements 68.8%. Go race profile across all selected packages using `-coverpkg=./...`. Separate subprocesses and browser runs do not contribute.

Full coverage targets, the 60-minute workload and the complete platform matrix remain unproven. Timings below are individual step durations. Zero seconds can mean a sub-second command.

| Step | Seconds | Exit |
| --- | --- | --- |
| `workflows` | 0 | 0 |
| `ready` | 0 | 0 |
| `modules` | 5 | 0 |
| `tidy` | 0 | 0 |
| `vet` | 2 | 0 |
| `unit` | 3 | 0 |
| `static` | 1 | 0 |
| `race` | 8 | 0 |
| `check-skips` | 0 | 0 |
| `coverage` | 0 | 0 |
| `binary` | 2 | 0 |
| `compose` | 69 | 0 |
| `advisory` | 7 | 0 |
| `checksum` | 0 | 0 |
| `benchmark` | 7 | 0 |

## Local artifact identity

| Local file | SHA-256 |
| --- | --- |
| `tock` | `eb1d855a7c8fe2d21e4a76b3774b1c5e22355779ba46faef22a5e38d1dbeb1ba` |

## External checks

| UTC | Read-only GET | HTTP | Provider response |
| --- | --- | --- | --- |
| 2026-12-30T13:21:59+00:00 | https://tock.rejisterjack.com/ | 402 | x-vercel-error: DEPLOYMENT_DISABLED |

Verify the published image and read-only hosted demo. Exercise a controlled down and recovery cycle against the intended email and Slack destinations in a private test installation.

## Recovery

Restore checks, pings, channels and pending alerts before resuming one scheduler. Confirm delivery counts across the first overdue and recovery ticks.

For earlier results and environment-specific limits see [release verification](RELEASE_VERIFICATION.md). The read-only checks above reflect the last observed public deployment. No publication, migration of live data or release approval follows from a local run.
