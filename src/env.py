"""Environment for the Target Expression Synthesis task (generalized 24-game)."""

from dataclasses import dataclass
import random
from typing import List


@dataclass(frozen=True)
class Task:
    task_id: str
    numbers: List[int]
    target: int
    difficulty: str

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "numbers": self.numbers,
            "target": self.target,
            "difficulty": self.difficulty,
        }


def generate_tasks(num_tasks: int = 30, seed: int = 42) -> List[Task]:
    """Generate a deterministic set of tasks with medium difficulty."""
    rng = random.Random(seed)
    tasks: List[Task] = []
    for i in range(num_tasks):
        # 4 numbers between 1 and 13, similar to standard 24-game
        nums = [rng.randint(1, 13) for _ in range(4)]
        # Pick a reachable target by sampling a random valid expression
        # so we know at least one solution exists, while keeping it non-trivial.
        target = _sample_reachable_target(nums, rng)
        difficulty = "medium" if 10 <= abs(target) <= 60 else "hard"
        tasks.append(
            Task(
                task_id=f"task_{i:03d}",
                numbers=nums,
                target=target,
                difficulty=difficulty,
            )
        )
    return tasks


def _sample_reachable_target(nums: List[int], rng: random.Random) -> int:
    """Build a random valid expression from all 4 numbers to guarantee solvability."""
    pool = [float(x) for x in nums]
    rng.shuffle(pool)
    while len(pool) > 1:
        a = pool.pop()
        b = pool.pop()
        ops = ["+", "-", "*"]
        if b != 0 and a % b == 0:
            ops.append("/")
        op = rng.choice(ops)
        if op == "+":
            pool.append(a + b)
        elif op == "-":
            pool.append(a - b)
        elif op == "*":
            pool.append(a * b)
        else:
            pool.append(a / b)
    val = int(round(pool[0]))
    # Keep targets in a reasonable range
    if abs(val) > 100 or val == 0:
        return 24 if sum(nums) >= 10 else sum(nums)
    return val
