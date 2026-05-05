"""Waydroid kurulum modülü.

CachyOS/Arch:
  pacman -S waydroid
  (gerekirse binder_linux modülü)
  waydroid init -s VANILLA|GAPPS
  systemctl enable --now waydroid-container.service
"""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Iterator
from typing import Literal

from waydroid_native.privilege import run_privileged, run_privileged_shell
from waydroid_native.waydroid import detect


ImageVariant = Literal["VANILLA", "GAPPS"]


def is_arch_like() -> bool:
    try:
        with open("/etc/os-release") as f:
            content = f.read().lower()
        return any(k in content for k in ("id=arch", "id=cachyos", "id_like=arch"))
    except Exception:
        return False


def has_pacman() -> bool:
    return shutil.which("pacman") is not None


def install_package_arch() -> Iterator[str]:
    """pacman -S waydroid (Sync)."""
    yield "Pacman ile waydroid paketi kuruluyor..."
    run_privileged(["pacman", "-Syu", "--needed", "--noconfirm", "waydroid"])
    yield "waydroid paketi kuruldu."


def ensure_binder_module() -> Iterator[str]:
    """Binder modülü gerekiyorsa kontrol et / yüklemeyi dene."""
    if detect.is_binder_loaded():
        yield "binder/anbox-binder mevcut."
        return
    yield "binder modülü algılanamadı; modprobe deneniyor..."
    try:
        run_privileged(["modprobe", "binder_linux"])
    except subprocess.CalledProcessError:
        try:
            run_privileged(["modprobe", "anbox-binder"])
        except subprocess.CalledProcessError:
            yield (
                "UYARI: binder modülü yüklenemedi. CachyOS çekirdeğinde gömülü gelir; "
                "Arch vanilla'da `binder_linux-dkms` paketini kurmanız gerekebilir."
            )
            return
    yield "binder modülü etkin."


def waydroid_init(variant: ImageVariant = "VANILLA") -> Iterator[str]:
    """waydroid init -s VARIANT (büyük indirme)."""
    if detect.is_initialized():
        yield "Waydroid zaten init edilmiş; atlanıyor."
        return
    yield f"waydroid init -s {variant} (görüntüler indirilecek, biraz sürebilir)..."
    run_privileged(["waydroid", "init", "-s", variant])
    yield "Waydroid init tamamlandı."


def enable_container_service() -> Iterator[str]:
    yield "waydroid-container.service etkinleştiriliyor..."
    run_privileged(["systemctl", "enable", "--now", "waydroid-container.service"])
    yield "Servis çalışıyor."


def full_install(variant: ImageVariant = "VANILLA") -> Iterator[str]:
    """Uçtan uca kurulum (yield ile ilerleme mesajı)."""
    if not is_arch_like() or not has_pacman():
        yield (
            "UYARI: Arch tabanlı sistem algılanmadı. Şu an yalnızca pacman destekleniyor; "
            "lütfen waydroid'i kendi paket yöneticinizle kurun."
        )
    elif not detect.has_waydroid():
        yield from install_package_arch()
    else:
        yield "waydroid binary zaten mevcut."

    yield from ensure_binder_module()
    yield from waydroid_init(variant)
    yield from enable_container_service()
    yield "Kurulum tamamlandı. Şimdi 'doctor' (network) çalıştırılması önerilir."
