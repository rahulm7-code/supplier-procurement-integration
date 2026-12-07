import pyodbc


def save_procurement_decision(
    decision,
    connection_string,
):
    exception_codes = decision["exceptions"]

    if exception_codes:
        exception_codes = ",".join(exception_codes)
    else:
        exception_codes = None

    sql = """
        INSERT INTO dbo.procurement_decision (
            procurement_request_id,
            supplier_id,
            sku,
            requested_quantity,
            supplier_unit_cost_usd,
            purchase_value_usd,
            approval_status,
            exception_codes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """

    with pyodbc.connect(connection_string) as connection:
        cursor = connection.cursor()

        cursor.execute(
            sql,
            decision["procurement_request_id"],
            decision["supplier_id"],
            decision["sku"],
            decision["requested_quantity"],
            decision["supplier_unit_cost_usd"],
            decision["purchase_value_usd"],
            decision["approval_status"],
            exception_codes,
        )

        connection.commit()


def procurement_request_exists(
    procurement_request_id,
    connection_string,
):
    sql = """
        SELECT COUNT(*)
        FROM dbo.procurement_decision
        WHERE procurement_request_id = ?
    """

    with pyodbc.connect(connection_string) as connection:
        cursor = connection.cursor()

        cursor.execute(
            sql,
            procurement_request_id,
        )

        count = cursor.fetchone()[0]

    return count > 0
