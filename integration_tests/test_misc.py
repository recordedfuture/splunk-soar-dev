import unittest

from recordedfuture.integrations.pi_testing_framework.test_bfi.samples import entity_types as sample_entities

from integration_tests.constants import EMPTY_FILE_SHA1
from integration_tests.constants import KNOWN_DOMAIN
from integration_tests.constants import KNOWN_IP
from integration_tests.constants import LINKS_SEARCH_SOURCE_TYPE_IPS
from integration_tests.constants import LINKS_SEARCH_TIMEFRAMES
from integration_tests.integration_base_test import SoarIntBaseTest
from integration_tests.utils import get_container_attachments
from integration_tests.utils import get_vault_document

DETECTION_RULE_KEYS = ["id", "type", "rules", "title", "created", "updated", "description"]
KNOWN_IP_ENTITY = {"entity_name": KNOWN_IP, "entity_type": "IpAddress"}
KNOWN_DOMAIN_ENTITY = {"entity_name": KNOWN_DOMAIN, "entity_type": "InternetDomainName"}


class DetectionRuleTest(SoarIntBaseTest):
    def search_detection_rule_files(self) -> list:
        """
        Run the detection rule search for the known domain and return the names of the rule files
        """
        result = self.run_successful_action(action="detection rule search", parameters=KNOWN_DOMAIN_ENTITY)
        detection_rules = self.first_data_item(result=result)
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
        result = self.run_successful_action(action="detection rule search", parameters=KNOWN_DOMAIN_ENTITY)
        detection_rules = self.first_data_item(result=result)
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


class LinksSearchTest(SoarIntBaseTest):
    def test_links_search(self):
        """
        Verify the links search for an IP address
        """
        result = self.run_successful_action(action="links search", parameters=KNOWN_IP_ENTITY)
        links = self.first_data_item(result=result)
        self.assertCountEqual(links.keys(), ["links", "entity"])

    def test_links_search_timeframes(self):
        """
        Verify the links search for each timeframe that succeeds today
        """
        for timeframe in LINKS_SEARCH_TIMEFRAMES:
            with self.subTest(msg=f"Verify links search with timeframe {timeframe}"):
                self.run_successful_action(action="links search", parameters={**KNOWN_IP_ENTITY, "timeframe": timeframe})

    @unittest.expectedFailure
    def test_links_search_timeframe_24h(self):
        """
        Known defect: the links search fails with 400 Bad Request for the timeframe -24h from the dropdown
        For https://recordedfuture.atlassian.net/browse/RFPD-150213
        """
        self.run_successful_action(action="links search", parameters={**KNOWN_IP_ENTITY, "timeframe": "-24h"})

    def test_links_search_source_types(self):
        """
        Verify that the links search returns only links of the selected source type
        """
        for source_type, ip in LINKS_SEARCH_SOURCE_TYPE_IPS.items():
            with self.subTest(msg=f"Verify links search with source type {source_type}"):
                parameters = {"entity_name": ip, "entity_type": "IpAddress", "source_type": source_type}
                result = self.run_successful_action(action="links search", parameters=parameters)
                links = [link for type_links in self.first_data_item(result=result).get("links", {}).values() for link in type_links or []]
                self.assertTrue(links, msg=f"No {source_type} links found for {ip}")
                self.assertEqual({link.get("source") for link in links}, {source_type})


class CollectiveInsightsTest(SoarIntBaseTest):
    def test_collective_insights_submit(self):
        """
        Verify the submission of the sample IP address of pi-testing-framework to Collective Insights
        """
        parameters = {"entity_name": sample_entities["ip"], "entity_type": "ip"}
        result = self.run_successful_action(action="collective insights submit", parameters=parameters)
        submission = self.first_data_item(result=result)
        self.assertEqual(
            submission.get("result", {}).get("status"), "OK", msg=f"Collective Insights did not accept the submission: {submission}"
        )
