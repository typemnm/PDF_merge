import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from gui import guide
from gui.app import MainApp
from gui.theme import apply_theme


def main():
    app = QApplication(sys.argv)
    apply_theme(app)
    window = MainApp()
    window.show()
    if guide.is_first_run():
        guide.mark_seen()
        QTimer.singleShot(0, window.show_guide)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
