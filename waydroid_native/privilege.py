"""Yetki yükseltme yardımcısı: pkexec / sudo otomatik seçimi."""

from __future__ import annotations

import os
import shutil
import subprocess
from typing import Sequence


def is_root() -> bool:
    return os.geteuid() == 0


def detect_elevator() -> list[str] | None:
    """pkexec varsa onu, yoksa sudo'yu döner. Hiçbiri yoksa None."""
    if is_root():
        return []
    if shutil.which("pkexec"):
        return ["pkexec"]
    if shutil.which("sudo"):
        # sudo -E: ortam değişkenlerini koru (DISPLAY/WAYLAND için)
        return ["sudo", "-E"]
    return None


def run_privileged(
    cmd: Sequence[str],
    *,
    check: bool = True,
    capture: bool = False,
    text: bool = True,
) -> subprocess.CompletedProcess:
    """Komutu yetki yükselterek çalıştır."""
    elevator = detect_elevator()
    if elevator is None:
        raise RuntimeError(
            "Yetki yükseltme aracı bulunamadı (pkexec veya sudo gerekli)."
        )
    full = list(elevator) + list(cmd)
    return subprocess.run(
        full,
        check=check,
        capture_output=capture,
        text=text,
    )


def run_privileged_shell(script: str, *, check: bool = True) -> subprocess.CompletedProcess:
    """Çoklu komutu tek shell oturumunda yetkiyle çalıştır."""
    return run_privileged(["sh", "-c", script], check=check)
