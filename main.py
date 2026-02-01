import argparse
import sys
from PySide6 import QtWidgets
from app.ui.main_window import MainWindow


def parse_args():
    parser = argparse.ArgumentParser(description="SLM + Camera Control UI")
    parser.add_argument("--mock", action="store_true", help="Run in mock mode without hardware")
    return parser.parse_args()


def main():
    args = parse_args()
    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow(mock=args.mock)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
