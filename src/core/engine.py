import math
import re

class CalculatorEngine:
    """Core calculation engine that safely evaluates mathematical expressions.
    
    Features:
    - Trig functions (sin, cos, tan) operate in DEGREE mode for user-friendliness.
    - Safe sandboxed eval() with strict allowlist of names and characters.
    - Handles Overflow, ZeroDivision, ValueError, SyntaxError, and TypeError gracefully.
    """

    def __init__(self):
        # Wrap trig functions to accept DEGREES (standard for calculator users)
        def _sin_deg(x):   return math.sin(math.radians(x))
        def _cos_deg(x):   return math.cos(math.radians(x))
        def _tan_deg(x):
            # tan(90), tan(270) etc. are undefined — catch them gracefully
            if abs(math.cos(math.radians(x))) < 1e-10:
                raise ValueError("tan undefined at 90°/270°")
            return math.tan(math.radians(x))

        self.allowed_names = {
            # Trig — degree-mode
            "sin":  _sin_deg,
            "cos":  _cos_deg,
            "tan":  _tan_deg,
            # Logarithms
            "log":  math.log10,   # log base 10
            "ln":   math.log,     # natural log
            # Roots / Power
            "sqrt": math.sqrt,
            "pow":  pow,           # built-in pow — returns int when possible
            # Constants
            "pi":   math.pi,
            "e":    math.e,
            # Utility
            "abs":  abs,
            "round": round,
            "ceil": math.ceil,
            "floor": math.floor,
        }

    def evaluate(self, expression: str) -> str:
        """Evaluates a mathematical string expression safely and returns a string result."""
        if not expression.strip():
            return ""

        # Step 1: Replace visual symbols with Python-compatible operators
        expr = expression.replace("×", "*").replace("÷", "/").replace("^", "**")

        # Step 2: Remove all whitespace
        expr = expr.replace(" ", "")

        # Step 3: Strict character allowlist — only digits, operators, parens, letters, dot, comma
        if not re.match(r'^[-+*/().,0-9a-zA-Z]+$', expr):
            return "Error: Invalid Chars"

        # Step 4: Check every alphabetic word is in the allowed names
        words = re.findall(r'[a-zA-Z]+', expr)
        for word in words:
            if word not in self.allowed_names:
                return f"Error: Unknown '{word}'"

        try:
            # Step 5: Execute in a fully sandboxed environment
            result = eval(expr, {"__builtins__": {}}, self.allowed_names)

            # Step 6: Format the result cleanly
            return self._format_result(result)

        except ZeroDivisionError:
            return "Error: Div by 0"
        except OverflowError:
            return "Error: Result too large"
        except ValueError as e:
            return "Error: Math Domain"
        except SyntaxError:
            return "Error: Syntax"
        except TypeError:
            return "Error: Type Mismatch"
        except Exception:
            return "Error: Invalid Expr"

    def _format_result(self, result) -> str:
        """Formats a numeric result cleanly, removing unnecessary trailing zeros."""
        if isinstance(result, float):
            if result != result:           # NaN check
                return "Error: Not a Number"
            if result == float('inf') or result == float('-inf'):
                return "Error: Infinity"
            if result.is_integer():
                return str(int(result))
            # Use up to 10 significant digits, strip trailing zeros
            formatted = f"{result:.10g}"
            return formatted
        if isinstance(result, int):
            return str(result)
        return str(result)
