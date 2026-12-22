import unittest

from integration_tests.constants import KNOWN_IP
from integration_tests.constants import LINKS_SEARCH_SOURCE_TYPE_IPS
from integration_tests.constants import LINKS_SEARCH_TIMEFRAMES
from integration_tests.integration_base_test import SoarIntBaseTest

KNOWN_IP_ENTITY = {"entity_name": KNOWN_IP, "entity_type": "IpAddress"}


class LinksSearchTest(SoarIntBaseTest):

    def test_links_search(self):
        """
        Verify the links search for an IP address
        """
        result = self.run_action(action="links search", parameters=KNOWN_IP_ENTITY, is_successful=True)
        links = self.get_first_data_item(result=result)
        self.assertCountEqual(links.keys(), ["links", "entity"])

    def test_links_search_timeframes(self):
        """
        Verify the links search for the timeframes -90d, -30d and -7d
        """
        for timeframe in LINKS_SEARCH_TIMEFRAMES:
            with self.subTest(msg=f"Verify links search with timeframe {timeframe}"):
                self.run_action(action="links search", parameters={**KNOWN_IP_ENTITY, "timeframe": timeframe}, is_successful=True)

    @unittest.expectedFailure
    def test_links_search_timeframe_24h(self):
        """
        Known defect: the links search fails with 400 Bad Request for the timeframe -24h from the dropdown
        For https://recordedfuture.atlassian.net/browse/RFPD-150213
        """
        self.run_action(action="links search", parameters={**KNOWN_IP_ENTITY, "timeframe": "-24h"}, is_successful=True)

    def test_links_search_source_types(self):
        """
        Verify that the links search returns only links of the selected source type
        """
        for source_type, ip in LINKS_SEARCH_SOURCE_TYPE_IPS.items():
            with self.subTest(msg=f"Verify links search with source type {source_type}"):
                parameters = {"entity_name": ip, "entity_type": "IpAddress", "source_type": source_type}
                result = self.run_action(action="links search", parameters=parameters, is_successful=True)
                links = [
                    link for type_links in self.get_first_data_item(result=result).get("links", {}).values() for link in type_links or []
                ]
                self.assertTrue(links, msg=f"No {source_type} links found for {ip}")
                self.assertEqual({link.get("source") for link in links}, {source_type})
