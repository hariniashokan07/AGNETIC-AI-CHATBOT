from langchain_core.tools import tool


@tool
def calculator(expression: str) -> str:
    """
    Calculate a mathematical expression.
    Example: 25 * 48
    """

    try:
        result = eval(expression)
        return str(result)

    except Exception:
        return "Sorry, I could not calculate that expression."