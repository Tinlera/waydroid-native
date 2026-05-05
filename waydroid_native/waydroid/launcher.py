"""Uygulama başlatma (multi_windows ve cage modları)."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from collections.abc import Iterator

from waydroid_native.waydroid import detect


def ensure_session() -> Iterator[str]:
    """Waydroid session'ını arka planda başlat."""
    if detect.session_running():
        yield "Waydroid session aktif."
        return

    if not detect.container_running():
        yield "waydroid-container.service başlatılıyor (yetki istenebilir)..."
        from waydroid_native.privilege import run_privileged
        try:
            run_privileged(["systemctl", "start", "waydroid-container.service"])
        except Exception as e:
            yield f"Container başlatılamadı: {e}"

    yield "waydroid session arka planda başlatılıyor..."
    # Session'ı arka planda başlat (tty bağlamadan)
    subprocess.Popen(
        ["waydroid", "session", "start"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        start_new_session=True,
    )
    # Hazır olana kadar bekle (max 30 sn)
    for _ in range(30):
        time.sleep(1)
        if detect.session_running():
            yield "Session hazır."
            return
    yield "UYARI: Session 30 saniye içinde hazır olmadı; yine de uygulama başlatma denenecek."


def launch_mw(package: str) -> Iterator[str]:
    """Multi-window modunda uygulamayı başlat."""
    yield from ensure_session()
    yield f"Uygulama başlatılıyor: {package}"
    r = subprocess.run(
        ["waydroid", "app", "launch", package],
        capture_output=True, text=True, check=False, timeout=20,
    )
    if r.returncode != 0:
        yield f"Hata: {(r.stdout + r.stderr).strip()}"
    else:
        yield "Başlatıldı."


def launch_cage(package: str) -> Iterator[str]:
    """Cage/Weston izole modunda uygulama başlat (deneysel).

    Cage tek pencereli compositor olduğundan, uygulama tek pencere şeklinde
    açılır. KWin altında Xwayland/Wayland penceresi olarak görünür.
    """
    cage = shutil.which("cage")
    if not cage:
        yield (
            "HATA: 'cage' kurulu değil. `pacman -S cage` ile kurun ya da "
            "ayarlardan multi_windows modunu seçin."
        )
        return

    yield from ensure_session()
    yield f"Cage içinde başlatılıyor: {package}"
    cmd = [cage, "--", "waydroid", "app", "launch", package]
    subprocess.Popen(
        cmd,
        env={**os.environ},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    yield "Cage başlatıldı."


def launch(package: str, mode: str = "mw") -> Iterator[str]:
    if mode == "cage":
        yield from launch_cage(package)
    else:
        yield from launch_mw(package)
