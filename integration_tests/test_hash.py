import unittest

from integration_tests.constants import KNOWN_HASH
from integration_tests.constants import REPUTATION_KEYS
from integration_tests.integration_base_test import SoarIntBaseTest

INTELLIGENCE_KEYS = [
    "risk",
    "entity",
    "intelCard",
    "mitreTags",
    "aiInsights",
    "timestamps",
    "ai_insights",
    "threatLists",
    "hashAlgorithm",
    "relatedEntities",
    "recordedfutureLinks",
]
# The gateway returns an empty result for this value
UNKNOWN_HASH = "abc"


class HashTest(SoarIntBaseTest):
    def test_file_reputation(self):
        """
        Verify the reputation of a known hash
        """
        result = self.run_action(action="file reputation", parameters={"hash": KNOWN_HASH}, is_successful=True)
        reputation = self.get_first_data_item(result=result)
        self.assertCountEqual(reputation.keys(), REPUTATION_KEYS)
        self.assertEqual(reputation.get("name"), KNOWN_HASH)

    def test_file_reputation_unknown_hash(self):
        """
        Verify that file reputation reports no information for an unknown hash
        """
        result = self.run_action(action="file reputation", parameters={"hash": UNKNOWN_HASH}, is_successful=True)
        reputation = self.get_first_data_item(result=result)
        self.assertEqual(reputation.get("riskscore"), 0)
        self.assertEqual(result.summary.get("riskscore"), "No information available.")

    @unittest.expectedFailure
    def test_file_reputation_unknown_hash_name(self):
        """
        Known defect: the gateway returns an empty name for a hash that Recorded Future cannot resolve, so the result does not show the hash
        For https://recordedfuture.atlassian.net/browse/RFPD-150235
        """
        result = self.run_action(action="file reputation", parameters={"hash": UNKNOWN_HASH}, is_successful=True)
        reputation = self.get_first_data_item(result=result)
        self.assertEqual(reputation.get("name"), UNKNOWN_HASH)

    def test_file_intelligence(self):
        """
        Verify the intelligence of a known hash
        """
        result = self.run_action(action="file intelligence", parameters={"hash": KNOWN_HASH}, is_successful=True)
        intelligence = self.get_first_data_item(result=result)
        self.assertCountEqual(intelligence.keys(), INTELLIGENCE_KEYS)
        self.assertEqual(intelligence.get("entity", {}).get("name"), KNOWN_HASH)
