from recordedfuture.integrations.pi_testing_framework.test_bfi.samples import entity_types as sample_entities

from integration_tests.integration_base_test import SoarIntBaseTest


class CollectiveInsightsTest(SoarIntBaseTest):

    def test_collective_insights_submit(self):
        """
        Verify the submission of an IP address to Collective Insights
        """
        parameters = {"entity_name": sample_entities.get("ip"), "entity_type": "ip"}
        result = self.run_action(action="collective insights submit", parameters=parameters, is_successful=True)
        submission = self.get_first_data_item(result=result)
        self.assertEqual(
            submission.get("result", {}).get("status"), "OK", msg=f"Collective Insights did not accept the submission: {submission}"
        )
