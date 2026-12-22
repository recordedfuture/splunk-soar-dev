from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string

from integration_tests.constants import ALERT_STATUSES
from integration_tests.constants import KNOWN_ALERT_ID
from integration_tests.constants import KNOWN_ALERT_RULE_ID
from integration_tests.constants import KNOWN_ALERT_TIMEFRAME
from integration_tests.integration_base_test import SoarIntBaseTest

ALERT_KEYS = [
    "id",
    "url",
    "rule",
    "type",
    "title",
    "review",
    "entities",
    "evidence",
    "triggered",
    "ai_insights",
    "criticalityLabel",
]
ALERT_UPDATE_KEYS = ["id", "note", "title", "status", "reviewDate", "statusDate", "statusChangeBy"]


class AlertTest(SoarIntBaseTest):

    def test_alert_rule_search(self):
        """
        Verify the alert rule search without a search text
        """
        result = self.run_action(action="alert rule search", parameters={"rule_search": ""}, is_successful=True)
        rule = self.get_first_data_item(result=result)
        self.assertCountEqual(rule.keys(), ["id", "name"])
        self.assertGreater(result.summary.get("rules_returned", 0), 0)

    def test_alert_rule_search_no_match(self):
        """
        Verify the alert rule search with a search text that matches no rule
        """
        result = self.run_action(
            action="alert rule search", parameters={"rule_search": f"qa-{generate_random_string()}"}, is_successful=True
        )
        self.assertEqual(result.data, [])
        self.assertEqual(result.summary.get("rules_returned"), 0)
        self.assertEqual(result.summary.get("total_number_of_rules"), 0)

    def test_alert_lookup(self):
        """
        Verify the lookup of a known alert
        """
        result = self.run_action(action="alert lookup", parameters={"alert_id": KNOWN_ALERT_ID}, is_successful=True)
        alert = self.get_first_data_item(result=result)
        self.assertCountEqual(alert.keys(), ALERT_KEYS)
        self.assertEqual(alert.get("id"), KNOWN_ALERT_ID)

    def test_alert_lookup_unknown_alert(self):
        """
        Verify that the alert lookup fails for an unknown alert
        """
        self.run_action(action="alert lookup", parameters={"alert_id": f"qa-{generate_random_string()}"}, is_successful=False)

    def test_alert_search(self):
        """
        Verify the alert search for a known rule in a fixed timeframe
        """
        result = self.run_action(
            action="alert search", parameters={"rule_id": KNOWN_ALERT_RULE_ID, "timeframe": KNOWN_ALERT_TIMEFRAME}, is_successful=True
        )
        search_result = self.get_first_data_item(result=result)
        self.assertCountEqual(search_result.keys(), ["rule", "alerts"])
        self.assertEqual(search_result.get("rule", {}).get("id"), KNOWN_ALERT_RULE_ID)
        self.assertTrue(search_result.get("alerts"), msg=f"No alerts for rule {KNOWN_ALERT_RULE_ID} in {KNOWN_ALERT_TIMEFRAME}")
        self.assertEqual(result.summary.get("alerts_returned"), len(search_result.get("alerts")))
        start_date, end_date = KNOWN_ALERT_TIMEFRAME.strip("[]").split(",")
        for alert in search_result.get("alerts"):
            with self.subTest(msg=f"Verify alert {alert.get('id')} is in {KNOWN_ALERT_TIMEFRAME}"):
                self.assertTrue(start_date <= str(alert.get("triggered"))[:10] <= end_date, msg=f"Triggered: {alert.get('triggered')}")
        self.assertIn(KNOWN_ALERT_ID, [alert.get("id") for alert in search_result.get("alerts")])

    def test_alert_search_unknown_rule(self):
        """
        Verify that the alert search returns no alerts for an unknown rule
        """
        rule_id = f"qa-{generate_random_string()}"
        result = self.run_action(action="alert search", parameters={"rule_id": rule_id, "timeframe": "-24h to now"}, is_successful=True)
        self.assertEqual(result.data, [])
        self.assertEqual(result.summary.get("total_number_of_alerts"), 0)
        self.assertIn(rule_id, result.message)

    def get_alert_status(self, alert_id) -> str:
        """
        Get the status of an alert from its lookup
        """
        result = self.run_action(action="alert lookup", parameters={"alert_id": alert_id}, is_successful=True)
        return self.get_first_data_item(result=result).get("review", {}).get("status")

    def test_alert_update(self):
        """
        Verify the update of the status and the note of a known alert
        """
        current_status = self.get_alert_status(alert_id=KNOWN_ALERT_ID)
        status = next(status for status in ALERT_STATUSES if status != current_status)
        note = f"Test note {generate_random_string()}"
        parameters = {"alert_id": KNOWN_ALERT_ID, "alert_status": status, "alert_note": note}
        result = self.run_action(action="alert update", parameters=parameters, is_successful=True)
        update = self.get_first_data_item(result=result)
        self.assertCountEqual(update.keys(), ALERT_UPDATE_KEYS)
        note_text = update.get("note", {}).get("text", "")
        self.assertTrue(note_text.endswith(f"Splunk (SOAR): {note}"), msg=f'The alert note does not end with "{note}": {note_text}')
        self.assertEqual(result.summary.get("update"), "Successful")
        self.assertEqual(self.get_alert_status(alert_id=KNOWN_ALERT_ID), status, msg=f"Status of alert {KNOWN_ALERT_ID} is not {status}")

    def test_alert_update_unknown_alert(self):
        """
        Verify that the alert update fails for an unknown alert
        """
        note = f"Test note {generate_random_string()}"
        parameters = {"alert_id": f"qa-{generate_random_string()}", "alert_status": "New", "alert_note": note}
        self.run_action(action="alert update", parameters=parameters, is_successful=False)
