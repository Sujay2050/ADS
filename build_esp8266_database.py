
from pathlib import Path
import hashlib

SOURCE = Path("database/domains.txt")
OUTPUT = Path("database/esp8266-domains.txt")

MAX_DOMAINS = 2000

# Important domains to prioritize
PRIORITY_DOMAINS = {
    "doubleclick.net",
    "googleadservices.com",
    "googlesyndication.com",
    "adservice.google.com",
    "adnxs.com",
    "adsrvr.org",
    "amazon-adsystem.com",
    "app-measurement.com",
    "scorecardresearch.com",
    "outbrain.com",
    "taboola.com",
}

domains = set()

if not SOURCE.exists():
    raise SystemExit("Source database not found")

with SOURCE.open("r", encoding="utf-8", errors="ignore") as f:
    for line in f:
        domain = line.strip().lower()

        if (
            domain
            and not domain.startswith("#")
            and len(domain) <= 253
            and "." in domain
            and all(
                part and len(part) <= 63
                and all(c.isalnum() or c == "-" for c in part)
                for part in domain.split(".")
            )
        ):
            domains.add(domain)

selected = set(PRIORITY_DOMAINS)

# Add remaining domains deterministically
remaining = sorted(
    domains - selected,
    key=lambda d: hashlib.sha256(d.encode()).hexdigest()
)

selected.update(remaining[:MAX_DOMAINS - len(selected)])

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(
    "\n".join(sorted(selected)) + "\n",
    encoding="utf-8"
)

print("Source domains:", len(domains))
print("Priority domains:", len(PRIORITY_DOMAINS))
print("ESP8266 domains:", len(selected))
print("Output bytes:", OUTPUT.stat().st_size)
