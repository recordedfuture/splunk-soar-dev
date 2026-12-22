import unittest

from integration_tests.constants import KNOWN_URL
from integration_tests.constants import REPUTATION_KEYS
from integration_tests.integration_base_test import SoarIntBaseTest

INTELLIGENCE_KEYS = [
    "risk",
    "entity",
    "mitreTags",
    "aiInsights",
    "timestamps",
    "ai_insights",
    "relatedEntities",
    "recordedfutureLinks",
]


class UrlTest(SoarIntBaseTest):

    def test_url_reputation(self):
        """
        Verify the reputation of a known URL
        """
        result = self.run_action(action="url reputation", parameters={"url": KNOWN_URL}, is_successful=True)
        reputation = self.get_first_data_item(result=result)
        self.assertCountEqual(reputation.keys(), REPUTATION_KEYS)
        self.assertEqual(reputation.get("name"), KNOWN_URL)

    @unittest.expectedFailure
    def test_url_reputation_with_ampersand(self):
        """
        Known defect: the gateway changes "&" in the URL to "&amp;", so the app scores a different URL
        For https://recordedfuture.atlassian.net/browse/RFPD-150227
        """
        url = f"{KNOWN_URL}?b=c&d=e"
        result = self.run_action(action="url reputation", parameters={"url": url}, is_successful=True)
        reputation = self.get_first_data_item(result=result)
        self.assertEqual(reputation.get("name"), url)

    def test_url_intelligence(self):
        """
        Verify the intelligence of a known URL
        """
        result = self.run_action(action="url intelligence", parameters={"url": KNOWN_URL}, is_successful=True)
        intelligence = self.get_first_data_item(result=result)
        self.assertCountEqual(intelligence.keys(), INTELLIGENCE_KEYS)
        self.assertEqual(intelligence.get("entity", {}).get("name"), KNOWN_URL)
