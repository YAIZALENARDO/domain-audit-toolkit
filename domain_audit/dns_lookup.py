"""DNS lookup helpers."""
import socket

def resolve_addresses(domain: str) -> list[str]:
    records = socket.getaddrinfo(domain, None, type=socket.SOCK_STREAM)
    return sorted({record[4][0] for record in records})

def resolve_mx(domain: str) -> list[str]:
    import dns.resolver
    answers = dns.resolver.resolve(domain, "MX", lifetime=5)
    return sorted(str(answer.exchange).rstrip(".") for answer in answers)
