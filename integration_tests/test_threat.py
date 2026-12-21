from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string

from integration_tests.constants import KNOWN_DOMAIN
from integration_tests.constants import KNOWN_IP
from integration_tests.constants import KNOWN_THREAT_ACTOR
from integration_tests.constants import SECOND_IP
from integration_tests.constants import THREAT_ASSESSMENT_CONTEXTS
from integration_tests.integration_base_test import SoarIntBaseTest

THREAT_ASSESSMENT_KEYS = ["context", "verdict", "entities", "triage_riskscore"]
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


class ThreatAssessmentTest(SoarIntBaseTest):

    def test_threat_assessment(self):
        """
        Verify the threat assessment of an IP address
        """
        result = self.run_action(action="threat assessment", parameters={"threat_context": "c2", "ip": KNOWN_IP}, is_successful=True)
        assessment = self.get_first_data_item(result=result)
        self.assertCountEqual(assessment.keys(), THREAT_ASSESSMENT_KEYS)
        self.assertEqual(assessment.get("context"), "c2")
        self.assertIn("assessment", result.summary, msg=f"No assessment in the summary: {result.summary}")

    def test_threat_assessment_multiple_entities(self):
        """
        Verify the threat assessment of two IP addresses and a domain
        """
        parameters = {"threat_context": "c2", "ip": f"{KNOWN_IP},{SECOND_IP}", "domain": KNOWN_DOMAIN}
        result = self.run_action(action="threat assessment", parameters=parameters, is_successful=True)
        assessment = self.get_first_data_item(result=result)
        names = [entity.get("name") for entity in assessment.get("entities", [])]
        self.assertCountEqual(names, [KNOWN_IP, SECOND_IP, KNOWN_DOMAIN])

    def test_threat_assessment_contexts(self):
        """
        Verify the threat assessment for each threat context
        """
        for context in THREAT_ASSESSMENT_CONTEXTS:
            with self.subTest(msg=f"Verify threat assessment with context {context}"):
                result = self.run_action(
                    action="threat assessment", parameters={"threat_context": context, "ip": KNOWN_IP}, is_successful=True
                )
                assessment = self.get_first_data_item(result=result)
                self.assertEqual(assessment.get("context"), context)

    def test_threat_assessment_without_entities(self):
        """
        Verify the threat assessment without entities
        """
        result = self.run_action(action="threat assessment", parameters={"threat_context": "c2"}, is_successful=True)
        assessment = self.get_first_data_item(result=result)
        self.assertEqual(assessment.get("entities"), [])
        self.assertEqual(result.summary.get("assessment"), "No information available")

    def test_list_contexts(self):
        """
        Verify the threat assessment contexts
        """
        result = self.run_action(action="list contexts", is_successful=True)
        self.assertTrue(result.data, msg=f"No contexts returned: {result.message}")
        for context in result.data:
            with self.subTest(msg=f"Verify keys of context {context.get('context')}"):
                self.assertCountEqual(context.keys(), ["name", "context", "datagroup"])
        contexts = [context.get("context") for context in result.data]
        for context in THREAT_ASSESSMENT_CONTEXTS:
            with self.subTest(msg=f"Verify context {context} is listed"):
                self.assertIn(context, contexts)
                self.assertIn(context, result.summary.get("contexts_available_for_threat_assessment", ""))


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
