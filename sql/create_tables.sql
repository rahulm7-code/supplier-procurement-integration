USE SupplierProcurementIntegration;
GO


CREATE TABLE procurement_decision (
    procurement_request_id VARCHAR(50) NOT NULL PRIMARY KEY,
    supplier_id VARCHAR(50) NOT NULL,
    sku VARCHAR(50) NOT NULL,
    requested_quantity INT NOT NULL,

    supplier_unit_cost_usd DECIMAL(18, 2) NULL,
    purchase_value_usd DECIMAL(18, 2) NULL,

    approval_status VARCHAR(50) NOT NULL,
    exception_codes VARCHAR(500) NULL,

    CONSTRAINT chk_requested_quantity_positive
        CHECK (requested_quantity > 0),

    CONSTRAINT chk_approval_status
        CHECK (
            approval_status IN (
                'AUTO_APPROVED',
                'MANAGER_APPROVAL_REQUIRED',
                'DIRECTOR_APPROVAL_REQUIRED',
                'EXCEPTION'
            )
        ),

    decision_timestamp DATETIME2 NOT NULL
        DEFAULT SYSDATETIME()
);
