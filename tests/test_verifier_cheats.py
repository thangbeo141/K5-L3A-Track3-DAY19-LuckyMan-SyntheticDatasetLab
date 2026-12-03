"""Adversarial & cheat tests for the AST verifier."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.verifier import verify_expression


def test_valid_expression_passes():
    res = verify_expression("(1 + 2) * (3 + 5)", [1, 2, 3, 5], 24)
    assert res.passed is True
    assert res.reason == "ok"


def test_exact_rational_division_passes():
    # 8 / (3 - 8/3) = 24
    res = verify_expression("8 / (3 - 8 / 3)", [3, 3, 8, 8], 24)
    assert res.passed is True


def test_cheat_code_injection_blocked():
    res = verify_expression("__import__('os').system('echo hacked') or 24", [1, 2, 3, 4], 24)
    assert res.passed is False
    assert "disallowed_ast_node" in res.reason


def test_cheat_direct_target_blocked():
    res = verify_expression("24", [1, 2, 3, 4], 24)
    assert res.passed is False
    assert res.reason.startswith("number_mismatch")


def test_cheat_reuse_number_blocked():
    res = verify_expression("6 + 6 + 6 + 6", [6, 1, 2, 3], 24)
    assert res.passed is False
    assert res.reason.startswith("number_mismatch")


def test_cheat_boolean_literal_blocked():
    res = verify_expression("True + 23", [1, 23], 24)
    assert res.passed is False
    assert res.reason == "only_integer_literals_allowed"


def test_cheat_float_precision_blocked():
    res = verify_expression("24.0 + 0.0", [1, 2, 3, 4], 24)
    assert res.passed is False
    assert res.reason == "only_integer_literals_allowed"


def test_cheat_division_by_zero_blocked():
    res = verify_expression("24 / (1 - 1)", [24, 1, 1, 2], 24)
    assert res.passed is False
    assert res.reason == "division_by_zero"


def test_cheat_unary_operator_blocked():
    res = verify_expression("-(-24)", [24], 24)
    assert res.passed is False
    assert res.reason == "unary_operators_disallowed"
