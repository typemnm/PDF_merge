"""
Light theme for the PDF Merge GUI (Qt).

Palette and typography are inspired by the Claude Code desktop app:
cream surfaces, near-black text, and a single terracotta accent.
"""

from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette
from PySide6.QtWidgets import QApplication

# Surfaces
BG = "#FAF9F5"          # main area
SIDEBAR = "#F3F1E9"     # sidebar, preview well
CARD = "#FFFFFF"        # composer, buttons, menus
HOVER = "#ECE9DF"
SELECT = "#E4E0D3"
BORDER = "#E0DDD1"
BORDER_STRONG = "#CFCBBD"
THUMB = "#D1CEC2"
THUMB_HOVER = "#B9B6AA"

# Text
TEXT = "#141413"
MUTED = "#73726C"
DISABLED = "#B0AEA5"

# Accent and status
ACCENT = "#D97757"
ACCENT_HOVER = "#C6613F"
ACCENT_PRESSED = "#B5573A"
ACCENT_SOFT = "#F3D9CE"
ON_ACCENT = "#FFFFFF"
SUCCESS = "#3F7D3A"
ERROR = "#BF4D43"

_UI_FONTS = ("Pretendard", "Malgun Gothic", "Apple SD Gothic Neo",
             "Noto Sans CJK KR", "Noto Sans KR", "Segoe UI",
             "Adwaita Sans", "Liberation Sans")
_MONO_FONTS = ("Cascadia Mono", "Consolas", "D2Coding", "SF Mono", "Menlo",
               "DejaVu Sans Mono", "Adwaita Mono", "Liberation Mono")
_SERIF_FONTS = ("Georgia", "Cambria", "Times New Roman", "DejaVu Serif",
                "Liberation Serif")


def _first_available(candidates, fallback: QFontDatabase.SystemFont) -> str:
    available = set(QFontDatabase.families())
    for name in candidates:
        if name in available:
            return name
    return QFontDatabase.systemFont(fallback).family()


def _stylesheet(ui: str, mono: str, serif: str) -> str:
    return f"""
QWidget {{ color: {TEXT}; font-family: "{ui}"; font-size: 13px; }}
QMainWindow, QDialog, #mainArea {{ background: {BG}; }}
#sidebar {{ background: {SIDEBAR}; border-right: 1px solid {BORDER}; }}

QLabel {{ background: transparent; }}
QLabel#appTitle {{ font-family: "{serif}"; font-size: 24px; }}
QLabel#previewTitle {{ font-size: 14px; font-weight: 600; }}
QLabel[role="muted"] {{ color: {MUTED}; }}
QLabel[role="small"] {{ color: {MUTED}; font-size: 12px; }}
QLabel[role="section"] {{ color: {MUTED}; font-size: 11px; font-weight: 600; }}
QLabel#guideTitle {{ font-family: "{serif}"; font-size: 22px; }}
QLabel[role="stepTitle"] {{ font-size: 14px; font-weight: 600; }}
QLabel[role="stepNumber"] {{
    background: {ACCENT}; color: {ON_ACCENT}; border-radius: 12px;
    font-size: 12px; font-weight: 700;
}}
QLabel[role="code"] {{
    font-family: "{mono}"; background: {SIDEBAR}; border: 1px solid {BORDER};
    border-radius: 6px; padding: 5px 10px;
}}
QLabel#prompt {{
    color: {ACCENT}; font-family: "{mono}"; font-size: 20px; font-weight: 700;
}}

QPushButton {{
    background: {CARD}; border: 1px solid {BORDER_STRONG};
    border-radius: 8px; padding: 7px 14px;
}}
QPushButton:hover {{ background: {HOVER}; }}
QPushButton:pressed {{ background: {SELECT}; }}
QPushButton:disabled {{
    color: {DISABLED}; background: transparent; border-color: {BORDER};
}}
QPushButton[variant="primary"] {{
    background: {ACCENT}; color: {ON_ACCENT}; border: 1px solid {ACCENT};
    border-radius: 10px; padding: 8px 22px; font-weight: 600;
}}
QPushButton[variant="primary"]:hover {{
    background: {ACCENT_HOVER}; border-color: {ACCENT_HOVER};
}}
QPushButton[variant="primary"]:pressed {{
    background: {ACCENT_PRESSED}; border-color: {ACCENT_PRESSED};
}}
QPushButton[variant="primary"]:disabled {{
    background: {HOVER}; color: {DISABLED}; border-color: {HOVER};
}}
QPushButton[variant="ghost"] {{
    background: transparent; border: none; padding: 6px 10px; color: {MUTED};
}}
QPushButton[variant="ghost"]:hover {{ background: {HOVER}; color: {TEXT}; }}
QPushButton[variant="ghost"]:pressed {{ background: {SELECT}; }}
QPushButton[variant="ghost"]:disabled {{ color: {DISABLED}; }}
QPushButton::menu-indicator {{ image: none; width: 0; }}

QListWidget#fileList {{ background: transparent; border: none; outline: 0; }}

QFrame#previewWell {{
    background: {SIDEBAR}; border: 1px solid {BORDER}; border-radius: 14px;
}}
QFrame#previewWell[dropTarget="true"] {{
    background: {ACCENT_SOFT}; border: 2px dashed {ACCENT};
}}
QFrame#composer {{
    background: {CARD}; border: 1px solid {BORDER_STRONG}; border-radius: 16px;
}}
QFrame#composer[state="focus"] {{ border-color: {ACCENT}; }}
QFrame#composer[state="error"] {{ border-color: {ERROR}; }}
QLineEdit {{
    background: {CARD}; border: 1px solid {BORDER_STRONG}; border-radius: 8px;
    padding: 6px 8px; selection-background-color: {ACCENT_SOFT};
    selection-color: {TEXT};
}}
QLineEdit#syntaxEdit {{
    border: none; background: transparent; padding: 4px 0;
    font-family: "{mono}"; font-size: 15px;
}}

QMenu {{
    background: {CARD}; border: 1px solid {BORDER_STRONG}; padding: 6px;
}}
QMenu::item {{ padding: 6px 24px 6px 12px; border-radius: 6px; }}
QMenu::item:selected {{ background: {HOVER}; color: {TEXT}; }}
QMenu::indicator {{ width: 0; }}
QMenu::item:checked {{ color: {ACCENT_PRESSED}; font-weight: 600; }}

QProgressBar {{
    background: {HOVER}; border: none; border-radius: 2px;
    min-height: 4px; max-height: 4px;
}}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 2px; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{
    background: {THUMB}; border-radius: 3px; min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: {THUMB_HOVER}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: none; }}

QToolTip {{
    background: {TEXT}; color: {BG}; border: none; padding: 4px 8px;
}}
"""


def _palette() -> QPalette:
    palette = QPalette()
    roles = {
        QPalette.ColorRole.Window: BG,
        QPalette.ColorRole.WindowText: TEXT,
        QPalette.ColorRole.Base: CARD,
        QPalette.ColorRole.AlternateBase: SIDEBAR,
        QPalette.ColorRole.Text: TEXT,
        QPalette.ColorRole.Button: CARD,
        QPalette.ColorRole.ButtonText: TEXT,
        QPalette.ColorRole.Highlight: ACCENT,
        QPalette.ColorRole.HighlightedText: ON_ACCENT,
        QPalette.ColorRole.PlaceholderText: DISABLED,
        QPalette.ColorRole.ToolTipBase: TEXT,
        QPalette.ColorRole.ToolTipText: BG,
    }
    for role, color in roles.items():
        palette.setColor(role, QColor(color))
    return palette


def apply_theme(app: QApplication) -> dict:
    """Apply the theme to *app*. Returns the chosen font families."""
    ui = _first_available(_UI_FONTS, QFontDatabase.SystemFont.GeneralFont)
    mono = _first_available(_MONO_FONTS, QFontDatabase.SystemFont.FixedFont)
    serif = _first_available(_SERIF_FONTS, QFontDatabase.SystemFont.GeneralFont)

    app.setStyle("Fusion")
    app.setPalette(_palette())
    app.setFont(QFont(ui, 10))
    app.setStyleSheet(_stylesheet(ui, mono, serif))
    return {"ui": ui, "mono": mono, "serif": serif}
