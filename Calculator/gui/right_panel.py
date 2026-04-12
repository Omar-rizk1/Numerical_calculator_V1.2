"""
gui/right_panel.py
──────────────────
Control panel: category → method → form → calculate.

Key design decisions:
 - Permanent keypad (always visible at bottom, tracks focused entry).
 - "Max Iterations" removed everywhere — methods auto-stop on convergence.
 - "Tolerance" renamed to "Precision" — determines both stopping criterion
   AND how many decimal places the result is displayed with.
 - e.g.  Precision = 0.0001  →  stop when error < 1e-4, show 4 dec. places.
"""
import math
import tkinter as tk
import customtkinter as ctk
from typing import Callable
from gui import theme

# ── Method registry ────────────────────────────────────────────────────────────
METHODS = {
    "Errors": [
        "Absolute Error", "Relative Error", "% Relative Error",
        "Significant Digits", "First-order Taylor",
        "Relative Error of F(X)", "Relative Error of X", "Condition Number",
    ],
    "Linear Systems": [
        "Doolittle Method", "Thomas Algorithm", "Jacobi Iteration", "Gauss-Seidel",
    ],
    "Root Finding": [
        "Bisection", "False Position", "Newton-Raphson", "Secant",
    ],
}

ITER_COLS = {
    "Bisection":      ["n", "a", "b", "c", "f(c)", "error"],
    "False Position": ["n", "a", "b", "c", "f(c)", "error"],
    "Newton-Raphson": ["n", "xn", "f(xn)", "f'(xn)", "x_new", "error"],
    "Secant":         ["n", "x0", "x1", "f(x1)", "x_new", "error"],
    "Thomas Algorithm": ["i", "y[i]", "z[i]", "x[i]"],
}

_PREC_LABEL = "Precision  (e.g. 0.0001):"


def _entry_style(**overrides):
    base = dict(
        fg_color=theme.BG_INPUT, text_color=theme.TEXT_PRIMARY,
        border_color=theme.BORDER, height=30, corner_radius=5,
        font=(theme.FONT_MONO, 10),
    )
    base.update(overrides)
    return base


def _tol_to_dp(tol: float) -> int:
    """Map tolerance value to decimal places.  0.0001 → 4,  0.001 → 3, ..."""
    if tol <= 0:
        return 6
    return max(0, -int(math.floor(math.log10(tol))))


# ══════════════════════════════════════════════════════════════════════════════
class RightPanel(ctk.CTkFrame):

    _KP_ROWS = [
        [("7","7"),    ("8","8"),    ("9","9"),    ("÷","/"),    ("×","*"),    ("(","("),    (")",")") ],
        [("4","4"),    ("5","5"),    ("6","6"),    ("−","-"),    ("+","+"),    ("^","**"),   ("x","x") ],
        [("1","1"),    ("2","2"),    ("3","3"),    (".","."),    ("π","pi"),   ("e","e"),    ("⌫","__DEL__") ],
        [("0","0"), ("sin(","sin("),("cos(","cos("),("tan(","tan("),("log(","log("),("√(","sqrt("),("C","__CLR__") ],
    ]

    def __init__(self, parent, on_result: Callable):
        super().__init__(parent, fg_color=theme.BG_PANEL, corner_radius=10)
        self._on_result = on_result

        # State
        self._current_cat    = None
        self._current_method = None
        self._cat_btns       = {}
        self._method_btns    = {}
        self._form_entries   = {}
        self._matrix_entries = []
        self._b_entries      = []
        self._x0_entries     = []
        self._a_diag         = []
        self._b_diag         = []
        self._c_diag         = []
        self._d_rhs          = []
        self._fx_entry: "ctk.CTkEntry | None"    = None
        self._last_focused: "tk.Entry | None"    = None

        self._build_ui()
        self._select_category("Errors")

    # ── Main layout ───────────────────────────────────────────────────────────
    def _build_ui(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkLabel(hdr, text="🔢  Calculator",
                     font=(theme.FONT_FAMILY, 15, "bold"),
                     text_color=theme.TEXT_PRIMARY).pack(side="left")

        cat_bar = ctk.CTkFrame(self, fg_color="transparent")
        cat_bar.pack(fill="x", padx=16, pady=(0, 6))
        for cat in METHODS:
            btn = ctk.CTkButton(
                cat_bar, text=cat,
                fg_color=theme.BG_CARD, hover_color=theme.ACCENT_HOVER,
                text_color=theme.TEXT_SECONDARY,
                border_width=1, border_color=theme.BORDER,
                corner_radius=6, height=34, font=(theme.FONT_FAMILY, 11),
                command=lambda c=cat: self._select_category(c),
            )
            btn.pack(side="left", padx=(0, 6))
            self._cat_btns[cat] = btn

        ctk.CTkFrame(self, fg_color=theme.BORDER, height=1,
                     corner_radius=0).pack(fill="x", padx=0, pady=(0, 4))

        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=theme.BORDER,
            scrollbar_fg_color=theme.BG_PANEL,
        )
        self._scroll.pack(fill="both", expand=True, padx=14, pady=(2, 0))

        self._mframe = ctk.CTkFrame(self._scroll, fg_color="transparent")
        self._mframe.pack(fill="x")
        self._fframe = ctk.CTkFrame(self._scroll, fg_color="transparent")
        self._fframe.pack(fill="x", pady=(8, 0))

        # ── PERMANENT KEYPAD ──────────────────────────────────────────────────
        self._build_keypad()

        # Action buttons
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=14, pady=(6, 12))
        ctk.CTkButton(
            btn_row, text="⚡  CALCULATE",
            fg_color=theme.SUCCESS, hover_color=theme.SUCCESS_HOVER,
            text_color="white", font=(theme.FONT_FAMILY, 13, "bold"),
            height=42, corner_radius=8,
            command=self._calculate,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(
            btn_row, text="🗑  Clear",
            fg_color=theme.BG_CARD, hover_color=theme.DANGER_HOVER,
            text_color=theme.TEXT_SECONDARY, font=(theme.FONT_FAMILY, 11),
            border_width=1, border_color=theme.BORDER,
            height=42, corner_radius=8,
            command=self._clear,
        ).pack(side="right")

    # ── Permanent keypad ──────────────────────────────────────────────────────
    def _build_keypad(self):
        ctk.CTkFrame(self, fg_color=theme.BORDER, height=1, corner_radius=0).pack(fill="x")
        outer = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=0)
        outer.pack(fill="x")

        tr = ctk.CTkFrame(outer, fg_color="transparent")
        tr.pack(fill="x", padx=10, pady=(5, 2))
        ctk.CTkLabel(tr, text="⌨  Keypad",
                     font=(theme.FONT_FAMILY, 9, "bold"),
                     text_color=theme.TEXT_SECONDARY).pack(side="left")
        ctk.CTkLabel(tr, text="Click any input field first, then use the keypad",
                     font=(theme.FONT_FAMILY, 8),
                     text_color=theme.TEXT_MUTED).pack(side="right")

        grid = ctk.CTkFrame(outer, fg_color="transparent")
        grid.pack(padx=6, pady=(0, 6), fill="x")

        for ri, row in enumerate(self._KP_ROWS):
            for ci, (label, val) in enumerate(row):
                if val == "__DEL__":
                    fg, hov, tc = theme.WARNING, "#b36200", "white"
                elif val == "__CLR__":
                    fg, hov, tc = theme.DANGER, theme.DANGER_HOVER, "white"
                elif label in ("π", "e", "x"):
                    fg, hov, tc = "#0d2137", "#1a4060", theme.ACCENT
                elif label in ("÷", "×", "−", "+", "^", "(", ")"):
                    fg, hov, tc = "#141e2b", "#1e2d40", "#79c0ff"
                elif ri == 3:
                    fg, hov, tc = "#101e10", "#182818", theme.SUCCESS
                else:
                    fg, hov, tc = "#0d1117", "#182028", theme.TEXT_PRIMARY

                btn = ctk.CTkButton(
                    grid, text=label,
                    width=54 if ri < 3 else 64,
                    height=32 if ri < 3 else 27,
                    fg_color=fg, hover_color=hov, text_color=tc,
                    corner_radius=5,
                    font=(theme.FONT_MONO, 11, "bold") if ri < 3 else (theme.FONT_FAMILY, 9),
                    border_width=1, border_color=theme.BORDER,
                    command=lambda v=val: self._kp_press(v),
                )
                btn.grid(row=ri, column=ci, padx=2, pady=2, sticky="ew")
                grid.grid_columnconfigure(ci, weight=1)

    # ── Focus tracking ─────────────────────────────────────────────────────────
    def _bind_focus(self, e: ctk.CTkEntry):
        try:
            raw: tk.Entry = e._entry
        except AttributeError:
            raw = e
        raw.bind("<FocusIn>",
                 lambda _ev, w=raw: setattr(self, "_last_focused", w),
                 add="+")

    def _kp_press(self, val: str):
        target = self._last_focused
        if target is None and self._fx_entry is not None:
            try:
                target = self._fx_entry._entry
            except AttributeError:
                target = None
        if target is None:
            return
        if val == "__DEL__":
            try:
                target.delete("sel.first", "sel.last")
            except Exception:
                try:
                    pos = target.index("insert")
                    if pos > 0:
                        target.delete(pos - 1, pos)
                except Exception:
                    pass
        elif val == "__CLR__":
            try:
                target.delete(0, "end")
            except Exception:
                pass
        else:
            try:
                pos = target.index("insert")
                target.insert(pos, val)
            except Exception:
                try:
                    target.insert("end", val)
                except Exception:
                    pass
            try:
                target.focus_set()
            except Exception:
                pass

    # ── Category ──────────────────────────────────────────────────────────────
    def _select_category(self, cat: str):
        self._current_cat    = cat
        self._current_method = None
        for c, b in self._cat_btns.items():
            if c == cat:
                b.configure(fg_color=theme.ACCENT, text_color="white",
                            border_color=theme.ACCENT)
            else:
                b.configure(fg_color=theme.BG_CARD, text_color=theme.TEXT_SECONDARY,
                            border_color=theme.BORDER)
        self._clear_frame(self._mframe)
        self._clear_frame(self._fframe)
        self._reset_entries()
        self._show_methods(cat)

    def _show_methods(self, cat: str):
        ctk.CTkLabel(self._mframe, text="Select Method:",
                     font=(theme.FONT_FAMILY, 10),
                     text_color=theme.TEXT_MUTED).pack(anchor="w", pady=(4, 4))
        grid = ctk.CTkFrame(self._mframe, fg_color="transparent")
        grid.pack(fill="x")
        self._method_btns = {}
        for i, m in enumerate(METHODS[cat]):
            btn = ctk.CTkButton(
                grid, text=m,
                fg_color=theme.BG_CARD, hover_color=theme.ACCENT_HOVER,
                text_color=theme.TEXT_PRIMARY,
                border_width=1, border_color=theme.BORDER,
                corner_radius=6, height=32, font=(theme.FONT_FAMILY, 10),
                command=lambda method=m: self._select_method(method),
            )
            row_i, col_i = divmod(i, 2)
            btn.grid(row=row_i, column=col_i, padx=(0, 4), pady=2, sticky="ew")
            grid.grid_columnconfigure(col_i, weight=1)
            self._method_btns[m] = btn

    def _select_method(self, method: str):
        self._current_method = method
        for m, b in self._method_btns.items():
            if m == method:
                b.configure(fg_color=theme.ACCENT, text_color="white",
                            border_color=theme.ACCENT)
            else:
                b.configure(fg_color=theme.BG_CARD, text_color=theme.TEXT_PRIMARY,
                            border_color=theme.BORDER)
        self._clear_frame(self._fframe)
        self._reset_entries()
        self._build_form(method)

    # ── Helpers ────────────────────────────────────────────────────────────────
    @staticmethod
    def _clear_frame(frame):
        for w in frame.winfo_children():
            w.destroy()

    def _reset_entries(self):
        self._form_entries   = {}
        self._matrix_entries = []
        self._b_entries      = []
        self._x0_entries     = []
        self._a_diag         = []
        self._b_diag         = []
        self._c_diag         = []
        self._d_rhs          = []
        self._fx_entry       = None

    # ── Widget factories ───────────────────────────────────────────────────────
    def _add_field(self, label: str, placeholder: str = "",
                   width: int = 180) -> ctk.CTkEntry:
        row = ctk.CTkFrame(self._fframe, fg_color="transparent")
        row.pack(fill="x", pady=3)
        ctk.CTkLabel(row, text=label,
                     font=(theme.FONT_FAMILY, 10),
                     text_color=theme.TEXT_SECONDARY,
                     width=195, anchor="w").pack(side="left")
        e = ctk.CTkEntry(row, width=width, placeholder_text=placeholder,
                         **_entry_style())
        e.pack(side="left")
        self._bind_focus(e)
        self._form_entries[label] = e
        return e

    def _add_fx_field(self) -> ctk.CTkEntry:
        ctk.CTkLabel(self._fframe, text="f(x):",
                     font=(theme.FONT_FAMILY, 10),
                     text_color=theme.TEXT_SECONDARY).pack(anchor="w", pady=(6, 2))
        e = ctk.CTkEntry(
            self._fframe,
            placeholder_text="Type here or click a field then use the keypad…",
            **_entry_style(text_color=theme.ACCENT, border_color=theme.ACCENT,
                           height=36, font=(theme.FONT_MONO, 12)),
        )
        e.pack(fill="x", pady=(0, 6))
        self._fx_entry = e
        self._bind_focus(e)
        self._form_entries["f(x):"] = e
        return e

    def _add_precision_field(self) -> ctk.CTkEntry:
        return self._add_field(_PREC_LABEL, "e.g. 0.0001")

    def _add_size_btn(self, label: str, callback, max_n: int = 8) -> ctk.CTkEntry:
        row = ctk.CTkFrame(self._fframe, fg_color="transparent")
        row.pack(fill="x", pady=(4, 2))
        ctk.CTkLabel(row, text=label, font=(theme.FONT_FAMILY, 10),
                     text_color=theme.TEXT_SECONDARY,
                     width=150, anchor="w").pack(side="left")
        size_e = ctk.CTkEntry(row, width=60, placeholder_text="e.g. 3",
                              **_entry_style())
        size_e.pack(side="left", padx=(0, 8))
        self._bind_focus(size_e)
        ctk.CTkButton(
            row, text="Generate ▶",
            fg_color=theme.ACCENT, hover_color=theme.ACCENT_HOVER,
            text_color="white", height=28, corner_radius=5,
            font=(theme.FONT_FAMILY, 10),
            command=lambda: callback(size_e, max_n),
        ).pack(side="left")
        return size_e

    # ── Matrix / grid builders ─────────────────────────────────────────────────
    def _build_matrix_grid(self, container, n: int, show_x0: bool = False):
        self._matrix_entries = []
        self._b_entries      = []
        self._x0_entries     = []

        hdr = ctk.CTkFrame(container, fg_color="transparent")
        hdr.pack(anchor="w", pady=(6, 2))
        ctk.CTkLabel(hdr, text="A", font=(theme.FONT_FAMILY, 9, "bold"),
                     text_color=theme.ACCENT).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(hdr, text="b", font=(theme.FONT_FAMILY, 9, "bold"),
                     text_color=theme.SUCCESS).pack(side="left", padx=(0, 8))
        if show_x0:
            ctk.CTkLabel(hdr, text="x₀", font=(theme.FONT_FAMILY, 9, "bold"),
                         text_color=theme.WARNING).pack(side="left")

        est = _entry_style(width=52, height=28, font=(theme.FONT_MONO, 9))
        for i in range(n):
            row_f = ctk.CTkFrame(container, fg_color="transparent")
            row_f.pack(anchor="w", pady=1)
            row_es = []
            for j in range(n):
                e = ctk.CTkEntry(row_f, **est)
                e.pack(side="left", padx=1)
                self._bind_focus(e)
                row_es.append(e)
            self._matrix_entries.append(row_es)

            ctk.CTkLabel(row_f, text="|", text_color=theme.BORDER,
                         font=(theme.FONT_FAMILY, 12)).pack(side="left", padx=3)
            b_e = ctk.CTkEntry(row_f, **_entry_style(
                width=52, height=28, border_color=theme.SUCCESS,
                font=(theme.FONT_MONO, 9)))
            b_e.pack(side="left", padx=1)
            self._bind_focus(b_e)
            self._b_entries.append(b_e)

            if show_x0:
                ctk.CTkLabel(row_f, text="|", text_color=theme.BORDER,
                             font=(theme.FONT_FAMILY, 12)).pack(side="left", padx=3)
                x0_e = ctk.CTkEntry(row_f, **_entry_style(
                    width=52, height=28, border_color=theme.WARNING,
                    font=(theme.FONT_MONO, 9)))
                x0_e.insert(0, "0")
                x0_e.pack(side="left", padx=1)
                self._bind_focus(x0_e)
                self._x0_entries.append(x0_e)

    def _gen_matrix_grid(self, container, size_entry, max_n, show_x0):
        self._clear_frame(container)
        try:
            n = int(size_entry.get().strip())
            assert 2 <= n <= max_n
        except (ValueError, AssertionError):
            ctk.CTkLabel(container,
                         text=f"⚠  Enter an integer between 2 and {max_n}",
                         text_color=theme.WARNING,
                         font=(theme.FONT_FAMILY, 10)).pack(anchor="w")
            return
        self._build_matrix_grid(container, n, show_x0)

    def _build_thomas_grid(self, container, size_entry, max_n):
        self._clear_frame(container)
        try:
            n = int(size_entry.get().strip())
            assert 2 <= n <= max_n
        except (ValueError, AssertionError):
            ctk.CTkLabel(container,
                         text=f"⚠  Enter an integer between 2 and {max_n}",
                         text_color=theme.WARNING,
                         font=(theme.FONT_FAMILY, 10)).pack(anchor="w")
            return

        self._a_diag = []
        self._b_diag = []
        self._c_diag = []
        self._d_rhs  = []
        diags = [
            ("b  (main diag)",   n,     theme.ACCENT,       self._b_diag),
            ("c  (super diag)",  n - 1, theme.SUCCESS,      self._c_diag),
            ("a  (sub diag)",    n - 1, theme.WARNING,      self._a_diag),
            ("d  (RHS)",         n,     theme.TEXT_PRIMARY,  self._d_rhs),
        ]
        for lbl, count, color, store in diags:
            row_f = ctk.CTkFrame(container, fg_color="transparent")
            row_f.pack(anchor="w", pady=3)
            ctk.CTkLabel(row_f, text=f"{lbl}:", width=130, anchor="w",
                         font=(theme.FONT_FAMILY, 9, "bold"),
                         text_color=color).pack(side="left")
            for _ in range(count):
                e = ctk.CTkEntry(row_f, **_entry_style(
                    width=52, height=28, border_color=color,
                    font=(theme.FONT_MONO, 9)))
                e.pack(side="left", padx=2)
                self._bind_focus(e)
                store.append(e)

    # ── Form builder ───────────────────────────────────────────────────────────
    def _build_form(self, method: str):
        ctk.CTkLabel(self._fframe,
                     text=f"  ↳  {method}",
                     font=(theme.FONT_FAMILY, 12, "bold"),
                     text_color=theme.TEXT_PRIMARY).pack(anchor="w", pady=(4, 8))

        # ── Errors ────────────────────────────────────
        if method in ("Absolute Error", "Relative Error", "% Relative Error"):
            self._add_field("X_true:",   "e.g. 0.5")
            self._add_field("X_approx:", "e.g. 0.495")

        elif method == "Significant Digits":
            self._add_field("t  (desired # of sig. digits):", "e.g. 4")
            self._add_field("X_true:",   "e.g. 0.5")
            self._add_field("X_approx:", "e.g. 0.495")

        elif method == "First-order Taylor":
            self._add_fx_field()
            self._add_field("x₀  (expansion point):", "e.g. 1.0")
            self._add_field("x   (evaluation point):", "e.g. 1.5")

        elif method == "Relative Error of F(X)":
            self._add_fx_field()
            self._add_field("x₀:", "e.g. 1.0")
            self._add_field("x:", "e.g. 1.5")

        elif method == "Relative Error of X":
            self._add_field("x:", "e.g. 3.14")
            self._add_field("εa  (absolute error):", "e.g. 0.005")

        elif method == "Condition Number":
            self._add_fx_field()
            self._add_field("x₀:", "e.g. 2.0")

        # ── Linear Systems ────────────────────────────
        elif method == "Doolittle Method":
            self._matrix_grid_frame = ctk.CTkFrame(self._fframe, fg_color="transparent")
            self._add_size_btn("Matrix size (n):",
                               lambda se, mx: self._gen_matrix_grid(
                                   self._matrix_grid_frame, se, mx, False), max_n=8)
            self._matrix_grid_frame.pack(fill="x")

        elif method == "Thomas Algorithm":
            self._thomas_grid_frame = ctk.CTkFrame(self._fframe, fg_color="transparent")
            self._add_size_btn("System size (n):",
                               lambda se, mx: self._build_thomas_grid(
                                   self._thomas_grid_frame, se, mx), max_n=8)
            self._thomas_grid_frame.pack(fill="x")

        elif method in ("Jacobi Iteration", "Gauss-Seidel"):
            self._iter_grid_frame = ctk.CTkFrame(self._fframe, fg_color="transparent")
            self._add_size_btn("Matrix size (n):",
                               lambda se, mx: self._gen_matrix_grid(
                                   self._iter_grid_frame, se, mx, True), max_n=6)
            self._iter_grid_frame.pack(fill="x")
            ctk.CTkFrame(self._fframe, fg_color=theme.BORDER, height=1).pack(
                fill="x", pady=8)
            self._add_precision_field()

        # ── Root Finding ──────────────────────────────
        elif method in ("Bisection", "False Position"):
            self._add_fx_field()
            self._add_field("a  (lower bound):", "e.g. 1.0")
            self._add_field("b  (upper bound):", "e.g. 2.0")
            self._add_precision_field()

        elif method == "Newton-Raphson":
            self._add_fx_field()
            self._add_field("x₀  (initial guess):", "e.g. 1.5")
            self._add_precision_field()

        elif method == "Secant":
            self._add_fx_field()
            self._add_field("x₀  (first guess):", "e.g. 1.0")
            self._add_field("x₁  (second guess):", "e.g. 2.0")
            self._add_precision_field()

    # ── Input helpers ──────────────────────────────────────────────────────────
    @staticmethod
    def _eval_num(raw: str) -> float:
        """Evaluate a user-typed numeric string that may contain math expressions.

        Supports: plain floats, 'e', 'pi', 'E', 'π', arithmetic operators,
        powers (^ or **), and basic functions (sin, cos, sqrt, log, exp …).

        Examples:  '3.14'  →  3.14
                   'e'     →  2.71828…
                   'pi'    →  3.14159…
                   '2*e'   →  5.43656…
                   'e^2'   →  7.38905…
        """
        import math, re
        s = raw.strip()
        if not s:
            raise ValueError("Empty field — please enter a value.")
        # Replace common Unicode / shorthand
        s = s.replace("π", "pi").replace("^", "**")
        # Replace standalone 'e' / 'E' with the numeric value
        s = re.sub(r'(?<![a-zA-Z0-9_])e(?![a-zA-Z0-9_])', str(math.e), s)
        s = re.sub(r'(?<![a-zA-Z0-9_])E(?![a-zA-Z0-9_])', str(math.e), s)
        safe = {
            "__builtins__": None,
            "pi": math.pi, "sin": math.sin, "cos": math.cos,
            "tan": math.tan, "sqrt": math.sqrt, "exp": math.exp,
            "log": math.log, "log10": math.log10, "abs": abs,
        }
        try:
            result = eval(s, safe)  # type: ignore
            return float(result)
        except Exception:
            raise ValueError(f"Cannot evaluate '{raw}' as a number.")

    def _val(self, key):
        return self._eval_num(self._form_entries[key].get())

    def _ival(self, key):
        return int(round(self._eval_num(self._form_entries[key].get())))

    def _sval(self, key): return self._form_entries[key].get().strip()

    def _read_matrix(self):
        return [[float(self._matrix_entries[i][j].get())
                 for j in range(len(self._matrix_entries[i]))]
                for i in range(len(self._matrix_entries))]

    def _read_vec(self, entries):
        return [float(e.get().strip()) for e in entries]

    def _precision(self) -> tuple:
        """Returns (tol: float, dp: int) from the precision field if present."""
        if _PREC_LABEL in self._form_entries:
            try:
                tol = float(self._form_entries[_PREC_LABEL].get().strip())
                return tol, _tol_to_dp(tol)
            except Exception:
                pass
        return 1e-6, 6

    # ── Calculate ──────────────────────────────────────────────────────────────
    def _calculate(self):
        if not self._current_method:
            return
        try:
            result, steps, iters, cols = self._dispatch()
            _, dp = self._precision()
            self._on_result(result, steps, iters, cols, dp)
        except Exception as exc:
            self._on_result(None, f"❌  Error:\n\n{exc}", [], [], 6)

    def _dispatch(self):
        m   = self._current_method
        tol, _ = self._precision()

        # ── Errors ────────────────────────────────────
        if m == "Absolute Error":
            from methods.errors import absolute_error
            r, s, it = absolute_error(self._val("X_true:"), self._val("X_approx:"))
            return r, s, it, []

        if m == "Relative Error":
            from methods.errors import relative_error
            r, s, it = relative_error(self._val("X_true:"), self._val("X_approx:"))
            return r, s, it, []

        if m == "% Relative Error":
            from methods.errors import percentage_relative_error
            r, s, it = percentage_relative_error(self._val("X_true:"), self._val("X_approx:"))
            return r, s, it, []

        if m == "Significant Digits":
            from methods.errors import significant_digits
            t = self._ival("t  (desired # of sig. digits):")
            r, s, it = significant_digits(
                t,
                self._val("X_true:"),
                self._val("X_approx:")
            )
            return r, s, it, []

        if m == "First-order Taylor":
            from methods.errors import first_order_taylor
            r, s, it = first_order_taylor(
                self._sval("f(x):"),
                self._val("x₀  (expansion point):"),
                self._val("x   (evaluation point):")
            )
            return r, s, it, []

        if m == "Relative Error of F(X)":
            from methods.errors import relative_error_of_fx
            r, s, it = relative_error_of_fx(
                self._sval("f(x):"),
                self._val("x₀:"),
                self._val("x:")
            )
            return r, s, it, []

        if m == "Relative Error of X":
            from methods.errors import relative_error_of_x
            r, s, it = relative_error_of_x(
                self._val("x:"), self._val("εa  (absolute error):")
            )
            return r, s, it, []

        if m == "Condition Number":
            from methods.errors import condition_number
            r, s, it = condition_number(self._sval("f(x):"), self._val("x₀:"))
            return r, s, it, []

        # ── Linear Systems ─────────────────────────────
        if m == "Doolittle Method":
            from methods.linear_systems import doolittle
            if not self._matrix_entries:
                raise ValueError("Please generate the matrix grid first.")
            r, s, it = doolittle(self._read_matrix(), self._read_vec(self._b_entries))
            return r.tolist(), s, it, []

        if m == "Thomas Algorithm":
            from methods.linear_systems import thomas_algorithm
            if not self._b_diag:
                raise ValueError("Please generate the system grid first.")
            r, s, it = thomas_algorithm(
                self._read_vec(self._a_diag), self._read_vec(self._b_diag),
                self._read_vec(self._c_diag), self._read_vec(self._d_rhs),
            )
            return r.tolist(), s, it, ITER_COLS["Thomas Algorithm"]

        if m in ("Jacobi Iteration", "Gauss-Seidel"):
            from methods.linear_systems import jacobi_iteration, gauss_seidel
            if not self._matrix_entries:
                raise ValueError("Please generate the matrix grid first.")
            A  = self._read_matrix()
            b  = self._read_vec(self._b_entries)
            x0 = self._read_vec(self._x0_entries) if self._x0_entries else [0.0] * len(b)
            fn = jacobi_iteration if m == "Jacobi Iteration" else gauss_seidel
            r, s, raw_it = fn(A, b, x0, tol)
            nv   = len(r)
            vnames = ["x", "y", "z", "w", "v", "u"]
            var_name = lambda i: vnames[i] if i < len(vnames) else f"x{i+1}"
            cols = ["n"] + [var_name(i) for i in range(nv)] + ["Error"]
            iters = [{"n": it["n"],
                      **{var_name(i): it["x"][i] for i in range(nv)},
                      "Error": it["error"]}
                     for it in raw_it]
            return r.tolist(), s, iters, cols

        # ── Root Finding ──────────────────────────────
        if m == "Bisection":
            from methods.root_finding import bisection
            r, s, it = bisection(
                self._sval("f(x):"),
                self._val("a  (lower bound):"),
                self._val("b  (upper bound):"),
                tol,
            )
            return r, s, it, ITER_COLS["Bisection"]

        if m == "False Position":
            from methods.root_finding import false_position
            r, s, it = false_position(
                self._sval("f(x):"),
                self._val("a  (lower bound):"),
                self._val("b  (upper bound):"),
                tol,
            )
            return r, s, it, ITER_COLS["False Position"]

        if m == "Newton-Raphson":
            from methods.root_finding import newton_raphson
            r, s, it = newton_raphson(
                self._sval("f(x):"),
                self._val("x₀  (initial guess):"),
                tol,
            )
            return r, s, it, ITER_COLS["Newton-Raphson"]

        if m == "Secant":
            from methods.root_finding import secant
            r, s, it = secant(
                self._sval("f(x):"),
                self._val("x₀  (first guess):"),
                self._val("x₁  (second guess):"),
                tol,
            )
            return r, s, it, ITER_COLS["Secant"]

        raise ValueError(f"Unknown method: {m}")

    # ── Clear ──────────────────────────────────────────────────────────────────
    def _clear(self):
        for e in self._form_entries.values():
            try: e.delete(0, "end")
            except Exception: pass
        for row in self._matrix_entries:
            for e in row:
                try: e.delete(0, "end")
                except Exception: pass
        for store in (self._b_entries, self._x0_entries,
                      self._a_diag, self._b_diag, self._c_diag, self._d_rhs):
            for e in store:
                try: e.delete(0, "end")
                except Exception: pass
        self._on_result(None, "", [], [], 6)
