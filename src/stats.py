"""Recompute and verify all dataset statistics from dataset/all_runs.jsonl."""

from collections import Counter, defaultdict
import json
from pathlib import Path

from src.verifier import verify_expression


def compute_stats(dataset_dir: Path) -> dict:
    all_runs_path = dataset_dir / "all_runs.jsonl"
    rows = [json.loads(line) for line in all_runs_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    total_runs = len(rows)
    passed_runs = sum(1 for r in rows if r["passed"])
    failed_runs = total_runs - passed_runs

    # Re-verify every row to guarantee reported numbers match verifier output
    reverify_mismatches = 0
    for r in rows:
        res = verify_expression(r["expression"], r["numbers"], r["target"])
        if res.passed != r["passed"]:
            reverify_mismatches += 1

    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task_id"]].append(r["passed"])

    all_pass_tasks = sum(1 for outcomes in by_task.values() if all(outcomes))
    all_fail_tasks = sum(1 for outcomes in by_task.values() if not any(outcomes))
    mixed_tasks = len(by_task) - all_pass_tasks - all_fail_tasks

    reason_counts = Counter(
        r["reason"].split(":")[0] for r in rows if not r["passed"]
    )

    stats = {
        "total_tasks": len(by_task),
        "total_runs": total_runs,
        "passed_runs": passed_runs,
        "failed_runs": failed_runs,
        "pass_rate": round(passed_runs / total_runs, 4) if total_runs else 0.0,
        "tasks_all_pass": all_pass_tasks,
        "tasks_all_fail": all_fail_tasks,
        "tasks_mixed_pass_and_fail": mixed_tasks,
        "reverify_mismatches": reverify_mismatches,
        "rejection_reasons": dict(reason_counts),
    }
    return stats


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    stats = compute_stats(root / "dataset")
    print(json.dumps(stats, indent=2, ensure_ascii=False))
