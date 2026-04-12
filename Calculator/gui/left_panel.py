"""
gui/left_panel.py
─────────────────
Output panel: result card + Steps tab + Iterations table.
"""
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from gui import theme


class LeftPanel(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=theme.BG_PANEL, corner_radius=10)
        self._setup_ui()

    # ──────────────────────────────────────────────────
    def _setup_ui(self):
        # ── Header ────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=16, pady=(14, 4))
        ctk.CTkLabel(
            hdr, text="📊  Results",
            font=(theme.FONT_FAMILY, 15, "bold"),
            text_color=theme.TEXT_PRIMARY,
        ).pack(side="left")
        self._status = ctk.CTkLabel(
            hdr, text="Waiting for input…",
            font=(theme.FONT_FAMILY, 10),
            text_color=theme.TEXT_MUTED,
        )
        self._status.pack(side="right")

        # ── Result Card ────────────────────────────────
        card = ctk.CTkFrame(self, fg_color=theme.BG_CARD, corner_radius=8)
        card.pack(fill="x", padx=14, pady=(4, 6))

        ctk.CTkLabel(
            card, text="RESULT",
            font=(theme.FONT_FAMILY, 8, "bold"),
            text_color=theme.TEXT_MUTED,
        ).pack(padx=14, pady=(10, 0), anchor="w")

        self._result_lbl = ctk.CTkLabel(
            card,
            text="—",
            font=(theme.FONT_MONO, 21, "bold"),
            text_color=theme.TEXT_MUTED,
            wraplength=420,
            justify="left",
            anchor="w",
        )
        self._result_lbl.pack(fill="x", padx=14, pady=(2, 12))

        # ── Tabs ──────────────────────────────────────
        self._tabs = ctk.CTkTabview(
            self,
            fg_color=theme.BG_CARD,
            segmented_button_fg_color=theme.BG_PANEL,
            segmented_button_selected_color=theme.ACCENT,
            segmented_button_selected_hover_color=theme.ACCENT_HOVER,
            segmented_button_unselected_color=theme.BG_PANEL,
            segmented_button_unselected_hover_color=theme.BG_CARD,
            text_color=theme.TEXT_PRIMARY,
            text_color_disabled=theme.TEXT_MUTED,
            corner_radius=8,
        )
        self._tabs.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        self._tabs.add("📋  Steps")
        self._tabs.add("📈  Iterations")

        # Steps tab
        steps_tab = self._tabs.tab("📋  Steps")
        self._steps_box = ctk.CTkTextbox(
            steps_tab,
            fg_color=theme.BG_DARK,
            text_color=theme.TEXT_PRIMARY,
            font=(theme.FONT_MONO, 10),
            corner_radius=6,
            wrap="none",
        )
        self._steps_box.pack(fill="both", expand=True, padx=4, pady=4)
        self._steps_box.insert("0.0", "← Select a method and press CALCULATE to see steps here.")
        self._steps_box.configure(state="disabled")

        # Iterations tab
        iter_tab = self._tabs.tab("📈  Iterations")
        self._build_treeview(iter_tab)

    # ──────────────────────────────────────────────────
    def _build_treeview(self, parent):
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
            rowheight=25,
            font=(theme.FONT_MONO, 9),
        )
        style.configure(
            "NM.Treeview.Heading",
            background=theme.BG_CARD,
            foreground=theme.ACCENT,
            font=(theme.FONT_FAMILY, 9, "bold"),
            relief="flat",
            borderwidth=0,
        )
        style.map("NM.Treeview",
                  background=[("selected", "#1c4a8a")],
                  foreground=[("selected", "white")])
        style.map("NM.Treeview.Heading",
                  background=[("active", theme.BG_CARD)])

        container = tk.Frame(parent, bg=theme.BG_DARK)
        container.pack(fill="both", expand=True, padx=4, pady=4)

        self._tree = ttk.Treeview(container, style="NM.Treeview", show="headings")

        vsb = ttk.Scrollbar(container, orient="vertical",   command=self._tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self._tree.xview)
        self._tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        self._tree.pack(fill="both", expand=True)

        self._tree.tag_configure("odd",  background="#111820")
        self._tree.tag_configure("even", background=theme.BG_DARK)

    # ──────────────────────────────────────────────────
    def show_result(self, result, steps_text: str, iterations: list,
                    columns: list, decimal_places: int = 6):
        """Main update method called by RightPanel after every calculation.
        decimal_places: how many digits after decimal to show (from tolerance)."""
        fmt = f"{{:.{decimal_places}f}}"

        # ── Result label ──────────────────────────────
        if result is None:
            is_err = steps_text.startswith("❌")
            self._result_lbl.configure(
                text="ERROR" if is_err else "—",
                text_color=theme.DANGER if is_err else theme.TEXT_MUTED,
            )
            self._status.configure(
                text="Failed ✗" if is_err else "Ready",
                text_color=theme.DANGER if is_err else theme.TEXT_MUTED,
            )
        elif isinstance(result, list):
            vnames = ["x", "y", "z", "w", "v", "u"]
            sol_str = "   ".join(
                f"{vnames[i] if i < len(vnames) else f'x{i+1}'} = {fmt.format(v)}" for i, v in enumerate(result)
            )
            self._result_lbl.configure(text=sol_str, text_color=theme.SUCCESS)
            self._status.configure(text="Solved ✓", text_color=theme.SUCCESS)
        else:
            self._result_lbl.configure(text=fmt.format(result), text_color=theme.ACCENT)
            self._status.configure(text="Done ✓", text_color=theme.SUCCESS)

        # ── Steps ─────────────────────────────────────
        self._steps_box.configure(state="normal")
        self._steps_box.delete("0.0", "end")
        self._steps_box.insert(
            "0.0",
            steps_text if steps_text else "← Select a method and press CALCULATE to see steps here."
        )
        self._steps_box.configure(state="disabled")

        # ── Iterations table ───────────────────────────
        self._update_tree(iterations, columns)

        # Switch tab
        if result is not None:
            if iterations:
                self._tabs.set("📈  Iterations")
            else:
                self._tabs.set("📋  Steps")

    # ──────────────────────────────────────────────────
    def _update_tree(self, iterations: list, columns: list):
        self._tree.delete(*self._tree.get_children())

        if not iterations or not columns:
            self._tree["columns"] = ("note",)
            self._tree.heading("note", text="No iteration data for this method")
            self._tree.column("note", width=350, anchor="center")
            return

        self._tree["columns"] = columns

        col_w = {
            "n": 38, "a": 95, "b": 95, "c": 95, "f(c)": 95,
            "error": 82, "Error": 82, "xn": 105, "f(xn)": 105,
            "f'(xn)": 105, "x_new": 105,
            "x0": 95, "x1": 95, "f(x1)": 95,
        }
        for col in columns:
            w = col_w.get(col, 90)
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, minwidth=45, anchor="center")

        error_cols = {"error", "Error", "f(c)", "f(xn)", "f'(xn)", "f(x1)"}

        for i, row in enumerate(iterations):
            vals = []
            for col in columns:
                v = row.get(col, "")
                if isinstance(v, float):
                    vals.append(f"{v:.3e}" if col in error_cols else f"{v:.6f}")
                else:
                    vals.append(str(v))
            tag = "odd" if i % 2 == 0 else "even"
            self._tree.insert("", "end", values=vals, tags=(tag,))
