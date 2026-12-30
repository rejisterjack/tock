# Getting help with Tock

Start with the [setup guide](README.md#quick-start). [Notification setup](README.md#notifications) · [API](README.md#api) · [Backup](README.md#backup)

## Choose a channel

| Situation | Where to go |
| --- | --- |
| Setup question | Search [open and closed issues](https://github.com/rejisterjack/tock/issues?q=is%3Aissue) or [ask a question](https://github.com/rejisterjack/tock/issues/new?template=question.yml). |
| Missing instructions | [Report a documentation issue](https://github.com/rejisterjack/tock/issues/new?template=documentation.yml) with the affected page and step. |
| Reproducible failure | [File a bug report](https://github.com/rejisterjack/tock/issues/new?template=bug_report.yml) with a version and a small example. |
| Missing behavior | [Request a feature](https://github.com/rejisterjack/tock/issues/new?template=feature_request.yml) and explain how to test it. |
| Possible security issue | [Report it privately](https://github.com/rejisterjack/tock/security/advisories/new). See the [security policy](SECURITY.md). |

## Prepare an example

Give the period, grace time and a UTC timeline of pings and alerts. Include pause state, delivery outcome and the number of instances.

Use separate test data. Remove ping tokens, API keys, admin cookies, webhook destinations, recipient addresses and connection strings. Review screenshots, terminal history and file names before posting.

The [verification record](docs/status/RELEASE_VERIFICATION.md) distinguishes local checks from hosted services. For a self-hosted outage, check the installed revision and deployment logs with your operator before sharing a sanitized reproduction.
