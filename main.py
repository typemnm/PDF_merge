import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from gui import guide
from gui.app import MainApp
from gui.theme import apply_theme


def resource_path(relative: str) -> str:
    """Path to a bundled file, both from source and from the PyInstaller exe."""
    base = getattr(sys, "_MEIPASS", os.path.abspath(os.path.dirname(__file__)))
    return os.path.join(base, relative)


def main():
    app = QApplication(sys.argv)
    apply_theme(app)
    app.setWindowIcon(QIcon(resource_path(os.path.join("assets", "icon.png"))))
    window = MainApp()
    window.show()
    if guide.is_first_run():
        guide.mark_seen()
        QTimer.singleShot(0, window.show_guide)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
