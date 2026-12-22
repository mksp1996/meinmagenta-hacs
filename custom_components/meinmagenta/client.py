"""Bounded read-only HTTP requests. Do not log account data or credentials."""
from __future__ import annotations

import asyncio
import json
from urllib.parse import urlparse

import aiohttp

from .const import DATAPASS_URL, LEGACY_URL, SOURCE_DATAPASS
from .datapass import parse_html, parse_legacy
from .model import Account, DataError, parse_snapshot

_MAX_SIZE = 2_000_000


class ConnectionError(Exception):
    """Data source unavailable."""


def validate_endpoint(value: str, token: str = "") -> str:
    """Bridge endpoints contain no credentials or query. Tokens need TLS."""
    parsed = urlparse(value.strip())
    if (parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username
            or parsed.password or parsed.query or parsed.fragment):
        raise ValueError("Invalid endpoint")
    # Also validates malformed ports.
    _ = parsed.port
    if token and parsed.scheme != "https":
        raise ValueError("Bearer tokens require HTTPS")
    if any(c.isspace() for c in value) or any(c in token for c in "\r\n"):
        raise ValueError("Invalid endpoint/token")
    return value.strip()


class Client:
    def __init__(self, session: aiohttp.ClientSession, source: str, label: str,
                 endpoint: str = "", token: str = ""):
        self.session = session
        self.source = source
        self.label = label
        self.endpoint = validate_endpoint(endpoint, token) if source != SOURCE_DATAPASS else ""
        self.token = token

    async def _get(self, url: str, *, bridge: bool = False) -> str:
        headers = {"Accept": "application/json" if bridge else "text/html, application/json",
                   "Accept-Language": "de-DE,de;q=0.9", "User-Agent": "MeinMagenta-HA/0.1"}
        if bridge and self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            async with self.session.get(url, headers=headers, allow_redirects=False,
                                        timeout=aiohttp.ClientTimeout(total=25)) as response:
                if response.status != 200:
                    raise ConnectionError(f"Source HTTP status {response.status}")
                result = bytearray()
                async for part in response.content.iter_chunked(64 * 1024):
                    result.extend(part)
                    if len(result) > _MAX_SIZE:
                        raise ConnectionError("Response exceeds size limit")
                return bytes(result).decode(response.charset or "utf-8", errors="replace")
        except (aiohttp.ClientError, asyncio.TimeoutError, LookupError) as err:
            raise ConnectionError("Unable to read data source") from err

    async def fetch(self) -> Account:
        if self.source == SOURCE_DATAPASS:
            try:
                return parse_html(await self._get(DATAPASS_URL), self.label)
            except (DataError, ConnectionError):
                try:
                    return parse_legacy(json.loads(await self._get(LEGACY_URL)), self.label)
                except (DataError, ConnectionError, json.JSONDecodeError):
                    raise ConnectionError("Datapass unavailable; check access from the correct SIM") from None
        try:
            return parse_snapshot(json.loads(await self._get(self.endpoint, bridge=True)))
        except json.JSONDecodeError:
            raise DataError("Bridge did not provide JSON") from None
