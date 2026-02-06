import ast
import operator as op
import re
from typing import Union


class EvaluationError(Exception):
    """Custom exception for evaluation errors."""

    pass


class Evaluator:
    """
    A safe expression evaluator using Python's AST module.
    """

    # Supported operators
    OPERATORS = {
        ast.Add: op.add,
        ast.Sub: op.sub,
        ast.Mult: op.mul,
        ast.Div: op.truediv,
        ast.USub: op.neg,
        ast.UAdd: op.pos,
    }

    def __init__(self):
        pass

    def evaluate(self, expression: str) -> Union[int, float]:
        """
        Safely evaluate a mathematical expression.

        Args:
            expression: The string expression to evaluate.

        Returns:
            The result of the evaluation.

        Raises:
            EvaluationError: If the expression is invalid or contains
                            unsupported operations.
        """
        if not expression.strip():
            return 0

        # Pre-process expression
        processed_expr = self._preprocess(expression)

        try:
            node = ast.parse(processed_expr, mode="eval").body
            result = self._eval_node(node)
            return result
        except ZeroDivisionError:
            raise EvaluationError("Division by zero")
        except Exception as e:
            raise EvaluationError(f"Invalid expression: {str(e)}")

    def _preprocess(self, expression: str) -> str:
        """
        Clean and normalize the expression.
        """
        # Convert UI symbols to standard operators
        expression = expression.replace("×", "*").replace("X", "*")
        expression = expression.replace("÷", "/").replace("\u00f7", "/")

        # Handle percentage: Convert "x%" to "(x/100)"
        # This regex looks for numbers followed by %
        expression = re.sub(r"(\d+(\.\d*)?)%", r"(\1/100)", expression)

        return expression

    def _eval_node(self, node):
        """
        Recursively evaluate AST nodes.
        """
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.Num):  # Python < 3.8
            return node.n
        elif isinstance(node, ast.BinOp):
            if type(node.op) not in self.OPERATORS:
                raise EvaluationError(
                    f"Unsupported binary operator: {type(node.op).__name__}"
                )
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return self.OPERATORS[type(node.op)](left, right)
        elif isinstance(node, ast.UnaryOp):
            if type(node.op) not in self.OPERATORS:
                raise EvaluationError(
                    f"Unsupported unary operator: {type(node.op).__name__}"
                )
            operand = self._eval_node(node.operand)
            return self.OPERATORS[type(node.op)](operand)
        elif isinstance(
            node, ast.ParenthesizedExpression
        ):  # Not used in ast.parse for eval mode usually
            pass

        # Handle specific node types if necessary, otherwise raise error
        if isinstance(node, ast.Expr):
            return self._eval_node(node.value)

        raise EvaluationError(
            f"Unsupported expression component: {type(node).__name__}"
        )
