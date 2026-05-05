"""Waydroid algılama ve durum sorgusu."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class WaydroidStatus:
    binary_present: bool
    version: str | None
    initialized: bool
    container_running: bool
    session_running: bool
    binder_loaded: bool
    image_dir_exists: bool


def has_waydroid() -> bool:
    return shutil.which("waydroid") is not None


def waydroid_version() -> str | None:
    if not has_waydroid():
        return None
    try:
        out = subprocess.run(
            ["waydroid", "--version"],
            capture_output=True, text=True, check=False, timeout=5,
        )
        return (out.stdout or out.stderr).strip() or None
    except Exception:
        return None


def is_initialized() -> bool:
    # Waydroid init sonrası /var/lib/waydroid/waydroid.cfg oluşur
    return Path("/var/lib/waydroid/waydroid.cfg").exists()


def image_dir_exists() -> bool:
    return Path("/var/lib/waydroid/images").is_dir() and any(
        Path("/var/lib/waydroid/images").iterdir()
    )


def is_binder_loaded() -> bool:
    try:
        with open("/proc/modules", "r") as f:
            data = f.read()
        if "binder_linux" in data or "ashmem_linux" in data:
            return True
    except Exception:
        pass
    # Built-in olarak çekirdekte olabilir (CachyOS)
    return Path("/dev/binder").exists() or Path("/dev/anbox-binder").exists()


def container_running() -> bool:
    try:
        r = subprocess.run(
            ["systemctl", "is-active", "waydroid-container.service"],
            capture_output=True, text=True, check=False, timeout=5,
        )
        return r.stdout.strip() == "active"
    except Exception:
        return False


def session_running() -> bool:
    if not has_waydroid():
        return False
    try:
        r = subprocess.run(
            ["waydroid", "status"],
            capture_output=True, text=True, check=False, timeout=10,
        )
        out = (r.stdout + r.stderr).lower()
        return "session:\trunning" in out or "session: running" in out or "running" in out and "session" in out
    except Exception:
        return False


def get_status() -> WaydroidStatus:
    return WaydroidStatus(
        binary_present=has_waydroid(),
        version=waydroid_version(),
        initialized=is_initialized(),
        container_running=container_running(),
        session_running=session_running(),
        binder_loaded=is_binder_loaded(),
        image_dir_exists=image_dir_exists(),
    )
