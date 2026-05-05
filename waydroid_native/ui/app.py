"""GUI giriş noktası."""

from __future__ import annotations

import sys
from typing import Sequence

from PyQt6.QtWidgets import QApplication

from waydroid_native.config import ensure_dirs
from waydroid_native.ui.main_window import MainWindow


def run_gui(argv: Sequence[str]) -> int:
    ensure_dirs()
    app = QApplication(list(argv) or sys.argv)
    app.setApplicationName("waydroid-native")
    app.setOrganizationName("waydroid-native")
    w = MainWindow()
    w.show()
    return app.exec()
