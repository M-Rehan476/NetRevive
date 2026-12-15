"""Small read-only RouterOS REST client for the first integration stage."""

from __future__ import annotations

from dataclasses import dataclass
from ipaddress import ip_address, ip_network
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import dotenv_values


class RouterError(Exception):
    """A safe-to-display router connection or response error."""


@dataclass(frozen=True)
class Settings:
    base_url: str
    username: str
    password: str
    timeout: float


def load_settings(path: Path = Path(".env")) -> Settings:
    values = dotenv_values(path)
    base_url = (values.get("ROUTEROS_BASE_URL") or "").rstrip("/")
    username = values.get("ROUTEROS_USERNAME") or ""
    password = values.get("ROUTEROS_PASSWORD") or ""
    if not base_url or not username or not password:
        raise RouterError("RouterOS settings are missing from the local .env file")

    parsed = urlparse(base_url)
    if parsed.path != "/rest" or parsed.username or parsed.password:
        raise RouterError("ROUTEROS_BASE_URL must end in /rest and contain no credentials")
    if parsed.scheme == "http":
        try:
            management_ip = ip_address(parsed.hostname or "")
        except ValueError as exc:
            raise RouterError("HTTP REST requires the isolated management IP") from exc
        if management_ip not in ip_network("192.168.56.0/24"):
            raise RouterError("HTTP REST is allowed only on the lab host-only subnet")
    elif parsed.scheme != "https":
        raise RouterError("RouterOS REST URL must use HTTP or HTTPS")

    try:
        timeout = float(values.get("ROUTEROS_TIMEOUT") or "5")
    except ValueError as exc:
        raise RouterError("ROUTEROS_TIMEOUT must be a number") from exc
    if not 0 < timeout <= 30:
        raise RouterError("ROUTEROS_TIMEOUT must be between 0 and 30 seconds")
    return Settings(base_url, username, password, timeout)


class RouterOSClient:
    """Fetch fixed monitoring menus; no arbitrary commands or writes."""

    PATHS = {
        "identity": "system/identity",
        "resource": "system/resource",
        "interfaces": "interface",
        "addresses": "ip/address",
        "dhcp_servers": "ip/dhcp-server",
        "dhcp_networks": "ip/dhcp-server/network",
        "dhcp_leases": "ip/dhcp-server/lease",
        "dns": "ip/dns",
        "nat": "ip/firewall/nat",
        "routes": "ip/route",
    }

    def __init__(self, settings: Settings, session: requests.Session | None = None):
        self.settings = settings
        self.session = session or requests.Session()
        self.session.auth = (settings.username, settings.password)

    def read(self, name: str):
        if name not in self.PATHS:
            raise ValueError(f"Unsupported RouterOS read: {name}")
        url = f"{self.settings.base_url}/{self.PATHS[name]}"
        try:
            response = self.session.get(url, timeout=self.settings.timeout)
            response.raise_for_status()
            return response.json()
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            raise RouterError(f"RouterOS returned HTTP {status} for {name}") from None
        except ValueError:
            raise RouterError(f"RouterOS returned invalid JSON for {name}") from None
        except requests.RequestException as exc:
            raise RouterError(f"RouterOS connection failed for {name}: {type(exc).__name__}") from None

    def snapshot(self) -> dict:
        return {name: self.read(name) for name in self.PATHS}
