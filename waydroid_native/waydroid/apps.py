"""`waydroid app list` çıktısı parse'i ve uygulama arama."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass


@dataclass
class AndroidApp:
    name: str
    package: str
    activity: str | None = None

    @property
    def display(self) -> str:
        return f"{self.name}  ({self.package})"


_NAME_RE = re.compile(r"^Name:\s*(.+)$", re.IGNORECASE)
_PKG_RE = re.compile(r"^packageName:\s*(\S+)", re.IGNORECASE)
_ACT_RE = re.compile(r"^Launch\s*Activity:\s*(\S+)", re.IGNORECASE)
_ALT_PKG_RE = re.compile(r"^Package:\s*(\S+)", re.IGNORECASE)


def list_apps(timeout: int = 30) -> list[AndroidApp]:
    """`waydroid app list` çıktısını parse eder. Session kapalıysa boş döner."""
    try:
        r = subprocess.run(
            ["waydroid", "app", "list"],
            capture_output=True, text=True, check=False, timeout=timeout,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []

    if r.returncode != 0:
        return []

    apps: list[AndroidApp] = []
    cur: dict[str, str] = {}

    def flush() -> None:
        if "name" in cur and "package" in cur:
            apps.append(AndroidApp(
                name=cur["name"],
                package=cur["package"],
                activity=cur.get("activity"),
            ))
        cur.clear()

    for raw in r.stdout.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if m := _NAME_RE.match(line):
            if "name" in cur:
                flush()
            cur["name"] = m.group(1).strip()
        elif m := _PKG_RE.match(line):
            cur["package"] = m.group(1).strip()
        elif m := _ALT_PKG_RE.match(line):
            cur.setdefault("package", m.group(1).strip())
        elif m := _ACT_RE.match(line):
            cur["activity"] = m.group(1).strip()
    flush()
    return apps


def search(query: str, apps: list[AndroidApp] | None = None) -> list[AndroidApp]:
    if apps is None:
        apps = list_apps()
    q = query.strip().lower()
    if not q:
        return apps
    scored: list[tuple[int, AndroidApp]] = []
    for a in apps:
        n = a.name.lower()
        p = a.package.lower()
        if n == q or p == q:
            scored.append((0, a))
        elif n.startswith(q) or p.startswith(q):
            scored.append((1, a))
        elif q in n or q in p:
            scored.append((2, a))
    scored.sort(key=lambda t: (t[0], t[1].name.lower()))
    return [a for _, a in scored]
