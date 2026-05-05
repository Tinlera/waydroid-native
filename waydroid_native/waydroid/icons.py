"""Uygulama ikonu çıkarma.

Stratejiler (sırayla):
1. Waydroid'in kendi sembolik ikonu (mevcutsa data dizininden).
2. APK'yı bulup `aapt`/`aapt2` ile ikon çıkar.
3. Genel fallback ikon.
"""

from __future__ import annotations

import shutil
import subprocess
import zipfile
from pathlib import Path

from waydroid_native.config import ICONS_DIR
from waydroid_native.privilege import run_privileged


WAYDROID_DATA_PATHS = [
    Path("/var/lib/waydroid/data/system_ce/0"),
    Path("/var/lib/waydroid/data/app"),
    Path("/var/lib/waydroid/data/data"),
]
WAYDROID_LAUNCHER_ICON_DIR = Path("/var/lib/waydroid/data/misc/wayland/icons")


def _find_apk(package: str) -> Path | None:
    """Verilen paket için APK yolunu bulmaya çalış (root gerektirir)."""
    try:
        r = run_privileged(
            ["sh", "-c", f"find /var/lib/waydroid/data/app -type f -name 'base.apk' -path '*{package}*' 2>/dev/null | head -1"],
            capture=True, check=False,
        )
        path = (r.stdout or "").strip()
        if path:
            return Path(path)
    except Exception:
        pass
    return None


def _aapt_icon_name(apk: Path) -> str | None:
    aapt = shutil.which("aapt2") or shutil.which("aapt")
    if not aapt:
        return None
    try:
        r = subprocess.run(
            [aapt, "dump", "badging", str(apk)],
            capture_output=True, text=True, check=False, timeout=15,
        )
        for line in r.stdout.splitlines():
            if line.startswith("application-icon"):
                # application-icon-640:'res/...png'
                if "'" in line:
                    return line.split("'")[1]
            if line.startswith("application:") and "icon='" in line:
                return line.split("icon='", 1)[1].split("'", 1)[0]
    except Exception:
        return None
    return None


def _extract_from_apk(apk: Path, icon_path: str, target: Path) -> bool:
    try:
        # APK okumak için kopyala (root path'te erişimimiz olmayabilir)
        with zipfile.ZipFile(apk) as zf:
            with zf.open(icon_path) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)
        return True
    except (PermissionError, OSError):
        # Root ile kopyala
        try:
            tmp = Path("/tmp") / f"waydroid-native-{apk.stat().st_ino}.apk"
            run_privileged(["cp", str(apk), str(tmp)])
            run_privileged(["chmod", "0644", str(tmp)])
            with zipfile.ZipFile(tmp) as zf:
                with zf.open(icon_path) as src, target.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
            tmp.unlink(missing_ok=True)
            return True
        except Exception:
            return False
    except Exception:
        return False


def extract_icon(package: str) -> Path | None:
    """İkonu çıkartıp ICONS_DIR altına kaydeder. Başarısızsa None."""
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    target = ICONS_DIR / f"waydroid-native-{package}.png"
    if target.exists():
        return target

    apk = _find_apk(package)
    if apk is None:
        return None

    icon_path = _aapt_icon_name(apk)
    if not icon_path:
        return None

    if not icon_path.lower().endswith((".png", ".webp", ".jpg")):
        # XML adaptive icon — atla
        return None

    if _extract_from_apk(apk, icon_path, target):
        return target
    return None


def fallback_icon() -> str:
    """İkon bulunamazsa kullanılacak generic isim."""
    return "android"
