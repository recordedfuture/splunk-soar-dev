from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string

from integration_tests.constants import KNOWN_THREAT_ACTOR
from integration_tests.integration_base_test import SoarIntBaseTest

THREAT_ACTOR_KEYS = [
    "id",
    "name",
    "alias",
    "intent",
    "location",
    "severity",
    "intelCard",
    "categories",
    "opportunity",
]


class ThreatActorTest(SoarIntBaseTest):

    def test_threat_actor_intelligence(self):
        """
        Verify the intelligence of a known threat actor
        """
        result = self.run_action(
            action="threat actor intelligence", parameters={"threat_actor": KNOWN_THREAT_ACTOR, "links": False}, is_successful=True
        )
        actor = self.get_first_data_item(result=result)
        self.assertCountEqual(actor.keys(), THREAT_ACTOR_KEYS)
        self.assertEqual(actor.get("name"), KNOWN_THREAT_ACTOR)

    def test_threat_actor_intelligence_unknown_actor(self):
        """
        Verify that threat actor intelligence fails for an unknown threat actor
        """
        self.run_action(
            action="threat actor intelligence",
            parameters={"threat_actor": f"qa-{generate_random_string()}", "links": False},
            is_successful=False,
        )

    def test_threat_map(self):
        """
        Verify the threat map
        """
        result = self.run_action(action="threat map", is_successful=True)
        threat_map = self.get_first_data_item(result=result)
        self.assertCountEqual(threat_map.keys(), ["threatActor"])
        self.assertTrue(threat_map.get("threatActor"), msg="The threat map has no threat actors")
