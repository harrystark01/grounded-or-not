"""Score only committed, independently supplied single-claim examples."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from grounded.aggregate import check
from grounded.judge import VERDICTS

LIMITS = {"refunds": (15, 20), "baggage": (10, 15)}


def validate(rows):
    if not isinstance(rows, list):
        raise ValueError("Expected an array of examples")
    seen = set()
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != {"policy", "answer", "gold"}:
            raise ValueError(f"Row {i}: expected policy, answer and gold")
        answer, gold = row["answer"], row["gold"]
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(f"Row {i}: empty claim")
        if row["policy"] not in tuple(LIMITS) or gold not in [[v] for v in VERDICTS]:
            raise ValueError(f"Row {i}: unknown policy or invalid single-label array")
        key = row["policy"], " ".join(answer.casefold().split())
        if key in seen:
            raise ValueError(f"Row {i}: duplicate claim")
        seen.add(key)
    for name, (lo, hi) in LIMITS.items():
        count = sum(r["policy"] == name for r in rows)
        if not lo <= count <= hi:
            raise ValueError(f"{name}: expected {lo}-{hi} claims, found {count}")


def score(rows, policies):
    results = []
    for row in rows:
        predictions = check(policies[row["policy"]], row["answer"])["claims"]
        actual = [c["verdict"] for c in predictions]
        results.append({**row, "predicted": actual, "correct": actual == row["gold"]})

    def metrics(group):
        conflicts = [r for r in group if r["gold"] == ["CONTRADICTED"]]
        return {"correct": sum(r["correct"] for r in group), "claims": len(group),
                "contradictions_found": sum(r["correct"] for r in conflicts),
                "contradictions": len(conflicts)}

    by_policy = {p: metrics([r for r in results if r["policy"] == p]) for p in policies}
    return {"overall": metrics(results), "by_policy": by_policy, "results": results}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main():
    data = ROOT / "cases/external.json"
    if not data.exists():
        sys.exit("NOT RUN: awaiting independently authored cases/external.json")
    if git("status", "--porcelain", "--", "grounded", "cases", "tools/external.py"):
        sys.exit("Commit the inputs and scorer before running the external evaluation.")
    rows = json.loads(data.read_text(encoding="utf8"))
    validate(rows)
    policies = {name: (ROOT / f"cases/policies/{name}.txt").read_text(encoding="utf8")
                for name in LIMITS}
    report = {"commit": git("rev-parse", "HEAD"),
              "dataset_sha256": hashlib.sha256(git_bytes()).hexdigest(),
              **score(rows, policies)}
    print(json.dumps(report, indent=2))


def git_bytes():
    return subprocess.check_output(["git", "show", "HEAD:cases/external.json"], cwd=ROOT)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
