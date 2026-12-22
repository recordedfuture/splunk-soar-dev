import os
from pathlib import Path

from recordedfuture.integrations.pi_testing_framework.test_bfi.base_test import BaseTest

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
# Connect and read timeout of each SOAR REST request, in seconds
SOAR_REQUEST_TIMEOUT_SECONDS = (10, 120)
# Statuses of an action run that has not ended
ACTION_RUN_ACTIVE_STATUSES = ("pending", "running")
# SHA-1 of empty content, the vault reports it for an empty file
EMPTY_FILE_SHA1 = "da39a3ee5e6b4b0d3255bfef95601890afd80709"

# IOC samples for TEST_ENV
BaseTest.set_ioc_data()
IOC_SAMPLES = BaseTest.samples

KNOWN_IP = IOC_SAMPLES.get("ip")[0]
SECOND_IP = IOC_SAMPLES.get("ip")[1]
# The domain has detection rules, the IP addresses have none
KNOWN_DOMAIN = IOC_SAMPLES.get("domain")[0]
KNOWN_HASH = IOC_SAMPLES.get("hash")[0]
KNOWN_VULNERABILITY = IOC_SAMPLES.get("vulnerability")[0]
KNOWN_URL = IOC_SAMPLES.get("url")[1]
# The same sample IP address that the gateway tests submit to Collective Insights
COLLECTIVE_INSIGHTS_IP = IOC_SAMPLES.get("ip")[-1]
# Values that Recorded Future cannot resolve, the gateway returns an empty result for them
UNKNOWN_HASH = "abc"
UNKNOWN_VULNERABILITY = "CVE-0000-00000"
KNOWN_THREAT_ACTOR = "Killnet"
KNOWN_ALERT_ID = "BawkRxK"
KNOWN_ALERT_RULE_ID = "n4mLkw"
# Fixed range with alerts of KNOWN_ALERT_RULE_ID, KNOWN_ALERT_ID is one of them
KNOWN_ALERT_TIMEFRAME = "[2026-12-18,2026-12-19]"
ALERT_STATUSES = ["New", "Pending", "Resolved", "Dismissed"]
LEAKED_CREDENTIALS_DOMAIN = "norsegods.online"
NO_INFORMATION_MESSAGE = "Recorded Future does not have any information on this indicator."

# Artifacts of the test run container, actions with one of these values run on the artifact as a user runs them in the UI
TEST_ARTIFACTS = [
    {"name": "QA IP address", "cef_field": "destinationAddress", "value": KNOWN_IP, "cef_types": ["ip"]},
    {"name": "QA domain", "cef_field": "destinationDnsDomain", "value": KNOWN_DOMAIN, "cef_types": ["domain"]},
    {"name": "QA hash", "cef_field": "fileHash", "value": KNOWN_HASH, "cef_types": ["hash", "md5"]},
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
PLAYBOOK_ALERT_PRIORITIES = ["High", "Moderate", "Informational"]
THREAT_ASSESSMENT_CONTEXTS = ["c2", "malware", "phishing"]
LINKS_SEARCH_TIMEFRAMES = ["-90d", "-30d", "-7d"]
# Sample IP address with links of each source type, no sample IP address has both
LINKS_SEARCH_SOURCE_TYPE_IPS = {"technical": SECOND_IP, "insikt": KNOWN_IP}
ANALYST_NOTE_SERIALIZATIONS = ["id", "min", "full"]
NOTES_LIMIT = 2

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
