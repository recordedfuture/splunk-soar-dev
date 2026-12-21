import unittest

from recordedfuture.integrations.pi_testing_framework.utils.helpers import generate_random_string

from integration_tests.constants import KNOWN_IP
from integration_tests.integration_base_test import SoarIntBaseTest

LIST_KEYS = [
    "id",
    "name",
    "type",
    "created",
    "updated",
    "owner_id",
    "owner_name",
    "organisation_id",
    "organisation_name",
]
LIST_SEARCH_KEYS = LIST_KEYS + ["owner_organisation_details"]
LIST_CREATION_DISABLED = "Each run creates a new list in the Recorded Future account, and the app has no action to delete lists"


class ListTest(SoarIntBaseTest):
    def get_entity_list_id(self) -> str:
        """
        Get the id of an existing list of type entity
        """
        result = self.run_successful_action(action="list search", parameters={"entity_types": "entity", "limit": 1})
        lists = self.first_data_item(result=result)
        self.assertTrue(lists, msg="No list of type entity found, enable test_list_create to create one")
        return lists[0].get("id")

    def add_known_ip(self, list_id):
        """
        Add the known IP address to a list
        """
        parameters = {"list_id": list_id, "entity_name": KNOWN_IP, "entity_type": "IpAddress"}
        return self.run_successful_action(action="list add entity", parameters=parameters)

    @unittest.skip(LIST_CREATION_DISABLED)
    def test_list_create(self):
        """
        Verify the creation of a list, disabled because each run creates a new list in the Recorded Future account and the app has no action to delete lists
        """
        parameters = {"list_name": f"QA list {generate_random_string()}", "entity_types": "entity"}
        result = self.run_successful_action(action="create list", parameters=parameters)
        created_list = self.first_data_item(result=result)
        self.assertCountEqual(created_list.keys(), LIST_KEYS)
        self.assertEqual(created_list.get("name"), parameters["list_name"])

    def test_list_search(self):
        """
        Verify the list search without filters
        """
        result = self.run_successful_action(action="list search")
        lists = self.first_data_item(result=result)
        self.assertTrue(lists, msg="No lists found")
        self.assertCountEqual(lists[0].keys(), LIST_SEARCH_KEYS)

    def test_list_search_by_list_id(self):
        """
        Verify the list search by list id
        """
        list_id = self.get_entity_list_id()
        result = self.run_successful_action(action="list search", parameters={"list_id": list_id})
        found_list = self.first_data_item(result=result)
        self.assertEqual(found_list.get("id"), list_id)

    def test_list_search_with_list_id_and_list_name(self):
        """
        Verify that the list search rejects a list id together with a list name
        """
        result = self.run_failing_action(action="list search", parameters={"list_id": "report:qa", "list_name": "QA list"})
        self.assertIn("'list_id' cannot be combined with 'list_name' or 'entity_types'", result.message)

    @unittest.skip(LIST_CREATION_DISABLED)
    @unittest.expectedFailure
    def test_list_search_by_name_with_ampersand(self):
        """
        Known defect: create list sends the name as is, but list search escapes "&" to "&amp;", so the search by exact name finds nothing
        For https://recordedfuture.atlassian.net/browse/RFPD-150226
        """
        list_name = f"QA list A&B {generate_random_string()}"
        self.run_successful_action(action="create list", parameters={"list_name": list_name, "entity_types": "entity"})
        result = self.run_successful_action(action="list search", parameters={"list_name": list_name})
        lists = self.first_data_item(result=result)
        self.assertIn(list_name, [found_list.get("name") for found_list in lists])

    def test_list_details(self):
        """
        Verify the deprecated list details action
        """
        list_id = self.get_entity_list_id()
        result = self.run_successful_action(action="list details", parameters={"list_id": list_id})
        details = self.first_data_item(result=result)
        self.assertCountEqual(details.keys(), LIST_SEARCH_KEYS)
        self.assertEqual(details.get("id"), list_id)

    def test_list_details_unknown_list(self):
        """
        Verify that the list details fail for an unknown list
        """
        self.run_failing_action(action="list details", parameters={"list_id": f"qa-{generate_random_string()}"})

    def test_list_status(self):
        """
        Verify the list status
        """
        result = self.run_successful_action(action="list status", parameters={"list_id": self.get_entity_list_id()})
        status = self.first_data_item(result=result)
        self.assertCountEqual(status.keys(), ["size", "status"])

    def test_list_add_entity(self):
        """
        Verify adding an entity to a list
        """
        result = self.add_known_ip(list_id=self.get_entity_list_id())
        self.assertCountEqual(self.first_data_item(result=result).keys(), ["result"])

    def test_list_entities(self):
        """
        Verify the entities of a list after adding an entity
        """
        list_id = self.get_entity_list_id()
        self.add_known_ip(list_id=list_id)
        result = self.run_successful_action(action="list entities", parameters={"list_id": list_id})
        entities = self.first_data_item(result=result)
        self.assertTrue(entities, msg=f"No entities in list {list_id}")
        self.assertCountEqual(entities[0].keys(), ["added", "entity", "status", "context"])
        self.assertIn(KNOWN_IP, [entity.get("entity", {}).get("name") for entity in entities])

    def test_list_remove_entity(self):
        """
        Verify removing an entity from a list
        """
        list_id = self.get_entity_list_id()
        self.add_known_ip(list_id=list_id)
        parameters = {"list_id": list_id, "entity_name": KNOWN_IP, "entity_type": "IpAddress"}
        result = self.run_successful_action(action="list remove entity", parameters=parameters)
        self.assertCountEqual(self.first_data_item(result=result).keys(), ["result"])


class EntitySearchTest(SoarIntBaseTest):
    def test_entity_search(self):
        """
        Verify the entity search by name
        """
        result = self.run_successful_action(action="entity search", parameters={"name": KNOWN_IP})
        entities = self.first_data_item(result=result)
        self.assertTrue(entities, msg=f"No entities found for {KNOWN_IP}")
        self.assertCountEqual(entities[0].keys(), ["id", "name", "type"])

    def test_entity_search_by_type(self):
        """
        Verify the entity search by name, type and limit
        """
        parameters = {"name": KNOWN_IP, "entity_type": "IpAddress", "limit": 3}
        result = self.run_successful_action(action="entity search", parameters=parameters)
        entities = self.first_data_item(result=result)
        self.assertTrue(entities, msg=f"No entities found for {parameters}")
        self.assertLessEqual(len(entities), 3)
        self.assertEqual({entity.get("type") for entity in entities}, {"IpAddress"})
