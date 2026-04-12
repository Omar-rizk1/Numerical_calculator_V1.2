import customtkinter as ctk
from gui import theme

class HomeView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.pack(fill="both", expand=True)
        
        # Center container
        self.center_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.center_frame.place(relx=0.5, rely=0.45, anchor="center")
        
        # Title
        title_frame = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        title_frame.pack(pady=(0, 10))
        
        ctk.CTkLabel(title_frame, text="NUMERICAL ", font=(theme.FONT_FAMILY, 56, "bold"), text_color=theme.TEXT_PRIMARY).pack(side="left")
        ctk.CTkLabel(title_frame, text="ANALYSIS", font=(theme.FONT_FAMILY, 56, "bold"), text_color=theme.CYAN).pack(side="left")
        
        # Subtitle
        ctk.CTkLabel(self.center_frame, text="WELCOME, CHOOSE YOUR METHOD", font=(theme.FONT_FAMILY, 14, "bold"), text_color=theme.TEXT_MUTED).pack(pady=(0, 40))
        
        # Cards container
        self.cards_frame = ctk.CTkFrame(self.center_frame, fg_color="transparent")
        self.cards_frame.pack()
        
        # Error Analysis card
        ea_card = ctk.CTkFrame(self.cards_frame, fg_color=theme.BG_CARD, corner_radius=12, width=320, height=280)
        ea_card.pack_propagate(False)
        ea_card.pack(side="left", padx=10)
        
        ctk.CTkLabel(ea_card, text="⚠", font=(theme.FONT_FAMILY, 60), text_color=theme.WARNING).pack(pady=(20, 10))
        ctk.CTkLabel(ea_card, text="ERROR ANALYSIS", font=(theme.FONT_FAMILY, 20, "bold"), text_color=theme.TEXT_PRIMARY).pack(pady=(0, 10))
        ctk.CTkLabel(ea_card, text="Analyze absolute/relative errors, signficant digits,\nTaylor series, and Condition Number.", 
                     font=(theme.FONT_FAMILY, 12), text_color=theme.TEXT_SECONDARY, justify="center").pack(pady=(0, 30))
        
        ctk.CTkButton(ea_card, text="SELECT", fg_color=theme.BG_PANEL, hover_color="#332B00", text_color=theme.WARNING,
                      border_width=1, border_color=theme.WARNING,
                      font=(theme.FONT_FAMILY, 14, "bold"), width=160, height=45, corner_radius=8,
                      command=self.controller.show_error_methods_menu).pack()

        # Root finding card
        rf_card = ctk.CTkFrame(self.cards_frame, fg_color=theme.BG_CARD, corner_radius=12, width=320, height=280)
        rf_card.pack_propagate(False)
        rf_card.pack(side="left", padx=10)
        
        # Heartbeat icon fake
        ctk.CTkLabel(rf_card, text="∿", font=(theme.FONT_FAMILY, 60), text_color=theme.CYAN).pack(pady=(20, 10))
        ctk.CTkLabel(rf_card, text="ROOT FINDING", font=(theme.FONT_FAMILY, 20, "bold"), text_color=theme.TEXT_PRIMARY).pack(pady=(0, 10))
        ctk.CTkLabel(rf_card, text="Solve nonlinear equations using various methods like\nBisection, Newton-Raphson, etc.", 
                     font=(theme.FONT_FAMILY, 12), text_color=theme.TEXT_SECONDARY, justify="center").pack(pady=(0, 30))
        
        ctk.CTkButton(rf_card, text="SELECT", fg_color=theme.BG_PANEL, hover_color="#003333", text_color=theme.CYAN,
                      border_width=1, border_color=theme.CYAN,
                      font=(theme.FONT_FAMILY, 14, "bold"), width=160, height=45, corner_radius=8,
                      command=self.controller.show_root_finding_menu).pack()

        # Linear systems card
        ls_card = ctk.CTkFrame(self.cards_frame, fg_color=theme.BG_CARD, corner_radius=12, width=320, height=280)
        ls_card.pack_propagate(False)
        ls_card.pack(side="left", padx=10)
        
        # Grid icon fake
        ctk.CTkLabel(ls_card, text="⊞", font=(theme.FONT_FAMILY, 60), text_color=theme.PURPLE).pack(pady=(20, 10))
        ctk.CTkLabel(ls_card, text="LINEAR SYSTEMS", font=(theme.FONT_FAMILY, 20, "bold"), text_color=theme.TEXT_PRIMARY).pack(pady=(0, 10))
        ctk.CTkLabel(ls_card, text="Solve systems of linear equations using methods like\nGauss Elimination, LU Decomposition, etc.", 
                     font=(theme.FONT_FAMILY, 12), text_color=theme.TEXT_SECONDARY, justify="center").pack(pady=(0, 30))
        
        # Button has dark bg, purple border in the screenshot
        ctk.CTkButton(ls_card, text="SELECT", fg_color=theme.BG_PANEL, hover_color="#20152b", text_color=theme.PURPLE,
                      border_width=1, border_color=theme.PURPLE,
                      font=(theme.FONT_FAMILY, 14, "bold"), width=160, height=45, corner_radius=8,
                      command=self.controller.show_linear_systems_menu).pack()
                      
        # Exit button at bottom right
        exit_btn = ctk.CTkButton(self, text="EXIT [-›", fg_color="transparent", hover_color=theme.DANGER_HOVER, text_color=theme.DANGER,
                      border_width=1, border_color=theme.DANGER, width=100, height=35, corner_radius=18,
                      command=self.controller.root.destroy)
        exit_btn.place(relx=0.95, rely=0.95, anchor="se")
