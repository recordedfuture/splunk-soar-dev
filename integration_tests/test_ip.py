from integration_tests.constants import KNOWN_IP
from integration_tests.constants import REPUTATION_KEYS
from integration_tests.integration_base_test import SoarIntBaseTest

INTELLIGENCE_KEYS = [
    "risk",
    "entity",
    "location",
    "intelCard",
    "mitreTags",
    "aiInsights",
    "timestamps",
    "ai_insights",
    "threatLists",
    "relatedEntities",
    "recordedfutureLinks",
]


class IpTest(SoarIntBaseTest):

    def test_ip_reputation(self):
        """
        Verify the reputation of a known IP address
        """
        result = self.run_action(action="ip reputation", parameters={"ip": KNOWN_IP}, is_successful=True)
        reputation = self.get_first_data_item(result=result)
        self.assertCountEqual(reputation.keys(), REPUTATION_KEYS)
        self.assertEqual(reputation.get("name"), KNOWN_IP)
        for key in ["riskscore", "rulecount", "maxrules"]:
            with self.subTest(msg=f"Verify {key} is a number"):
                self.assertIsInstance(reputation.get(key), int, msg=f"{key}: {reputation.get(key)}")
        self.assertEqual(result.summary.get("risk score"), reputation.get("riskscore"))
        self.assertEqual(result.summary.get("risk summary"), f"{reputation.get('rulecount')} rules triggered of {reputation.get('maxrules')}")

    def test_ip_reputation_invalid_ip(self):
        """
        Verify that ip reputation rejects an invalid IP address
        """
        result = self.run_action(action="ip reputation", parameters={"ip": "999.1.1.1"}, is_successful=False)
        self.assertIn("Parameter 'ip' failed validation", result.message)

    def test_ip_intelligence(self):
        """
        Verify the intelligence of a known IP address
        """
        result = self.run_action(action="ip intelligence", parameters={"ip": KNOWN_IP}, is_successful=True)
        intelligence = self.get_first_data_item(result=result)
        self.assertCountEqual(intelligence.keys(), INTELLIGENCE_KEYS)
        self.assertEqual(intelligence.get("entity", {}).get("name"), KNOWN_IP)
        self.assertIn("riskSummary", result.summary, msg=f"No risk summary in the summary: {result.summary}")
