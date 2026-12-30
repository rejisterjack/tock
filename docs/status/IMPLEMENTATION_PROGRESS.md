# Tock implementation progress

2026-12-30 · dev · baseline `c6ef0ef`

7 local acceptance groups passed. One public check failed. Counts cover the groups below and do not measure feature completeness by percentage.

- tock-01 · ✅ Done · Apply migrations to a new database and check that overdue alerts persist with the status transition.
- tock-02 · ✅ Done · Exercise session and bearer access, read-only demo and ping URL redaction.
- tock-03 · ✅ Done · Finish an in-flight send after a concurrent recovery, record both outcomes and avoid repeat delivery across ticks.
- tock-04 · ✅ Done · Keep endpoint tokens out of errors and refuse redirect forwarding. Check Slack payloads and webhook headers.
- tock-05 · ✅ Done · Test create, ping, pause and resume with status and persisted history. Verify retention in PostgreSQL.
- tock-06 · ✅ Done · Use a 70-character name on 320px screens and check history, edits, channel forms and sign-out.
- tock-07 · ✅ Done · Pass the isolated Compose test including email, webhook, database outage and recovery before publishing an image.
- tock-08 · 🛑 Broken · Restore the read-only demo, verify readiness and rejection of mutations. Use an isolated self-hosted instance for a controlled live inbox and Slack down and recovery check.

The public URL returned DEPLOYMENT_DISABLED. Restore hosting and deploy the reviewed revision, then repeat the public check. See [verification](RELEASE_VERIFICATION.md).

## Latest release evidence

[Production readiness](PRODUCTION_READINESS.md) · [Feature matrix](FEATURE_TEST_MATRIX.md) · [Release checklist](RELEASE_CHECKLIST.md)
