import ast
import math
import operator as op
from dataclasses import dataclass

# ─── Supported Operators ──────────────────────────────────────────────────────
OPERATORS = {
    ast.Add:  op.add,
    ast.Sub:  op.sub,
    ast.Mult: op.mul,
    ast.Div:  op.truediv,
    ast.Pow:  op.pow,
    ast.USub: op.neg,
    ast.Mod:  op.mod,
    ast.FloorDiv: op.floordiv,
}

# ─── Supported Math Functions ─────────────────────────────────────────────────
FUNCTIONS = {
    "sqrt":  math.sqrt,
    "sin":   math.sin,
    "cos":   math.cos,
    "tan":   math.tan,
    "log":   math.log,
    "log10": math.log10,
    "log2":  math.log2,
    "exp":   math.exp,
    "abs":   abs,
    "round": round,
    "ceil":  math.ceil,
    "floor": math.floor,
    "pi":    lambda: math.pi,
    "e":     lambda: math.e,
}

# ─── Result Dataclass ─────────────────────────────────────────────────────────
@dataclass
class CalcResult:
    expression: str
    result: float | int | None
    error: str | None = None

    @property
    def success(self) -> bool:
        return self.error is None

    def formatted(self) -> str:
        if not self.success:
            return f"Error: {self.error}"
        # Format integers cleanly, floats to 6 significant figures
        if isinstance(self.result, float) and self.result == int(self.result):
            return str(int(self.result))
        if isinstance(self.result, float):
            return f"{self.result:.6g}"
        return str(self.result)


# ─── AST Evaluator ────────────────────────────────────────────────────────────
def _evaluate(node) -> float | int:
    if isinstance(node, ast.Constant):
        if not isinstance(node.value, (int, float)):
            raise ValueError(f"Unsupported constant type: {type(node.value)}")
        return node.value

    elif isinstance(node, ast.BinOp):
        op_fn = OPERATORS.get(type(node.op))
        if op_fn is None:
            raise ValueError(f"Unsupported operator: {type(node.op).__name__}")
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Div) and right == 0:
            raise ZeroDivisionError("Division by zero")
        return op_fn(left, right)

    elif isinstance(node, ast.UnaryOp):
        op_fn = OPERATORS.get(type(node.op))
        if op_fn is None:
            raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
        return op_fn(_evaluate(node.operand))

    elif isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("Invalid function call syntax")
        func_name = node.func.id
        if func_name not in FUNCTIONS:
            raise ValueError(f"Unsupported function: '{func_name}'")
        # Handle constants like pi(), e()
        args = [_evaluate(arg) for arg in node.args]
        return FUNCTIONS[func_name](*args)

    elif isinstance(node, ast.Name):
        # Support bare constants: pi, e
        name = node.id
        if name == "pi":
            return math.pi
        elif name == "e":
            return math.e
        raise ValueError(f"Unknown variable: '{name}'")

    raise ValueError(f"Unsupported expression type: {type(node).__name__}")


# ─── Public API ───────────────────────────────────────────────────────────────
def calculator(expression: str) -> str:
    """
    Safely evaluate a mathematical expression string.
    Returns the result as a string, or an error message.
    """
    result = safe_calculate(expression)
    return result.formatted()


def safe_calculate(expression: str) -> CalcResult:
    """
    Evaluate expression and return a CalcResult with full metadata.
    """
    expr = expression.strip()
    try:
        tree = ast.parse(expr, mode="eval")
        value = _evaluate(tree.body)
        return CalcResult(expression=expr, result=value)
    except ZeroDivisionError:
        return CalcResult(expression=expr, result=None, error="Division by zero")
    except (ValueError, KeyError, TypeError) as e:
        return CalcResult(expression=expr, result=None, error=str(e))
    except SyntaxError:
        return CalcResult(expression=expr, result=None, error=f"Invalid expression syntax: '{expr}'")
    except Exception as e:
        return CalcResult(expression=expr, result=None, error=f"Unexpected error: {str(e)}")


# ─── Quick self-test ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    tests = [
        "25 * 18",
        "(245 + 89) / 2",
        "sqrt(625)",
        "2 ** 10",
        "10 % 3",
        "sin(0)",
        "log(1)",
        "pi",
        "1 / 0",
        "unknown_fn(5)",
    ]
    for expr in tests:
        r = safe_calculate(expr)
        print(f"  {expr:30s} => {r.formatted()}")