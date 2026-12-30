"""Check release record consistency in CI without contacting any provider."""

from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
STATUS = ROOT / "docs" / "status"


def load(name):
    return json.loads((STATUS / name).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    audit = load("project-status.json")
    tasks = load("implementation-plan.json")
    matrix = load("feature-test-matrix.json")
    release = load("release-readiness.json")
    require(len(audit) == len(matrix) > 0, "Feature count differs from audit")
    ids = {row["id"] for row in matrix}
    require(len(ids) == len(matrix), "Duplicate feature ID")
    mapped = set()
    for index, (feature, row) in enumerate(zip(audit, matrix)):
        label = row["id"]
        require(row["feature"] == feature["feature"], f"{label}: feature mismatch")
        require(row["source"] == f"docs/status/project-status.json#/{index}",
                f"{label}: stale audit pointer")
        mapped.update(row["tasks"])
        for field in ("implementation", "verification"):
            require(row[field], f"{label}: missing {field}")
            for name in row[field]:
                path = (ROOT / name).resolve()
                require(ROOT in path.parents and path.is_file(),
                        f"{label}: invalid evidence path {name}")
    task_ids = {task["id"] for task in tasks}
    require(len(tasks) == len(task_ids) == release["task_count"], "Task count mismatch")
    require(mapped == task_ids, f"Unknown or unmapped tasks: {mapped ^ task_ids}")
    counts = Counter(row["status"] for row in matrix)
    require(release["features"] == {"total": len(matrix), "by_review": counts},
            "Release summary does not match matrix")
    require(re.fullmatch("[0-9a-f]{40}", release["commit"]), "Invalid tested commit")
    steps = release["steps"]
    require(steps and release["mode"] == "all", "Missing all-mode result")
    if release["local_result"] == "passed":
        require(all(step["exit_code"] == 0 for step in steps), "Failed step marked green")
    if release["release_decision"] != "hold":
        require(release["release_decision"] == "approved" and not release["remaining"]
                and release["local_result"] == "passed" and release["public_probes"]
                and all(p["http"] == 200 and p["curl_exit"] == 0 for p in release["public_probes"]),
                "Approval conflicts with open release gates")
    print(f"Checked {len(matrix)} features, {len(tasks)} tasks and {len(steps)} steps")


if __name__ == "__main__":
    main()
