import unittest
import warnings

from recordedfuture.integrations.pi_testing_framework.exceptions import TestException
from recordedfuture.integrations.pi_testing_framework.utils.loggers.logger import logger
from urllib3.exceptions import InsecureRequestWarning

from integration_tests.constants import PHOST
from integration_tests.constants import PTOK
from integration_tests.constants import RF_TOKEN
from integration_tests.constants import VERIFY_SSL
from integration_tests.utils import ActionResult
from integration_tests.utils import create_container
from integration_tests.utils import get_run_id
from integration_tests.utils import get_shared_asset
from integration_tests.utils import run_action


class SoarIntBaseTest(unittest.TestCase):
    asset = None
    container_id = None

    @classmethod
    def setUpClass(cls):
        """
        Verify the environment and create the container of the test class
        """
        warnings.simplefilter("ignore", ResourceWarning)
        if not VERIFY_SSL:
            warnings.simplefilter("ignore", InsecureRequestWarning)
        if not PHOST or not PTOK or not RF_TOKEN:
            raise TestException("This test script must be called with the environment variables PHOST, PTOK and RF_TOKEN set.")
        cls.asset = get_shared_asset()
        cls.container_id = create_container(name=f"QA {cls.__name__} {get_run_id()}")

    def setUp(self):
        logger.debug(f'*** Starting test: "{self._testMethodName}"')

    def run_action(self, action, parameters=None, asset=None) -> ActionResult:
        """
        Run an app action and return its action result
        """
        results = run_action(
            action=action,
            parameters=[parameters or {}],
            container_id=self.container_id,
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
