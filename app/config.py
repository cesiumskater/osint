"""Settings. Everything comes from environment variables (see .env.example)."""
import os
from pathlib import Path

from . import __version__

DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
USER_AGENT = f"osint-workbench/{__version__}"
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]

# Optional keys. Every one is free: no payment and no card. Never add a paid service here (see PAID_APIS).
# A source whose key is missing is reported as "skipped", never as "nothing found".
KEYS = {
    "VT_API_KEY": "VirusTotal verdicts for domains, IPs and hashes",
    "ABUSEIPDB_API_KEY": "AbuseIPDB reports for IPs",
    "COURTLISTENER_TOKEN": "CourtListener federal dockets for companies",
    "SEC_USER_AGENT": "SEC EDGAR (the SEC asks callers to identify themselves, e.g. 'Name email@example.com')",
    "FIRMS_MAP_KEY": "NASA FIRMS satellite fire detections on the map",
    "GITHUB_TOKEN": "Higher GitHub rate limit (no scopes needed)",
    "NVD_API_KEY": "Higher NVD rate limit",
}


# Services that charge for API access. net.py refuses to contact them, whatever the code or settings say.
PAID_APIS = ("api.shodan.io", "haveibeenpwned.com", "api.hunter.io", "api.whoxy.com", "api.dehashed.com", "dehashed.com",
             "pcl.uscourts.gov", "pacer.uscourts.gov", "api.securitytrails.com", "api.intelx.io", "api.peopledatalabs.com",
             "api.pipl.com", "api.opensanctions.org", "api.opencorporates.com", "whois.whoisxmlapi.com", "api.domaintools.com",
             "lookups.twilio.com", "api.truecnam.net")


def is_paid(host: str) -> bool:
    return any(host == h or host.endswith("." + h) for h in PAID_APIS)


def key(name: str) -> str:
    return os.getenv(name, "").strip()


def redact(text: str) -> str:
    """Remove any configured key from text before it is stored or shown."""
    for name in KEYS:
        value = key(name)
        if value:
            text = text.replace(value, f"[{name}]")
    return text
