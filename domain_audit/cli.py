"""Command line runner."""
import argparse
import csv
from pathlib import Path
from .checker import check_domains
from .validator import unique_domains

def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Audit authorized domains and export CSV.")
    p.add_argument("input", type=Path)
    p.add_argument("-o", "--output", type=Path, default=Path("report.csv"))
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--timeout", type=float, default=4)
    p.add_argument("--mx", action="store_true")
    p.add_argument("--dns-only", action="store_true")
    p.add_argument("--allow-private", action="store_true")
    args = p.parse_args(argv)
    if not 1 <= args.workers <= 32:
        p.error("--workers must be between 1 and 32")
    if not 0.5 <= args.timeout <= 30:
        p.error("--timeout must be between 0.5 and 30")
    try:
        domains, invalid, duplicates = unique_domains(args.input.read_text(encoding="utf-8-sig").splitlines())
    except (OSError, UnicodeError) as exc:
        p.error(str(exc))
    if not domains:
        p.error("no valid domains in input")
    results = check_domains(domains, workers=args.workers, timeout=args.timeout, include_mx=args.mx, include_http=not args.dns_only, allow_private=args.allow_private)
    try:
        with args.output.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(results[0].to_dict()))
            writer.writeheader()
            writer.writerows(r.to_dict() for r in results)
    except OSError as exc:
        p.error(str(exc))
    print(f"Checked {len(domains)} domains; {invalid} invalid, {duplicates} duplicate. Saved {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
