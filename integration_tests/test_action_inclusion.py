import ast
import unittest
from pathlib import Path

from integration_tests.utils import get_manifest

TESTS_PATH = Path(__file__).parent


def extract_test_names(test_folder_path) -> dict:
    """
    Get the test method names of each test file
    """
    test_names = {}
    for test_file in sorted(test_folder_path.glob("test_*.py")):
        tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=test_file.name)
        names = [
            item.name
            for node in ast.walk(tree)
            if isinstance(node, ast.ClassDef)
            for item in node.body
            if isinstance(item, ast.FunctionDef) and item.name.startswith("test_")
        ]
        if names:
            test_names[test_file.name] = names
    return test_names


class ActionInclusionTest(unittest.TestCase):
    def test_all_actions_tested(self):
        """
        Verify that each app action has a test method named test_<action identifier>
        """
        action_ids = {action["identifier"].replace("-", "_") for action in get_manifest()["actions"]}
        test_names = set()
        for file_name, names in extract_test_names(test_folder_path=TESTS_PATH).items():
            with self.subTest(msg=f"Verify test method names of {file_name} are globally unique"):
                self.assertTrue(test_names.isdisjoint(names), msg=f"Duplicate test method names: {sorted(test_names.intersection(names))}")
            test_names.update(names)
        tested_ids = {name.removeprefix("test_") for name in test_names}
        self.assertTrue(action_ids.issubset(tested_ids), msg=f"These actions have no tests: {sorted(action_ids - tested_ids)}")
