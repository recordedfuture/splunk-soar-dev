import unittest

from integration_tests.constants import KNOWN_DOMAIN
from integration_tests.integration_base_test import SoarIntBaseTest
from integration_tests.utils import get_container_attachments

DETECTION_RULE_KEYS = ["id", "type", "rules", "title", "created", "updated", "description"]
KNOWN_DOMAIN_ENTITY = {"entity_name": KNOWN_DOMAIN, "entity_type": "InternetDomainName"}


class DetectionRuleTest(SoarIntBaseTest):

    def get_attachment_ids(self) -> set:
        """
        Get the ids of the attachments of the test container
        """
        return {attachment.get("id") for attachment in get_container_attachments(container_id=self.container.id)}

    def search_detection_rules(self) -> tuple:
        """
        Run the detection rule search for the known domain, and return the detection rules and the attachments that the search added
        """
        attachment_ids = self.get_attachment_ids()
        result = self.run_action(action="detection rule search", parameters=KNOWN_DOMAIN_ENTITY, is_successful=True)
        detection_rules = self.get_first_data_item(result=result)
        self.assertTrue(detection_rules, msg=f"No detection rules found for {KNOWN_DOMAIN}")
        new_attachments = [
            attachment
            for attachment in get_container_attachments(container_id=self.container.id)
            if attachment.get("id") not in attachment_ids
        ]
        return detection_rules, new_attachments

    def get_rule_file_names(self, detection_rules) -> list:
        """
        Get the names of the rule files of the detection rules
        """
        file_names = [rule.get("file_name") for detection_rule in detection_rules for rule in detection_rule.get("rules", [])]
        self.assertTrue(file_names, msg=f"No rule files in the detection rules of {KNOWN_DOMAIN}")
        return file_names

    def test_detection_rule_search(self):
        """
        Verify the detection rule search and the rule files that it adds to the container
        """
        detection_rules, attachments = self.search_detection_rules()
        self.assertCountEqual(detection_rules[0].keys(), DETECTION_RULE_KEYS)
        attachment_names = [attachment.get("name") for attachment in attachments]
        for file_name in self.get_rule_file_names(detection_rules=detection_rules):
            with self.subTest(msg=f"Verify rule file {file_name} is attached to the container"):
                self.assertIn(file_name, attachment_names)

    @unittest.expectedFailure
    def test_detection_rule_search_file_content(self):
        """
        Known defect: the app adds the rule file to the vault before the file is flushed, so the vault file is empty
        For https://recordedfuture.atlassian.net/browse/RFPD-150212
        """
        detection_rules, attachments = self.search_detection_rules()
        file_names = self.get_rule_file_names(detection_rules=detection_rules)
        rule_attachments = [attachment for attachment in attachments if attachment.get("name") in file_names]
        self.assertTrue(rule_attachments, msg=f"No new attachments for the rule files {file_names} in container {self.container.id}")
        for attachment in rule_attachments:
            with self.subTest(msg=f"Verify rule file {attachment.get('name')} is not empty"):
                self.verify_vault_file(attachment=attachment)
