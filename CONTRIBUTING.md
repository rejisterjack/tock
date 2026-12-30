# Contributing to Tock

Start with a [bug](https://github.com/rejisterjack/tock/issues/new?template=bug_report.yml), [feature proposal](https://github.com/rejisterjack/tock/issues/new?template=feature_request.yml) or [documentation correction](https://github.com/rejisterjack/tock/issues/new?template=documentation.yml). Small fixes can go straight to a pull request. For a public interface or storage change, discuss the compatibility plan first.

Read the [code of conduct](CODE_OF_CONDUCT.md). Send suspected vulnerabilities through the [private channel](https://github.com/rejisterjack/tock/security/advisories/new).

## Find the right code

| Path | Responsibility |
| --- | --- |
| [`internal/app`](internal/app) | Scheduler and delivery |
| [`internal/store`](internal/store) | Memory and PostgreSQL adapters |
| [`internal/notify`](internal/notify) | Email, Slack and webhook senders |
| [`web`](web) | Dashboard templates and CSS |
| [`migrations`](migrations) | Database schema |

[Notification setup](README.md#notifications) · [API](README.md#api) · [Backup](README.md#backup)

## Work locally

Fork the repository, clone your fork and create a topic branch from the current `dev` branch. Use `git fetch upstream dev` after adding `https://github.com/rejisterjack/tock.git` as the upstream remote. Keep generated builds, real data and credentials out of the diff.

Go 1.27.5, Docker Compose and Python 3. Run the integration suite only with a disposable PostgreSQL database. It truncates tables.

```sh
go vet ./...
go test -race -count=1 ./...
go build ./...
python3 scripts/smoke.py
```

See the [verification guide](docs/status/RELEASE_VERIFICATION.md) for integration prerequisites and additional checks. For documentation changes, run the edited examples with synthetic inputs and follow the changed links.

## Test the change

Use a controlled clock to check the grace boundary, overlapping pings, one down event and one recovery. Test readiness across a database restart.

## Submit for review

1. Run `git diff --check` and inspect the staged files with `git diff --cached`.
2. Open a focused pull request against `dev`. Include the previous behavior, the new result and the commands you ran. State which checks still need another environment.
3. Explain how existing users can upgrade and roll back changes to configuration, data or public interfaces. Update the [changelog](CHANGELOG.md) for user-visible behavior.

Keep changes under the existing project license, [MIT](LICENSE). Maintainers handle promotion to `main` and publication.
