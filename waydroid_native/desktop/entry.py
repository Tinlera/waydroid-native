"""XDG .desktop dosyası üretimi ve yönetimi."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from waydroid_native.config import APPLICATIONS_DIR, ICONS_DIR
from waydroid_native.waydroid.apps import AndroidApp


_SAFE_RE = re.compile(r"[^A-Za-z0-9._-]")


def _safe_id(package: str) -> str:
    return _SAFE_RE.sub("-", package)


def desktop_path(package: str) -> Path:
    return APPLICATIONS_DIR / f"waydroid-native-{_safe_id(package)}.desktop"


def write_entry(
    app: AndroidApp,
    *,
    icon: Path | str | None = None,
    mode: str = "mw",
    extra_categories: str = "",
) -> Path:
    """Bir Waydroid uygulaması için .desktop dosyası üret."""
    APPLICATIONS_DIR.mkdir(parents=True, exist_ok=True)
    path = desktop_path(app.package)

    # waydroid-native binary'sinin yolu
    cmd = shutil.which("waydroid-native") or "waydroid-native"

    if isinstance(icon, Path):
        icon_field = str(icon) if icon.is_absolute() else icon.name
    else:
        icon_field = icon or "android"

    # Multi-window modunda KWin pencereyi tanıyabilsin diye StartupWMClass=Waydroid<package>
    # waydroid genelde wm_class olarak "Waydroid" + activity ismi kullanır.
    wmclass = f"waydroid.{app.package}"

    content = f"""[Desktop Entry]
Type=Application
Name={app.name}
GenericName=Android — {app.name}
Comment=Waydroid uygulamasını yerel pencere olarak çalıştırır
Exec={cmd} launch {app.package} --mode={mode}
Icon={icon_field}
Terminal=false
Categories=Android;Utility;{extra_categories}
StartupNotify=true
StartupWMClass={wmclass}
X-Waydroid-Package={app.package}
X-Waydroid-Native=true
"""
    path.write_text(content, encoding="utf-8")
    path.chmod(0o644)
    _refresh_database()
    return path


def remove_entry(package: str) -> bool:
    path = desktop_path(package)
    icon = ICONS_DIR / f"waydroid-native-{package}.png"
    removed = False
    if path.exists():
        path.unlink()
        removed = True
    if icon.exists():
        icon.unlink()
    if removed:
        _refresh_database()
    return removed


def list_entries() -> list[Path]:
    if not APPLICATIONS_DIR.is_dir():
        return []
    return sorted(APPLICATIONS_DIR.glob("waydroid-native-*.desktop"))


def list_managed_packages() -> list[str]:
    out = []
    for p in list_entries():
        try:
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith("X-Waydroid-Package="):
                    out.append(line.split("=", 1)[1].strip())
                    break
        except Exception:
            pass
    return out


def _refresh_database() -> None:
    """update-desktop-database ile menülerin yenilenmesini iste (best-effort)."""
    if not shutil.which("update-desktop-database"):
        return
    try:
        subprocess.run(
            ["update-desktop-database", str(APPLICATIONS_DIR.parent)],
            check=False, capture_output=True, timeout=10,
        )
    except Exception:
        pass
