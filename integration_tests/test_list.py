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

    def get_list_id(self) -> str:
        """
        Get the id of an existing list of type entity
        """
        result = self.run_action(action="list search", parameters={"entity_types": "entity", "limit": 1}, is_successful=True)
        lists = self.get_first_data_item(result=result)
        self.assertTrue(lists, msg="No list of type entity found, enable test_list_create to create one")
        return lists[0].get("id")

    def add_entity_to_list(self, list_id, entity_name, entity_type):
        """
        Add an entity to a list
        """
        parameters = {"list_id": list_id, "entity_name": entity_name, "entity_type": entity_type}
        return self.run_action(action="list add entity", parameters=parameters, is_successful=True)

    @unittest.skip(LIST_CREATION_DISABLED)
    def test_list_create(self):
        """
        Verify the creation of a list
        """
        parameters = {"list_name": f"QA list {generate_random_string()}", "entity_types": "entity"}
        result = self.run_action(action="create list", parameters=parameters, is_successful=True)
        created_list = self.get_first_data_item(result=result)
        self.assertCountEqual(created_list.keys(), LIST_KEYS)
        self.assertEqual(created_list.get("name"), parameters.get("list_name"))

    def test_list_search(self):
        """
        Verify the list search without filters
        """
        result = self.run_action(action="list search", is_successful=True)
        lists = self.get_first_data_item(result=result)
        self.assertTrue(lists, msg="No lists found")
        self.assertCountEqual(lists[0].keys(), LIST_SEARCH_KEYS)

    def test_list_search_by_list_id(self):
        """
        Verify the list search by list id
        """
        list_id = self.get_list_id()
        result = self.run_action(action="list search", parameters={"list_id": list_id}, is_successful=True)
        found_list = self.get_first_data_item(result=result)
        self.assertEqual(found_list.get("id"), list_id)

    def test_list_search_with_list_id_and_list_name(self):
        """
        Verify that the list search rejects a list id together with a list name
        """
        result = self.run_action(action="list search", parameters={"list_id": "report:qa", "list_name": "QA list"}, is_successful=False)
        self.assertIn("'list_id' cannot be combined with 'list_name' or 'entity_types'", result.message)

    @unittest.skip(LIST_CREATION_DISABLED)
    @unittest.expectedFailure
    def test_list_search_by_name_with_ampersand(self):
        """
        Known defect: create list sends the name as is, but list search escapes "&" to "&amp;", so the search by exact name finds nothing
        For https://recordedfuture.atlassian.net/browse/RFPD-150226
        """
        list_name = f"QA list A&B {generate_random_string()}"
        self.run_action(action="create list", parameters={"list_name": list_name, "entity_types": "entity"}, is_successful=True)
        result = self.run_action(action="list search", parameters={"list_name": list_name}, is_successful=True)
        lists = self.get_first_data_item(result=result)
        self.assertIn(list_name, [found_list.get("name") for found_list in lists])

    def test_list_details(self):
        """
        Verify the deprecated list details action
        """
        list_id = self.get_list_id()
        result = self.run_action(action="list details", parameters={"list_id": list_id}, is_successful=True)
        details = self.get_first_data_item(result=result)
        self.assertCountEqual(details.keys(), LIST_SEARCH_KEYS)
        self.assertEqual(details.get("id"), list_id)

    def test_list_details_unknown_list(self):
        """
        Verify that the list details fail for an unknown list
        """
        self.run_action(action="list details", parameters={"list_id": f"qa-{generate_random_string()}"}, is_successful=False)

    def test_list_status(self):
        """
        Verify the list status
        """
        result = self.run_action(action="list status", parameters={"list_id": self.get_list_id()}, is_successful=True)
        status = self.get_first_data_item(result=result)
        self.assertCountEqual(status.keys(), ["size", "status"])

    def test_list_add_entity(self):
        """
        Verify adding an entity to a list
        """
        result = self.add_entity_to_list(list_id=self.get_list_id(), entity_name=KNOWN_IP, entity_type="IpAddress")
        self.assertCountEqual(self.get_first_data_item(result=result).keys(), ["result"])

    def test_list_entities(self):
        """
        Verify the entities of a list after adding an entity
        """
        list_id = self.get_list_id()
        self.add_entity_to_list(list_id=list_id, entity_name=KNOWN_IP, entity_type="IpAddress")
        result = self.run_action(action="list entities", parameters={"list_id": list_id}, is_successful=True)
        entities = self.get_first_data_item(result=result)
        self.assertTrue(entities, msg=f"No entities in list {list_id}")
        self.assertCountEqual(entities[0].keys(), ["added", "entity", "status", "context"])
        self.assertIn(KNOWN_IP, [entity.get("entity", {}).get("name") for entity in entities])

    def test_list_remove_entity(self):
        """
        Verify removing an entity from a list
        """
        list_id = self.get_list_id()
        self.add_entity_to_list(list_id=list_id, entity_name=KNOWN_IP, entity_type="IpAddress")
        parameters = {"list_id": list_id, "entity_name": KNOWN_IP, "entity_type": "IpAddress"}
        result = self.run_action(action="list remove entity", parameters=parameters, is_successful=True)
        removal = self.get_first_data_item(result=result)
        self.assertCountEqual(removal.keys(), ["result"])
        self.assertEqual(removal.get("result"), "removed")
        result = self.run_action(action="list entities", parameters={"list_id": list_id}, is_successful=True)
        entities = result.data[0] if result.data else []
        names = [entity.get("entity", {}).get("name") for entity in entities]
        self.assertNotIn(KNOWN_IP, names, msg=f"{KNOWN_IP} is still in list {list_id}")
