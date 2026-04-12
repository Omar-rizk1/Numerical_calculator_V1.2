"""
methods/errors.py
─────────────────
All error-analysis calculations.
Each function returns: (result: float, steps: str, iterations: list)
"""
import math
import sympy as sp
from typing import Tuple


import re


def _preprocess(f_str: str) -> str:
    """Prepare a user-typed expression for SymPy.
    - ^  →  **   (power)
    - standalone 'e'  →  'E'   (Euler's number, recognised by SymPy as sp.E)
      Uses lookbehind/lookahead to avoid replacing 'e' inside exp, sec, etc.
    """
    f_str = f_str.replace("^", "**")
    f_str = re.sub(r'(?<![a-zA-Z0-9_])e(?![a-zA-Z0-9_])', 'E', f_str)
    return f_str


def _hdr(title: str) -> str:
    line = "═" * 44
    return f"\n{line}\n   {title}\n{line}\n"


# ──────────────────────────────────────────────────────
#  1. Absolute Error
# ──────────────────────────────────────────────────────
def absolute_error(x_true: float, x_approx: float) -> Tuple[float, str, list]:
    err = abs(x_true - x_approx)
    steps = (
        _hdr("ABSOLUTE ERROR")
        + "\n   Formula:  εa = |X_true − X_approx|"
        + f"\n\n   εa = |{x_true} − {x_approx}|"
        + f"\n      = |{x_true - x_approx}|"
        + f"\n      = {err:.10g}"
    )
    return err, steps, []


# ──────────────────────────────────────────────────────
#  2. Relative Error
# ──────────────────────────────────────────────────────
def relative_error(x_true: float, x_approx: float) -> Tuple[float, str, list]:
    if x_true == 0:
        raise ValueError("X_true cannot be zero for relative error.")
    abs_err = abs(x_true - x_approx)
    rel_err  = abs_err / abs(x_true)
    steps = (
        _hdr("RELATIVE ERROR")
        + "\n   Formula:  εr = |X_true − X_approx| / |X_true|"
        + f"\n\n   Step 1 — Absolute Error:"
        + f"\n     |{x_true} − {x_approx}| = {abs_err:.10g}"
        + f"\n\n   Step 2 — Relative Error:"
        + f"\n     εr = {abs_err:.10g} / |{x_true}|"
        + f"\n        = {abs_err:.10g} / {abs(x_true)}"
        + f"\n        = {rel_err:.10g}"
    )
    return rel_err, steps, []


# ──────────────────────────────────────────────────────
#  3. Percentage Relative Error
# ──────────────────────────────────────────────────────
def percentage_relative_error(x_true: float, x_approx: float) -> Tuple[float, str, list]:
    if x_true == 0:
        raise ValueError("X_true cannot be zero.")
    abs_err = abs(x_true - x_approx)
    rel_err  = abs_err / abs(x_true)
    pct_err  = rel_err * 100
    steps = (
        _hdr("PERCENTAGE RELATIVE ERROR")
        + "\n   Formula:  εr% = (|X_true − X_approx| / |X_true|) × 100%"
        + f"\n\n   Absolute Error  = {abs_err:.10g}"
        + f"\n   Relative Error  = {abs_err:.10g} / {abs(x_true)} = {rel_err:.10g}"
        + f"\n   % Relative Err  = {rel_err:.10g} × 100% = {pct_err:.10g}%"
    )
    return pct_err, steps, []


# ──────────────────────────────────────────────────────
#  4. Significant Digits
# ──────────────────────────────────────────────────────
def significant_digits(t: int, x_true: float, x_approx: float) -> tuple:
    """Check whether the approximation has at least t significant digits.
    Uses:  εr = |x_true - x_approx| / |x_true|
    Criterion:  εr < 5 × 10^(-t)
    """
    if t <= 0:
        raise ValueError("t must be a positive integer.")
    if x_true == 0:
        raise ValueError("X_true cannot be zero (division by zero in εr).")

    epsilon_s  = 5.0 * (10.0 ** (-t))
    abs_err    = abs(x_true - x_approx)
    epsilon_r  = abs_err / abs(x_true)
    satisfies  = epsilon_r < epsilon_s

    verdict    = (
        f"✓  SATISFIED  →  the approximation has at least {t} significant digit(s)."
        if satisfies else
        f"✗  NOT satisfied  →  the approximation does NOT have {t} significant digit(s)."
    )

    steps = (
        _hdr("SIGNIFICANT DIGITS")
        + "\n   Step 1 — Compute Relative Error (εr):"
        + "\n   Formula:  εr = |X_true − X_approx| / |X_true|"
        + f"\n\n     |{x_true} − {x_approx}|  =  {abs_err:.10g}"
        + f"\n     εr = {abs_err:.10g} / |{x_true}|"
        + f"\n        = {abs_err:.10g} / {abs(x_true)}"
        + f"\n        = {epsilon_r:.10g}"
        + "\n\n   Step 2 — Compute Stopping Criterion (εs):"
        + "\n   Formula:  εs = 5 × 10⁻ᵗ"
        + f"\n\n     t  = {t}"
        + f"\n     εs = 5 × 10^(−{t})"
        + f"\n        = {epsilon_s:.2e}"
        + "\n\n   Step 3 — Check the Condition:  εr < εs ?"
        + f"\n\n     εr  = {epsilon_r:.6e}"
        + f"\n     εs  = {epsilon_s:.2e}"
        + f"\n\n     {epsilon_r:.6e}  {'<' if satisfies else '≥'}  {epsilon_s:.2e}"
        + f"\n\n   {verdict}"
    )
    return epsilon_r, steps, []


# ──────────────────────────────────────────────────────
#  5. First-Order Taylor Series
# ──────────────────────────────────────────────────────
def first_order_taylor(f_str: str, x0: float, x: float) -> Tuple[float, str, list]:
    f_str = _preprocess(f_str)
    sym_x = sp.Symbol("x")
    try:
        f_sym = sp.sympify(f_str)
    except Exception as e:
        raise ValueError(f"Cannot parse f(x): {e}")

    f_prime = sp.diff(f_sym, sym_x)
    f_x0    = float(f_sym.subs(sym_x, x0))
    fp_x0   = float(f_prime.subs(sym_x, x0))
    approx  = f_x0 + fp_x0 * (x - x0)
    actual  = float(f_sym.subs(sym_x, x))
    abs_err = abs(actual - approx)

    steps = (
        _hdr("FIRST-ORDER TAYLOR SERIES")
        + f"\n   f(x)  = {f_str}"
        + f"\n   f′(x) = {f_prime}"
        + "\n\n   Formula:  f(x) ≈ f(x₀) + f′(x₀) · (x − x₀)"
        + f"\n\n   x₀ = {x0},   x = {x}"
        + f"\n\n   f(x₀)  = f({x0})  = {f_x0:.8f}"
        + f"\n   f′(x₀) = f′({x0}) = {fp_x0:.8f}"
        + f"\n\n   f({x}) ≈ {f_x0:.8f} + {fp_x0:.8f} × ({x} − {x0})"
        + f"\n          ≈ {f_x0:.8f} + {fp_x0 * (x - x0):.8f}"
        + f"\n          ≈ {approx:.8f}"
        + f"\n\n   Actual f({x})  = {actual:.8f}"
        + f"\n   Absolute Error = {abs_err:.2e}"
    )
    return approx, steps, []


# ──────────────────────────────────────────────────────
#  6. Relative Error of F(X)
# ──────────────────────────────────────────────────────
def relative_error_of_fx(f_str: str, x0: float, x: float) -> Tuple[float, str, list]:
    """Relative error of F(X):  |f'(x₀)·(x−x₀) / f(x₀)|"""
    f_str = _preprocess(f_str)
    sym_x = sp.Symbol("x")
    try:
        f_sym = sp.sympify(f_str)
    except Exception as e:
        raise ValueError(f"Cannot parse f(x): {e}")

    f_prime = sp.diff(f_sym, sym_x)
    f_x0    = float(f_sym.subs(sym_x, x0))
    fp_x0   = float(f_prime.subs(sym_x, x0))

    if f_x0 == 0:
        raise ValueError("f(x₀) = 0 — relative error of F(x) undefined.")

    delta_x = x - x0
    result  = abs(fp_x0 * delta_x / f_x0)

    steps = (
        _hdr("RELATIVE ERROR OF F(X)")
        + f"\n   f(x)  = {f_str}"
        + f"\n   f′(x) = {f_prime}"
        + "\n\n   Formula:  εr(F) ≈ |f′(x₀) · (x − x₀) / f(x₀)|"
        + f"\n\n   x₀ = {x0},   x = {x}"
        + f"\n   (x − x₀) = {delta_x}"
        + f"\n\n   f(x₀)  = f({x0}) = {f_x0:.8f}"
        + f"\n   f′(x₀) = f′({x0}) = {fp_x0:.8f}"
        + f"\n\n   εr(F) = |{fp_x0:.6g} × {delta_x} / {f_x0:.6g}|"
        + f"\n         = |{fp_x0 * delta_x / f_x0:.8f}|"
        + f"\n         = {result:.8f}"
    )
    return result, steps, []


# ──────────────────────────────────────────────────────
#  7. Relative Error of X
# ──────────────────────────────────────────────────────
def relative_error_of_x(x: float, epsilon_a: float) -> Tuple[float, str, list]:
    if x == 0:
        raise ValueError("x cannot be zero.")
    epsilon_r = epsilon_a / abs(x)
    steps = (
        _hdr("RELATIVE ERROR OF X")
        + "\n   Formula:  εr(x) = εa / |x|"
        + f"\n\n   εr(x) = {epsilon_a} / |{x}|"
        + f"\n         = {epsilon_a} / {abs(x)}"
        + f"\n         = {epsilon_r:.8f}"
    )
    return epsilon_r, steps, []


# ──────────────────────────────────────────────────────
#  8. Condition Number
# ──────────────────────────────────────────────────────
def condition_number(f_str: str, x0: float) -> Tuple[float, str, list]:
    """Condition Number  C = |x₀ · f'(x₀) / f(x₀)| with 4-state classification."""
    f_str = _preprocess(f_str)
    sym_x = sp.Symbol("x")
    try:
        f_sym = sp.sympify(f_str)
    except Exception as e:
        raise ValueError(f"Cannot parse f(x): {e}")

    f_prime = sp.diff(f_sym, sym_x)
    f_val   = float(f_sym.subs(sym_x, x0))
    fp_val  = float(f_prime.subs(sym_x, x0))

    if f_val == 0:
        raise ValueError("f(x₀) = 0 — condition number undefined.")

    cond = abs(x0 * fp_val / f_val)

    # 4-state classification
    if abs(cond - 1.0) < 1e-8:
        state = "No amplification or attenuation  (C = 1)"
        icon  = "⚖"
    elif cond > 10:
        state = "Ill-conditioned ✗  (C >> 1)  small input errors → huge output errors"
        icon  = "🔴"
    elif cond > 1:
        state = "Amplification ⚠  (C > 1)  errors are amplified"
        icon  = "🟠"
    else:
        state = "Attenuation ✓  (C < 1)  errors are reduced"
        icon  = "🟢"

    steps = (
        _hdr("CONDITION NUMBER")
        + f"\n   f(x)   = {f_str}"
        + f"\n   f′(x)  = {f_prime}"
        + "\n\n   Formula:  C = |x₀ · f′(x₀) / f(x₀)|"
        + f"\n\n   x₀ = {x0}"
        + f"\n   f(x₀)  = {f_val:.8f}"
        + f"\n   f′(x₀) = {fp_val:.8f}"
        + f"\n\n   C = |{x0} × {fp_val:.6g} / {f_val:.6g}|"
        + f"\n     = |{x0 * fp_val / f_val:.8f}|"
        + f"\n     = {cond:.8f}"
        + f"\n\n   {icon}  State: {state}"
        + f"\n\n   ── Classification Reference ────────────────"
        + f"\n   C = 1       → No amplification or attenuation"
        + f"\n   0 < C < 1   → Attenuation"
        + f"\n   1 < C ≤ 10  → Amplification"
        + f"\n   C  >  10    → Ill-conditioned"
    )
    return cond, steps, []
