from integration_tests.constants import EMPTY_FILE_SHA1
from integration_tests.integration_base_test import SoarIntBaseTest
from integration_tests.utils import create_asset
from integration_tests.utils import get_asset_container_count
from integration_tests.utils import get_asset_containers
from integration_tests.utils import get_container_attachments
from integration_tests.utils import get_vault_document

ON_POLL_PLAYBOOK_ALERTS_CONFIGURATION = {"on_poll_playbook_alert_type": "malicious_sites", "first_max_count": 1, "max_count": 1}


class AppTest(SoarIntBaseTest):

    def test_test_connectivity(self):
        """
        Verify the test connectivity of the asset
        """
        self.run_action(action="test connectivity", is_successful=True)

    def test_test_connectivity_wrong_token(self):
        """
        Verify that the test connectivity fails for an asset with a wrong API token
        """
        asset = create_asset(api_token="0" * 32)
        self.run_action(action="test connectivity", asset=asset, is_successful=False)

    def test_on_poll(self):
        """
        Verify that on poll without polling settings succeeds and ingests nothing
        """
        container_count = get_asset_container_count(asset_id=self.asset.id)
        self.run_action(action="on poll", parameters={"container_count": 1}, is_successful=True)
        self.assertEqual(get_asset_container_count(asset_id=self.asset.id), container_count)

    def test_on_poll_playbook_alerts(self):
        """
        Verify that on poll ingests a malicious sites playbook alert with its screenshot files
        """
        asset = create_asset(configuration=ON_POLL_PLAYBOOK_ALERTS_CONFIGURATION)
        self.run_action(action="on poll", parameters={"container_count": 1}, asset=asset, is_successful=True)
        containers = get_asset_containers(asset_id=asset.id)
        self.assertEqual(len(containers), 1, msg=f"Expected one ingested container for asset {asset.name}, got: {containers}")
        self.assertIn("Malicious Sites", containers[0].get("name"))
        attachments = get_container_attachments(container_id=containers[0].get("id"))
        self.assertTrue(attachments, msg=f"No screenshot files in container {containers[0].get('id')}")
        for attachment in attachments:
            with self.subTest(msg=f"Verify screenshot file {attachment.get('name')} is not empty"):
                vault_document = get_vault_document(vault_document_id=attachment.get("vault_document"))
                self.assertNotEqual(vault_document.get("hash"), EMPTY_FILE_SHA1)
