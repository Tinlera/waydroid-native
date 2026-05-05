"""Ana pencere: giriş menüsü + alt sayfalar."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from waydroid_native.ui.install_page import InstallPage
from waydroid_native.ui.add_app_page import AddAppPage
from waydroid_native.ui.settings_page import SettingsPage
from waydroid_native.ui.status_page import StatusPage


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Waydroid Native")
        self.resize(960, 640)

        central = QWidget()
        self.setCentralWidget(central)
        h = QHBoxLayout(central)

        # Sol kenar: navigasyon
        self.nav = QListWidget()
        self.nav.setFixedWidth(220)
        for label in ("Durum", "Kurulum", "Uygulama Ekle", "Ayarlar"):
            self.nav.addItem(QListWidgetItem(label))
        self.nav.setCurrentRow(0)
        self.nav.currentRowChanged.connect(self._on_nav)

        # Sağ: içerik yığını
        self.stack = QStackedWidget()
        self.status_page = StatusPage()
        self.install_page = InstallPage()
        self.add_page = AddAppPage()
        self.settings_page = SettingsPage()

        for page in (self.status_page, self.install_page, self.add_page, self.settings_page):
            self.stack.addWidget(page)

        h.addWidget(self.nav)
        h.addWidget(self.stack, 1)

    def _on_nav(self, idx: int) -> None:
        self.stack.setCurrentIndex(idx)
        # Aktif sayfa "refresh" varsa çağır
        page = self.stack.currentWidget()
        if hasattr(page, "refresh"):
            page.refresh()
