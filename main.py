"""
main.py - Entry point for TravelMate AI.

Run this file to start the application:
    python main.py

What this file does:
1. Loads environment variables from the .env file (API keys etc.)
2. Creates the Qt application object (required by PySide6)
3. Creates and shows the main window
4. Starts the event loop (keeps the window open and responsive)
"""

import sys
import os

# Load environment variables from .env file before anything else.
# python-dotenv reads key=value pairs from .env and puts them into
# os.environ so the rest of the application can access them safely.
from dotenv import load_dotenv
load_dotenv()

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from app.ui.main_window import MainWindow


def main():
    """
    Application entry point.

    QApplication must be created before any QWidget.
    sys.argv passes command-line arguments to Qt (usually just the
    script name, but Qt may use them for platform-specific options).
    """

    # Enable high-DPI scaling so the app looks sharp on 4K/HiDPI screens
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("TravelMate AI")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("TravelMate")

    # Set a clean default font for the whole application
    default_font = QFont("Segoe UI", 10)
    app.setFont(default_font)

    # Create and show the main window
    window = MainWindow()
    window.show()

    # app.exec() starts the Qt event loop.
    # It blocks here until the user closes the window,
    # then returns an exit code which we pass to sys.exit.
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
