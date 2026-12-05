# Domain Audit Toolkit

[![Tests](https://github.com/YAIZALENARDO/domain-audit-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/YAIZALENARDO/domain-audit-toolkit/actions/workflows/tests.yml)

An open-source Python tool for bulk domain validation, DNS records and HTTP reachability reports. Maintained by [YAIZALENARDO](https://github.com/YAIZALENARDO). Early-stage v0.1.0 project; no downloads or community adoption are claimed.

## Features

- Normalize domains or HTTP(S) URLs, including internationalized names
- Remove duplicates, count invalid entries, preserve input order
- Query IPv4/IPv6 addresses and optional MX records
- HTTPS-first HTTP HEAD status checks without following redirects
- Export results as CSV using up to 32 concurrent workers
- Skip HTTP requests to non-public addresses by default

## Requirements & installation

Python 3.10+.

```bash
git clone https://github.com/YAIZALENARDO/domain-audit-toolkit.git
cd domain-audit-toolkit
python -m pip install -e .
```

## Usage

Create `domains.txt` with one hostname or HTTP(S) URL per line:

```text
example.com
example.org
https://www.iana.org/domains/reserved
```

Run DNS-only checks:

```bash
domain-audit domains.txt --dns-only --output dns-report.csv
```

Run DNS plus HTTP reachability checks:

```bash
domain-audit domains.txt --workers 8 --timeout 4 --output report.csv
```

Include MX DNS records:

```bash
domain-audit domains.txt --mx --output report.csv
```

Alternatively run `python -m domain_audit domains.txt --dns-only`.

## Output columns

| Column | Description |
| --- | --- |
| domain | Normalized ASCII hostname |
| dns_status | resolved / no_addresses / failed |
| addresses | Semicolon-separated IPv4 and IPv6 addresses |
| http_status | https / http / unreachable / skipped / skipped_dns_failure / skipped_non_public_ip |
| http_code | HTTP status code if available |
| mx_status | skipped / found / none / error |
| mx_hosts | Semicolon-separated MX hostnames |

A 3xx response is reported without following the redirect, and some servers reject HEAD requests. This is an indicative point-in-time check, not a service-health guarantee.

## Testing

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs tests on Python 3.10–3.13.

## Safety and limitations

**Only check domains you own or are authorized to audit.** HTTP requests to non-global addresses are blocked by default; `--allow-private` overrides this on trusted networks. DNS rebinding can bypass simplistic prechecks, so run with minimal privileges and constrained network access when processing untrusted inputs. Timeout and thread limits help reduce unintended load.

## Roadmap

- Streaming input for very large inventories
- HTTP retry options and richer error classification
- JSON reports and progress indication
- Additional DNS record types

## Community

Contributions, tests, documentation improvements, and issue reports are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). The project is licensed under [MIT](LICENSE).
