import unittest
import warnings

from recordedfuture.integrations.pi_testing_framework.exceptions import TestException
from recordedfuture.integrations.pi_testing_framework.test_bfi.env import DEVTRACK_ENVS
from recordedfuture.integrations.pi_testing_framework.test_bfi.env import TEST_ENV
from recordedfuture.integrations.pi_testing_framework.utils.loggers.logger import logger
from urllib3.exceptions import InsecureRequestWarning

from integration_tests.constants import EMPTY_FILE_SHA1
from integration_tests.constants import PHOST
from integration_tests.constants import PTOK
from integration_tests.constants import RF_TOKEN
from integration_tests.utils import ActionResult
from integration_tests.utils import get_shared_asset
from integration_tests.utils import get_shared_container
from integration_tests.utils import get_vault_document
from integration_tests.utils import run_action


class SoarIntBaseTest(unittest.TestCase):
    asset = None
    container = None

    @classmethod
    def setUpClass(cls):
        """
        Verify the environment and get the asset and the container that the test run shares
        """
        warnings.simplefilter("ignore", ResourceWarning)
        warnings.simplefilter("ignore", InsecureRequestWarning)
        if not PHOST or not PTOK or not RF_TOKEN:
            raise TestException("This test script must be called with the environment variables PHOST, PTOK and RF_TOKEN set.")
        # The IOC samples in constants.py depend on TEST_ENV, the devtrack samples do not match the production gateway
        if TEST_ENV in DEVTRACK_ENVS:
            raise TestException(f'TEST_ENV "{TEST_ENV}" is not supported: the assets use the production gateway. Use "prod" or "bfi_qa".')
        cls.asset = get_shared_asset()
        cls.container = get_shared_container()

    def setUp(self):
        logger.debug(f'*** Starting test: "{self._testMethodName}"')

    def get_artifact_context(self, parameters) -> dict:
        """
        Get the context of the first artifact with a parameter value, as SOAR sets it when a user runs an action on an artifact
        """
        artifact_ids = self.container.artifact_ids
        artifact_id = next(
            (artifact_ids.get(value) for value in parameters.values() if isinstance(value, str) and value in artifact_ids), None
        )
        return {"context": {"artifact_id": artifact_id}} if artifact_id else {}

    def run_action(self, action, parameters=None, asset=None, *, is_successful) -> ActionResult:
        """
        Run an app action as a user runs it in the UI, verify its status and return its action result

        :param action: name of the app action, for example "ip reputation"
        :param parameters: action parameters. If a parameter value is an artifact value of the test container,
            the action runs on that artifact. Default: no parameters
        :param asset: asset to run the action on. Default: the asset that the test run shares
        :param is_successful: required keyword. True to verify that the action status is "success", False to verify that it is "failed"
        :return: the one action result of the action run
        """
        parameters = parameters or {}
        results = run_action(
            action=action,
            parameters=[{**parameters, **self.get_artifact_context(parameters=parameters)}],
            container_id=self.container.id,
            asset=asset or self.asset,
        )
        self.assertEqual(len(results), 1, msg=f'Expected one action result for "{action}", got: {results}')
        result = results[0]
        expected_status = "success" if is_successful else "failed"
        self.assertEqual(
            result.status,
            expected_status,
            msg=f'"{action}" with {parameters} has status "{result.status}", not "{expected_status}": {result.message}',
        )
        return result

    def verify_vault_file(self, attachment, extension=None):
        """
        Verify that a vault attachment has content, and that its name ends with the extension if one is given
        """
        name = attachment.get("name")
        if extension:
            self.assertTrue(str(name).endswith(extension), msg=f'Vault file "{name}" does not end with "{extension}"')
        vault_document = get_vault_document(vault_document_id=attachment.get("vault_document"))
        file_hash = vault_document.get("hash")
        self.assertTrue(file_hash, msg=f'No hash for vault file "{name}"')
        self.assertNotEqual(file_hash, EMPTY_FILE_SHA1, msg=f'Vault file "{name}" is empty')

    def get_first_data_item(self, result):
        """
        Get the first data item of an action result
        """
        self.assertTrue(result.data, msg=f"No data in the action result: {result.message}")
        return result.data[0]
