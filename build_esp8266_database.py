
from pathlib import Path
import hashlib

SOURCE = Path("database/domains.txt")
OUTPUT = Path("database/esp8266-domains.txt")

MAX_DOMAINS = 2000

if not SOURCE.exists():
    raise SystemExit("Source database not found")

domains = set()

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

# Deterministic sampling across the complete database.
selected = sorted(
    domains,
    key=lambda d: hashlib.sha256(d.encode()).hexdigest()
)[:MAX_DOMAINS]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text("\n".join(sorted(selected)) + "\n",
                  encoding="utf-8")

print("Total source domains:", len(domains))
print("ESP8266 domains:", len(selected))
print("Output bytes:", OUTPUT.stat().st_size)
