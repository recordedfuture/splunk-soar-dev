from integration_tests.constants import KNOWN_DOMAIN
from integration_tests.constants import KNOWN_IP
from integration_tests.constants import SECOND_IP
from integration_tests.constants import THREAT_ASSESSMENT_CONTEXTS
from integration_tests.integration_base_test import SoarIntBaseTest

THREAT_ASSESSMENT_KEYS = ["context", "verdict", "entities", "triage_riskscore"]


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
