"""Hostname normalization and deduplication."""
import ipaddress
import re
from urllib.parse import urlsplit

_LABEL = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$", re.ASCII)

def normalize_domain(value: str) -> str | None:
    item = value.strip()
    if not item or any(c.isspace() for c in item):
        return None
    try:
        parts = urlsplit(item if "://" in item else "//" + item)
        if "://" in item and parts.scheme.lower() not in ("http", "https"):
            return None
        if parts.username is not None or parts.password is not None:
            return None
        _ = parts.port
        host = parts.hostname
        if not host:
            return None
        host = host.rstrip(".").lower().encode("idna").decode("ascii")
        if len(host) > 253 or "." not in host:
            return None
        try:
            ipaddress.ip_address(host)
            return None
        except ValueError:
            pass
        labels = host.split(".")
        if any(not _LABEL.fullmatch(label) for label in labels):
            return None
        if len(labels[-1]) < 2 or labels[-1].isdigit():
            return None
        return host
    except (ValueError, UnicodeError):
        return None

def unique_domains(lines: list[str]) -> tuple[list[str], int, int]:
    seen = set()
    domains = []
    invalid = duplicate = 0
    for raw in lines:
        item = raw.strip()
        if not item or item.startswith("#"):
            continue
        domain = normalize_domain(item)
        if domain is None:
            invalid += 1
        elif domain in seen:
            duplicate += 1
        else:
            domains.append(domain)
            seen.add(domain)
    return domains, invalid, duplicate
