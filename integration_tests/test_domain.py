from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string

from integration_tests.constants import KNOWN_DOMAIN
from integration_tests.constants import NO_INFORMATION_MESSAGE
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
    "relatedEntities",
    "recordedfutureLinks",
]


class DomainTest(SoarIntBaseTest):

    def test_domain_reputation(self):
        """
        Verify the reputation of a known domain
        """
        result = self.run_action(action="domain reputation", parameters={"domain": KNOWN_DOMAIN}, is_successful=True)
        reputation = self.get_first_data_item(result=result)
        self.assertCountEqual(reputation.keys(), REPUTATION_KEYS)
        self.assertEqual(reputation.get("name"), KNOWN_DOMAIN)

    def test_domain_intelligence(self):
        """
        Verify the intelligence of a known domain
        """
        result = self.run_action(action="domain intelligence", parameters={"domain": KNOWN_DOMAIN}, is_successful=True)
        intelligence = self.get_first_data_item(result=result)
        self.assertCountEqual(intelligence.keys(), INTELLIGENCE_KEYS)
        self.assertEqual(intelligence.get("entity", {}).get("name"), KNOWN_DOMAIN)

    def test_domain_intelligence_unknown_domain(self):
        """
        Verify that domain intelligence reports no information for an unknown domain
        """
        domain = f"qa-{generate_random_string(include_lowercase_only=True)}.com"
        result = self.run_action(action="domain intelligence", parameters={"domain": domain}, is_successful=True)
        self.assertEqual(result.message, NO_INFORMATION_MESSAGE)
        self.assertEqual(result.data, [])
