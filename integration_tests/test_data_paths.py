import unittest

from integration_tests.constants import KNOWN_ALERT_ID
from integration_tests.constants import KNOWN_ALERT_RULE_ID
from integration_tests.constants import KNOWN_ALERT_TIMEFRAME
from integration_tests.constants import KNOWN_DOMAIN
from integration_tests.constants import KNOWN_HASH
from integration_tests.constants import KNOWN_IP
from integration_tests.constants import KNOWN_THREAT_ACTOR
from integration_tests.constants import KNOWN_URL
from integration_tests.constants import KNOWN_VULNERABILITY
from integration_tests.constants import LEAKED_CREDENTIALS_DOMAIN
from integration_tests.integration_base_test import SoarIntBaseTest
from integration_tests.utils import get_manifest_action

ACTION_PARAMETERS = {
    "ip reputation": {"ip": KNOWN_IP},
    "ip intelligence": {"ip": KNOWN_IP},
    "domain reputation": {"domain": KNOWN_DOMAIN},
    "domain intelligence": {"domain": KNOWN_DOMAIN},
    "file reputation": {"hash": KNOWN_HASH},
    "file intelligence": {"hash": KNOWN_HASH},
    "vulnerability reputation": {"vulnerability": KNOWN_VULNERABILITY},
    "vulnerability intelligence": {"vulnerability": KNOWN_VULNERABILITY},
    "url reputation": {"url": KNOWN_URL},
    "url intelligence": {"url": KNOWN_URL},
    "threat assessment": {"threat_context": "c2", "ip": KNOWN_IP},
    "list contexts": {},
    "alert rule search": {"rule_search": ""},
    "alert lookup": {"alert_id": KNOWN_ALERT_ID},
    "alert search": {"rule_id": KNOWN_ALERT_RULE_ID, "timeframe": KNOWN_ALERT_TIMEFRAME},
    "playbook alerts search": {"category": "malicious_sites"},
    "list search": {"entity_types": "entity", "limit": 2},
    "entity search": {"name": KNOWN_IP, "limit": 3},
    "links search": {"entity_name": KNOWN_IP, "entity_type": "IpAddress"},
    "detection rule search": {"entity_name": KNOWN_DOMAIN, "entity_type": "InternetDomainName"},
    "threat actor intelligence": {"threat_actor": KNOWN_THREAT_ACTOR, "links": True},
    "threat map": {},
    "fetch analyst notes": {"limit": 2},
    "identity leaked credentials search": {"domains": LEAKED_CREDENTIALS_DOMAIN, "limit": 2},
}
LIST_ID_ACTIONS = ["list details", "list status", "list entities"]
PLAYBOOK_ALERT_ID_ACTIONS = ["playbook alert details"]
# Actions with declared data paths that do not match the action result today
KNOWN_MISMATCH_ACTIONS = [
    "ip reputation",
    "domain reputation",
    "file reputation",
    "vulnerability reputation",
    "url reputation",
    "threat assessment",
    "playbook alerts search",
    "list search",
    "list entities",
    "entity search",
    "detection rule search",
    "threat actor intelligence",
    "threat map",
    "fetch analyst notes",
    "identity leaked credentials search",
]


class DataPathTest(SoarIntBaseTest):

    def get_action_parameters(self, action) -> dict:
        """
        Get the happy path parameters of an action
        """
        if action in LIST_ID_ACTIONS:
            result = self.run_action(action="list search", parameters={"entity_types": "entity", "limit": 1}, is_successful=True)
            lists = self.get_first_data_item(result=result)
            self.assertTrue(lists, msg="No list of type entity found")
            list_id = lists[0].get("id")
            if action == "list entities":
                parameters = {"list_id": list_id, "entity_name": KNOWN_IP, "entity_type": "IpAddress"}
                self.run_action(action="list add entity", parameters=parameters, is_successful=True)
            return {"list_id": list_id}
        if action in PLAYBOOK_ALERT_ID_ACTIONS:
            result = self.run_action(action="playbook alerts search", parameters={"category": "malicious_sites"}, is_successful=True)
            alerts = self.get_first_data_item(result=result)
            self.assertTrue(alerts, msg="No malicious sites playbook alert found")
            return {"alert_id": alerts[0].get("playbook_alert_id")}
        self.assertIn(action, ACTION_PARAMETERS, msg=f'No happy path parameters for "{action}"')
        return ACTION_PARAMETERS.get(action)

    def get_data_path_problems(self, action, result) -> list:
        """
        Compare the declared data paths of an action with its action result
        """
        problems = [
            f"data item {index} is a {type(item).__name__}, not an object"
            for index, item in enumerate(result.data)
            if not isinstance(item, dict)
        ]
        missing_summary_keys, missing_data_keys, paths_without_star = set(), set(), set()
        for output in get_manifest_action(name=action).get("output", []):
            parts = output.get("data_path").split(".")
            if len(parts) < 3:
                continue
            if parts[:2] == ["action_result", "summary"] and parts[2] not in result.summary:
                missing_summary_keys.add(parts[2])
            elif parts[:2] == ["action_result", "data"] and parts[2] != "*":
                paths_without_star.add(output.get("data_path"))
            elif parts[:3] == ["action_result", "data", "*"] and len(parts) > 3:
                if not any(isinstance(item, dict) and parts[3] in item for item in result.data):
                    missing_data_keys.add(parts[3])
        problems += [f'summary key "{key}" is declared but missing' for key in sorted(missing_summary_keys)]
        problems += [f'data key "{key}" is declared but missing' for key in sorted(missing_data_keys)]
        problems += [f'data path "{path}" has no "*" for the data list' for path in sorted(paths_without_star)]
        return problems

    def verify_declared_data_paths(self, actions):
        """
        Verify that the declared data paths of the actions match their action results
        """
        for action in actions:
            with self.subTest(msg=f"Verify declared data paths of {action}"):
                result = self.run_action(action=action, parameters=self.get_action_parameters(action=action), is_successful=True)
                self.assertTrue(result.data, msg=f'No data in the action result of "{action}"')
                problems = self.get_data_path_problems(action=action, result=result)
                self.assertEqual(problems, [], msg=f'Declared data paths of "{action}" do not match the action result')

    def test_declared_data_paths(self):
        """
        Verify that the declared data paths of the actions match their action results
        """
        actions = [
            action for action in [*ACTION_PARAMETERS, *LIST_ID_ACTIONS, *PLAYBOOK_ALERT_ID_ACTIONS] if action not in KNOWN_MISMATCH_ACTIONS
        ]
        self.verify_declared_data_paths(actions=actions)

    @unittest.expectedFailure
    def test_declared_data_paths_known_mismatches(self):
        """
        Known defect: the declared data paths of these actions do not match the action results, so playbooks get no values
        For https://recordedfuture.atlassian.net/browse/RFPD-150217
        """
        self.verify_declared_data_paths(actions=KNOWN_MISMATCH_ACTIONS)
