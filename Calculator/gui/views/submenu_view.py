import customtkinter as ctk
from gui import theme

class SubmenuView(ctk.CTkFrame):
    def __init__(self, parent, controller, category, color):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.category = category
        self.color = color
        
        self.pack(fill="both", expand=True)
        
        # Center container
        self.center_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.center_frame.place(relx=0.5, rely=0.45, anchor="center")
        
        # Title
        title_text = f"{self.category.upper()} METHOD SELECTION"
        ctk.CTkLabel(self.center_frame, text=title_text, font=(theme.FONT_FAMILY, 36, "bold"), text_color=self.color).pack(pady=(0, 40))
        
        # Grid for cards
        self.grid_frame = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        self.grid_frame.pack()
        
        if category == "Root Finding":
            methods = [
                ("Bisection", "Iterative bracket refinement."),
                ("False Position", "Linear interpolation within a bracket."),
                ("Newton-Raphson", "Uses derivative to find root quickly."),
                ("Secant", "Does not require derivative calculation.")
            ]
        elif category == "Errors":
            methods = [
                ("Absolute Error", "Compare approximate value to true value absolutely."),
                ("Relative Error", "Compare error relative to true value size."),
                ("% Relative Error", "Percentage representation of relative error."),
                ("Significant Digits", "Check how many digits are reliable."),
                ("First-order Taylor", "Approximate function at a point using derivative."),
                ("Relative Error of F(X)", "Approximate relative error for a function evaluation."),
                ("Relative Error of X", "Calculate relative error given absolute error."),
                ("Condition Number", "Analyze how an error is amplified by a function.")
            ]
        else: # Linear Systems
            methods = [
                ("Doolittle Method", "Factorize a matrix into lower and upper triangular matrices."),
                ("Thomas Algorithm", "Efficient solver for tridiagonal systems."),
                ("Jacobi Iteration", "Iteratively solve linear systems for approximate solutions."),
                ("Gauss-Seidel", "Improved iterative solver utilizing latest values.")
            ]
            
        for i, (name, desc) in enumerate(methods):
            row = i // 2
            col = i % 2
            
            card = ctk.CTkFrame(self.grid_frame, fg_color=theme.BG_CARD, corner_radius=8, width=380, height=120)
            card.pack_propagate(False)
            card.grid(row=row, column=col, padx=15, pady=15)
            
            # Subtle border/glow effect wrapper could be added here, but simplicity is better.
            # Using hover effect via binding
            card.bind("<Enter>", lambda e, c=card: c.configure(border_width=1, border_color=self.color))
            card.bind("<Leave>", lambda e, c=card: c.configure(border_width=0))
            
            # Clickable frame (we need to bind everything inside it to the click)
            def make_cmd(m_name=name):
                return lambda e: self.controller.show_input(m_name, self.category)
            
            cmd = make_cmd(name)
            card.bind("<Button-1>", cmd)
            
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=20, pady=20)
            inner.bind("<Button-1>", cmd)
            
            # Icon placeholder
            icon_lbl = ctk.CTkLabel(inner, text="✧", font=(theme.FONT_FAMILY, 24), text_color=self.color)
            icon_lbl.pack(side="left", padx=(0, 20))
            icon_lbl.bind("<Button-1>", cmd)
            
            text_frame = ctk.CTkFrame(inner, fg_color="transparent")
            text_frame.pack(side="left", fill="both", expand=True)
            text_frame.bind("<Button-1>", cmd)
            
            t_lbl = ctk.CTkLabel(text_frame, text=name.upper(), font=(theme.FONT_FAMILY, 16, "bold"), text_color=theme.TEXT_PRIMARY, anchor="w")
            t_lbl.pack(fill="x")
            t_lbl.bind("<Button-1>", cmd)
            
            d_lbl = ctk.CTkLabel(text_frame, text=desc, font=(theme.FONT_FAMILY, 11), text_color=theme.TEXT_SECONDARY, anchor="w", justify="left", wraplength=280)
            d_lbl.pack(fill="x", pady=(2, 0))
            d_lbl.bind("<Button-1>", cmd)
