from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string

from integration_tests.constants import PLAYBOOK_ALERT_CATEGORIES
from integration_tests.constants import PLAYBOOK_ALERT_PRIORITIES
from integration_tests.integration_base_test import SoarIntBaseTest

SEARCH_KEYS = [
    "title",
    "status",
    "created",
    "updated",
    "category",
    "owner_id",
    "priority",
    "owner_name",
    "actions_taken",
    "organisation_id",
    "organisation_name",
    "playbook_alert_id",
    "owner_organisation_details",
]
DETAILS_KEYS = [
    "images",
    "category",
    "panel_log",
    "panel_log_v2",
    "panel_status",
    "playbook_alert_id",
    "panel_evidence_dns",
    "panel_evidence_whois",
    "panel_evidence_summary",
]
CATEGORY_DETAILS_KEYS = {
    "malicious_sites": ["panel_triage"],
    "dark_web": ["panel_triage", "panel_cached_content"],
}


class PlaybookAlertTest(SoarIntBaseTest):

    def search_playbook_alerts(self, parameters) -> list:
        """
        Search playbook alerts and return the found alerts
        """
        result = self.run_action(action="playbook alerts search", parameters=parameters, is_successful=True)
        alerts = self.get_first_data_item(result=result)
        self.assertTrue(alerts, msg=f"No playbook alerts found for {parameters}")
        return alerts

    def get_playbook_alert_priority(self, alert_id) -> str:
        """
        Get the priority of a playbook alert from its details
        """
        result = self.run_action(action="playbook alert details", parameters={"alert_id": alert_id}, is_successful=True)
        return self.get_first_data_item(result=result).get("panel_status", {}).get("priority")

    def test_playbook_alerts_search(self):
        """
        Verify the playbook alerts search without filters
        """
        alerts = self.search_playbook_alerts(parameters={})
        self.assertCountEqual(alerts[0].keys(), SEARCH_KEYS)

    def test_playbook_alerts_search_by_category(self):
        """
        Verify the playbook alerts search for each category
        """
        for category in PLAYBOOK_ALERT_CATEGORIES:
            with self.subTest(msg=f"Verify playbook alerts search for category {category}"):
                alerts = self.search_playbook_alerts(parameters={"category": category})
                self.assertEqual({alert.get("category") for alert in alerts}, {category})

    def test_playbook_alerts_search_by_status(self):
        """
        Verify the playbook alerts search for status In Progress
        """
        alerts = self.search_playbook_alerts(parameters={"status": "In Progress"})
        self.assertEqual({alert.get("status") for alert in alerts}, {"InProgress"})

    def test_playbook_alerts_search_unknown_category(self):
        """
        Verify that the playbook alerts search fails for an unknown category
        """
        self.run_action(action="playbook alerts search", parameters={"category": f"qa_{generate_random_string()}"}, is_successful=False)

    def test_playbook_alerts_search_invalid_from_date(self):
        """
        Verify that the playbook alerts search fails for an invalid date
        """
        self.run_action(action="playbook alerts search", parameters={"from_date": "not-a-date"}, is_successful=False)

    def test_playbook_alert_details(self):
        """
        Verify the playbook alert details for each category
        """
        for category in PLAYBOOK_ALERT_CATEGORIES:
            with self.subTest(msg=f"Verify playbook alert details for category {category}"):
                alert_id = self.search_playbook_alerts(parameters={"category": category})[0].get("playbook_alert_id")
                result = self.run_action(action="playbook alert details", parameters={"alert_id": alert_id}, is_successful=True)
                details = self.get_first_data_item(result=result)
                self.assertCountEqual(details.keys(), DETAILS_KEYS + CATEGORY_DETAILS_KEYS.get(category, []))
                self.assertEqual(details.get("playbook_alert_id"), alert_id)
                self.assertEqual(details.get("category"), category)
                self.assertTrue(details.get("panel_status"), msg=f"No status panel in playbook alert {alert_id}")

    def test_playbook_alert_details_unknown_alert(self):
        """
        Verify that the playbook alert details fail for an unknown alert
        """
        self.run_action(action="playbook alert details", parameters={"alert_id": f"qa-{generate_random_string()}"}, is_successful=False)

    def test_malicious_sites_playbook_alert(self):
        """
        Verify the evidence of a malicious sites playbook alert
        """
        alert_id = self.search_playbook_alerts(parameters={"category": "malicious_sites"})[0].get("playbook_alert_id")
        result = self.run_action(action="playbook alert details", parameters={"alert_id": alert_id}, is_successful=True)
        details = self.get_first_data_item(result=result)
        self.assertEqual(details.get("panel_status", {}).get("case_rule_label"), "Malicious Sites")
        attackers = details.get("panel_evidence_summary", {}).get("attackers")
        self.assertTrue(attackers, msg=f"No attackers in playbook alert {alert_id}")
        for attacker in attackers:
            with self.subTest(msg=f"Verify attacker of playbook alert {alert_id}"):
                self.assertTrue(attacker.get("attacker"), msg=f"Empty attacker: {attacker}")
        screenshots = [screenshot for attacker in attackers for screenshot in attacker.get("screenshots", [])]
        self.assertTrue(
            any(screenshot.get("image_id") for screenshot in screenshots), msg=f"No screenshot image in playbook alert {alert_id}"
        )

    def test_update_playbook_alert(self):
        """
        Verify the update of the priority and the log of a playbook alert
        """
        alert_id = self.search_playbook_alerts(parameters={})[0].get("playbook_alert_id")
        current_priority = self.get_playbook_alert_priority(alert_id=alert_id)
        priority = next(priority for priority in PLAYBOOK_ALERT_PRIORITIES if priority != current_priority)
        parameters = {"alert_id": alert_id, "priority": priority, "log_message": f"Test PBA note {generate_random_string()}"}
        result = self.run_action(action="playbook alert update", parameters=parameters, is_successful=True)
        update = self.get_first_data_item(result=result)
        self.assertCountEqual(update.keys(), ["status"])
        self.assertEqual(self.get_playbook_alert_priority(alert_id=alert_id), priority, msg=f"Priority of {alert_id} is not {priority}")
