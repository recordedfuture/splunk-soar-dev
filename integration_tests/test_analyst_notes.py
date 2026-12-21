import unittest

from integration_tests.constants import ANALYST_NOTE_SERIALIZATIONS
from integration_tests.constants import NOTES_LIMIT
from integration_tests.integration_base_test import SoarIntBaseTest


class AnalystNotesTest(SoarIntBaseTest):

    def test_fetch_analyst_notes(self):
        """
        Verify the fetch of analyst notes with a limit
        """
        result = self.run_action(action="fetch analyst notes", parameters={"limit": NOTES_LIMIT}, is_successful=True)
        total_notes = result.summary.get("total_notes")
        self.assertIsInstance(total_notes, int, msg=f"No total_notes in the summary: {result.summary}")
        self.assertLessEqual(total_notes, NOTES_LIMIT)
        self.assertEqual(result.summary.get("message"), f"Fetched {total_notes} analyst note(s)")

    @unittest.expectedFailure
    def test_fetch_analyst_notes_data_count(self):
        """
        Known defect: the app adds the list of notes and then each note again, so the data has one item more than the number of notes
        For https://recordedfuture.atlassian.net/browse/RFPD-150214
        """
        result = self.run_action(action="fetch analyst notes", parameters={"limit": NOTES_LIMIT}, is_successful=True)
        self.assertEqual(len(result.data), result.summary.get("total_notes"))
        for note in result.data:
            with self.subTest(msg="Verify each data item is an analyst note"):
                self.assertIsInstance(note, dict)
                self.assertTrue(note.get("id"), msg=f"No id in the analyst note: {note}")

    def test_fetch_analyst_notes_serialization(self):
        """
        Verify the fetch of analyst notes for each serialization
        """
        for serialization in ANALYST_NOTE_SERIALIZATIONS:
            with self.subTest(msg=f"Verify fetch analyst notes with serialization {serialization}"):
                result = self.run_action(
                    action="fetch analyst notes", parameters={"limit": 1, "serialization": serialization}, is_successful=True
                )
                self.assertLessEqual(result.summary.get("total_notes"), 1)
