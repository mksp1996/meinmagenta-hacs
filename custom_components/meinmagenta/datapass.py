"""Parse the read-only Telekom data-volume page and historic JSON response."""
from __future__ import annotations

from datetime import datetime, timezone
from html.parser import HTMLParser
import re
from zoneinfo import ZoneInfo

from .model import Account, Contract, DataError

_FIELDS = {
    "remaining-volume-value", "remaining-volume-unit", "start-volume",
    "start-volume-unit", "days", "hours", "mins", "secs", "last-update",
    "pass-name", "tariff-name",
}
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class _Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, set[str]]] = []
        self.fields: dict[str, list[str]] = {}
        self.visible: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in _VOID:
            return
        attrs = dict(attrs)
        keys = set((attrs.get("class") or "").split()) & _FIELDS
        if tag == "title":
            keys.add("title")
        self.stack.append((tag, keys))

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if any(tag in {"script", "style", "noscript"} for tag, _ in self.stack):
            return
        if not data.strip():
            return
        self.visible.append(data.strip())
        for key in set().union(*(keys for _, keys in self.stack)):
            self.fields.setdefault(key, []).append(data.strip())

    def get(self, key: str) -> str:
        return " ".join(self.fields.get(key, []))


_NUMBER = r"(?:\d{1,3}(?:[.\s]\d{3})+|\d+)(?:[,.]\d+)?"
_UNITS = {"kb": 1 / 1024**2, "mb": 1 / 1024, "gb": 1, "tb": 1024,
          "kib": 1 / 1024**2, "mib": 1 / 1024, "gib": 1, "tib": 1024}
_UNIT = r"(?:KiB|MiB|GiB|TiB|KB|MB|GB|TB)"


def _decimal(value: str) -> float:
    v = re.sub(r"\s", "", value)
    if "," in v:
        v = v.replace(".", "").replace(",", ".")
    return float(v)


def _volume(value: str, unit_hint: str = "") -> float | None:
    match = re.fullmatch(rf"\s*({_NUMBER})\s*({_UNIT})?\s*", value, re.I)
    if not match:
        return None
    unit = (match.group(2) or unit_hint).lower().strip()
    if unit not in _UNITS:
        return None
    return _decimal(match.group(1)) * _UNITS[unit]


def _unit(text: str) -> str:
    match = re.search(rf"\b({_UNIT})\b", text, re.I)
    return match.group(1) if match else ""


def parse_html(html: str, label: str) -> Account:
    """Use published page classes; missing/changed data fails closed."""
    page = _Page()
    page.feed(html)
    page.close()
    remaining_text, total_text = page.get("remaining-volume-value"), page.get("start-volume")
    # Prefer unit attached to each field. Telecom historically uses GB for GiB.
    common = _unit(total_text) or _unit(page.get("start-volume-unit")) or _unit(page.get("remaining-volume-unit")) or _unit(remaining_text)
    remaining = _volume(remaining_text, _unit(page.get("remaining-volume-unit")) or common)
    total = _volume(total_text, _unit(page.get("start-volume-unit")) or common)
    visible = " ".join(page.visible)
    if total is None or remaining is None:
        # Some templates render the two quantities in one visible ratio.
        if "datenvolumen" in visible.casefold() or "data volume" in visible.casefold():
            ratio = re.search(rf"({_NUMBER})\s*({_UNIT})?\s*/\s*({_NUMBER})\s*({_UNIT})\b", visible, re.I)
            if ratio:
                remaining = _volume(ratio.group(1), ratio.group(2) or ratio.group(4))
                total = _volume(ratio.group(3), ratio.group(4))
    if total is None or remaining is None or remaining > total:
        raise DataError("No supported data allowance page (login/network, unlimited plan or changed HTML)")
    countdown = 0
    present = False
    for field, multiplier in (("days", 86400), ("hours", 3600), ("mins", 60), ("secs", 1)):
        match = re.match(r"^\s*(\d+)", page.get(field))
        if match:
            present = True
            countdown += int(match.group(1)) * multiplier
    updated = None
    match = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})\s+um\s+(\d{1,2}):(\d{2})", page.get("last-update"))
    if match:
        d, m, y, h, minute = map(int, match.groups())
        try:
            updated = datetime(y, m, d, h, minute, tzinfo=ZoneInfo("Europe/Berlin"))
        except ValueError:
            pass
    tariff = page.get("pass-name") or page.get("tariff-name")
    if not tariff:
        title = page.get("title")
        if re.search(r"MagentaMobil|MagentaZuhause", title, re.I):
            tariff = re.sub(r"^(?:Datennutzung|Data usage)\s*[-–:]\s*", "", title, flags=re.I)
    return Account((Contract("mobile", label, kind="mobile", tariff=tariff[:200] or None,
                             total_gb=total, remaining_gb=remaining,
                             remaining_seconds=countdown if present else None),),
                   datetime.now(timezone.utc), updated)


def parse_legacy(payload: dict, label: str) -> Account:
    """Compatibility only: the obsolete API may no longer be reachable."""
    if not isinstance(payload, dict):
        raise DataError("Invalid legacy response")
    total, used = payload.get("initialVolume"), payload.get("usedVolume")
    if type(total) is not int or type(used) is not int or not 0 <= used <= total <= 10**17:
        raise DataError("Invalid legacy data volumes")
    seconds = payload.get("remainingSeconds")
    if type(seconds) is not int or seconds < 0:
        seconds = None
    name = payload.get("passName")
    stamp = payload.get("usedAt")
    updated = None
    if type(stamp) is int:
        try:
            updated = datetime.fromtimestamp(stamp / 1000, tz=timezone.utc)
        except (ValueError, OverflowError, OSError):
            pass
    return Account((Contract("mobile", label, kind="mobile",
                             tariff=name[:200] if isinstance(name, str) else None,
                             total_gb=total / 1024**3, remaining_gb=(total-used) / 1024**3,
                             remaining_seconds=seconds),), datetime.now(timezone.utc), updated)
