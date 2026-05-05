"""Konfigürasyon: ~/.config/waydroid-native/config.toml"""

from __future__ import annotations

import os
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

try:
    import tomli_w  # type: ignore
    _HAS_TOMLI_W = True
except ImportError:
    _HAS_TOMLI_W = False


CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "waydroid-native"
CONFIG_FILE = CONFIG_DIR / "config.toml"

DATA_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "waydroid-native"
APPLICATIONS_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "applications" / "waydroid-native"
ICONS_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "icons" / "hicolor" / "512x512" / "apps"


@dataclass
class Config:
    # "mw" = multi_windows, "cage" = izole cage/weston
    launcher_mode: str = "mw"
    # Waydroid IME'sini bastır (donanım klavyesi simülasyonu + null IME)
    suppress_ime: bool = True
    # Lawnchair / Pixel Launcher feed (-1 ekran) kapat
    disable_feed: bool = True
    # multi_windows propunu otomatik etkinleştir
    auto_enable_multi_windows: bool = True
    # Waydroid varyantı tercihi (init için)
    image_variant: str = "VANILLA"  # veya "GAPPS"
    # KWin pencere kuralı oluşturulsun mu (StartupWMClass eşleştirme)
    write_kwin_rules: bool = False


def _to_dict(cfg: Config) -> dict[str, Any]:
    return asdict(cfg)


def _from_dict(data: dict[str, Any]) -> Config:
    cfg = Config()
    for k, v in data.items():
        if hasattr(cfg, k):
            setattr(cfg, k, v)
    return cfg


def load() -> Config:
    if not CONFIG_FILE.exists():
        return Config()
    try:
        with CONFIG_FILE.open("rb") as f:
            data = tomllib.load(f)
        return _from_dict(data)
    except Exception:
        return Config()


def save(cfg: Config) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = _to_dict(cfg)
    if _HAS_TOMLI_W:
        with CONFIG_FILE.open("wb") as f:
            tomli_w.dump(data, f)
    else:
        # Basit TOML yazıcı (sadece scalar değerler)
        lines = []
        for k, v in data.items():
            if isinstance(v, bool):
                lines.append(f"{k} = {str(v).lower()}")
            elif isinstance(v, (int, float)):
                lines.append(f"{k} = {v}")
            else:
                lines.append(f'{k} = "{v}"')
        CONFIG_FILE.write_text("\n".join(lines) + "\n")


def ensure_dirs() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    APPLICATIONS_DIR.mkdir(parents=True, exist_ok=True)
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
