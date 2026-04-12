"""
Numerical Methods Calculator
Entry point.

Run:
    python app.py
"""
import sys

# Dependency check
try:
    import customtkinter as ctk
    import numpy          # noqa: F401
    import sympy          # noqa: F401
except ImportError as e:
    print("=" * 60)
    print("  Missing dependency:", e)
    print("  Install with:")
    print("    pip install customtkinter numpy sympy")
    print("=" * 60)
    sys.exit(1)

from gui.main_window import MainWindow

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = MainWindow()
    app.run()
