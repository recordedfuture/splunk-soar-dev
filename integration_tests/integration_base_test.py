import unittest
import warnings

from recordedfuture.integrations.pi_testing_framework.exceptions import TestException
from recordedfuture.integrations.pi_testing_framework.test_bfi.env import DEVTRACK_ENVS
from recordedfuture.integrations.pi_testing_framework.test_bfi.env import TEST_ENV
from recordedfuture.integrations.pi_testing_framework.utils.loggers.logger import logger
from urllib3.exceptions import InsecureRequestWarning

from integration_tests.constants import PHOST
from integration_tests.constants import PTOK
from integration_tests.constants import RF_TOKEN
from integration_tests.utils import ActionResult
from integration_tests.utils import get_shared_asset
from integration_tests.utils import get_shared_container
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
        artifact_id = next((artifact_ids[value] for value in parameters.values() if isinstance(value, str) and value in artifact_ids), None)
        return {"context": {"artifact_id": artifact_id}} if artifact_id else {}

    def run_action(self, action, parameters=None, asset=None) -> ActionResult:
        """
        Run an app action, on the artifact with a parameter value if there is one, and return its action result
        """
        parameters = parameters or {}
        results = run_action(
            action=action,
            parameters=[{**parameters, **self.get_artifact_context(parameters=parameters)}],
            container_id=self.container.id,
            asset=asset or self.asset,
        )
        self.assertEqual(len(results), 1, msg=f'Expected one action result for "{action}", got: {results}')
        return results[0]

    def run_successful_action(self, action, parameters=None, asset=None) -> ActionResult:
        """
        Run an app action and verify that it succeeds
        """
        result = self.run_action(action=action, parameters=parameters, asset=asset)
        self.assertEqual(result.status, "success", msg=f'"{action}" with {parameters} failed: {result.message}')
        return result

    def run_failing_action(self, action, parameters=None, asset=None) -> ActionResult:
        """
        Run an app action and verify that it fails
        """
        result = self.run_action(action=action, parameters=parameters, asset=asset)
        self.assertEqual(result.status, "failed", msg=f'"{action}" with {parameters} did not fail: {result.message}')
        return result

    def first_data_item(self, result):
        """
        Get the first data item of an action result
        """
        self.assertTrue(result.data, msg=f"No data in the action result: {result.message}")
        return result.data[0]
