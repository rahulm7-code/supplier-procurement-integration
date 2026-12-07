from src.database import (
    procurement_request_exists,
    save_procurement_decision,
)
from src.procurement_integration import (
    evaluate_procurement_request,
)


def process_procurement_request(
    procurement_request_id,
    supplier_id,
    sku,
    requested_quantity,
    reference_unit_cost_usd,
    connection_string,
    as_of_date=None,
):
    if procurement_request_exists(
        procurement_request_id,
        connection_string,
    ):
        return {
            "procurement_request_id": procurement_request_id,
            "supplier_id": supplier_id,
            "sku": sku,
            "requested_quantity": requested_quantity,
            "supplier_unit_cost_usd": None,
            "purchase_value_usd": None,
            "exceptions": ["DUPLICATE_REQUEST"],
            "approval_status": "EXCEPTION",
        }

    decision = evaluate_procurement_request(
        procurement_request_id,
        supplier_id,
        sku,
        requested_quantity,
        reference_unit_cost_usd,
        set(),
        as_of_date,
    )

    save_procurement_decision(
        decision,
        connection_string,
    )

    return decision
