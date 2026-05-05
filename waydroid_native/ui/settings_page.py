"""Ayarlar sayfası."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from waydroid_native import config as cfg


class SettingsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._cfg = cfg.load()

        v = QVBoxLayout(self)
        v.addWidget(QLabel("<h2>Ayarlar</h2>"))

        form = QFormLayout()
        self.mode = QComboBox()
        self.mode.addItem("Multi-window (önerilen)", "mw")
        self.mode.addItem("Cage / Weston (deneysel)", "cage")
        self.mode.setCurrentIndex(0 if self._cfg.launcher_mode == "mw" else 1)

        self.cb_ime = QCheckBox("Waydroid sanal klavyesini bastır (donanım klavyesi modu)")
        self.cb_ime.setChecked(self._cfg.suppress_ime)
        self.cb_feed = QCheckBox("Sol kaydırınca Discover (-1 ekran) gösterilmesin")
        self.cb_feed.setChecked(self._cfg.disable_feed)
        self.cb_mw = QCheckBox("multi_windows propunu otomatik etkinleştir")
        self.cb_mw.setChecked(self._cfg.auto_enable_multi_windows)
        self.cb_kwin = QCheckBox("KWin pencere kuralları yaz (StartupWMClass eşleme)")
        self.cb_kwin.setChecked(self._cfg.write_kwin_rules)

        self.variant = QComboBox()
        self.variant.addItems(["VANILLA", "GAPPS"])
        self.variant.setCurrentText(self._cfg.image_variant)

        form.addRow("Pencere modu:", self.mode)
        form.addRow("Image varyantı:", self.variant)
        form.addRow(self.cb_ime)
        form.addRow(self.cb_feed)
        form.addRow(self.cb_mw)
        form.addRow(self.cb_kwin)
        v.addLayout(form)

        row = QHBoxLayout()
        row.addStretch(1)
        self.btn_save = QPushButton("Kaydet")
        self.btn_save.clicked.connect(self._save)
        row.addWidget(self.btn_save)
        v.addLayout(row)
        v.addStretch(1)

    def refresh(self) -> None:
        self._cfg = cfg.load()

    def _save(self) -> None:
        self._cfg.launcher_mode = self.mode.currentData()
        self._cfg.suppress_ime = self.cb_ime.isChecked()
        self._cfg.disable_feed = self.cb_feed.isChecked()
        self._cfg.auto_enable_multi_windows = self.cb_mw.isChecked()
        self._cfg.write_kwin_rules = self.cb_kwin.isChecked()
        self._cfg.image_variant = self.variant.currentText()
        cfg.save(self._cfg)
        self.btn_save.setText("Kaydedildi ✓")
