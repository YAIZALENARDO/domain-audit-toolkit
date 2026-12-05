"""Concurrent DNS and HTTP probes. Only audit authorized domains."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, asdict
from ipaddress import ip_address
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from .dns_lookup import resolve_addresses, resolve_mx

@dataclass
class DomainResult:
    domain: str
    dns_status: str
    addresses: str
    http_status: str
    http_code: int | None
    mx_status: str
    mx_hosts: str

    def to_dict(self):
        return asdict(self)

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def _is_public(addresses: list[str]) -> bool:
    return bool(addresses) and all(ip_address(addr).is_global for addr in addresses)

def http_check(domain: str, timeout: float = 4) -> tuple[str, int | None]:
    opener = build_opener(_NoRedirect)
    for scheme in ("https", "http"):
        request = Request(f"{scheme}://{domain}/", method="HEAD", headers={"User-Agent": "domain-audit-toolkit/0.1"})
        try:
            with opener.open(request, timeout=timeout) as response:
                return scheme, response.status
        except HTTPError as exc:
            return scheme, exc.code
        except (URLError, TimeoutError, OSError, ValueError):
            pass
    return "unreachable", None

def check_domain(domain: str, *, timeout: float = 4, include_mx: bool = False, include_http: bool = True, allow_private: bool = False) -> DomainResult:
    result = DomainResult(domain, "error", "", "skipped", None, "skipped", "")
    try:
        addresses = resolve_addresses(domain)
        result.addresses = ";".join(addresses)
        result.dns_status = "resolved" if addresses else "no_addresses"
    except OSError:
        addresses = []
        result.dns_status = "failed"
    if include_mx:
        try:
            mx = resolve_mx(domain)
            result.mx_hosts = ";".join(mx)
            result.mx_status = "found" if mx else "none"
        except Exception as exc:
            result.mx_status = "error:" + type(exc).__name__
    if include_http:
        if result.dns_status != "resolved":
            result.http_status = "skipped_dns_failure"
        elif not allow_private and not _is_public(addresses):
            result.http_status = "skipped_non_public_ip"
        else:
            result.http_status, result.http_code = http_check(domain, timeout)
    return result

def check_domains(domains: list[str], *, workers: int = 8, timeout: float = 4, include_mx: bool = False, include_http: bool = True, allow_private: bool = False) -> list[DomainResult]:
    results = [None] * len(domains)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(check_domain, domain, timeout=timeout, include_mx=include_mx, include_http=include_http, allow_private=allow_private): i for i, domain in enumerate(domains)}
        for future in as_completed(futures):
            results[futures[future]] = future.result()
    return results
