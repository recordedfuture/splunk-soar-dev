import os
from pathlib import Path

PHOST = os.environ.get("PHOST")
PTOK = os.environ.get("PTOK")
RF_TOKEN = os.environ.get("RF_TOKEN")
BASEURL = f"https://{PHOST}/rest"
RF_BASE_URL = "https://api.recordedfuture.com/gw/phantom"

# Off for the self-signed certificate of the test instances
VERIFY_SSL = os.environ.get("SOAR_VERIFY_SSL", "0") == "1"

ROOT = Path(__file__).parent.parent
MANIFEST_PATH = ROOT / "splunk-soar" / "recordedfuture.json"

ASSET_NAME_PREFIX = "QA asset"
CONTAINER_NAME_PREFIX = "QA Event:"
CONTAINER_DESCRIPTION = "Integration test container"
CONTAINER_TAG = "qa-it"
ACTION_TIMEOUT_SECONDS = 600
ACTION_POLL_INTERVAL_SECONDS = 2
# SHA-1 of empty content, the vault reports it for an empty file
EMPTY_FILE_SHA1 = "da39a3ee5e6b4b0d3255bfef95601890afd80709"

KNOWN_IP = "8.8.8.8"
KNOWN_DOMAIN = "google.com"
KNOWN_HASH = "f3c20ff70c1c69098bcacc8d6857d542661781851d68094d8aa9126a111ad541"
KNOWN_VULNERABILITY = "CVE-2013-2094"
KNOWN_URL = "https://www.example.com"
KNOWN_THREAT_ACTOR = "Killnet"
KNOWN_ALERT_ID = "BawkRxK"
KNOWN_ALERT_RULE_ID = "n4mLkw"
# Fixed range with alerts of KNOWN_ALERT_RULE_ID, KNOWN_ALERT_ID is one of them
KNOWN_ALERT_TIMEFRAME = "[2026-12-18,2026-12-19]"
LEAKED_CREDENTIALS_DOMAIN = "norsegods.online"
NO_INFORMATION_MESSAGE = "Recorded Future does not have any information on this indicator."

# Artifacts of the test run container, actions with one of these values run on the artifact as a user runs them in the UI
TEST_ARTIFACTS = [
    {"name": "QA IP address", "cef_field": "destinationAddress", "value": KNOWN_IP, "cef_types": ["ip"]},
    {"name": "QA domain", "cef_field": "destinationDnsDomain", "value": KNOWN_DOMAIN, "cef_types": ["domain"]},
    {"name": "QA hash", "cef_field": "fileHash", "value": KNOWN_HASH, "cef_types": ["hash", "sha256"]},
    {"name": "QA URL", "cef_field": "requestURL", "value": KNOWN_URL, "cef_types": ["url"]},
    {"name": "QA vulnerability", "cef_field": "cve", "value": KNOWN_VULNERABILITY, "cef_types": ["cve", "vulnerability"]},
    {"name": "QA leaked credentials domain", "cef_field": "destinationDnsDomain", "value": LEAKED_CREDENTIALS_DOMAIN, "cef_types": ["domain"]},
]

PLAYBOOK_ALERT_CATEGORIES = [
    "domain_abuse",
    "cyber_vulnerability",
    "code_repo_leakage",
    "malicious_sites",
    "identity_novel_exposures",
    "third_party_risk",
    "malware_report",
    "dark_web",
    "socmed_impersonation",
]
THREAT_ASSESSMENT_CONTEXTS = ["c2", "malware", "phishing"]
LINKS_SEARCH_TIMEFRAMES = ["-90d", "-30d", "-7d"]
LINKS_SEARCH_SOURCE_TYPES = ["technical", "insikt"]
ANALYST_NOTE_SERIALIZATIONS = ["id", "min", "full"]

REPUTATION_KEYS = [
    "id",
    "name",
    "type",
    "evidence",
    "maxrules",
    "risklevel",
    "riskscore",
    "rulecount",
    "description",
]
