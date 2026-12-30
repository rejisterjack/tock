#!/usr/bin/env python3
"""Compose smoke test for a Tock release.

Signs in, pings a check, waits for one down alert and one recovery over email
and a webhook, then checks pause and /readyz. Run from anywhere; the script
finds the repository root.
"""

import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = f"tock-smoke-{os.getpid()}"
BASE = "http://127.0.0.1:18080"
MAILPIT = "http://127.0.0.1:18025"
COMPOSE = [
    "docker", "compose", "--env-file", os.devnull, "-p", PROJECT,
    "-f", str(ROOT / "docker-compose.yml"),
    "-f", str(ROOT / "scripts" / "smoke.override.yml"),
    "--profile", "smtp",
]


def fail(msg):
    print("FAIL", msg, file=sys.stderr)
    sys.exit(1)


def compose(*args, check=True):
    result = subprocess.run([*COMPOSE, *args], cwd=ROOT, text=True, capture_output=True)
    if check and result.returncode != 0:
        fail(result.stderr.strip() or result.stdout.strip() or "compose failed")
    return result


def env_value(key):
    env = ROOT / ".env.example"
    if not env.exists():
        fail("missing smoke defaults in .env.example")
    for line in env.read_text().splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        if name == key:
            return value
    fail(f"{key} is missing from .env.example")


def http(method, url, data=None, headers=None, timeout=10):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return res.status, dict(res.headers), res.read()
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers), err.read()


def check_hooks(expected, secret):
    # Nothing is published to the host. Read only this project's ephemeral capture.
    deadline = time.monotonic() + 10
    while True:
        raw = compose("exec", "-T", "webhook", "cat", "/tmp/hooks.jsonl").stdout
        received = [json.loads(line) for line in raw.splitlines()]
        for entry in received:
            if entry["path"] != "/hook":
                fail("webhook delivered to unexpected path")
            if entry["auth"] != "Bearer smoke" or secret in entry["body"]:
                fail("webhook auth header missing or ping token leaked")
        events = [json.loads(entry["body"])["event"] for entry in received]
        if events == expected:
            return
        if events != expected[:len(events)] or time.monotonic() >= deadline:
            fail(f"webhook events {events}, expected {expected}")
        time.sleep(0.5)


def wait_ready():
    for _ in range(30):
        try:
            code, _, _ = http("GET", BASE + "/readyz")
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            time.sleep(1)
            continue
        if code == 200:
            return
        time.sleep(1)
    fail("Tock did not become ready")


def wait_status(check_id, token, want):
    # Allow two full 15-second scheduler ticks on a busy Docker host.
    deadline = time.monotonic() + 40
    last = None
    while time.monotonic() < deadline:
        code, _, body = http("GET", f"{BASE}/api/v1/checks/{check_id}", headers={"Authorization": "Bearer " + token})
        last = json.loads(body)["status"] if code == 200 else f"HTTP {code}"
        if last == want:
            return
        time.sleep(1)
    fail(f"check did not become {want}, last status {last}")


def subjects(name):
    mail = json.load(urllib.request.urlopen(MAILPIT + "/api/v1/messages"))
    return [m["Subject"] for m in mail.get("messages", []) if name in m["Subject"]]


def main():
    password = env_value("TOCK_ADMIN_PASSWORD")
    token = env_value("TOCK_API_TOKEN")

    def interrupted(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGINT, interrupted)
    signal.signal(signal.SIGTERM, interrupted)

    print("starting compose")
    try:
        compose("up", "-d", "--build")
        wait_ready()
        code, _, _ = http("GET", BASE + "/healthz")
        if code != 200:
            fail(f"healthz {code}")
        health = compose("exec", "-T", "app", "/tock", "healthcheck")
        if health.returncode != 0:
            fail("healthcheck failed while ready")

        created_body = json.dumps({"name": "smoke-backup", "period_seconds": 60, "grace_seconds": 0}).encode()
        code, _, body = http("POST", BASE + "/api/v1/checks", created_body, {
            "Authorization": "Bearer " + token, "Content-Type": "application/json",
        })
        if code != 201:
            fail(f"create check {code} {body[:200]!r}")
        created = json.loads(body)
        check_id = created["id"]
        ping = created["ping_url"].replace("http://127.0.0.1:18080", BASE)
        secret = ping.rsplit("/", 1)[-1]

        for kind, config in (
            ("email", {"to": ["ops@example.com"]}),
            ("webhook", {"url": "http://webhook:8081/hook", "headers": {"Authorization": "Bearer smoke"}}),
        ):
            payload = json.dumps({"kind": kind, "name": kind, "enabled": True, "config": config}).encode()
            code, _, body = http("POST", BASE + "/api/v1/channels", payload, {
                "Authorization": "Bearer " + token, "Content-Type": "application/json",
            })
            if code != 201:
                fail(f"create {kind} {code} {body[:200]!r}")

        code, _, text = http("GET", ping)
        if code != 200 or text != b"OK\n":
            fail(f"ping {code} {text!r}")
        code, _, body = http("GET", f"{BASE}/api/v1/checks/{check_id}", headers={"Authorization": "Bearer " + token})
        if json.loads(body)["status"] != "up":
            fail("ping did not mark the check up")

        # Sign in and confirm the dashboard shows the job.
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        page = opener.open(BASE + "/login").read().decode()
        csrf = page.split('name="csrf" value="', 1)[1].split('"', 1)[0]
        data = urllib.parse.urlencode({"csrf": csrf, "password": password}).encode()
        res = opener.open(urllib.request.Request(BASE + "/login", data=data))
        home = res.read().decode()
        if "smoke-backup" not in home:
            fail("dashboard did not list the check after sign-in")

        overdue = compose("exec", "-T", "postgres", "psql", "-U", "tock", "-d", "tock", "-c",
                          f"UPDATE checks SET last_ping_at = now() - interval '5 minutes' WHERE id = '{check_id}';")
        if overdue.stdout.strip() != "UPDATE 1":
            fail("could not mark the smoke check overdue")
        wait_status(check_id, token, "down")
        time.sleep(1)
        check_hooks(["down"], secret)
        if subjects("smoke-backup").count("Tock: smoke-backup is down") != 1:
            fail(f"mailpit subjects {subjects('smoke-backup')}")

        code, _, _ = http("POST", ping)
        if code != 200:
            fail(f"recovery ping {code}")
        time.sleep(1)
        code, _, _ = http("POST", ping)
        time.sleep(1)
        check_hooks(["down", "recovered"], secret)
        mailed = subjects("smoke-backup")
        if mailed.count("Tock: smoke-backup is down") != 1 or mailed.count("Tock: smoke-backup recovered") != 1:
            fail(f"mailpit subjects {mailed}")

        code, _, body = http("POST", f"{BASE}/api/v1/checks/{check_id}/pause", b"{}", {
            "Authorization": "Bearer " + token, "Content-Type": "application/json",
        })
        if code != 200 or not json.loads(body)["paused"]:
            fail(f"pause {code} {body[:120]!r}")
        http("POST", ping)
        code, _, body = http("GET", f"{BASE}/api/v1/checks/{check_id}", headers={"Authorization": "Bearer " + token})
        got = json.loads(body)
        if not got["paused"] or got["status"] != "up":
            fail(f"paused ping changed the check: {got['status']} paused={got['paused']}")
        code, _, _ = http("POST", f"{BASE}/api/v1/checks/{check_id}/resume", b"{}", {
            "Authorization": "Bearer " + token, "Content-Type": "application/json",
        })
        if code != 200:
            fail(f"resume {code}")
        code, _, _ = http("DELETE", f"{BASE}/api/v1/checks/{check_id}", headers={"Authorization": "Bearer " + token})
        if code != 204:
            fail(f"delete {code}")

        print("stopping postgres")
        compose("stop", "postgres")
        deadline = time.time() + 20
        saw_down = False
        while time.time() < deadline:
            try:
                code, _, _ = http("GET", BASE + "/readyz", timeout=3)
            except (urllib.error.URLError, TimeoutError):
                time.sleep(1)
                continue
            if code == 503:
                saw_down = True
                break
            time.sleep(1)
        if not saw_down:
            fail("readyz stayed ready while postgres was stopped")
        down = compose("exec", "-T", "app", "/tock", "healthcheck", check=False)
        if down.returncode == 0:
            fail("healthcheck succeeded while postgres was stopped")
        compose("start", "postgres")
        wait_ready()
        up = compose("exec", "-T", "app", "/tock", "healthcheck")
        if up.returncode != 0:
            fail("healthcheck failed after postgres returned")
        print("smoke passed")
    except (Exception, SystemExit):
        print(compose("logs", "--tail=10", "webhook", check=False).stdout, file=sys.stderr)
        raise
    finally:
        compose("down", "-v", "--remove-orphans", "--rmi", "local")


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
