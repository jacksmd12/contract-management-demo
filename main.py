#!/usr/bin/env python3
"""
Compass Contact Reconciler
Multiagent PDF ↔ Excel CRM comparison tool
"""
import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Compass Contact Reconciler")
    app.setOrganizationName("MultiAgent Demo")
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
