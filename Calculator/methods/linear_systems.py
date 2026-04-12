"""
methods/linear_systems.py
─────────────────────────
Doolittle LU, Thomas (tridiagonal), Jacobi, Gauss-Seidel.
Each returns: (solution: np.ndarray, steps: str, iterations: list)
"""
import numpy as np
from typing import Tuple, List


def _hdr(title: str) -> str:
    line = "═" * 44
    return f"\n{line}\n   {title}\n{line}\n"


def _fmt_mat(M: np.ndarray, name: str = "") -> str:
    n = len(M)
    lines = [f"\n   {name}:"] if name else []
    brackets = {0: ("⎡", "⎤"), n - 1: ("⎣", "⎦")}
    for i, row in enumerate(M):
        l, r = brackets.get(i, ("⎢", "⎥"))
        row_s = "  ".join(f"{v:9.4f}" for v in row)
        lines.append(f"     {l} {row_s} {r}")
    return "\n".join(lines)


def _fmt_vec(v, name: str = "x") -> str:
    return "\n".join(f"     {name}[{i+1}] = {val:.8f}" for i, val in enumerate(v))


# ──────────────────────────────────────────────────────
#  1. Doolittle LU Decomposition
# ──────────────────────────────────────────────────────
def doolittle(A_in: list, b_in: list) -> Tuple[np.ndarray, str, list]:
    n = len(A_in)
    A = np.array(A_in, dtype=float)
    b = np.array(b_in, dtype=float)

    L = np.zeros((n, n))
    U = np.zeros((n, n))

    for j in range(n):
        L[j][j] = 1.0
        for i in range(j + 1):
            U[i][j] = A[i][j] - sum(L[i][k] * U[k][j] for k in range(i))
        for i in range(j + 1, n):
            if abs(U[j][j]) < 1e-14:
                raise ValueError(f"Zero pivot encountered at column {j+1} — matrix may be singular.")
            L[i][j] = (A[i][j] - sum(L[i][k] * U[k][j] for k in range(j))) / U[j][j]

    # Forward substitution: L y = b  (L has unit diagonal)
    y = np.zeros(n)
    for i in range(n):
        y[i] = b[i] - sum(L[i][k] * y[k] for k in range(i))

    # Backward substitution: U x = y
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(U[i][k] * x[k] for k in range(i + 1, n))) / U[i][i]

    steps = (
        _hdr("DOOLITTLE LU DECOMPOSITION")
        + "\n   Factorize  A = L × U  (diag(L) = 1)"
        + _fmt_mat(A, "A  (input)")
        + _fmt_mat(L, "L  (lower triangular)")
        + _fmt_mat(U, "U  (upper triangular)")
        + "\n\n   ── Step 2: Forward Substitution  (L y = b) ──"
        + f"\n\n{_fmt_vec(y, 'y')}"
        + "\n\n   ── Step 3: Backward Substitution  (U x = y) ──"
        + f"\n\n{_fmt_vec(x, 'x')}"
        + "\n\n   ────────────────────────────────────────────"
        + "\n   Solution:"
        + f"\n\n{_fmt_vec(x)}"
    )
    return x, steps, []


# ──────────────────────────────────────────────────────
#  2. Thomas Algorithm (Tridiagonal System)
# ──────────────────────────────────────────────────────
def thomas_algorithm(a_in: list, b_in: list, c_in: list, d_in: list) -> tuple:
    """
    Tridiagonal system using the y / z / x formulation:
      a_in : sub-diagonal   (n-1 elements)
      b_in : main diagonal  (n   elements)  [= a_i2 in textbook]
      c_in : super-diagonal (n-1 elements)  [= a_i3 in textbook]
      d_in : right-hand side(n   elements)

    Forward pass:    y[0] = b[0]            ;  z[0] = d[0]/y[0]
                     y[i] = b[i] - a[i]*c[i-1]/y[i-1]  ;  z[i] = (d[i]-a[i]*z[i-1])/y[i]
    Back-sub:        x[n-1] = z[n-1]
                     x[i]   = z[i] - c[i]*x[i+1]/y[i]
    """
    n  = len(b_in)
    a  = [float(v) for v in a_in]   # sub-diag  (n-1)
    b  = [float(v) for v in b_in]   # main diag (n)
    c  = [float(v) for v in c_in]   # super-diag (n-1)
    d  = [float(v) for v in d_in]   # rhs (n)

    y = [0.0] * n
    z = [0.0] * n
    x = [0.0] * n

    lines = [
        _hdr("THOMAS ALGORITHM  (Tridiagonal System)"),
        "   Notation:  aᵢ₁ = sub-diag,  aᵢ₂ = main diag,  aᵢ₃ = super-diag",
        "\n   Formulas:",
        "     y₁ = a₁₂                          z₁ = b₁ / a₁₂",
        "     yᵢ = aᵢ₂ - aᵢ₁·aᵢ₋₁₃/yᵢ₋₁       zᵢ = (bᵢ - aᵢ₁·zᵢ₋₁)/yᵢ",
        "     x_n = z_n               xᵢ = zᵢ - aᵢ₃·xᵢ₊₁/yᵢ",
    ]

    # ── Forward pass: compute y and z ──────────────────────────────────────
    lines.append("\n   ── Forward Pass (compute y and z) ────────────────────")
    y[0] = b[0]
    z[0] = d[0] / y[0]
    lines.append(f"\n   i=1:  y₁ = a₁₂ = {b[0]}")
    lines.append(f"         z₁ = b₁/y₁ = {d[0]}/{y[0]} = {z[0]:.6f}")

    for i in range(1, n):
        if abs(y[i-1]) < 1e-14:
            raise ValueError(f"Zero pivot y[{i}] — system may be singular.")
        y[i] = b[i] - a[i-1] * c[i-1] / y[i-1]
        z[i] = (d[i] - a[i-1] * z[i-1]) / y[i]
        lines.append(f"\n   i={i+1}:")
        lines.append(f"     yᵢ = {b[i]} - {a[i-1]}·{c[i-1]}/{y[i-1]:.6f}"
                     f" = {y[i]:.6f}")
        lines.append(f"     zᵢ = ({d[i]} - {a[i-1]}·{z[i-1]:.6f}) / {y[i]:.6f}"
                     f" = {z[i]:.6f}")

    # ── Back substitution: compute x ───────────────────────────────────────
    lines.append("\n\n   ── Back Substitution (compute x) ──────────────────────")
    x[n-1] = z[n-1]
    lines.append(f"   x[{n}] = z[{n}] = {x[n-1]:.8f}")
    for i in range(n-2, -1, -1):
        x[i] = z[i] - c[i] * x[i+1] / y[i]
        lines.append(f"   x[{i+1}] = {z[i]:.6f} - {c[i]}·{x[i+1]:.6f}/{y[i]:.6f}"
                     f" = {x[i]:.8f}")

    # ── Summary table ──────────────────────────────────────────────────────
    lines.append("\n\n   ── y / z / x Summary ─────────────────────────")
    lines.append(f"   {'i':>4}  {'y[i]':>12}  {'z[i]':>12}  {'x[i]':>12}")
    lines.append("   " + "-" * 46)
    for i in range(n):
        lines.append(f"   {i+1:>4}  {y[i]:>12.6f}  {z[i]:>12.6f}  {x[i]:>12.8f}")

    lines.append("\n   Solution:")
    for i, v in enumerate(x):
        lines.append(f"     x[{i+1}] = {v:.8f}")

    iterations = [{"i": i+1, "y[i]": y[i], "z[i]": z[i], "x[i]": x[i]}
                  for i in range(n)]

    return np.array(x), "\n".join(lines), iterations


# ──────────────────────────────────────────────────────
#  3. Jacobi Iteration
# ──────────────────────────────────────────────────────
def jacobi_iteration(A_in: list, b_in: list, x0_in: list,
                     tolerance: float) -> Tuple[np.ndarray, str, list]:
    """Auto-stops when relative error < tolerance (max 500 iterations)."""
    n      = len(A_in)
    A      = np.array(A_in, dtype=float)
    b      = np.array(b_in, dtype=float)
    x      = np.array(x0_in, dtype=float)
    MAX_IT = 500

    iterations: List[dict] = []
    lines = [
        _hdr("JACOBI ITERATION"),
        f"   Tolerance: {tolerance}",
        f"   Initial Guess: [{', '.join(f'{v:.4f}' for v in x0_in)}]",
        "\n   Formula:  x[i]_new = (b[i] − Σ a[i][j]·x[j]_old) / a[i][i]   (j≠i)",
    ]

    x_new = x.copy()
    
    # Check Diagonal Dominance
    is_dominant = True
    for i in range(n):
        if abs(A[i][i]) < sum(abs(A[i][j]) for j in range(n) if j != i):
            is_dominant = False
            break
            
    if not is_dominant:
        raise ValueError("Not diagonally dominant. Please add an applicable equation matrices.")

    for k in range(MAX_IT):
        x_old = x.copy()
        x_new = np.zeros(n)
        for i in range(n):
            sigma = sum(A[i][j] * x_old[j] for j in range(n) if j != i)
            x_new[i] = (b[i] - sigma) / A[i][i]

        error = float(np.max(np.abs(x_new - x_old)) / (np.max(np.abs(x_new)) + 1e-15))
        iterations.append({"n": k + 1, "x": x_new.copy(), "error": error})

        lines.append(f"\n   Iteration {k+1}:")
        for i in range(n):
            lines.append(f"     x[{i+1}] = {x_new[i]:.8f}")
        lines.append(f"     Error  = {error:.4e}")

        x = x_new.copy()
        if error < tolerance and k > 0:
            lines.append(f"\n   ✓ Converged after {k+1} iterations!")
            break
    else:
        lines.append(f"\n   ⚠ Reached internal limit ({MAX_IT} iterations) without convergence.")

    lines.append("\n   ─" * 22)
    lines.append("   Final Solution:")
    for i, v in enumerate(x_new):
        lines.append(f"     x[{i+1}] = {v:.8f}")

    return x_new, "\n".join(lines), iterations


# ──────────────────────────────────────────────────────
#  4. Gauss-Seidel Iteration
# ──────────────────────────────────────────────────────
def gauss_seidel(A_in: list, b_in: list, x0_in: list,
                 tolerance: float) -> Tuple[np.ndarray, str, list]:
    """Auto-stops when relative error < tolerance (max 500 iterations)."""
    n      = len(A_in)
    A      = np.array(A_in, dtype=float)
    b      = np.array(b_in, dtype=float)
    x      = np.array(x0_in, dtype=float)
    MAX_IT = 500

    iterations: List[dict] = []
    lines = [
        _hdr("GAUSS-SEIDEL ITERATION"),
        f"   Tolerance: {tolerance}",
        f"   Initial Guess: [{', '.join(f'{v:.4f}' for v in x0_in)}]",
        "\n   Formula:  x[i] = (b[i] − Σ a[i][j]·x[j]) / a[i][i]   (uses updated values)",
    ]

    # Check Diagonal Dominance
    is_dominant = True
    for i in range(n):
        if abs(A[i][i]) < sum(abs(A[i][j]) for j in range(n) if j != i):
            is_dominant = False
            break
            
    if not is_dominant:
        raise ValueError("Not diagonally dominant. Please add an applicable equation matrices.")

    for k in range(MAX_IT):
        x_old = x.copy()
        for i in range(n):
            sigma = sum(A[i][j] * x[j] for j in range(n) if j != i)
            x[i]  = (b[i] - sigma) / A[i][i]

        error = float(np.max(np.abs(x - x_old)) / (np.max(np.abs(x)) + 1e-15))
        iterations.append({"n": k + 1, "x": x.copy(), "error": error})

        lines.append(f"\n   Iteration {k+1}:")
        for i in range(n):
            lines.append(f"     x[{i+1}] = {x[i]:.8f}")
        lines.append(f"     Error  = {error:.4e}")

        if error < tolerance and k > 0:
            lines.append(f"\n   ✓ Converged after {k+1} iterations!")
            break
    else:
        lines.append(f"\n   ⚠ Reached internal limit ({MAX_IT} iterations) without convergence.")

    lines.append("\n   ─" * 22)
    lines.append("   Final Solution:")
    for i, v in enumerate(x):
        lines.append(f"     x[{i+1}] = {v:.8f}")

    return x, "\n".join(lines), iterations
