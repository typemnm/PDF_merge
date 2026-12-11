"""
Warm dark theme for the PDF Merge GUI.

Palette and typography are inspired by the Claude Code desktop app:
warm charcoal surfaces, cream text, and a single terracotta accent.
"""

import sys
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

# Surfaces
BG = "#262624"        # window background
SUNKEN = "#1F1E1D"    # inputs, lists, preview well
SURFACE = "#30302E"   # buttons, raised controls
HOVER = "#3A3A37"
SELECT = "#42413D"
BORDER = "#3F3E3A"

# Text
TEXT = "#FAF9F5"
MUTED = "#A8A59B"
DISABLED = "#6B6962"

# Accent and status
ACCENT = "#D97757"
ACCENT_HOVER = "#E08A6D"
ACCENT_PRESSED = "#C6613F"
ON_ACCENT = "#FFFFFF"
SUCCESS = "#8FBF7F"
ERROR = "#F0857A"

_UI_FONTS = ("Pretendard", "Malgun Gothic", "Apple SD Gothic Neo",
             "Noto Sans CJK KR", "Noto Sans KR", "Segoe UI")
_MONO_FONTS = ("Cascadia Mono", "Consolas", "D2Coding", "SF Mono",
               "Menlo", "DejaVu Sans Mono")
_SERIF_FONTS = ("Georgia", "Cambria", "Times New Roman", "DejaVu Serif")


def _pick(candidates, fallback_named_font):
    available = set(tkfont.families())
    for name in candidates:
        if name in available:
            return name
    return tkfont.nametofont(fallback_named_font).actual("family")


def _enable_dark_title_bar(root):
    """Ask Windows to draw a dark title bar; no-op elsewhere."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        value = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(value), ctypes.sizeof(value)
        )
    except Exception:
        pass


def style_menu(menu: tk.Menu) -> None:
    menu.configure(
        bg=SURFACE, fg=TEXT, activebackground=SELECT, activeforeground=TEXT,
        bd=0, relief="flat",
    )


def apply_theme(root: tk.Tk) -> dict:
    """Apply the theme to *root*. Returns the chosen font families."""
    ui = _pick(_UI_FONTS, "TkDefaultFont")
    mono = _pick(_MONO_FONTS, "TkFixedFont")
    serif = _pick(_SERIF_FONTS, "TkDefaultFont")

    for named in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
        tkfont.nametofont(named).configure(family=ui, size=10)
    tkfont.nametofont("TkFixedFont").configure(family=mono, size=11)

    root.configure(bg=BG)
    _enable_dark_title_bar(root)

    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(
        ".", background=BG, foreground=TEXT, fieldbackground=SUNKEN,
        bordercolor=BORDER, lightcolor=BG, darkcolor=BG, troughcolor=SUNKEN,
        focuscolor=BG, selectbackground=SELECT, selectforeground=TEXT,
        insertcolor=TEXT,
    )

    # Labels
    style.configure("Title.TLabel", font=(serif, 18), foreground=TEXT)
    style.configure("Muted.TLabel", foreground=MUTED)
    style.configure("Prompt.TLabel", font=(mono, 13, "bold"),
                    foreground=ACCENT, background=SUNKEN)
    style.configure("Preview.TLabel", background=SUNKEN, foreground=MUTED)
    style.configure("Sunken.TFrame", background=SUNKEN)
    for name, color in (("Input", BORDER), ("InputFocus", ACCENT),
                        ("InputError", ERROR)):
        style.configure(f"{name}.TFrame", background=SUNKEN,
                        bordercolor=color, lightcolor=SUNKEN,
                        darkcolor=SUNKEN, relief="solid", borderwidth=1)

    # Buttons
    style.configure(
        "TButton", background=SURFACE, foreground=TEXT, bordercolor=BORDER,
        lightcolor=SURFACE, darkcolor=SURFACE, relief="flat",
        padding=(12, 6), focusthickness=0,
    )
    style.map(
        "TButton",
        background=[("disabled", BG), ("pressed", SELECT), ("active", HOVER)],
        lightcolor=[("disabled", BG), ("pressed", SELECT), ("active", HOVER)],
        darkcolor=[("disabled", BG), ("pressed", SELECT), ("active", HOVER)],
        foreground=[("disabled", DISABLED)],
    )
    style.configure(
        "Accent.TButton", background=ACCENT, foreground=ON_ACCENT,
        bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT,
        padding=(18, 8), font=(ui, 10, "bold"),
    )
    accent_states = [("disabled", SURFACE), ("pressed", ACCENT_PRESSED),
                     ("active", ACCENT_HOVER)]
    style.map(
        "Accent.TButton",
        background=accent_states, lightcolor=accent_states,
        darkcolor=accent_states,
        bordercolor=[("disabled", BORDER), ("pressed", ACCENT_PRESSED),
                     ("active", ACCENT_HOVER)],
        foreground=[("disabled", DISABLED)],
    )
    style.configure("Small.TButton", padding=(8, 4))

    # Cards
    style.configure("TLabelframe", background=BG, bordercolor=BORDER,
                    lightcolor=BG, darkcolor=BG, relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label", background=BG, foreground=MUTED,
                    font=(ui, 9, "bold"))

    # File list
    style.configure(
        "Treeview", background=SUNKEN, fieldbackground=SUNKEN,
        foreground=TEXT, bordercolor=BORDER, lightcolor=SUNKEN,
        darkcolor=SUNKEN, rowheight=30, borderwidth=1,
    )
    style.map("Treeview", background=[("selected", SELECT)],
              foreground=[("selected", TEXT)])
    style.configure(
        "Treeview.Heading", background=BG, foreground=MUTED, relief="flat",
        bordercolor=BORDER, lightcolor=BG, darkcolor=BG, padding=(6, 6),
        font=(ui, 9),
    )
    style.map("Treeview.Heading", background=[("active", SURFACE)])

    # Inputs
    style.configure(
        "TEntry", fieldbackground=SUNKEN, foreground=TEXT, insertcolor=TEXT,
        bordercolor=BORDER, lightcolor=SUNKEN, darkcolor=SUNKEN, padding=8,
    )
    style.map("TEntry", bordercolor=[("invalid", ERROR), ("focus", ACCENT)])
    style.configure("Prompt.TEntry", bordercolor=SUNKEN, padding=(4, 8))
    style.map("Prompt.TEntry",
              bordercolor=[("invalid", SUNKEN), ("focus", SUNKEN)])

    style.configure(
        "TCombobox", fieldbackground=SUNKEN, background=SURFACE,
        foreground=TEXT, arrowcolor=MUTED, bordercolor=BORDER,
        lightcolor=SUNKEN, darkcolor=SUNKEN, padding=6,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", SUNKEN)],
        foreground=[("readonly", TEXT)],
        selectbackground=[("readonly", SUNKEN)],
        selectforeground=[("readonly", TEXT)],
        bordercolor=[("focus", ACCENT)],
        arrowcolor=[("active", TEXT)],
    )
    root.option_add("*TCombobox*Listbox.background", SURFACE)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", SELECT)
    root.option_add("*TCombobox*Listbox.selectForeground", TEXT)
    root.option_add("*TCombobox*Listbox.borderWidth", 0)

    # Progress, scrollbars, sash
    style.configure(
        "Horizontal.TProgressbar", troughcolor=SUNKEN, background=ACCENT,
        bordercolor=SUNKEN, lightcolor=ACCENT, darkcolor=ACCENT, thickness=6,
    )
    style.configure(
        "Vertical.TScrollbar", background=SURFACE, troughcolor=SUNKEN,
        bordercolor=SUNKEN, lightcolor=SURFACE, darkcolor=SURFACE,
        arrowcolor=MUTED, relief="flat",
    )
    style.map("Vertical.TScrollbar",
              background=[("active", HOVER), ("disabled", SUNKEN)],
              lightcolor=[("active", HOVER), ("disabled", SUNKEN)],
              darkcolor=[("active", HOVER), ("disabled", SUNKEN)])
    style.configure("TPanedwindow", background=BG)
    style.configure("Sash", sashthickness=10, background=BG)

    return {"ui": ui, "mono": mono, "serif": serif}
