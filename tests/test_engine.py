import sys
import os
import math
import pytest

# Ensure src/ is on the path regardless of where pytest is invoked from
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
from core.engine import CalculatorEngine

@pytest.fixture
def engine():
    return CalculatorEngine()


# ── Basic Arithmetic ──────────────────────────────────────────────────────────

def test_addition(engine):
    assert engine.evaluate("2+2") == "4"
    assert engine.evaluate("100+200") == "300"

def test_subtraction(engine):
    assert engine.evaluate("5-3") == "2"
    assert engine.evaluate("0-1") == "-1"

def test_multiplication(engine):
    assert engine.evaluate("4*3") == "12"
    assert engine.evaluate("4×3") == "12"   # visual × symbol

def test_division(engine):
    assert engine.evaluate("10/2") == "5"
    assert engine.evaluate("10÷2") == "5"   # visual ÷ symbol

def test_operator_precedence(engine):
    assert engine.evaluate("2+3*4") == "14"
    assert engine.evaluate("(2+3)*4") == "20"


# ── Scientific Functions ──────────────────────────────────────────────────────

def test_sqrt(engine):
    assert engine.evaluate("sqrt(9)") == "3"
    assert engine.evaluate("sqrt(4)") == "2"

def test_pow(engine):
    # pow(base, exponent) uses Python's built-in pow
    assert engine.evaluate("pow(2,3)") == "8"
    assert engine.evaluate("pow(5,0)") == "1"

def test_pow_caret_syntax(engine):
    # Users can also type 2^3 which is translated to 2**3
    assert engine.evaluate("2^3") == "8"

def test_abs(engine):
    assert engine.evaluate("abs(-5)") == "5"
    assert engine.evaluate("abs(5)") == "5"

def test_log(engine):
    assert engine.evaluate("log(100)") == "2"
    assert engine.evaluate("log(1)") == "0"

def test_ln(engine):
    result = engine.evaluate("ln(1)")
    assert result == "0"


# ── Trig in DEGREE mode ───────────────────────────────────────────────────────

def test_sin_degrees(engine):
    # sin(90°) must be 1, not 0.893... (which would be radians)
    result = engine.evaluate("sin(90)")
    assert result == "1", f"Expected '1' but got '{result}' — trig must be in degree mode"

def test_cos_degrees(engine):
    # cos(0°) = 1
    result = engine.evaluate("cos(0)")
    assert result == "1", f"Expected '1' but got '{result}'"

def test_tan_degrees(engine):
    # tan(45°) = 1
    result = engine.evaluate("tan(45)")
    assert result == "1", f"Expected '1' but got '{result}'"

def test_tan_undefined(engine):
    # tan(90°) is undefined — must return an error
    result = engine.evaluate("tan(90)")
    assert result.startswith("Error"), f"Expected error for tan(90) but got '{result}'"


# ── Constants ─────────────────────────────────────────────────────────────────

def test_pi_constant(engine):
    result = engine.evaluate("pi")
    assert float(result) == pytest.approx(math.pi, rel=1e-6)

def test_e_constant(engine):
    result = engine.evaluate("e")
    assert float(result) == pytest.approx(math.e, rel=1e-6)


# ── Error Handling ────────────────────────────────────────────────────────────

def test_division_by_zero(engine):
    assert engine.evaluate("10/0") == "Error: Div by 0"

def test_sqrt_negative(engine):
    assert engine.evaluate("sqrt(-1)") == "Error: Math Domain"

def test_syntax_error(engine):
    assert engine.evaluate("(2+3") == "Error: Syntax"

def test_empty_expression(engine):
    assert engine.evaluate("") == ""
    assert engine.evaluate("   ") == ""

def test_overflow_error(engine):
    result = engine.evaluate("pow(99999,99999)")
    assert result.startswith("Error"), f"Expected overflow error but got '{result}'"


# ── Security (Sandbox) ────────────────────────────────────────────────────────

def test_rejects_import(engine):
    # __import__ contains non-alphanumeric chars — blocked by char validation
    assert engine.evaluate("__import__('os')") == "Error: Invalid Chars"

def test_rejects_unknown_builtin(engine):
    # print() not in allowlist
    assert engine.evaluate("print(5)") == "Error: Unknown 'print'"

def test_rejects_exec(engine):
    assert engine.evaluate("exec('x=1')") == "Error: Invalid Chars"
