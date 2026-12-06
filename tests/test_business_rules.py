import unittest
from datetime import date

from src.procurement_integration import (
    determine_approval_status,
    validate_duplicate_request,
    validate_price_variance,
    validate_supplier_quote,
)


class TestBusinessRules(unittest.TestCase):

    def test_new_request_is_not_duplicate(self):
        processed_request_ids = {
            "PR-1001",
            "PR-1002",
        }

        result = validate_duplicate_request(
            "PR-1003",
            processed_request_ids,
        )

        self.assertEqual(
            result,
            [],
        )

    def test_duplicate_request_is_detected(self):
        processed_request_ids = {
            "PR-1001",
            "PR-1002",
        }

        result = validate_duplicate_request(
            "PR-1001",
            processed_request_ids,
        )

        self.assertEqual(
            result,
            ["DUPLICATE_REQUEST"],
        )

    def test_auto_approval(self):
        result = determine_approval_status(
            "9000.00",
            [],
        )

        self.assertEqual(
            result,
            "AUTO_APPROVED",
        )

    def test_exact_auto_approval_limit(self):
        result = determine_approval_status(
            "10000.00",
            [],
        )

        self.assertEqual(
            result,
            "AUTO_APPROVED",
        )

    def test_manager_approval(self):
        result = determine_approval_status(
            "21817.15",
            [],
        )

        self.assertEqual(
            result,
            "MANAGER_APPROVAL_REQUIRED",
        )

    def test_exact_manager_approval_limit(self):
        result = determine_approval_status(
            "25000.00",
            [],
        )

        self.assertEqual(
            result,
            "MANAGER_APPROVAL_REQUIRED",
        )

    def test_director_approval(self):
        result = determine_approval_status(
            "30000.00",
            [],
        )

        self.assertEqual(
            result,
            "DIRECTOR_APPROVAL_REQUIRED",
        )

    def test_exception_overrides_approval(self):
        result = determine_approval_status(
            "5000.00",
            ["LEAD_TIME_EXCEEDED"],
        )

        self.assertEqual(
            result,
            "EXCEPTION",
        )

    def test_price_variance_within_tolerance(self):
        result = validate_price_variance(
            "420.00",
            "400.00",
        )

        self.assertEqual(
            result,
            [],
        )

    def test_price_variance_exactly_at_tolerance(self):
        result = validate_price_variance(
            "440.00",
            "400.00",
        )

        self.assertEqual(
            result,
            [],
        )

    def test_price_variance_exceeds_tolerance(self):
        result = validate_price_variance(
            "450.00",
            "400.00",
        )

        self.assertEqual(
            result,
            ["PRICE_VARIANCE_EXCEEDED"],
        )

    def test_invalid_reference_cost(self):
        result = validate_price_variance(
            "450.00",
            "0",
        )

        self.assertEqual(
            result,
            ["INVALID_REFERENCE_COST"],
        )

    def test_invalid_supplier_price(self):
        result = validate_price_variance(
            "0",
            "400.00",
        )

        self.assertEqual(
            result,
            ["INVALID_SUPPLIER_PRICE"],
        )

    def test_valid_supplier_quote(self):
        quote = {
            "available_quantity": 100,
            "minimum_order_quantity": 10,
            "lead_time_days": 8,
            "currency": "USD",
            "quote_expiration_date": "2026-12-20",
        }

        result = validate_supplier_quote(
            quote,
            30,
            date(2026, 12, 10),
        )

        self.assertEqual(
            result,
            [],
        )

    def test_insufficient_available_quantity(self):
        quote = {
            "available_quantity": 20,
            "minimum_order_quantity": 5,
            "lead_time_days": 8,
            "currency": "USD",
            "quote_expiration_date": "2026-12-20",
        }

        result = validate_supplier_quote(
            quote,
            30,
            date(2026, 12, 10),
        )

        self.assertEqual(
            result,
            ["INSUFFICIENT_AVAILABLE_QUANTITY"],
        )

    def test_moq_not_met(self):
        quote = {
            "available_quantity": 100,
            "minimum_order_quantity": 10,
            "lead_time_days": 8,
            "currency": "USD",
            "quote_expiration_date": "2026-12-20",
        }

        result = validate_supplier_quote(
            quote,
            5,
            date(2026, 12, 10),
        )

        self.assertEqual(
            result,
            ["MOQ_NOT_MET"],
        )

    def test_lead_time_exceeded(self):
        quote = {
            "available_quantity": 100,
            "minimum_order_quantity": 5,
            "lead_time_days": 18,
            "currency": "USD",
            "quote_expiration_date": "2026-12-20",
        }

        result = validate_supplier_quote(
            quote,
            30,
            date(2026, 12, 10),
        )

        self.assertEqual(
            result,
            ["LEAD_TIME_EXCEEDED"],
        )

    def test_unsupported_currency(self):
        quote = {
            "available_quantity": 100,
            "minimum_order_quantity": 5,
            "lead_time_days": 8,
            "currency": "AUD",
            "quote_expiration_date": "2026-12-20",
        }

        result = validate_supplier_quote(
            quote,
            30,
            date(2026, 12, 10),
        )

        self.assertEqual(
            result,
            ["UNSUPPORTED_CURRENCY"],
        )

    def test_quote_expired(self):
        quote = {
            "available_quantity": 100,
            "minimum_order_quantity": 5,
            "lead_time_days": 8,
            "currency": "USD",
            "quote_expiration_date": "2026-12-15",
        }

        result = validate_supplier_quote(
            quote,
            30,
            date(2026, 12, 16),
        )

        self.assertEqual(
            result,
            ["QUOTE_EXPIRED"],
        )


if __name__ == "__main__":
    unittest.main()