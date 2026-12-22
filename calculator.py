"""A mini command-line calculator supporting basic arithmetic and safe expressions."""

import ast
import math
import operator
from typing import Callable, Dict, List, Tuple, Union

Number = Union[int, float]


def add(a: Number, b: Number) -> Number:
    return a + b


def subtract(a: Number, b: Number) -> Number:
    return a - b


def multiply(a: Number, b: Number) -> Number:
    return a * b


def divide(a: Number, b: Number) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a / b


def floor_divide(a: Number, b: Number) -> Number:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a // b


def modulo(a: Number, b: Number) -> Number:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a % b


def power(a: Number, b: Number) -> Number:
    if abs(b) > 1000:
        raise ValueError("Exponent is too large (must be between -1000 and 1000).")
    return a ** b


def sqrt(a: Number) -> float:
    if a < 0:
        raise ValueError("Cannot take the square root of a negative number.")
    return math.sqrt(a)


_BINARY_OPS: Dict[type, Callable[[Number, Number], Number]] = {
    ast.Add: add,
    ast.Sub: subtract,
    ast.Mult: multiply,
    ast.Div: divide,
    ast.FloorDiv: floor_divide,
    ast.Mod: modulo,
    ast.Pow: power,
}

_UNARY_OPS: Dict[type, Callable[[Number], Number]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_FUNCTIONS: Dict[str, Callable[..., Number]] = {
    "sqrt": sqrt,
    "abs": abs,
    "round": round,
}

_CONSTANTS: Dict[str, float] = {
    "pi": math.pi,
    "e": math.e,
}


def _eval_node(node: ast.AST, ans: Number) -> Number:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body, ans)

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value

    if isinstance(node, ast.Name):
        if node.id == "ans":
            return ans
        if node.id in _CONSTANTS:
            return _CONSTANTS[node.id]
        raise ValueError(f"Unknown name: '{node.id}'")

    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left = _eval_node(node.left, ans)
        right = _eval_node(node.right, ans)
        return _BINARY_OPS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        operand = _eval_node(node.operand, ans)
        return _UNARY_OPS[type(node.op)](operand)

    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        func_name = node.func.id
        if func_name not in _FUNCTIONS:
            raise ValueError(f"Unsupported function: '{func_name}'")
        if node.keywords:
            raise ValueError("Keyword arguments are not supported.")
        args = [_eval_node(arg, ans) for arg in node.args]
        return _FUNCTIONS[func_name](*args)

    raise ValueError("Unsupported expression.")


def calculate(expression: str, ans: Number = 0) -> Number:
    """Safely evaluate a mathematical expression string without using eval()."""
    cleaned = expression.strip()
    if not cleaned:
        raise ValueError("Expression cannot be empty.")

    try:
        tree = ast.parse(cleaned, mode="eval")
    except SyntaxError as exc:
        raise ValueError("Invalid syntax.") from exc

    return _eval_node(tree, ans)


def format_result(value: Number) -> str:
    """Format a numeric result cleanly for display."""
    if isinstance(value, float):
        if math.isinf(value) or math.isnan(value):
            return str(value)
        if value.is_integer() and abs(value) < 1e15:
            return str(int(value))
        return f"{value:.12g}"
    return str(value)


HELP_TEXT = """
Supported operations:
  +  -  *  /  //  %  **   (plus parentheses)

Functions & constants:
  sqrt(x), abs(x), round(x[, n]), pi, e, ans (previous result)

Commands:
  history   Show recent calculations
  clear     Clear calculation history
  help      Show this help message
  quit      Exit the calculator (or q / exit)
""".strip()


def main() -> None:
    print("Mini Calculator (type 'help' for options, 'quit' to exit)")
    history: List[Tuple[str, str]] = []
    last_result: Number = 0

    while True:
        try:
            raw = input("calc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not raw:
            continue

        cmd = raw.lower()
        if cmd in {"quit", "exit", "q"}:
            print("Goodbye!")
            break
        if cmd == "help":
            print(HELP_TEXT)
            continue
        if cmd == "clear":
            history.clear()
            print("History cleared.")
            continue
        if cmd == "history":
            if not history:
                print("No history yet.")
            else:
                for idx, (expr, res) in enumerate(history, start=1):
                    print(f"  {idx}. {expr} = {res}")
            continue

        try:
            result = calculate(raw, ans=last_result)
        except (ZeroDivisionError, ValueError, TypeError, OverflowError) as exc:
            print(f"Error: {exc}")
            continue

        formatted = format_result(result)
        last_result = result
        history.append((raw, formatted))
        print(f"= {formatted}")


if __name__ == "__main__":
    main()
