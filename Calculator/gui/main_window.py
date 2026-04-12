import customtkinter as ctk
from gui import theme

class MainWindow:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Numerical Analysis Hub")
        self.root.geometry("1400x900")
        self.root.minsize(1100, 700)
        self.root.configure(fg_color=theme.BG_DARK)

        self._build_header()

        self.container = ctk.CTkFrame(self.root, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.current_view = None
        
        # We will lazy load views to avoid circular imports during init
        self.show_home()

    def _build_header(self):
        self.header = ctk.CTkFrame(self.root, fg_color=theme.BG_DARK, height=60, corner_radius=0)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        self.breadcrumb_frame = ctk.CTkFrame(self.header, fg_color="transparent")
        self.breadcrumb_frame.pack(side="left", padx=30, pady=15)

    def switch_view(self, view_class, *args, breadcrumbs=None, **kwargs):
        if self.current_view:
            self.current_view.destroy()
        
        self._update_breadcrumbs(breadcrumbs or [])
        self.current_view = view_class(self.container, self, *args, **kwargs)
        self.current_view.pack(fill="both", expand=True)

    def _update_breadcrumbs(self, breadcrumbs):
        for w in self.breadcrumb_frame.winfo_children():
            w.destroy()
        
        btn = ctk.CTkButton(
            self.breadcrumb_frame, text="⌂ HOME", fg_color=theme.BG_CARD,
            hover_color=theme.BORDER, text_color=theme.TEXT_PRIMARY,
            width=90, height=32, corner_radius=16,
            font=(theme.FONT_FAMILY, 11, "bold"),
            command=self.show_home
        )
        btn.pack(side="left", padx=(0, 10))

        for idx, (label, cmd) in enumerate(breadcrumbs):
            ctk.CTkLabel(self.breadcrumb_frame, text="›", font=(theme.FONT_FAMILY, 16), text_color=theme.TEXT_MUTED).pack(side="left", padx=8)
            color = theme.TEXT_PRIMARY if idx == len(breadcrumbs)-1 else theme.TEXT_SECONDARY
            if cmd:
                b = ctk.CTkButton(self.breadcrumb_frame, text=label, fg_color="transparent", hover_color=theme.BG_PANEL,
                                  text_color=color, font=(theme.FONT_FAMILY, 12), command=cmd)
                b.pack(side="left")
            else:
                ctk.CTkLabel(self.breadcrumb_frame, text=label, font=(theme.FONT_FAMILY, 12), text_color=color).pack(side="left")

    def show_home(self):
        from gui.views.home_view import HomeView
        self.switch_view(HomeView, breadcrumbs=[])

    def show_root_finding_menu(self):
        from gui.views.submenu_view import SubmenuView
        self.switch_view(SubmenuView, category="Root Finding", color=theme.CYAN, 
                         breadcrumbs=[("Root Finding", self.show_root_finding_menu)])

    def show_linear_systems_menu(self):
        from gui.views.submenu_view import SubmenuView
        self.switch_view(SubmenuView, category="Linear Systems", color=theme.PURPLE, 
                         breadcrumbs=[("Linear Systems", self.show_linear_systems_menu)])

    def show_error_methods_menu(self):
        from gui.views.submenu_view import SubmenuView
        self.switch_view(SubmenuView, category="Errors", color=theme.WARNING, 
                         breadcrumbs=[("Error Analysis", self.show_error_methods_menu)])

    def show_input(self, method, category):
        from gui.views.input_view import InputView
        color = theme.WARNING if category == "Errors" else (theme.CYAN if category == "Root Finding" else theme.PURPLE)
        back_cmd = self.show_error_methods_menu if category == "Errors" else (self.show_root_finding_menu if category == "Root Finding" else self.show_linear_systems_menu)
        self.switch_view(InputView, method=method, category=category, color=color, breadcrumbs=[
            (category, back_cmd),
            (method, None)
        ])
        
    def show_results(self, method, category, result, steps, iters, cols, dp):
        from gui.views.results_view import ResultsView
        color = theme.WARNING if category == "Errors" else (theme.CYAN if category == "Root Finding" else theme.PURPLE)
        back_cmd = self.show_error_methods_menu if category == "Errors" else (self.show_root_finding_menu if category == "Root Finding" else self.show_linear_systems_menu)
        
        def back_to_input():
            self.show_input(method, category)
            
        self.switch_view(ResultsView, method=method, category=category, color=color, 
                         result=result, steps_=steps, iters=iters, cols=cols, dp=dp,
                         breadcrumbs=[
                             (category, back_cmd),
                             (method, back_to_input),
                             ("Results", None)
                         ])

    def run(self):
        self.root.mainloop()
