"""Uygulama ekleme sayfası: ara, seç, masaüstüne ekle."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from waydroid_native import config as cfg
from waydroid_native.desktop import entry as dentry
from waydroid_native.waydroid import apps as wapps
from waydroid_native.waydroid.icons import extract_icon, fallback_icon
from waydroid_native.ui.worker import run_in_thread


class AddAppPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._all: list[wapps.AndroidApp] = []

        v = QVBoxLayout(self)
        v.addWidget(QLabel("<h2>Uygulamayı Masaüstüne Ekle</h2>"))
        v.addWidget(QLabel(
            "Waydroid içinde yüklü uygulamaları arayıp .desktop kısayolu oluşturur.\n"
            "Eklenen uygulama uygulama menüsünden açılabilir ve normal pencere gibi davranır."
        ))

        srow = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Uygulama adı veya paket adı...")
        self.search.textChanged.connect(self._filter)
        self.btn_refresh = QPushButton("Listeyi Yenile")
        self.btn_refresh.clicked.connect(self.refresh)
        srow.addWidget(self.search, 1)
        srow.addWidget(self.btn_refresh)
        v.addLayout(srow)

        self.list = QListWidget()
        v.addWidget(self.list, 1)

        brow = QHBoxLayout()
        self.btn_add = QPushButton("Seçileni Masaüstüne Ekle")
        self.btn_add.clicked.connect(self._add_selected)
        self.btn_remove = QPushButton("Eklenmişi Kaldır")
        self.btn_remove.clicked.connect(self._remove_selected)
        brow.addWidget(self.btn_add)
        brow.addWidget(self.btn_remove)
        brow.addStretch(1)
        v.addLayout(brow)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(120)
        v.addWidget(self.log)

    def refresh(self) -> None:
        self.log.append("Uygulama listesi yükleniyor...")
        self.btn_refresh.setEnabled(False)
        # Asenkron yükle
        thread, worker = run_in_thread(self, self._load_apps_factory)
        worker.message.connect(self.log.append)
        worker.finished.connect(self._loaded)
        thread.start()
        self._t = thread

    def _load_apps_factory(self):
        self._all = wapps.list_apps()
        if self._all:
            yield f"{len(self._all)} uygulama bulundu."
        else:
            yield "Liste boş — Waydroid session aktif mi? (waydroid session start)"

    def _loaded(self, ok: bool, err: str) -> None:
        self.btn_refresh.setEnabled(True)
        if not ok:
            self.log.append(f"HATA: {err}")
            return
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        self.list.clear()
        if not self._all:
            return
        results = wapps.search(text, self._all)
        managed = set(dentry.list_managed_packages())
        for a in results:
            mark = " ★" if a.package in managed else ""
            item = QListWidgetItem(f"{a.name}  —  {a.package}{mark}")
            item.setData(Qt.ItemDataRole.UserRole, a)
            self.list.addItem(item)

    def _add_selected(self) -> None:
        item = self.list.currentItem()
        if not item:
            QMessageBox.information(self, "Seçim yok", "Listeden bir uygulama seçin.")
            return
        app: wapps.AndroidApp = item.data(Qt.ItemDataRole.UserRole)
        c = cfg.load()
        self.log.append(f"İkon çıkarılıyor: {app.package}")
        icon = extract_icon(app.package) or fallback_icon()
        path = dentry.write_entry(app, icon=icon, mode=c.launcher_mode)
        self.log.append(f"Eklendi: {path}")
        self._filter(self.search.text())

    def _remove_selected(self) -> None:
        item = self.list.currentItem()
        if not item:
            return
        app: wapps.AndroidApp = item.data(Qt.ItemDataRole.UserRole)
        if dentry.remove_entry(app.package):
            self.log.append(f"Kaldırıldı: {app.package}")
        else:
            self.log.append(f"Kayıt yoktu: {app.package}")
        self._filter(self.search.text())
