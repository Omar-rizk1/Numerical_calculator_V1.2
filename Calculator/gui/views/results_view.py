import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from gui import theme

class ResultsView(ctk.CTkFrame):
    def __init__(self, parent, controller, method, category, color, result, steps_, iters, cols, dp):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.pack(fill="both", expand=True)
        
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=40, pady=(30, 10))
        
        ctk.CTkLabel(header_frame, text="RESULTS: ", font=(theme.FONT_FAMILY, 28, "bold"), text_color=theme.TEXT_PRIMARY).pack(side="left")
        ctk.CTkLabel(header_frame, text=method.upper(), font=(theme.FONT_FAMILY, 28, "bold"), text_color=color).pack(side="left")
        
        # Result overview card
        res_card = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=10)
        res_card.pack(fill="x", padx=40, pady=10)
        
        fmt = f"{{:.{dp}f}}"
        
        if result is None:
            res_text = "ERROR"
            color_res = theme.DANGER
        elif isinstance(result, list):
            vnames = ["x", "y", "z", "w", "v", "u"]
            res_text = "   ".join(f"{vnames[i] if i < len(vnames) else f'x{i+1}'} = {fmt.format(v)}" for i, v in enumerate(result))
            color_res = theme.SUCCESS
        else:
            res_text = fmt.format(result)
            color_res = color
            
        ctk.CTkLabel(res_card, text=res_text, font=(theme.FONT_MONO, 24, "bold"), text_color=color_res, wraplength=1000).pack(pady=30, padx=20)
        
        # Tabs for Steps and Iterations
        self.tabs = ctk.CTkTabview(
            self,
            fg_color=theme.BG_CARD,
            segmented_button_fg_color=theme.BG_PANEL,
            segmented_button_selected_color=color,
            segmented_button_selected_hover_color=color,
            segmented_button_unselected_color=theme.BG_PANEL,
            segmented_button_unselected_hover_color=theme.BG_INPUT,
            text_color=theme.TEXT_PRIMARY,
            text_color_disabled=theme.TEXT_MUTED,
            corner_radius=8,
        )
        self.tabs.pack(fill="both", expand=True, padx=40, pady=(10, 30))
        
        self.tabs.add("  STEPS  ")
        self.tabs.add("  ITERATIONS  ")
        
        # Steps
        steps_tb = ctk.CTkTextbox(self.tabs.tab("  STEPS  "), fg_color=theme.BG_DARK, text_color=theme.TEXT_PRIMARY, font=(theme.FONT_MONO, 12), wrap="none")
        steps_tb.pack(fill="both", expand=True, padx=10, pady=10)
        steps_tb.insert("0.0", steps_ if steps_ else "No steps available.")
        steps_tb.configure(state="disabled")
        
        # Iterations tree
        iter_tab = self.tabs.tab("  ITERATIONS  ")
        self._build_treeview(iter_tab, iters, cols)
        
        if iters and not steps_.startswith("❌"):
            self.tabs.set("  ITERATIONS  ")
        else:
            self.tabs.set("  STEPS  ")

    def _build_treeview(self, parent, iterations, columns):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "NM.Treeview",
            background=theme.BG_DARK,
            foreground=theme.TEXT_PRIMARY,
            fieldbackground=theme.BG_DARK,
            bordercolor=theme.BORDER,
            lightcolor=theme.BG_DARK,
            darkcolor=theme.BG_DARK,
            rowheight=35,
            font=(theme.FONT_MONO, 11),
        )
        style.configure(
            "NM.Treeview.Heading",
            background=theme.BG_CARD,
            foreground=theme.CYAN,  # generic colorful headings
            font=(theme.FONT_FAMILY, 12, "bold"),
            relief="flat",
            borderwidth=0,
        )
        style.map("NM.Treeview", background=[("selected", theme.BORDER)], foreground=[("selected", "white")])
        style.map("NM.Treeview.Heading", background=[("active", theme.BG_INPUT)])

        container = tk.Frame(parent, bg=theme.BG_DARK)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        self._tree = ttk.Treeview(container, style="NM.Treeview", show="headings")

        vsb = ttk.Scrollbar(container, orient="vertical", command=self._tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self._tree.xview)
        self._tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self._tree.pack(fill="both", expand=True)

        self._tree.tag_configure("odd", background="#0a0e14")
        self._tree.tag_configure("even", background=theme.BG_DARK)
        
        if not iterations or not columns:
            self._tree["columns"] = ("note",)
            self._tree.heading("note", text="No iteration data")
            self._tree.column("note", anchor="center")
            return
            
        self._tree["columns"] = columns
        
        for col in columns:
            self._tree.heading(col, text=col.upper())
            self._tree.column(col, minwidth=60, width=120, anchor="center")
            
        error_cols = {"error", "Error", "f(c)", "f(xn)", "f'(xn)", "f(x1)"}

        for i, row in enumerate(iterations):
            vals = []
            for col in columns:
                v = row.get(col, "")
                if isinstance(v, float):
                    vals.append(f"{v:.4e}" if col in error_cols else f"{v:.6f}")
                else:
                    vals.append(str(v))
            tag = "odd" if i % 2 == 0 else "even"
            self._tree.insert("", "end", values=vals, tags=(tag,))
