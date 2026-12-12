
#!/usr/bin/env python3
"""Build DNS Shield database from root-level domain lists and online sources."""

from pathlib import Path
from urllib.request import Request, urlopen
import re
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "database" / "domains.txt"
SOURCES = ROOT / "sources.txt"

LOCAL_FILES = [
    "ad_websites.txt",
    "youtube-ad-domains.txt",
    "custom-ads.txt",
    "india-ads.txt",
    "custom-tracking.txt",
]

ALLOWLIST = ROOT / "allowlist.txt"

DOMAIN_RE = re.compile(
    r"(?i)(?<![a-z0-9_-])(?:\*\.)?"
    r"([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    r"(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+)"
)


def normalize_domain(value):
    value = value.strip().lower().rstrip(".")

    if value.startswith("*."):
        value = value[2:]
    if value.startswith("||"):
        value = value[2:]

    value = value.split("^", 1)[0].split("/", 1)[0]

    if len(value) > 253 or "." not in value:
        return None

    labels = value.split(".")
    if any(
        not label or len(label) > 63
        or label.startswith("-") or label.endswith("-")
        for label in labels
    ):
        return None

    if not all(re.fullmatch(r"[a-z0-9-]+", x) for x in labels):
        return None

    if value in {"localhost", "local", "localdomain"}:
        return None

    if re.fullmatch(r"[0-9.]+", value):
        return None

    return value


def extract(line):
    line = line.strip()

    if not line or line.startswith(("#", "!", ";", "[")):
        return set()

    parts = line.split()

    if len(parts) >= 2 and re.fullmatch(
        r"(?:0\.0\.0\.0|127\.0\.0\.1|::1)", parts[0]
    ):
        domain = normalize_domain(parts[1])
        return {domain} if domain else set()

    if line.lower().startswith("address=/"):
        bits = line.split("/")
        if len(bits) >= 3:
            domain = normalize_domain(bits[2])
            return {domain} if domain else set()

    if line.startswith("||"):
        domain = normalize_domain(line)
        return {domain} if domain else set()

    match = DOMAIN_RE.search(line)
    if match:
        domain = normalize_domain(match.group(1))
        return {domain} if domain else set()

    return set()


def main():
    domains = set()

    if not SOURCES.is_file():
        raise FileNotFoundError(f"Missing source file: {SOURCES}")

    urls = [
        line.strip()
        for line in SOURCES.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]

    for url in urls:
        print(f"Downloading: {url}")
        try:
            request = Request(
                url,
                headers={"User-Agent": "DNS-Shield-Dataset-Builder/1.0"},
            )
            with urlopen(request, timeout=45) as response:
                content = response.read().decode("utf-8", errors="ignore")

            before = len(domains)
            for line in content.splitlines():
                domains.update(extract(line))

            print(f"  New domains: {len(domains) - before}")

        except Exception as exc:
            print(f"WARNING: {url}: {exc}", file=sys.stderr)

    for filename in LOCAL_FILES:
        path = ROOT / filename

        if not path.is_file():
            print(f"WARNING: Missing optional file: {filename}")
            continue

        print(f"Reading: {filename}")

        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            domains.update(extract(line))

    allowed = set()

    if ALLOWLIST.is_file():
        for line in ALLOWLIST.read_text(
            encoding="utf-8", errors="ignore"
        ).splitlines():
            allowed.update(extract(line))

    filtered = {
        domain for domain in domains
        if not any(
            domain == item or domain.endswith("." + item)
            for item in allowed
        )
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)

    OUT.write_text(
        "".join(domain + "\n" for domain in sorted(filtered)),
        encoding="utf-8",
    )

    print("\n========== DNS SHIELD DATABASE ==========")
    print(f"Unique domains: {len(filtered):,}")
    print(f"Output: {OUT}")
    print(f"File size: {OUT.stat().st_size:,} bytes")
    print("==========================================")


if __name__ == "__main__":
    main()
