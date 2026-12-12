#!/usr/bin/env python3
"""Download configured lists, normalize domains, apply allowlist, write sorted output."""
from pathlib import Path
from urllib.request import Request, urlopen
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "database" / "domains.txt"
SOURCES = ROOT / "sources.txt"
LOCAL_DIRS = [ROOT / "ads", ROOT / "tracking"]

DOMAIN_RE = re.compile(
    r"(?i)(?<![a-z0-9_-])(?:\*\.)?([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    r"(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+)"
)

def normalize_domain(value):
    value = value.strip().lower().rstrip(".")
    if value.startswith("*."):
        value = value[2:]
    if value.startswith("||"):
        value = value[2:]
    value = value.split("^", 1)[0].split("/", 1)[0]
    if value.startswith("."):
        value = value[1:]
    if len(value) > 253 or "." not in value:
        return None
    if any(not label or len(label) > 63 or label.startswith("-") or label.endswith("-")
           for label in value.split(".")):
        return None
    if not all(re.fullmatch(r"[a-z0-9-]+", label) for label in value.split(".")):
        return None
    # Avoid local names and IP-like entries.
    if value in {"localhost", "local", "localdomain"}:
        return None
    if re.fullmatch(r"[0-9.]+", value):
        return None
    return value

def extract(line):
    line = line.strip()
    if not line or line.startswith(("#", "!", ";", "[")):
        return set()
    # Hosts format: 0.0.0.0 domain or 127.0.0.1 domain
    parts = line.split()
    if len(parts) >= 2 and re.fullmatch(r"(?:0\.0\.0\.0|127\.0\.0\.1|::1)", parts[0]):
        d = normalize_domain(parts[1])
        return {d} if d else set()
    # dnsmasq: address=/domain/0.0.0.0
    if line.lower().startswith("address=/"):
        bits = line.split("/")
        if len(bits) >= 3:
            d = normalize_domain(bits[2])
            return {d} if d else set()
    # Adblock: ||domain.example^
    if line.startswith("||"):
        d = normalize_domain(line)
        return {d} if d else set()
    # Plain domain, or a URL containing a hostname.
    match = DOMAIN_RE.search(line)
    if match:
        d = normalize_domain(match.group(1))
        return {d} if d else set()
    return set()

def read_allowlist():
    allowed = set()
    for path in (ROOT / "allowlist").glob("*.txt"):
        for line in path.read_text(errors="ignore").splitlines():
            allowed.update(extract(line))
    return allowed

def main():
    domains = set()
    urls = [x.strip() for x in SOURCES.read_text().splitlines()
            if x.strip() and not x.lstrip().startswith("#")]
    for url in urls:
        print(f"Downloading: {url}")
        try:
            req = Request(url, headers={"User-Agent": "DNS-Shield-Dataset-Builder/1.0"})
            with urlopen(req, timeout=45) as response:
                content = response.read().decode("utf-8", errors="ignore")
            before = len(domains)
            for line in content.splitlines():
                domains.update(extract(line))
            print(f"  parsed; new domains: {len(domains) - before}")
        except Exception as exc:
            print(f"  WARNING: source failed: {exc}", file=sys.stderr)

    for folder in LOCAL_DIRS:
        for path in folder.glob("*.txt"):
            if path.name.startswith("README"):
                continue
            for line in path.read_text(errors="ignore").splitlines():
                domains.update(extract(line))

    allow = read_allowlist()
    # An allowlisted parent excludes itself and all its subdomains.
    filtered = {
        d for d in domains
        if not any(d == a or d.endswith("." + a) for a in allow)
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(d + "\n" for d in sorted(filtered)), encoding="utf-8")
    print(f"\nDone: {len(filtered):,} unique domains")
    print(f"Output: {OUT}")
    print(f"Size: {OUT.stat().st_size:,} bytes")

if __name__ == "__main__":
    main()
