"""Generate a structural, value-free report from a LOCAL Kundencenter HAR.

Run on the account owner's machine. Never upload the original HAR. No network
access; only allowlisted Telekom HTTPS GET response structures are processed.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = "/mein-magenta-kundencenter/api/"
# Only static, non-personal words observed in public material or named by users.
# Other segment names are intentionally redacted for manual review.
STATIC_SEGMENTS = {
    "oaw", "contractdetails", "contracts", "contract", "billing", "bill",
    "bills", "invoices", "invoice", "payments", "payment", "usage", "datausage",
    "data", "datagift", "datagifts", "gifts", "account", "accounts", "customer",
    "customers", "v1", "v2", "v3", "mobile", "fixedline", "products", "product",
}
# Field names are only preserved if from this non-personal vocabulary, in
# order not to expose account identifiers or names used as dynamic JSON keys.
FIELD_KEYS = {
    "id", "contractid", "contract", "contracts", "contractdetails", "type",
    "tariff", "tariffname", "product", "products", "productname", "name",
    "description", "status", "amount", "currency", "price", "monthlyprice",
    "contractend", "cancellationdeadline", "startdate", "enddate", "date",
    "invoice", "invoices", "bill", "bills", "billdate", "invoicedate",
    "invoiceamount", "paymentstatus", "outstanding", "saldo", "balance",
    "total", "remaining", "used", "initialvolume", "remainingvolume",
    "usedvolume", "volume", "unit", "remainingseconds", "usedpercentage",
    "validity", "validuntil", "data", "items", "results", "result", "content",
    "gift", "gifts", "datagifts", "availablegifts", "available", "count",
    "giftvolume", "eligible", "success", "error", "errors", "code", "message",
}
MAX_BYTES = 25_000_000

def field_key(k):
    return k if re.sub(r"[_-]", "", k).lower() in FIELD_KEYS and len(k) <= 48 else "<field>"

def structure(value, depth=0):
    if depth >= 8:
        return "<depth-limit>"
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        # Deduplicate shapes, not account values or lengths.
        shapes = {}
        for v in value[:10]:
            shape = structure(v, depth+1)
            shapes[json.dumps(shape, sort_keys=True)] = shape
        return {"array_of": list(shapes.values())}
    if isinstance(value, dict):
        out = {}
        for key, val in list(value.items())[:100]:
            safe = field_key(key)
            shape = structure(val, depth+1)
            if safe not in out:
                out[safe] = shape
            elif out[safe] != shape:
                out[safe] = "<mixed>"
        return out
    return "<unknown>"

def summarize(har):
    reports = {}
    for entry in har.get("log", {}).get("entries", [])[:3000]:
        request = entry.get("request", {})
        response = entry.get("response", {})
        if request.get("method") != "GET":
            continue
        try:
            url = urlsplit(request.get("url", ""))
            if (url.scheme != "https" or url.hostname != "www.telekom.de"
                    or url.port not in (None, 443) or url.username or url.password
                    or not url.path.startswith(ROOT)):
                continue
        except ValueError:
            continue
        # Never include query, fragment, headers, cookies, or response values.
        segments = url.path[len(ROOT):].split("/")
        if any(s.lower() in {"login", "logout", "token", "auth", "oauth", "session", "callback"} for s in segments):
            continue
        path = ROOT + "/".join(s if s.lower() in STATIC_SEGMENTS else "<segment>" for s in segments if s)
        status = response.get("status")
        if type(status) is not int or not 100 <= status <= 599:
            continue
        content = response.get("content", {})
        body = content.get("text", "")
        shape = "<not-json>"
        try:
            if content.get("encoding") == "base64":
                body = base64.b64decode(body, validate=True).decode("utf-8")
            if isinstance(body, str) and len(body) <= 2_000_000 and "json" in content.get("mimeType", "").lower():
                shape = structure(json.loads(body))
        except (ValueError, UnicodeError):
            pass
        report = {"method": "GET", "path": path, "status": status, "response_shape": shape}
        reports[json.dumps(report, sort_keys=True)] = report
    return {"report_version": 1, "endpoints": list(reports.values())}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("har", type=Path)
    parser.add_argument("--out", type=Path, default=Path("portal-schema.json"))
    args = parser.parse_args()
    if args.har.stat().st_size > MAX_BYTES:
        parser.error("HAR too large (maximum 25 MB)")
    if args.har.resolve() == args.out.resolve() or args.out.exists():
        parser.error("Output must be a new file, not the original HAR")
    try:
        report = summarize(json.loads(args.har.read_text(encoding="utf-8")))
    except (ValueError, OSError, TypeError, AttributeError):
        parser.error("Invalid HAR. Details suppressed to protect private data")
    with args.out.open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
        out.write("\n")
    print("Structural report created. Review before sharing; NEVER share the original HAR.")

if __name__ == "__main__":
    main()
