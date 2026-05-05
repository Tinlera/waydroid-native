"""Kurulum sihirbazı sayfası."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from waydroid_native.waydroid import installer, tweaks
from waydroid_native.ui.worker import run_in_thread


class InstallPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        v = QVBoxLayout(self)
        v.addWidget(QLabel("<h2>Kurulum</h2>"))
        v.addWidget(QLabel(
            "Waydroid'i kurar, init eder ve önerilen tweaks'i uygular.\n"
            "İşlem sırasında yetki istenecek (pkexec)."
        ))

        row = QHBoxLayout()
        row.addWidget(QLabel("Image:"))
        self.variant = QComboBox()
        self.variant.addItems(["VANILLA", "GAPPS"])
        row.addWidget(self.variant)
        row.addStretch(1)
        self.btn_install = QPushButton("Kurulumu Başlat")
        self.btn_install.clicked.connect(self._install)
        row.addWidget(self.btn_install)
        v.addLayout(row)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        v.addWidget(self.log, 1)

        bottom = QHBoxLayout()
        self.btn_tweaks = QPushButton("Önerilen Tweaks'i Uygula")
        self.btn_tweaks.clicked.connect(self._apply_tweaks)
        bottom.addWidget(self.btn_tweaks)
        bottom.addStretch(1)
        v.addLayout(bottom)

    def _install(self) -> None:
        variant = self.variant.currentText()
        self.log.append(f"=== Kurulum başlıyor ({variant}) ===")
        self.btn_install.setEnabled(False)
        thread, worker = run_in_thread(
            self, lambda: installer.full_install(variant=variant)
        )
        worker.message.connect(self.log.append)
        worker.finished.connect(self._done_install)
        thread.start()
        self._t = thread

    def _done_install(self, ok: bool, err: str) -> None:
        self.btn_install.setEnabled(True)
        if not ok:
            self.log.append(f"HATA: {err}")
        else:
            self.log.append("Kurulum tamamlandı.\n")

    def _apply_tweaks(self) -> None:
        self.log.append("=== Tweaks uygulanıyor ===")
        self.btn_tweaks.setEnabled(False)
        thread, worker = run_in_thread(self, tweaks.apply_recommended)
        worker.message.connect(self.log.append)
        worker.finished.connect(self._done_tweaks)
        thread.start()
        self._t2 = thread

    def _done_tweaks(self, ok: bool, err: str) -> None:
        self.btn_tweaks.setEnabled(True)
        if not ok:
            self.log.append(f"HATA: {err}")
