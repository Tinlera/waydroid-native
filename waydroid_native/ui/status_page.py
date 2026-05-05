"""Durum sayfası — Waydroid'in kurulum/çalışma durumu, hızlı eylemler."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from waydroid_native.waydroid import detect, network
from waydroid_native.ui.worker import run_in_thread


def _bool(b: bool) -> str:
    return "✓ evet" if b else "✗ hayır"


class StatusPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        v = QVBoxLayout(self)

        title = QLabel("<h2>Durum</h2>")
        v.addWidget(title)

        box = QGroupBox("Waydroid")
        form = QFormLayout(box)
        self.lbl_binary = QLabel()
        self.lbl_version = QLabel()
        self.lbl_init = QLabel()
        self.lbl_binder = QLabel()
        self.lbl_container = QLabel()
        self.lbl_session = QLabel()
        form.addRow("Binary:", self.lbl_binary)
        form.addRow("Versiyon:", self.lbl_version)
        form.addRow("Init edildi:", self.lbl_init)
        form.addRow("Binder:", self.lbl_binder)
        form.addRow("Container servisi:", self.lbl_container)
        form.addRow("Session:", self.lbl_session)
        v.addWidget(box)

        net_box = QGroupBox("Ağ Tanısı")
        nv = QVBoxLayout(net_box)
        self.net_log = QTextEdit()
        self.net_log.setReadOnly(True)
        nv.addWidget(self.net_log)
        row = QHBoxLayout()
        self.btn_diag = QPushButton("Tanıyı Çalıştır")
        self.btn_fix = QPushButton("Otomatik Onar")
        self.btn_diag.clicked.connect(self._diag)
        self.btn_fix.clicked.connect(self._fix)
        row.addWidget(self.btn_diag)
        row.addWidget(self.btn_fix)
        row.addStretch(1)
        nv.addLayout(row)
        v.addWidget(net_box, 1)

        self.refresh()

    def refresh(self) -> None:
        s = detect.get_status()
        self.lbl_binary.setText(_bool(s.binary_present))
        self.lbl_version.setText(s.version or "-")
        self.lbl_init.setText(_bool(s.initialized))
        self.lbl_binder.setText(_bool(s.binder_loaded))
        self.lbl_container.setText(_bool(s.container_running))
        self.lbl_session.setText(_bool(s.session_running))

    def _diag(self) -> None:
        self.net_log.clear()
        for c in network.diagnose():
            mark = "✓" if c.ok else "✗"
            self.net_log.append(f"{mark} {c.name}: {c.detail}")

    def _fix(self) -> None:
        self.net_log.append("---\nOnarım başlıyor...\n")
        self.btn_fix.setEnabled(False)
        thread, worker = run_in_thread(self, network.auto_fix)
        worker.message.connect(self.net_log.append)
        worker.finished.connect(self._fix_done)
        thread.start()
        self._thread = thread

    def _fix_done(self, ok: bool, err: str) -> None:
        self.btn_fix.setEnabled(True)
        if not ok:
            self.net_log.append(f"HATA: {err}")
        else:
            self.net_log.append("Onarım tamamlandı.")
            self.refresh()
