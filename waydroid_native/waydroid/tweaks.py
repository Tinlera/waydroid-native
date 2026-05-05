"""Android tarafı tweaks:
- multi_windows propu
- IME (Waydroid sanal klavye) bastırma
- Lawnchair / -1 ekran feed kapatma
"""

from __future__ import annotations

import subprocess
from collections.abc import Iterator


def _shell(args: list[str], *, check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["waydroid", "shell", "--"] + args,
        capture_output=True, text=True, check=check, timeout=15,
    )


def _prop(name: str, value: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["waydroid", "prop", "set", name, value],
        capture_output=True, text=True, check=False, timeout=10,
    )


def enable_multi_windows() -> Iterator[str]:
    yield "persist.waydroid.multi_windows=true ayarlanıyor..."
    _prop("persist.waydroid.multi_windows", "true")
    _prop("persist.waydroid.cursor_on_subsurface", "true")
    yield "Multi-window modu etkin (yeniden başlatma sonrası tam etkili)."


def disable_multi_windows() -> Iterator[str]:
    yield "Multi-window modu kapatılıyor..."
    _prop("persist.waydroid.multi_windows", "false")
    yield "Kapatıldı."


def suppress_ime() -> Iterator[str]:
    """Waydroid'in sanal klavyesini bastır.

    İki yaklaşım birlikte uygulanır:
    1. show_ime_with_hard_keyboard=0 (yazılım klavyesi gizle)
    2. Aktif IME'yi disable et (kullanıcı dilerse Settings>Languages'tan açabilir)
    """
    yield "show_ime_with_hard_keyboard=0..."
    _shell(["settings", "put", "secure", "show_ime_with_hard_keyboard", "0"])
    yield "Donanım klavyesi bağlıyken yazılım klavyesi gizlenecek."

    # Ek: hardware_keyboard_enabled propu
    _prop("persist.waydroid.hw_keyboard", "1")

    # Aktif IME'yi tespit et ve devre dışı bırak (en azından mevcut session için)
    try:
        r = _shell(["settings", "get", "secure", "default_input_method"])
        ime = (r.stdout or "").strip()
        if ime and "/" in ime:
            yield f"Aktif IME ({ime}) devre dışı bırakılıyor..."
            _shell(["ime", "disable", ime])
            yield "IME devre dışı."
    except Exception:
        pass

    yield "IME bastırma tamamlandı."


def restore_ime() -> Iterator[str]:
    yield "show_ime_with_hard_keyboard=1 (varsayılan)..."
    _shell(["settings", "put", "secure", "show_ime_with_hard_keyboard", "1"])
    _shell(["ime", "reset"])
    yield "IME varsayılana döndürüldü."


def disable_feed_minus_one() -> Iterator[str]:
    """Lawnchair / Pixel Launcher'da -1 (Discover) ekranını kapatma denemesi.

    Multi-window modunda launcher zaten görünmediği için pratikte fark etmez,
    ancak full-session açıldığında da kapalı kalsın diye:
    """
    yield "Sol tarafta -1 ekranı (feed) kapatma denemesi..."
    candidates = [
        # Lawnchair v2/v3
        "ch.deletescape.lawnchair.plah",
        "app.lawnchair",
        # Pixel Launcher (yoksa hata olur, sorun değil)
        "com.google.android.apps.nexuslauncher",
    ]
    for pkg in candidates:
        # Bu uygulamalarda 'feed_provider'/'enable_minus_one' tercihleri vardır;
        # ortak çözüm: Google App'i overlay sağlayıcı olarak kaldırma değil,
        # launcher prefs xml'i değiştirmek gerekir; vanilla Launcher3 zaten -1 ekranı sunmaz.
        _shell(["pm", "disable-user", "--user", "0", pkg])
    yield (
        "Vanilla imajda zaten -1 ekran yoktur. GAPPS imajında Pixel Launcher kullanılıyorsa, "
        "varsayılan launcher'ı 'com.android.launcher3' yapmanız önerilir."
    )


def apply_recommended() -> Iterator[str]:
    yield from enable_multi_windows()
    yield from suppress_ime()
    yield from disable_feed_minus_one()
    yield "Tüm önerilen tweaks uygulandı."
