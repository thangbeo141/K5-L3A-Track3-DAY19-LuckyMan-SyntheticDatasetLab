"""Stochastic solver & dataset generator for Target Expression Synthesis."""

import json
import random
from pathlib import Path
from typing import List, Tuple

from src.env import Task, generate_tasks
from src.verifier import verify_expression


def stochastic_solve(
    numbers: List[int],
    target: int,
    rng: random.Random,
    max_candidates: int = 80,
) -> str:
    """
    Simulate a bounded-budget stochastic policy/model:
    samples up to `max_candidates` random expression trees and returns
    the first one that hits `target` (or the last sampled expression if none hit).
    """
    last_expr = ""
    for _ in range(max_candidates):
        expr, val = _sample_random_expr(numbers, rng)
        last_expr = expr
        if val is not None and val == target:
            return expr
    return last_expr


def _sample_random_expr(numbers: List[int], rng: random.Random) -> Tuple[str, float | None]:
    pool: List[Tuple[str, float]] = [(str(n), float(n)) for n in numbers]
    rng.shuffle(pool)
    while len(pool) > 1:
        expr_a, val_a = pool.pop()
        expr_b, val_b = pool.pop()
        op = rng.choice(["+", "-", "*", "/"])
        if op == "+":
            pool.append((f"({expr_a} + {expr_b})", val_a + val_b))
        elif op == "-":
            pool.append((f"({expr_a} - {expr_b})", val_a - val_b))
        elif op == "*":
            pool.append((f"({expr_a} * {expr_b})", val_a * val_b))
        else:
            if abs(val_b) < 1e-9:
                return f"({expr_a} / {expr_b})", None
            pool.append((f"({expr_a} / {expr_b})", val_a / val_b))
    return pool[0][0], pool[0][1]


def run_pipeline(
    num_tasks: int = 30,
    k_rollouts: int = 5,
    max_candidates: int = 80,
    seed: int = 42,
    out_dir: Path = Path("dataset"),
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    tasks: List[Task] = generate_tasks(num_tasks=num_tasks, seed=seed)
    rng = random.Random(seed + 1000)

    all_runs = []
    accepted = []
    rejected = []

    for task in tasks:
        for rollout_id in range(k_rollouts):
            expr = stochastic_solve(task.numbers, task.target, rng, max_candidates=max_candidates)
            res = verify_expression(expr, task.numbers, task.target)
            record = {
                "task_id": task.task_id,
                "rollout_id": rollout_id,
                "numbers": task.numbers,
                "target": task.target,
                "difficulty": task.difficulty,
                "expression": expr,
                "passed": res.passed,
                "reason": res.reason,
            }
            all_runs.append(record)
            if res.passed:
                accepted.append(record)
            else:
                rejected.append(record)

    _write_jsonl(out_dir / "all_runs.jsonl", all_runs)
    _write_jsonl(out_dir / "accepted.jsonl", accepted)
    _write_jsonl(out_dir / "rejected.jsonl", rejected)
    print(
        f"Generated {len(all_runs)} runs across {num_tasks} tasks (k={k_rollouts}): "
        f"{len(accepted)} accepted, {len(rejected)} rejected."
    )


def _write_jsonl(path: Path, rows: List[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    run_pipeline(out_dir=root / "dataset")
