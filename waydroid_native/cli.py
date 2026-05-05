"""waydroid-native CLI."""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from waydroid_native import __version__
from waydroid_native import config as cfg
from waydroid_native.waydroid import (
    apps as wapps,
    detect,
    installer,
    launcher,
    network,
    tweaks,
)
from waydroid_native.waydroid.icons import extract_icon, fallback_icon
from waydroid_native.desktop import entry as dentry


def _print_stream(it):
    for msg in it:
        print(msg)


def cmd_install(args: argparse.Namespace) -> int:
    _print_stream(installer.full_install(variant=args.variant))
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    print("# Tanı")
    for c in network.diagnose():
        mark = "✓" if c.ok else "✗"
        print(f" {mark} {c.name}: {c.detail}")
    if args.fix:
        print("\n# Onarım")
        _print_stream(network.auto_fix())
    else:
        print("\nOnarım için: waydroid-native doctor --fix")
    return 0


def cmd_status(_: argparse.Namespace) -> int:
    s = detect.get_status()
    print(f"binary       : {s.binary_present} ({s.version or '-'})")
    print(f"binder       : {s.binder_loaded}")
    print(f"initialized  : {s.initialized}")
    print(f"image dir    : {s.image_dir_exists}")
    print(f"container    : {s.container_running}")
    print(f"session      : {s.session_running}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    apps = wapps.list_apps()
    if args.query:
        apps = wapps.search(args.query, apps)
    if not apps:
        print("Uygulama listesi alınamadı (Waydroid session'ı aktif mi?).")
        return 1
    for a in apps:
        print(f"{a.name}\t{a.package}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    """Uygulama adıyla arar, eşleşeni masaüstüne ekler."""
    config = cfg.load()
    apps = wapps.list_apps()
    if not apps:
        print("Hata: Waydroid session'ından uygulama listesi alınamadı.", file=sys.stderr)
        print("Önce 'waydroid session start' veya bir uygulamayı bir kez açın.", file=sys.stderr)
        return 1

    matches = wapps.search(args.query, apps)
    if not matches:
        print(f"'{args.query}' için eşleşme yok.", file=sys.stderr)
        return 1

    if len(matches) > 1 and not args.first:
        print("Birden fazla eşleşme:")
        for i, a in enumerate(matches, 1):
            print(f"  {i}) {a.display}")
        try:
            sel = input("Seçim numarası: ").strip()
            idx = int(sel) - 1
            chosen = matches[idx]
        except (ValueError, IndexError, EOFError, KeyboardInterrupt):
            print("İptal.", file=sys.stderr)
            return 1
    else:
        chosen = matches[0]

    icon = extract_icon(chosen.package) or fallback_icon()
    path = dentry.write_entry(chosen, icon=icon, mode=config.launcher_mode)
    print(f"Eklendi: {path}")
    print(f"Uygulama menüsünden '{chosen.name}' artık erişilebilir.")
    return 0


def cmd_remove(args: argparse.Namespace) -> int:
    if dentry.remove_entry(args.package):
        print(f"Kaldırıldı: {args.package}")
        return 0
    print(f"Bu paket için .desktop bulunamadı: {args.package}", file=sys.stderr)
    return 1


def cmd_launch(args: argparse.Namespace) -> int:
    config = cfg.load()
    mode = args.mode or config.launcher_mode
    _print_stream(launcher.launch(args.package, mode=mode))
    return 0


def cmd_tweaks(args: argparse.Namespace) -> int:
    if args.action == "apply":
        _print_stream(tweaks.apply_recommended())
    elif args.action == "ime-on":
        _print_stream(tweaks.restore_ime())
    elif args.action == "ime-off":
        _print_stream(tweaks.suppress_ime())
    elif args.action == "mw-on":
        _print_stream(tweaks.enable_multi_windows())
    elif args.action == "mw-off":
        _print_stream(tweaks.disable_multi_windows())
    elif args.action == "feed-off":
        _print_stream(tweaks.disable_feed_minus_one())
    return 0


def cmd_settings(args: argparse.Namespace) -> int:
    config = cfg.load()
    if args.show or (not args.set):
        for k, v in config.__dict__.items():
            print(f"{k} = {v}")
        return 0
    for kv in args.set:
        if "=" not in kv:
            print(f"Geçersiz: {kv} (k=v bekleniyor)", file=sys.stderr)
            return 2
        k, v = kv.split("=", 1)
        if not hasattr(config, k):
            print(f"Bilinmeyen anahtar: {k}", file=sys.stderr)
            return 2
        cur = getattr(config, k)
        if isinstance(cur, bool):
            v_cast = v.lower() in ("1", "true", "yes", "on")
        elif isinstance(cur, int):
            v_cast = int(v)
        else:
            v_cast = v
        setattr(config, k, v_cast)
    cfg.save(config)
    print("Ayarlar kaydedildi.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="waydroid-native",
        description="Waydroid uygulamalarını yerel Linux pencereleri gibi çalıştırın.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    ip = sub.add_parser("install", help="Waydroid'i kur ve init et")
    ip.add_argument("--variant", choices=["VANILLA", "GAPPS"], default="VANILLA")
    ip.set_defaults(func=cmd_install)

    dp = sub.add_parser("doctor", help="İnternet/network sorunlarını tanı/onar")
    dp.add_argument("--fix", action="store_true", help="Otomatik onarımı uygula")
    dp.set_defaults(func=cmd_doctor)

    sp = sub.add_parser("status", help="Waydroid durumunu göster")
    sp.set_defaults(func=cmd_status)

    lp = sub.add_parser("list", help="Yüklü Waydroid uygulamalarını listele")
    lp.add_argument("query", nargs="?", default="", help="Filtre")
    lp.set_defaults(func=cmd_list)

    ap = sub.add_parser("add", help="Uygulamayı masaüstü menüsüne ekle")
    ap.add_argument("query", help="Uygulama adı veya paket adı")
    ap.add_argument("--first", action="store_true", help="İlk eşleşmeyi otomatik seç")
    ap.set_defaults(func=cmd_add)

    rp = sub.add_parser("remove", help=".desktop kaydını kaldır")
    rp.add_argument("package")
    rp.set_defaults(func=cmd_remove)

    lap = sub.add_parser("launch", help="Bir uygulamayı başlat")
    lap.add_argument("package")
    lap.add_argument("--mode", choices=["mw", "cage"], default=None)
    lap.set_defaults(func=cmd_launch)

    tp = sub.add_parser("tweaks", help="Android tarafı tweaks uygula")
    tp.add_argument("action", choices=[
        "apply", "ime-on", "ime-off", "mw-on", "mw-off", "feed-off",
    ])
    tp.set_defaults(func=cmd_tweaks)

    stp = sub.add_parser("settings", help="Ayarları gör / değiştir")
    stp.add_argument("--show", action="store_true")
    stp.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    stp.set_defaults(func=cmd_settings)

    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\nİptal edildi.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"Hata: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
