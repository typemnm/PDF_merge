import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from gui.app import MainApp

def main():
    app = MainApp()
    app.mainloop()

if __name__ == "__main__":
    main()
