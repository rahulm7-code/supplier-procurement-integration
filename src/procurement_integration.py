import json
from datetime import date
from decimal import Decimal
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


SUPPLIER_API_BASE_URL = "http://127.0.0.1:4010"
FX_API_BASE_URL = "https://api.frankfurter.dev/v2"

SUPPORTED_CURRENCIES = {"USD", "EUR", "GBP", "CAD", "JPY"}
MAX_LEAD_TIME_DAYS = 14
MAX_PRICE_VARIANCE_PCT = Decimal("10.00")

AUTO_APPROVAL_LIMIT_USD = Decimal("10000.00")
MANAGER_APPROVAL_LIMIT_USD = Decimal("25000.00")


def get_supplier_quote(supplier_id, sku, requested_quantity):
    url = (
        f"{SUPPLIER_API_BASE_URL}/suppliers/"
        f"{supplier_id}/quotes/{sku}"
        f"?requestedQuantity={requested_quantity}"
    )

    try:
        with urlopen(url) as response:
            response_body = response.read().decode("utf-8")
            return json.loads(response_body)

    except HTTPError as error:
        error_body = error.read().decode("utf-8")
        raise RuntimeError(
            f"Supplier API returned HTTP {error.code}: {error_body}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"Could not connect to Supplier API: {error.reason}"
        ) from error


def get_fx_rate(base_currency, quote_currency="USD"):
    if base_currency == quote_currency:
        return Decimal("1")

    url = (
        f"{FX_API_BASE_URL}/rate/"
        f"{base_currency}/{quote_currency}"
    )

    try:
        with urlopen(url) as response:
            response_body = response.read().decode("utf-8")
            response_data = json.loads(response_body)

            return Decimal(str(response_data["rate"]))

    except HTTPError as error:
        error_body = error.read().decode("utf-8")
        raise RuntimeError(
            f"FX API returned HTTP {error.code}: {error_body}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"Could not connect to FX API: {error.reason}"
        ) from error


def convert_to_usd(amount, currency, fx_rate=None):
    amount_decimal = Decimal(str(amount))

    if fx_rate is None:
        fx_rate = get_fx_rate(currency, "USD")
    else:
        fx_rate = Decimal(str(fx_rate))

    amount_usd = (
        amount_decimal * fx_rate
    ).quantize(Decimal("0.01"))

    return {
        "fx_rate": fx_rate,
        "amount_usd": amount_usd,
    }


def calculate_purchase_value(
    quote,
    requested_quantity,
    fx_rate=None,
):
    unit_price = Decimal(str(quote["unit_price"]))
    currency = quote["currency"]

    total_quote_amount = (
        unit_price * Decimal(str(requested_quantity))
    )

    conversion = convert_to_usd(
        total_quote_amount,
        currency,
        fx_rate,
    )

    return {
        "total_quote_amount": total_quote_amount,
        "quote_currency": currency,
        "fx_rate": conversion["fx_rate"],
        "purchase_value_usd": conversion["amount_usd"],
    }


def validate_supplier_quote(
    quote,
    requested_quantity,
    as_of_date=None,
):
    exceptions = []

    if as_of_date is None:
        as_of_date = date.today()

    quote_expiration_date = date.fromisoformat(
        quote["quote_expiration_date"]
    )

    if quote_expiration_date < as_of_date:
        exceptions.append("QUOTE_EXPIRED")

    if quote["available_quantity"] < requested_quantity:
        exceptions.append(
            "INSUFFICIENT_AVAILABLE_QUANTITY"
        )

    if requested_quantity < quote["minimum_order_quantity"]:
        exceptions.append("MOQ_NOT_MET")

    if quote["lead_time_days"] > MAX_LEAD_TIME_DAYS:
        exceptions.append("LEAD_TIME_EXCEEDED")

    if quote["currency"] not in SUPPORTED_CURRENCIES:
        exceptions.append("UNSUPPORTED_CURRENCY")

    return exceptions


def validate_duplicate_request(
    procurement_request_id,
    processed_request_ids,
):
    if procurement_request_id in processed_request_ids:
        return ["DUPLICATE_REQUEST"]

    return []


def validate_price_variance(
    supplier_unit_cost_usd,
    reference_unit_cost_usd,
):
    exceptions = []

    supplier_cost = Decimal(
        str(supplier_unit_cost_usd)
    )
    reference_cost = Decimal(
        str(reference_unit_cost_usd)
    )

    if supplier_cost <= 0:
        exceptions.append("INVALID_SUPPLIER_PRICE")
        return exceptions

    if reference_cost <= 0:
        exceptions.append("INVALID_REFERENCE_COST")
        return exceptions

    price_variance_pct = (
        (supplier_cost - reference_cost)
        / reference_cost
        * Decimal("100")
    )

    if price_variance_pct > MAX_PRICE_VARIANCE_PCT:
        exceptions.append("PRICE_VARIANCE_EXCEEDED")

    return exceptions


def determine_approval_status(
    purchase_value_usd,
    exceptions,
):
    if exceptions:
        return "EXCEPTION"

    purchase_value = Decimal(
        str(purchase_value_usd)
    )

    if purchase_value <= AUTO_APPROVAL_LIMIT_USD:
        return "AUTO_APPROVED"

    if purchase_value <= MANAGER_APPROVAL_LIMIT_USD:
        return "MANAGER_APPROVAL_REQUIRED"

    return "DIRECTOR_APPROVAL_REQUIRED"


def evaluate_procurement_request(
    procurement_request_id,
    supplier_id,
    sku,
    requested_quantity,
    reference_unit_cost_usd,
    processed_request_ids,
    as_of_date=None,
):
    exceptions = validate_duplicate_request(
        procurement_request_id,
        processed_request_ids,
    )

    quote = get_supplier_quote(
        supplier_id,
        sku,
        requested_quantity,
    )

    supplier_exceptions = validate_supplier_quote(
        quote,
        requested_quantity,
        as_of_date,
    )

    exceptions.extend(supplier_exceptions)

    if "UNSUPPORTED_CURRENCY" in exceptions:
        return {
            "procurement_request_id": procurement_request_id,
            "supplier_id": supplier_id,
            "sku": sku,
            "requested_quantity": requested_quantity,
            "supplier_unit_cost_usd": None,
            "purchase_value_usd": None,
            "exceptions": exceptions,
            "approval_status": "EXCEPTION",
        }

    fx_rate = get_fx_rate(
        quote["currency"],
        "USD",
    )

    unit_cost_conversion = convert_to_usd(
        quote["unit_price"],
        quote["currency"],
        fx_rate,
    )

    supplier_unit_cost_usd = (
        unit_cost_conversion["amount_usd"]
    )

    price_exceptions = validate_price_variance(
        supplier_unit_cost_usd,
        reference_unit_cost_usd,
    )

    exceptions.extend(price_exceptions)

    purchase_value = calculate_purchase_value(
        quote,
        requested_quantity,
        fx_rate,
    )

    approval_status = determine_approval_status(
        purchase_value["purchase_value_usd"],
        exceptions,
    )

    return {
        "procurement_request_id": procurement_request_id,
        "supplier_id": supplier_id,
        "sku": sku,
        "requested_quantity": requested_quantity,
        "supplier_unit_cost_usd": supplier_unit_cost_usd,
        "purchase_value_usd": purchase_value[
            "purchase_value_usd"
        ],
        "exceptions": exceptions,
        "approval_status": approval_status,
    }
