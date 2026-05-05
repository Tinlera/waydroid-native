"""Giriş noktası: argümansız çağrıda GUI, --cli ile CLI çalışır."""

from __future__ import annotations

import sys


def main() -> int:
    argv = sys.argv[1:]

    # CLI alt-komut isimleri varsa CLI'ya yönlendir.
    cli_commands = {
        "install", "doctor", "add", "launch", "list", "remove",
        "settings", "tweaks", "status", "--help", "-h", "--version",
    }
    if argv and argv[0] in cli_commands:
        from waydroid_native.cli import main as cli_main
        return cli_main(argv)

    # GUI'yi açmaya çalış; PyQt6 yoksa CLI'ya düş.
    try:
        from waydroid_native.ui.app import run_gui
    except ImportError as exc:
        sys.stderr.write(
            f"GUI bağımlılıkları yüklenemedi ({exc}); CLI moduna geçiliyor.\n"
            "Yardım için: waydroid-native --help\n"
        )
        from waydroid_native.cli import main as cli_main
        return cli_main(["--help"])

    return run_gui(argv)


if __name__ == "__main__":
    raise SystemExit(main())
