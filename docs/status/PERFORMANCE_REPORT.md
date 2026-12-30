# Tock performance report

Local run on macOS arm64, 30 December 2026. Tested commit `3d19b8c51b0d017fba99639d04b26b3ee7c881e4`.

Compute the operator-facing grace status for a fixed interval.

| Operation | Samples in ns per operation | Median in ns |
| --- | --- | --- |
| `BenchmarkGraceStatus` | 187.6, 186.1, 192.4 | 187.6 |

## Repeat and extend

Run `scripts/verify-release.sh performance` from a clean checkout. Archive the machine details and raw output. Repeat three times on an otherwise idle host using the same inputs and a known good revision. These local measurements include shared-machine effects. They do not establish production capacity.

## Sustained workload still required

Alternate timely pings with overdue intervals across a timezone change, pause a channel and interrupt delivery. Restart the scheduler, replay pending work and reconcile down and recovery deliveries against the alert table. Track backlog age and duplicate deliveries.

Use disposable data. Record a cold baseline, warm up for five minutes and run for 60 minutes at the expected peak rate. Then ramp to twice that rate in a controlled environment and drain. Capture throughput, error counts, p50, p95 and p99 latency, CPU, memory and queue depth where applicable every minute. Compare steady state and recovery with the baseline. Stop on an integrity failure, growing backlog that fails to drain or a breached service objective. Record the workload, threshold, decision and raw trace for each supported platform.

[Release checklist](RELEASE_CHECKLIST.md) · [Production readiness](PRODUCTION_READINESS.md)
