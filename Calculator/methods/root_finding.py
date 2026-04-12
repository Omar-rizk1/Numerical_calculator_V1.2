"""
methods/root_finding.py
───────────────────────
Bisection, False Position, Newton-Raphson, Secant.
Each returns: (root: float, steps: str, iterations: list[dict])
No max_iter parameter — auto-stops on convergence (internal limit: 500).
"""
import math
import re
import sympy as sp
from typing import Tuple, List, Callable

_MAX_IT = 500    # internal safety limit


def _hdr(title: str) -> str:
    line = "═" * 44
    return f"\n{line}\n   {title}\n{line}\n"


def _preprocess(f_str: str) -> str:
    """Prepare user expression for both SymPy and eval.
    - ^  →  **
    - standalone 'e'  →  'E'  (Euler's number)
    """
    f_str = f_str.replace("^", "**")
    f_str = re.sub(r'(?<![a-zA-Z0-9_])e(?![a-zA-Z0-9_])', 'E', f_str)
    return f_str


def _make_func(f_str: str) -> Callable[[float], float]:
    f_str = _preprocess(f_str)
    safe = {
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "asin": math.asin, "acos": math.acos, "atan": math.atan,
        "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
        "exp": math.exp, "log": math.log, "log10": math.log10,
        "log2": math.log2, "sqrt": math.sqrt, "abs": abs,
        "pi": math.pi, "e": math.e, "E": math.e,   # both 'e' and 'E' → Euler's number
    }

    def f(x: float) -> float:
        return eval(f_str, {"__builtins__": None}, {"x": x, **safe})  # type: ignore

    return f


# ──────────────────────────────────────────────────────
#  1. Bisection Method
# ──────────────────────────────────────────────────────
def bisection(f_str: str, a: float, b: float,
              tolerance: float) -> Tuple[float, str, List[dict]]:
    f  = _make_func(f_str)
    fa = f(a)
    fb = f(b)

    if fa * fb > 0:
        raise ValueError(
            f"f(a) and f(b) must have opposite signs.\n"
            f"f({a}) = {fa:.6f},  f({b}) = {fb:.6f}"
        )

    iterations: List[dict] = []
    lines = [
        _hdr("BISECTION METHOD"),
        f"   f(x) = {f_str}",
        f"   Interval: [{a}, {b}]",
        f"   f(a) = {fa:.8f},  f(b) = {fb:.8f}",
        f"   Tolerance: {tolerance}",
        "\n   Formula:  c = (a + b) / 2",
    ]

    root, c_prev = (a + b) / 2, None
    for k in range(_MAX_IT):
        c  = (a + b) / 2
        fc = f(c)
        err = abs(c - c_prev) / (abs(c) + 1e-15) if c_prev is not None else float("inf")

        iterations.append({"n": k + 1, "a": a, "b": b, "c": c, "f(c)": fc, "error": err})
        lines.append(f"\n   Iter {k+1}: a={a:.6f}  b={b:.6f}  c={c:.8f}  f(c)={fc:.6e}  err={err:.3e}")

        root, c_prev = c, c
        if err < tolerance or abs(fc) < 1e-14:
            lines.append(f"\n   ✓ Converged after {k+1} iterations!")
            break

        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
    else:
        lines.append(f"\n   ⚠ Reached internal limit ({_MAX_IT} iterations).")

    lines.append(f"\n   Root ≈ {root:.10f}")
    lines.append(f"   f(root) = {f(root):.2e}")
    return root, "\n".join(lines), iterations


# ──────────────────────────────────────────────────────
#  2. False Position Method (Regula Falsi)
# ──────────────────────────────────────────────────────
def false_position(f_str: str, a: float, b: float,
                   tolerance: float) -> Tuple[float, str, List[dict]]:
    f  = _make_func(f_str)
    fa = f(a)
    fb = f(b)

    if fa * fb > 0:
        raise ValueError(
            f"f(a) and f(b) must have opposite signs.\n"
            f"f({a}) = {fa:.6f},  f({b}) = {fb:.6f}"
        )

    iterations: List[dict] = []
    lines = [
        _hdr("FALSE POSITION METHOD  (Regula Falsi)"),
        f"   f(x) = {f_str}",
        f"   Interval: [{a}, {b}]",
        f"   Tolerance: {tolerance}",
        "\n   Formula:  c = [a·f(b) − b·f(a)] / [f(b) − f(a)]",
    ]

    root, c_prev = b, None
    for k in range(_MAX_IT):
        denom = fb - fa
        if abs(denom) < 1e-14:
            raise ValueError("f(b) ≈ f(a) — method stagnated.")

        c  = (a * fb - b * fa) / denom
        fc = f(c)
        err = abs(c - c_prev) / (abs(c) + 1e-15) if c_prev is not None else float("inf")

        iterations.append({"n": k + 1, "a": a, "b": b, "c": c, "f(c)": fc, "error": err})
        lines.append(
            f"\n   Iter {k+1}: a={a:.6f}  b={b:.6f}"
            f"  c=({a:.4f}×{fb:.4f} − {b:.4f}×{fa:.4f})/({fb:.4f}−{fa:.4f})"
            f"  = {c:.8f}  f(c)={fc:.6e}  err={err:.3e}"
        )

        root, c_prev = c, c
        if err < tolerance or abs(fc) < 1e-14:
            lines.append(f"\n   ✓ Converged after {k+1} iterations!")
            break

        if fa * fc < 0:
            b, fb = c, fc
        else:
            a, fa = c, fc
    else:
        lines.append(f"\n   ⚠ Reached internal limit ({_MAX_IT} iterations).")

    lines.append(f"\n   Root ≈ {root:.10f}")
    lines.append(f"   f(root) = {f(root):.2e}")
    return root, "\n".join(lines), iterations


# ──────────────────────────────────────────────────────
#  3. Newton-Raphson Method
# ──────────────────────────────────────────────────────
def newton_raphson(f_str: str, x0: float,
                   tolerance: float) -> Tuple[float, str, List[dict]]:
    f_str_p = _preprocess(f_str)
    sym_x   = sp.Symbol("x")
    try:
        f_sym = sp.sympify(f_str_p)
    except Exception as e:
        raise ValueError(f"Cannot parse f(x): {e}")

    fp_sym = sp.diff(f_sym, sym_x)
    fp_str = str(fp_sym)
    f      = _make_func(f_str_p)
    fp     = _make_func(fp_str)

    iterations: List[dict] = []
    lines = [
        _hdr("NEWTON-RAPHSON METHOD"),
        f"   f(x)  = {f_str}",
        f"   f′(x) = {fp_sym}",
        f"   x₀ = {x0}    Tolerance: {tolerance}",
        "\n   Formula:  x_{n+1} = x_n − f(x_n) / f′(x_n)",
    ]

    x    = float(x0)
    root = x
    for k in range(_MAX_IT):
        fx  = f(x)
        fpx = fp(x)
        if abs(fpx) < 1e-14:
            raise ValueError(f"f′({x:.6f}) ≈ 0 — derivative vanished.")

        x_new = x - fx / fpx
        err   = abs(x_new - x) / (abs(x_new) + 1e-15)

        iterations.append({"n": k + 1, "xn": x, "f(xn)": fx, "f'(xn)": fpx,
                            "x_new": x_new, "error": err})
        lines.append(
            f"\n   Iter {k+1}:  xₙ={x:.8f}  f(xₙ)={fx:.6e}  "
            f"f′(xₙ)={fpx:.6e}  x_{{n+1}}={x_new:.8f}  err={err:.3e}"
        )

        x, root = x_new, x_new
        if err < tolerance:
            lines.append(f"\n   ✓ Converged after {k+1} iterations!")
            break
    else:
        lines.append(f"\n   ⚠ Reached internal limit ({_MAX_IT} iterations).")

    lines.append(f"\n   Root ≈ {root:.10f}")
    lines.append(f"   f(root) = {f(root):.2e}")
    return root, "\n".join(lines), iterations


# ──────────────────────────────────────────────────────
#  4. Secant Method
# ──────────────────────────────────────────────────────
def secant(f_str: str, x0: float, x1: float,
           tolerance: float) -> Tuple[float, str, List[dict]]:
    f = _make_func(f_str)

    iterations: List[dict] = []
    lines = [
        _hdr("SECANT METHOD"),
        f"   f(x) = {f_str}",
        f"   x₀ = {x0},  x₁ = {x1}    Tolerance: {tolerance}",
        "\n   Formula:  x_{n+1} = x_n − f(x_n)·(x_n − x_{n-1}) / (f(x_n) − f(x_{n-1}))",
    ]

    root = x1
    for k in range(_MAX_IT):
        fx0, fx1 = f(x0), f(x1)
        if abs(fx1 - fx0) < 1e-14:
            raise ValueError("f(x₁) ≈ f(x₀) — method stagnated.")

        x_new = x1 - fx1 * (x1 - x0) / (fx1 - fx0)
        err   = abs(x_new - x1) / (abs(x_new) + 1e-15)

        iterations.append({"n": k + 1, "x0": x0, "x1": x1,
                            "f(x1)": fx1, "x_new": x_new, "error": err})
        lines.append(
            f"\n   Iter {k+1}:  x₀={x0:.6f}  x₁={x1:.6f}  "
            f"f(x₁)={fx1:.6e}  x_new={x_new:.8f}  err={err:.3e}"
        )

        x0, x1, root = x1, x_new, x_new
        if err < tolerance:
            lines.append(f"\n   ✓ Converged after {k+1} iterations!")
            break
    else:
        lines.append(f"\n   ⚠ Reached internal limit ({_MAX_IT} iterations).")

    lines.append(f"\n   Root ≈ {root:.10f}")
    lines.append(f"   f(root) = {f(root):.2e}")
    return root, "\n".join(lines), iterations
