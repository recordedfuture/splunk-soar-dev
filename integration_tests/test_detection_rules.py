import unittest

from integration_tests.constants import EMPTY_FILE_SHA1
from integration_tests.constants import KNOWN_DOMAIN
from integration_tests.integration_base_test import SoarIntBaseTest
from integration_tests.utils import get_container_attachments
from integration_tests.utils import get_vault_document

DETECTION_RULE_KEYS = ["id", "type", "rules", "title", "created", "updated", "description"]
KNOWN_DOMAIN_ENTITY = {"entity_name": KNOWN_DOMAIN, "entity_type": "InternetDomainName"}


class DetectionRuleTest(SoarIntBaseTest):

    def search_detection_rule_files(self) -> list:
        """
        Run the detection rule search for the known domain and return the names of the rule files
        """
        result = self.run_action(action="detection rule search", parameters=KNOWN_DOMAIN_ENTITY, is_successful=True)
        detection_rules = self.get_first_data_item(result=result)
        self.assertTrue(detection_rules, msg=f"No detection rules found for {KNOWN_DOMAIN}")
        file_names = [rule.get("file_name") for detection_rule in detection_rules for rule in detection_rule.get("rules", [])]
        self.assertTrue(file_names, msg=f"No rule files in the detection rules: {detection_rules}")
        return file_names

    def get_rule_attachments(self, file_names) -> list:
        """
        Get the container attachments of the rule files
        """
        attachments = [
            attachment for attachment in get_container_attachments(container_id=self.container.id) if attachment.get("name") in file_names
        ]
        self.assertTrue(attachments, msg=f"No attachments for the rule files {file_names} in container {self.container.id}")
        return attachments

    def test_detection_rule_search(self):
        """
        Verify the detection rule search and the rule files in the container
        """
        result = self.run_action(action="detection rule search", parameters=KNOWN_DOMAIN_ENTITY, is_successful=True)
        detection_rules = self.get_first_data_item(result=result)
        self.assertTrue(detection_rules, msg=f"No detection rules found for {KNOWN_DOMAIN}")
        self.assertCountEqual(detection_rules[0].keys(), DETECTION_RULE_KEYS)
        file_names = [rule.get("file_name") for detection_rule in detection_rules for rule in detection_rule.get("rules", [])]
        attachment_names = [attachment.get("name") for attachment in self.get_rule_attachments(file_names=file_names)]
        for file_name in file_names:
            with self.subTest(msg=f"Verify rule file {file_name} is attached to the container"):
                self.assertIn(file_name, attachment_names)

    @unittest.expectedFailure
    def test_detection_rule_search_file_content(self):
        """
        Known defect: the app adds the rule file to the vault before the file is flushed, so the vault file is empty
        For https://recordedfuture.atlassian.net/browse/RFPD-150212
        """
        file_names = self.search_detection_rule_files()
        for attachment in self.get_rule_attachments(file_names=file_names):
            with self.subTest(msg=f"Verify rule file {attachment.get('name')} is not empty"):
                vault_document = get_vault_document(vault_document_id=attachment.get("vault_document"))
                self.assertNotEqual(vault_document.get("hash"), EMPTY_FILE_SHA1)
