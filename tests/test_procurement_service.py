import unittest
from unittest.mock import patch

from src.procurement_service import process_procurement_request


class TestProcurementService(unittest.TestCase):

    @patch("src.procurement_service.save_procurement_decision")
    @patch("src.procurement_service.evaluate_procurement_request")
    @patch("src.procurement_service.procurement_request_exists")
    def test_new_request_is_evaluated_and_saved(
        self,
        mock_request_exists,
        mock_evaluate,
        mock_save,
    ):
        mock_request_exists.return_value = False

        expected_decision = {
            "procurement_request_id": "PR-6001",
            "supplier_id": "SUP-102",
            "sku": "LAP-100",
            "requested_quantity": 48,
            "supplier_unit_cost_usd": 454.44,
            "purchase_value_usd": 21813.12,
            "exceptions": [],
            "approval_status": "MANAGER_APPROVAL_REQUIRED",
        }

        mock_evaluate.return_value = expected_decision

        result = process_procurement_request(
            "PR-6001",
            "SUP-102",
            "LAP-100",
            48,
            "440.00",
            "test-connection-string",
        )

        self.assertEqual(
            result,
            expected_decision,
        )

        mock_evaluate.assert_called_once()

        mock_save.assert_called_once_with(
            expected_decision,
            "test-connection-string",
        )


    @patch("src.procurement_service.save_procurement_decision")
    @patch("src.procurement_service.evaluate_procurement_request")
    @patch("src.procurement_service.procurement_request_exists")
    def test_duplicate_request_stops_processing(
        self,
        mock_request_exists,
        mock_evaluate,
        mock_save,
    ):
        mock_request_exists.return_value = True

        result = process_procurement_request(
            "PR-5001",
            "SUP-102",
            "LAP-100",
            48,
            "440.00",
            "test-connection-string",
        )

        self.assertEqual(
            result["exceptions"],
            ["DUPLICATE_REQUEST"],
        )

        self.assertEqual(
            result["approval_status"],
            "EXCEPTION",
        )

        mock_evaluate.assert_not_called()
        mock_save.assert_not_called()


if __name__ == "__main__":
    unittest.main()