"""Waydroid network doctor — internet sorunlarını tanılayıp otomatik çözer."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass

from waydroid_native.privilege import run_privileged, run_privileged_shell


WAYDROID_IF = "waydroid0"
WAYDROID_SUBNET = "192.168.240.0/24"


@dataclass
class NetCheck:
    name: str
    ok: bool
    detail: str = ""


def _has(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def _run(cmd: list[str]) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=10)
        return r.returncode, (r.stdout + r.stderr)
    except Exception as e:
        return 1, str(e)


def check_interface() -> NetCheck:
    code, out = _run(["ip", "link", "show", WAYDROID_IF])
    return NetCheck(
        name="waydroid0 arayüzü",
        ok=(code == 0),
        detail="mevcut" if code == 0 else "yok (waydroid container çalışmıyor olabilir)",
    )


def check_ip_forward() -> NetCheck:
    try:
        with open("/proc/sys/net/ipv4/ip_forward") as f:
            v = f.read().strip()
        return NetCheck("ip_forward", v == "1", v)
    except Exception as e:
        return NetCheck("ip_forward", False, str(e))


def check_ufw() -> NetCheck | None:
    if not _has("ufw"):
        return None
    code, out = _run(["sudo", "-n", "ufw", "status"])
    if code != 0:
        return NetCheck("ufw", True, "yetki verilmedi (atlanıyor)")
    active = "Status: active" in out
    return NetCheck("ufw", not active, "aktif" if active else "kapalı")


def check_firewalld() -> NetCheck | None:
    if not _has("firewall-cmd"):
        return None
    code, out = _run(["systemctl", "is-active", "firewalld"])
    active = out.strip() == "active"
    return NetCheck("firewalld", not active, "aktif" if active else "kapalı")


def check_nft_iptables_forward() -> NetCheck:
    """waydroid0 için iptables FORWARD kuralı var mı?"""
    if not _has("iptables"):
        return NetCheck("iptables FORWARD", False, "iptables yok")
    code, out = _run(["sudo", "-n", "iptables", "-S", "FORWARD"])
    if code != 0:
        return NetCheck("iptables FORWARD", False, "yetki verilmedi (kontrol edilemedi)")
    has_rule = WAYDROID_IF in out
    return NetCheck("iptables FORWARD", has_rule, "var" if has_rule else "yok")


def diagnose() -> list[NetCheck]:
    checks: list[NetCheck] = []
    checks.append(check_interface())
    checks.append(check_ip_forward())
    for c in (check_ufw(), check_firewalld()):
        if c is not None:
            checks.append(c)
    checks.append(check_nft_iptables_forward())
    return checks


# ---- Onarım ----

def fix_ip_forward() -> Iterator[str]:
    yield "ip_forward etkinleştiriliyor..."
    run_privileged_shell(
        "sysctl -w net.ipv4.ip_forward=1 >/dev/null && "
        "echo 'net.ipv4.ip_forward=1' > /etc/sysctl.d/99-waydroid-native.conf"
    )
    yield "ip_forward kalıcı olarak açıldı."


def fix_iptables_forward() -> Iterator[str]:
    yield "iptables FORWARD/MASQUERADE kuralları yazılıyor..."
    script = f"""
        set -e
        iptables -C FORWARD -i {WAYDROID_IF} -j ACCEPT 2>/dev/null || iptables -I FORWARD -i {WAYDROID_IF} -j ACCEPT
        iptables -C FORWARD -o {WAYDROID_IF} -j ACCEPT 2>/dev/null || iptables -I FORWARD -o {WAYDROID_IF} -j ACCEPT
        iptables -t nat -C POSTROUTING -s {WAYDROID_SUBNET} -j MASQUERADE 2>/dev/null \
            || iptables -t nat -A POSTROUTING -s {WAYDROID_SUBNET} -j MASQUERADE
    """
    run_privileged_shell(script)
    yield "iptables kuralları uygulandı."


def fix_ufw() -> Iterator[str]:
    if not _has("ufw"):
        return
    yield "UFW: FORWARD politikası ALLOW + waydroid0 yönlendirme kuralı..."
    script = """
        set -e
        # /etc/default/ufw içinde DEFAULT_FORWARD_POLICY="ACCEPT"
        sed -i 's/^DEFAULT_FORWARD_POLICY=.*/DEFAULT_FORWARD_POLICY="ACCEPT"/' /etc/default/ufw || true
        ufw default allow routed || true
        ufw route allow in on waydroid0 || true
        ufw route allow out on waydroid0 || true
        ufw reload || true
    """
    run_privileged_shell(script)
    yield "UFW kuralları güncellendi."


def fix_firewalld() -> Iterator[str]:
    if not _has("firewall-cmd"):
        return
    yield "firewalld: waydroid0 trusted zone'a ekleniyor..."
    script = """
        set -e
        firewall-cmd --permanent --zone=trusted --add-interface=waydroid0 || true
        firewall-cmd --reload
    """
    run_privileged_shell(script)
    yield "firewalld güncellendi."


def fix_dns() -> Iterator[str]:
    """Waydroid içinde DNS düzeltmesi (session çalışıyorsa)."""
    yield "Waydroid içi DNS ayarları (1.1.1.1 / 8.8.8.8)..."
    try:
        subprocess.run(
            ["waydroid", "prop", "set", "persist.waydroid.fake_wifi", "1"],
            check=False, timeout=10,
        )
        # net.dns* propları sadece session açıkken etkili
        for i, dns in enumerate(["1.1.1.1", "8.8.8.8"], start=1):
            subprocess.run(
                ["waydroid", "shell", "--", "setprop", f"net.dns{i}", dns],
                check=False, timeout=10,
            )
        yield "DNS ayarlandı (session açıksa)."
    except Exception as e:
        yield f"DNS ayarı atlandı: {e}"


def auto_fix() -> Iterator[str]:
    """Tüm bilinen onarımları sırayla uygula."""
    yield "Network doctor başlıyor..."
    yield from fix_ip_forward()
    yield from fix_iptables_forward()
    yield from fix_ufw()
    yield from fix_firewalld()
    yield from fix_dns()
    yield "Network doctor tamamlandı. Test için bir uygulama açıp internet bağlantısını deneyin."
