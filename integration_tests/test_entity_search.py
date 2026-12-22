from integration_tests.constants import KNOWN_IP
from integration_tests.integration_base_test import SoarIntBaseTest


class EntitySearchTest(SoarIntBaseTest):

    def test_entity_search(self):
        """
        Verify the entity search by name
        """
        result = self.run_action(action="entity search", parameters={"name": KNOWN_IP}, is_successful=True)
        entities = self.get_first_data_item(result=result)
        self.assertTrue(entities, msg=f"No entities found for {KNOWN_IP}")
        self.assertCountEqual(entities[0].keys(), ["id", "name", "type"])
        self.assertIn(KNOWN_IP, [entity.get("name") for entity in entities])

    def test_entity_search_by_type(self):
        """
        Verify the entity search by name, type and limit
        """
        parameters = {"name": KNOWN_IP, "entity_type": "IpAddress", "limit": 3}
        result = self.run_action(action="entity search", parameters=parameters, is_successful=True)
        entities = self.get_first_data_item(result=result)
        self.assertTrue(entities, msg=f"No entities found for {parameters}")
        self.assertLessEqual(len(entities), 3)
        self.assertEqual({entity.get("type") for entity in entities}, {"IpAddress"})
        self.assertIn(KNOWN_IP, [entity.get("name") for entity in entities])
