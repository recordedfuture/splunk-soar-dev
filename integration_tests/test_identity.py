from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string

from integration_tests.constants import LEAKED_CREDENTIALS_DOMAIN
from integration_tests.integration_base_test import SoarIntBaseTest


class IdentityTest(SoarIntBaseTest):

    def get_detections(self, parameters) -> list:
        """
        Search leaked credentials and return the detections
        """
        result = self.run_action(action="identity leaked credentials search", parameters=parameters, is_successful=True)
        response = self.get_first_data_item(result=result)
        self.assertIn("detections", response, msg=f"No detections key in the response: {response.keys()}")
        return response.get("detections")

    def test_identity_leaked_credentials(self):
        """
        Verify the leaked credentials search for one and two domains with a limit
        """
        with self.subTest(msg=f"Verify leaked credentials search for {LEAKED_CREDENTIALS_DOMAIN}"):
            detections = self.get_detections(parameters={"domains": LEAKED_CREDENTIALS_DOMAIN, "limit": 2})
            self.assertTrue(detections, msg=f"No leaked credentials found for {LEAKED_CREDENTIALS_DOMAIN}")
            self.assertLessEqual(len(detections), 2)
        with self.subTest(msg="Verify leaked credentials search for two domains with a space after the comma"):
            unknown_domain = f"qa-{generate_random_string(include_lowercase_only=True)}.com"
            detections = self.get_detections(parameters={"domains": f"{unknown_domain}, {LEAKED_CREDENTIALS_DOMAIN}", "limit": 1})
            self.assertEqual(len(detections), 1)
            is_known_domain = str(detections[0].get("subject")).endswith(f"@{LEAKED_CREDENTIALS_DOMAIN}")
            self.assertTrue(is_known_domain, msg=f"The detection is not for {LEAKED_CREDENTIALS_DOMAIN}")
        with self.subTest(msg="Verify leaked credentials search with limit 0"):
            detections = self.get_detections(parameters={"domains": LEAKED_CREDENTIALS_DOMAIN, "limit": 0})
            self.assertEqual(detections, [])

    def test_identity_leaked_credentials_empty_domains(self):
        """
        Verify that the leaked credentials search fails for a domain list without domains
        """
        self.run_action(action="identity leaked credentials search", parameters={"domains": ","}, is_successful=False)

    def test_identity_leaked_credentials_invalid_date(self):
        """
        Verify that the leaked credentials search fails for an invalid date
        """
        parameters = {"domains": LEAKED_CREDENTIALS_DOMAIN, "created_after": "not-a-date"}
        self.run_action(action="identity leaked credentials search", parameters=parameters, is_successful=False)
