USE SupplierProcurementIntegration;
GO

-- Baseline audit query
SELECT
    procurement_request_id,
    supplier_id,
    sku,
    requested_quantity,
    supplier_unit_cost_usd,
    purchase_value_usd,
    approval_status,
    exception_codes,
    decision_timestamp
FROM procurement_decision
ORDER BY procurement_request_id;


-- Exception decisions
SELECT
    procurement_request_id,
    supplier_id,
    sku,
    approval_status,
    exception_codes
FROM procurement_decision
WHERE approval_status = 'EXCEPTION'
ORDER BY procurement_request_id;


-- Find logically inconsistent decision records
SELECT
    procurement_request_id,
    approval_status,
    supplier_unit_cost_usd,
    purchase_value_usd,
    exception_codes
FROM procurement_decision
WHERE
    (
        approval_status = 'EXCEPTION'
        AND exception_codes IS NULL
    )
    OR
    (
        approval_status <> 'EXCEPTION'
        AND exception_codes IS NOT NULL
    )
    OR
    (
        approval_status <> 'EXCEPTION'
        AND (
            supplier_unit_cost_usd IS NULL
            OR purchase_value_usd IS NULL
        )
    );


-- Find approval statuses that do not match purchase-value thresholds
SELECT
    procurement_request_id,
    purchase_value_usd,
    approval_status
FROM procurement_decision
WHERE
    approval_status <> 'EXCEPTION'
    AND (
        (
            purchase_value_usd <= 10000.00
            AND approval_status <> 'AUTO_APPROVED'
        )
        OR
        (
            purchase_value_usd > 10000.00
            AND purchase_value_usd <= 25000.00
            AND approval_status <> 'MANAGER_APPROVAL_REQUIRED'
        )
        OR
        (
            purchase_value_usd > 25000.00
            AND approval_status <> 'DIRECTOR_APPROVAL_REQUIRED'
        )
    );


-- Find duplicate procurement request IDs
SELECT
    procurement_request_id,
    COUNT(*) AS request_count
FROM procurement_decision
GROUP BY procurement_request_id
HAVING COUNT(*) > 1;
