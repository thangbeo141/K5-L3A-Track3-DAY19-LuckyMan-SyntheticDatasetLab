"""Strict AST-based verifier for Target Expression Synthesis."""

import ast
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from typing import List, Optional, Tuple


@dataclass
class VerifyResult:
    passed: bool
    reason: str
    value: Optional[str] = None


ALLOWED_BINOPS = (ast.Add, ast.Sub, ast.Mult, ast.Div)


def verify_expression(expr: str, allowed_numbers: List[int], target: int) -> VerifyResult:
    """
    Verify that `expr` is a valid arithmetic expression using each number in
    `allowed_numbers` exactly once, with no other literals, and evaluates
    exactly (using rational arithmetic) to `target`.
    """
    if not isinstance(expr, str) or not expr.strip():
        return VerifyResult(False, "empty_or_non_string")

    if len(expr) > 200:
        return VerifyResult(False, "expression_too_long")

    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError:
        return VerifyResult(False, "syntax_error")

    used_numbers: List[int] = []
    try:
        val = _eval_ast(tree.body, used_numbers)
    except ValueError as exc:
        return VerifyResult(False, str(exc))

    if Counter(used_numbers) != Counter(allowed_numbers):
        return VerifyResult(
            False,
            f"number_mismatch:expected={sorted(allowed_numbers)},got={sorted(used_numbers)}",
        )

    if val != Fraction(target):
        return VerifyResult(False, f"wrong_value:expected={target},got={val}", value=str(val))

    return VerifyResult(True, "ok", value=str(val))


def _eval_ast(node: ast.AST, used_numbers: List[int]) -> Fraction:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, int):
            raise ValueError("only_integer_literals_allowed")
        used_numbers.append(node.value)
        return Fraction(node.value)

    if isinstance(node, ast.BinOp):
        if not isinstance(node.op, ALLOWED_BINOPS):
            raise ValueError("disallowed_operator")
        left = _eval_ast(node.left, used_numbers)
        right = _eval_ast(node.right, used_numbers)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            if right == 0:
                raise ValueError("division_by_zero")
            return left / right

    if isinstance(node, ast.UnaryOp):
        # Disallow unary minus/plus to prevent sign-flipping cheats on literals
        raise ValueError("unary_operators_disallowed")

    raise ValueError(f"disallowed_ast_node:{type(node).__name__}")
