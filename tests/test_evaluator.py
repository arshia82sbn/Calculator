import pytest

from calculator_app.evaluator import EvaluationError, Evaluator


@pytest.fixture
def evaluator():
    return Evaluator()


def test_basic_arithmetic(evaluator):
    assert evaluator.evaluate("1+2") == 3
    assert evaluator.evaluate("10-5") == 5
    assert evaluator.evaluate("4*3") == 12
    assert evaluator.evaluate("10/2") == 5.0


def test_operator_precedence(evaluator):
    assert evaluator.evaluate("1+2*3") == 7
    assert evaluator.evaluate("10-4/2") == 8.0


def test_parentheses(evaluator):
    assert evaluator.evaluate("(1+2)*3") == 9
    assert evaluator.evaluate("10/(2+3)") == 2.0


def test_unary_minus(evaluator):
    assert evaluator.evaluate("-5+3") == -2
    assert evaluator.evaluate("5+(-3)") == 2
    assert evaluator.evaluate("-5*(-2)") == 10


def test_percentage(evaluator):
    assert evaluator.evaluate("10%") == 0.1
    assert evaluator.evaluate("100+10%") == 100.1
    assert evaluator.evaluate("50*10%") == 5.0


def test_ui_symbols(evaluator):
    assert evaluator.evaluate("5×2") == 10
    assert evaluator.evaluate("10÷2") == 5.0
    assert evaluator.evaluate("5X2") == 10


def test_decimal_numbers(evaluator):
    assert evaluator.evaluate("0.1+0.2") == pytest.approx(0.3)
    assert evaluator.evaluate("1.5*2") == 3.0


def test_division_by_zero(evaluator):
    with pytest.raises(EvaluationError, match="Division by zero"):
        evaluator.evaluate("1/0")


def test_invalid_expression(evaluator):
    with pytest.raises(EvaluationError):
        evaluator.evaluate("1+*2")
    with pytest.raises(EvaluationError):
        evaluator.evaluate("abc")
    with pytest.raises(EvaluationError):
        evaluator.evaluate("1.2.3")


def test_empty_expression(evaluator):
    assert evaluator.evaluate("") == 0
    assert evaluator.evaluate("  ") == 0
