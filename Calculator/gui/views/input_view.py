import tkinter as tk
import customtkinter as ctk
import math
from gui import theme

from methods.root_finding import bisection, false_position, newton_raphson, secant
from methods.linear_systems import doolittle, thomas_algorithm, jacobi_iteration, gauss_seidel
from methods.errors import (absolute_error, relative_error, percentage_relative_error, 
                            significant_digits, first_order_taylor, relative_error_of_fx, 
                            relative_error_of_x, condition_number)

def _eval_num(raw: str) -> float:
    import re
    s = str(raw).strip()
    if not s: raise ValueError("Empty field.")
    s = s.replace("π", "pi").replace("^", "**")
    s = re.sub(r'(?<![a-zA-Z0-9_])e(?![a-zA-Z0-9_])', str(math.e), s)
    s = re.sub(r'(?<![a-zA-Z0-9_])E(?![a-zA-Z0-9_])', str(math.e), s)
    safe = {
        "__builtins__": None,
        "pi": math.pi, "sin": math.sin, "cos": math.cos,
        "tan": math.tan, "sqrt": math.sqrt, "exp": math.exp,
        "log": math.log, "log10": math.log10, "abs": abs,
    }
    return float(eval(s, safe))

class InputView(ctk.CTkFrame):
    def __init__(self, parent, controller, method, category, color):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.method = method
        self.category = category
        self.color = color
        
        self.entries = {}
        self.matrix_a = []
        self.matrix_b = []
        self.matrix_size_var = ctk.StringVar(value="3")
        
        self.thomas_a = []
        self.thomas_b = []
        self.thomas_c = []
        self.thomas_d = []

        self.pack(fill="both", expand=True)
        
        self.scroll_canvas = ctk.CTkFrame(self, fg_color="transparent")
        self.scroll_canvas.pack(fill="both", expand=True)
        
        self.center_frame = ctk.CTkFrame(self.scroll_canvas, fg_color="transparent")
        self.center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = f"{category.upper()} METHOD" if category == "Errors" else (f"{category.upper()} SOLVER" if category == "Root Finding" else f"{category.upper()} MATRIX INPUT")
        ctk.CTkLabel(self.center_frame, text=title, font=(theme.FONT_FAMILY, 32, "bold"), text_color=self.color).pack(pady=(0, 10))
        ctk.CTkLabel(self.center_frame, text=method.upper(), font=(theme.FONT_FAMILY, 20, "bold"), text_color=theme.TEXT_PRIMARY).pack(pady=(0, 30))
        
        self.form_frame = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        self.form_frame.pack(fill="both", expand=True)
        
        self.error_label = ctk.CTkLabel(self.center_frame, text="", text_color=theme.DANGER, font=(theme.FONT_FAMILY, 12))
        self.error_label.pack(pady=(10, 0))
        
        self._build_form()
        
        self.action_frame = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        self.action_frame.pack(pady=(20, 0))
        
        # Dynamic hover colors depending on category
        hover_col = "#003333" if category == "Root Finding" else ("#332B00" if category == "Errors" else "#20152b")
        btn = ctk.CTkButton(
            self.action_frame, text="SOLVE", fg_color=theme.BG_PANEL, hover_color=hover_col,
            text_color=self.color, border_width=1, border_color=self.color,
            font=(theme.FONT_FAMILY, 16, "bold"), width=200, height=50, corner_radius=10,
            command=self._on_solve
        )
            
        btn.pack()

    def _create_input_field(self, parent, label_text, prefix, placeholder="", width=500, height=45):
        ctk.CTkLabel(parent, text=label_text, font=(theme.FONT_FAMILY, 10), text_color=theme.TEXT_SECONDARY).pack(anchor="w", pady=(10, 2))
        
        container = ctk.CTkFrame(parent, fg_color=theme.BG_INPUT, border_width=1, border_color=theme.BORDER, corner_radius=8, height=height, width=width)
        container.pack(fill="x")
        container.pack_propagate(False)
        
        if prefix:
            ctk.CTkLabel(container, text=prefix, font=(theme.FONT_MONO, 14, "bold"), text_color=self.color).pack(side="left", padx=15)
            
        entry = ctk.CTkEntry(container, fg_color="transparent", border_width=0, placeholder_text=placeholder, 
                             text_color=theme.TEXT_PRIMARY, font=(theme.FONT_MONO, 14))
        entry.pack(side="left", fill="both", expand=True, padx=(0, 10))
        return entry

    def _build_form(self):
        m = self.method
        if self.category == "Root Finding":
            self.entries["fx"] = self._create_input_field(self.form_frame, "ENTER THE EQUATION", "f(x) \n=", "x^3 - x - 1", height=70)
            self.entries["fx"].master.configure(height=70)
            
            self.entries["tol"] = self._create_input_field(self.form_frame, "TOLERANCE", "ε", "0.001", width=300)
            
            int_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
            int_frame.pack(fill="x", pady=(15, 0))
            
            if m in ("Bisection", "False Position"):
                f1 = ctk.CTkFrame(int_frame, fg_color="transparent")
                f1.pack(side="left", fill="x", expand=True, padx=(0, 10))
                self.entries["a"] = self._create_input_field(f1, "Start (a)", "a", "")
                
                f2 = ctk.CTkFrame(int_frame, fg_color="transparent")
                f2.pack(side="left", fill="x", expand=True, padx=(10, 0))
                self.entries["b"] = self._create_input_field(f2, "End (b)", "b", "")
                
            elif m == "Newton-Raphson":
                self.entries["x0"] = self._create_input_field(int_frame, "Initial Guess (x0)", "x0", "")
                
            elif m == "Secant":
                f1 = ctk.CTkFrame(int_frame, fg_color="transparent")
                f1.pack(side="left", fill="x", expand=True, padx=(0, 10))
                self.entries["x0"] = self._create_input_field(f1, "First Guess (x0)", "x0", "")
                
                f2 = ctk.CTkFrame(int_frame, fg_color="transparent")
                f2.pack(side="left", fill="x", expand=True, padx=(10, 0))
                self.entries["x1"] = self._create_input_field(f2, "Second Guess (x1)", "x1", "")
                
        elif self.category == "Errors":
            if m in ("Absolute Error", "Relative Error", "% Relative Error"):
                self.entries["X_true"] = self._create_input_field(self.form_frame, "True Value (X_true)", "", "0.5")
                self.entries["X_approx"] = self._create_input_field(self.form_frame, "Approximate Value (X_approx)", "", "0.495")
            elif m == "Significant Digits":
                self.entries["t"] = self._create_input_field(self.form_frame, "Desired # of significant digits (t)", "", "4")
                self.entries["X_true"] = self._create_input_field(self.form_frame, "True Value (X_true)", "", "0.5")
                self.entries["X_approx"] = self._create_input_field(self.form_frame, "Approximate Value (X_approx)", "", "0.495")
            elif m == "First-order Taylor":
                self.entries["fx"] = self._create_input_field(self.form_frame, "ENTER THE EQUATION", "f(x) \n=", "x^2", height=70)
                self.entries["x0"] = self._create_input_field(self.form_frame, "Expansion point (x0)", "", "1.0")
                self.entries["x"] = self._create_input_field(self.form_frame, "Evaluation point (x)", "", "1.5")
            elif m == "Relative Error of F(X)":
                self.entries["fx"] = self._create_input_field(self.form_frame, "ENTER THE EQUATION", "f(x) \n=", "sin(x)", height=70)
                self.entries["x0"] = self._create_input_field(self.form_frame, "Initial Point (x0)", "", "1.0")
                self.entries["x"] = self._create_input_field(self.form_frame, "Evaluation Point (x)", "", "1.5")
            elif m == "Relative Error of X":
                self.entries["x"] = self._create_input_field(self.form_frame, "Value (x)", "", "3.14")
                self.entries["ea"] = self._create_input_field(self.form_frame, "Absolute Error (εa)", "", "0.005")
            elif m == "Condition Number":
                self.entries["fx"] = self._create_input_field(self.form_frame, "ENTER THE EQUATION", "f(x) \n=", "x^2", height=70)
                self.entries["x0"] = self._create_input_field(self.form_frame, "Point (x0)", "", "2.0")

        elif self.category == "Linear Systems":
            size_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
            size_frame.pack(fill="x", pady=(0, 20))
            ctk.CTkLabel(size_frame, text="MATRIX SIZE (n x n): ", font=(theme.FONT_FAMILY, 12), text_color=theme.TEXT_SECONDARY).pack(side="left", padx=(0, 10))
            size_entry = ctk.CTkEntry(size_frame, textvariable=self.matrix_size_var, width=60, justify="center", fg_color=theme.BG_INPUT)
            size_entry.pack(side="left")
            ctk.CTkButton(size_frame, text="GENERATE", width=100, fg_color=theme.BG_CARD, hover_color=theme.BORDER, 
                          command=self._generate_matrix).pack(side="left", padx=10)
            
            if m in ("Jacobi Iteration", "Gauss-Seidel"):
                 self.entries["tol"] = self._create_input_field(self.form_frame, "TOLERANCE", "ε", "0.001", width=300)
            
            self.matrix_container = ctk.CTkFrame(self.form_frame, fg_color="transparent")
            self.matrix_container.pack(fill="both", expand=True, pady=20)
            self._generate_matrix()
            
    def _generate_matrix(self):
        try:
            n = int(self.matrix_size_var.get())
            if not (2 <= n <= 8): raise ValueError
        except:
            self.error_label.configure(text="Matrix size must be integer 2-8")
            return
            
        self.error_label.configure(text="")
        for w in self.matrix_container.winfo_children(): w.destroy()
        
        self.matrix_a = []
        self.matrix_b = []
        
        self.thomas_a = []
        self.thomas_b = []
        self.thomas_c = []
        self.thomas_d = []
        
        if self.method == "Thomas Algorithm":
            ctk.CTkLabel(self.matrix_container, text="Thomas Algorithm Tridiagonal System", font=(theme.FONT_FAMILY, 18, "bold"), text_color=self.color).pack()
            f = ctk.CTkFrame(self.matrix_container, fg_color="transparent")
            f.pack(pady=10)
            
            row_b = ctk.CTkFrame(f, fg_color="transparent")
            row_b.pack(pady=4)
            ctk.CTkLabel(row_b, text="Main (b):", width=100).pack(side="left")
            for _ in range(n):
                e = ctk.CTkEntry(row_b, width=50, height=35, justify="center", text_color=theme.ACCENT)
                e.insert(0, "0"); e.pack(side="left", padx=2); self.thomas_b.append(e)

            row_c = ctk.CTkFrame(f, fg_color="transparent")
            row_c.pack(pady=4)
            ctk.CTkLabel(row_c, text="Super (c):", width=100).pack(side="left")
            for _ in range(n-1):
                e = ctk.CTkEntry(row_c, width=50, height=35, justify="center", text_color=theme.SUCCESS)
                e.insert(0, "0"); e.pack(side="left", padx=2); self.thomas_c.append(e)

            row_a = ctk.CTkFrame(f, fg_color="transparent")
            row_a.pack(pady=4)
            ctk.CTkLabel(row_a, text="Sub (a):", width=100).pack(side="left")
            for _ in range(n-1):
                e = ctk.CTkEntry(row_a, width=50, height=35, justify="center", text_color=theme.WARNING)
                e.insert(0, "0"); e.pack(side="left", padx=2); self.thomas_a.append(e)

            row_d = ctk.CTkFrame(f, fg_color="transparent")
            row_d.pack(pady=4)
            ctk.CTkLabel(row_d, text="RHS (d):", width=100).pack(side="left")
            for _ in range(n):
                e = ctk.CTkEntry(row_d, width=50, height=35, justify="center", text_color=theme.TEXT_PRIMARY)
                e.insert(0, "0"); e.pack(side="left", padx=2); self.thomas_d.append(e)
            
        else:
            ctk.CTkLabel(self.matrix_container, text="A", font=(theme.FONT_FAMILY, 24, "bold"), text_color=self.color).grid(row=0, column=0, padx=20)
            ctk.CTkLabel(self.matrix_container, text="=", font=(theme.FONT_FAMILY, 30, "bold"), text_color=theme.PURPLE).grid(row=0, column=1)
            ctk.CTkLabel(self.matrix_container, text="b", font=(theme.FONT_FAMILY, 24, "bold"), text_color=theme.CYAN).grid(row=0, column=2, padx=20)
            
            a_frame = ctk.CTkFrame(self.matrix_container, fg_color="transparent")
            a_frame.grid(row=1, column=0, padx=20, pady=10)
            b_frame = ctk.CTkFrame(self.matrix_container, fg_color="transparent")
            b_frame.grid(row=1, column=2, padx=20, pady=10)
            
            for i in range(n):
                row_a = []
                for j in range(n):
                    e = ctk.CTkEntry(a_frame, width=50, height=40, justify="center", fg_color=theme.BG_CARD, border_color=theme.BORDER, text_color=theme.TEXT_PRIMARY)
                    e.insert(0, "0")
                    e.grid(row=i, column=j, padx=2, pady=2)
                    row_a.append(e)
                self.matrix_a.append(row_a)
                
                be = ctk.CTkEntry(b_frame, width=50, height=40, justify="center", fg_color=theme.BG_CARD, border_color=theme.BORDER, text_color=theme.CYAN)
                be.insert(0, "0")
                be.grid(row=i, column=0, padx=2, pady=2)
                self.matrix_b.append(be)

    def _get_val(self, key):
        return _eval_num(self.entries[key].get())
        
    def _on_solve(self):
        self.error_label.configure(text="")
        m = self.method
        
        try:
            tol = self._get_val("tol") if "tol" in self.entries else 1e-6
            dp = max(0, -int(math.floor(math.log10(tol)))) if tol > 0 else 6
            
            result, steps, iters, cols = None, "", [], []
            
            if self.category == "Root Finding":
                fx = self.entries["fx"].get().strip()
                if not fx: raise ValueError("Equation cannot be empty.")
                
                if m == "Bisection":
                    result, steps, iters = bisection(fx, self._get_val("a"), self._get_val("b"), tol)
                    cols = ["n", "a", "b", "c", "f(c)", "error"]
                elif m == "False Position":
                    result, steps, iters = false_position(fx, self._get_val("a"), self._get_val("b"), tol)
                    cols = ["n", "a", "b", "c", "f(c)", "error"]
                elif m == "Newton-Raphson":
                    result, steps, iters = newton_raphson(fx, self._get_val("x0"), tol)
                    cols = ["n", "xn", "f(xn)", "f'(xn)", "x_new", "error"]
                elif m == "Secant":
                    result, steps, iters = secant(fx, self._get_val("x0"), self._get_val("x1"), tol)
                    cols = ["n", "x0", "x1", "f(x1)", "x_new", "error"]
                    
            elif self.category == "Errors":
                if m == "Absolute Error":
                    result, steps, iters = absolute_error(self._get_val("X_true"), self._get_val("X_approx"))
                elif m == "Relative Error":
                    result, steps, iters = relative_error(self._get_val("X_true"), self._get_val("X_approx"))
                elif m == "% Relative Error":
                    result, steps, iters = percentage_relative_error(self._get_val("X_true"), self._get_val("X_approx"))
                elif m == "Significant Digits":
                    result, steps, iters = significant_digits(int(self._get_val("t")), self._get_val("X_true"), self._get_val("X_approx"))
                elif m == "First-order Taylor":
                    result, steps, iters = first_order_taylor(self.entries["fx"].get(), self._get_val("x0"), self._get_val("x"))
                elif m == "Relative Error of F(X)":
                    result, steps, iters = relative_error_of_fx(self.entries["fx"].get(), self._get_val("x0"), self._get_val("x"))
                elif m == "Relative Error of X":
                    result, steps, iters = relative_error_of_x(self._get_val("x"), self._get_val("ea"))
                elif m == "Condition Number":
                    result, steps, iters = condition_number(self.entries["fx"].get(), self._get_val("x0"))

            else: # Linear Systems
                if m == "Thomas Algorithm":
                    a = [float(e.get()) for e in self.thomas_a]
                    b = [float(e.get()) for e in self.thomas_b]
                    c = [float(e.get()) for e in self.thomas_c]
                    d = [float(e.get()) for e in self.thomas_d]
                    r, steps, iters = thomas_algorithm(a, b, c, d)
                    result, cols = r.tolist(), ["i", "y[i]", "z[i]", "x[i]"]
                else:
                    A = [[float(self.matrix_a[i][j].get()) for j in range(len(self.matrix_a))] for i in range(len(self.matrix_a))]
                    b = [float(self.matrix_b[i].get()) for i in range(len(self.matrix_b))]
                    
                    if m == "Doolittle Method":
                        r, steps, iters = doolittle(A, b)
                        result, cols = r.tolist(), []
                    elif m in ("Jacobi Iteration", "Gauss-Seidel"):
                        fn = jacobi_iteration if m == "Jacobi Iteration" else gauss_seidel
                        x0 = [0.0] * len(b)
                        r, steps, raw_it = fn(A, b, x0, tol)
                        nv = len(r)
                        vnames = ["x", "y", "z", "w", "v", "u"]
                        var_name = lambda i: vnames[i] if i < len(vnames) else f"x{i+1}"
                        cols = ["n"] + [var_name(i) for i in range(nv)] + ["Error"]
                        iters = [{"n": it["n"], **{var_name(i): it["x"][i] for i in range(nv)}, "Error": it["error"]} for it in raw_it]
                        result = r.tolist()

            self.controller.show_results(self.method, self.category, result, steps, iters, cols, dp)
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.error_label.configure(text=f"Error: {e}")
