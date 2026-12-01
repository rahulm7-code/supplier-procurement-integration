# Business Rules

## 1. Purpose

This document defines the business rules used by the Supplier Procurement Integration & Approval Automation solution.

These rules are project-defined assumptions created to demonstrate procurement decision logic, API validation, approval routing, and exception management.

---

# 2. Inventory Rules

### BR-001 - Replenishment Trigger

A product shall be evaluated for replenishment when:

```text
Current Inventory <= Reorder Point

```
If current inventory is above the reorder point, no procurement request shall be created.

### BR-002 - Required Quantity

Required replenishment quantity shall be calculated as:

```text
Required Quantity = Target Stock Level - Current Inventory

```
### BR-003 - Invalid Required Quantity

If required quantity is less than or equal to zero, the request shall not proceed.

Exception code:

```text
INVALID_REPLENISHMENT_QUANTITY

```
---

# 3. Supplier Quote Rules

### BR-004 - Required Supplier Fields

A valid supplier quote must include:

- supplier ID
- SKU
- unit price
- currency
- available quantity
- minimum-order quantity
- lead time in days
- quote expiration date

If one or more required values are missing, the request shall be routed to exception.

Exception code:

```text
MISSING_REQUIRED_DATA

```
### BR-005 - SKU Match

The SKU returned by the supplier must match the SKU requested by the procurement system.

If the values do not match:

```text
INVALID_SKU

```
### BR-006 - Positive Unit Price

Supplier unit price must be greater than zero.

If:

```text
Unit Price <= 0

```
the quote shall be considered invalid.

Exception code:

```text
INVALID_SUPPLIER_PRICE

```
### BR-007 - Supplier Availability

Supplier available quantity must be greater than or equal to the required replenishment quantity.

```text
Available Quantity >= Required Quantity

```
If available quantity is zero:

```text
SUPPLIER_OUT_OF_STOCK

```
If available quantity is greater than zero but less than required quantity:

```text
INSUFFICIENT_AVAILABLE_QUANTITY

```
### BR-008 - Minimum-Order Quantity

Required quantity must satisfy the supplier minimum-order quantity.

```text
Required Quantity >= Minimum Order Quantity

```
If not:

```text
MOQ_NOT_MET

```
### BR-009 - Lead-Time Limit

Maximum acceptable supplier lead time for automated processing shall be:

```text
14 calendar days

```
If:

```text
Supplier Lead Time > 14 days

```
the request shall be routed to exception.

Exception code:

```text
LEAD_TIME_EXCEEDED

```
### BR-010 - Quote Validity

The quote expiration date must be on or after the procurement decision date.

```text
Quote Expiration Date >= Decision Date

```
If the quote has expired:

```text
QUOTE_EXPIRED

```
---

# 4. Currency and FX Rules

### BR-011 - Base Currency

The organization's base currency for this project shall be:

```text
USD

```
### BR-012 - Supported Currencies

The initial supported supplier currencies shall be:

```text
USD

EUR

GBP

CAD

JPY

```
A quote using another currency shall be routed to exception.

Exception code:

```text
UNSUPPORTED_CURRENCY

```
### BR-013 - USD Quote Handling

When the supplier quote currency is USD:

```text
FX Rate = 1.000000

```
No external FX conversion shall be required.

### BR-014 - Foreign Currency Conversion

For supported non-USD currencies, the system shall retrieve an FX rate that converts the supplier currency into USD.

### BR-015 - FX Rate Validation

A valid FX rate must:

- be present
- be numeric
- be greater than zero

If a valid rate cannot be obtained:

```text
FX_RATE_UNAVAILABLE

```
### BR-016 - FX Precision

FX rates shall be retained to a maximum of six decimal places for project calculations.

Example:

```text
1.163427

```
### BR-017 - Normalized Unit Cost

Normalized supplier unit cost shall be calculated as:

```text
Normalized Unit Cost =

Supplier Unit Price ÃƒÆ’Ã¢â‚¬â€ FX Rate

```
Financial output shall be rounded to two decimal places after calculation.

---

# 5. Pricing Rules

### BR-018 - Valid Reference Cost

Internal reference unit cost must be greater than zero before price variance can be calculated.

If reference cost is missing or less than or equal to zero:

```text
INVALID_REFERENCE_COST

```
### BR-019 - Price Variance

Price variance percentage shall be calculated as:

```text
Price Variance % =

((Normalized Supplier Cost - Reference Cost)

&#x20;**/ Reference Cost) ÃƒÆ’Ã¢â‚¬â€ 100**

```
### BR-020 - Price Variance Tolerance

The maximum positive supplier price variance allowed for normal approval routing shall be:

```text
10.00%

```
If:

```text
Price Variance > 10.00%

```
the request shall be routed to exception.

Exception code:

```text
PRICE_VARIANCE_EXCEEDED

```
A negative price variance does not generate this exception because it indicates the supplier price is below the internal reference cost.

---

# 6. Purchase Value Rules

### BR-021 - Total Purchase Value

Total purchase value shall be calculated as:

```text
Total Purchase Value =

Required Quantity ÃƒÆ’Ã¢â‚¬â€ Normalized Unit Cost

```
The final purchase value shall be rounded to two decimal places.

---

# 7. Approval Rules

### BR-022 - Automatic Approval

A procurement request shall receive:

```text
AUTO_APPROVED

```
when:

- all required validations pass
- no blocking exception exists
- total purchase value is less than or equal to $10,000.00

### BR-023 - Manager Approval

A request shall receive:

```text
MANAGER_APPROVAL_REQUIRED

```
when:

```text
Total Purchase Value > $10,000.00

AND

Total Purchase Value <= $25,000.00

```
and no blocking exception exists.

### BR-024 - Director Approval

A request shall receive:

```text
DIRECTOR_APPROVAL_REQUIRED

```
when:

```text
Total Purchase Value > $25,000.00

```
and no blocking exception exists.

### BR-025 - Exception Priority

A blocking exception overrides financial approval routing.

For example, a $5,000 purchase with insufficient supplier inventory shall be assigned:

```text
EXCEPTION

```
not:

```text
AUTO_APPROVED

```
---

# 8. Duplicate Request Rules

### BR-026 - Duplicate Definition

A procurement request shall be treated as a duplicate when an active request already exists for the same replenishment event.

For this project, duplicate detection shall use the procurement request identifier as the primary idempotency key.

### BR-027 - Duplicate Processing

A previously processed procurement request ID shall not create a second procurement decision.

Exception code:

```text
DUPLICATE_REQUEST

```
---

# 9. Exception Rules

### BR-028 - Blocking Exceptions

The following exceptions shall prevent approval processing:

```text
INVALID_REPLENISHMENT_QUANTITY

MISSING_REQUIRED_DATA

INVALID_SKU

INVALID_SUPPLIER_PRICE

SUPPLIER_OUT_OF_STOCK

INSUFFICIENT_AVAILABLE_QUANTITY

MOQ_NOT_MET

LEAD_TIME_EXCEEDED

QUOTE_EXPIRED

UNSUPPORTED_CURRENCY

FX_RATE_UNAVAILABLE

INVALID_REFERENCE_COST

PRICE_VARIANCE_EXCEEDED

DUPLICATE_REQUEST

```
### BR-029 - Multiple Exceptions

A procurement request may contain multiple exception codes when multiple independent validations fail.

Example:

```text
MOQ_NOT_MET

LEAD_TIME_EXCEEDED

PRICE_VARIANCE_EXCEEDED

```
### BR-030 - Exception Status

New exceptions shall initially receive:

```text
OPEN

```
Future workflow states may include:

```text
OPEN

UNDER_REVIEW

RESOLVED

CLOSED

```
---

# 10. Exception Severity

For this project, exceptions shall be categorized using the following severity levels.

### Critical

Used when processing cannot safely continue because required financial or integration data is unavailable.

Examples:

```text
FX_RATE_UNAVAILABLE

MISSING_REQUIRED_DATA

```
### High

Used when a procurement rule prevents purchasing from continuing.

Examples:

```text
SUPPLIER_OUT_OF_STOCK

INSUFFICIENT_AVAILABLE_QUANTITY

QUOTE_EXPIRED

PRICE_VARIANCE_EXCEEDED

INVALID_SKU

```
### Medium

Used when the request requires operational review but does not indicate corrupt system data.

Examples:

```text
MOQ_NOT_MET

LEAD_TIME_EXCEEDED

DUPLICATE_REQUEST

```
---

# 11. Validation Sequence

The procurement workflow shall evaluate rules in the following general sequence:

```text
1. Validate procurement request

2. Validate SKU

3. Validate supplier response

4. Validate supplier availability

5. Validate MOQ

6. Validate lead time

7. Validate quote expiration

8. Validate currency

9. Retrieve FX rate if required

10. Normalize supplier cost

11. Validate reference cost

12. Calculate price variance

13. Validate price tolerance

14. Calculate total purchase value

15. Check for blocking exceptions

16. Determine approval level

17. Generate procurement decision

```
Where practical, independent validations may still be evaluated so that multiple exception conditions can be reported in a single decision.

---

# 12. Decision Precedence

The final decision shall follow this priority:

```text
1. EXCEPTION

2. DIRECTOR_APPROVAL_REQUIRED

3. MANAGER_APPROVAL_REQUIRED

4. AUTO_APPROVED

```
`EXCEPTION` has the highest priority because a failed validation must be resolved before financial approval routing is meaningful.

---

# 13. Business Rule Summary

| Rule Area | Project Threshold / Policy |

|---|---|

| Replenishment trigger | Current inventory <= reorder point |

| Required quantity | Target stock - current inventory |

| Maximum lead time | 14 calendar days |

| Base currency | USD |

| Supported currencies | USD, EUR, GBP, CAD, JPY |

| Price variance tolerance | Maximum +10.00% |

| Auto approval | <= $10,000 |

| Manager approval | > $10,000 and <= $25,000 |

| Director approval | > $25,000 |

| Financial rounding | 2 decimal places |

| FX precision | Up to 6 decimal places |

| Duplicate key | Procurement request ID |
