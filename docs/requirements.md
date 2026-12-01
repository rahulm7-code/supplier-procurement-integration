# Functional and Non-Functional Requirements

## 1. Purpose

This document defines the business-system requirements for the Supplier Procurement Integration & Approval Automation solution.

The requirements cover:

- replenishment evaluation
- supplier quote retrieval
- supplier validation
- FX conversion
- purchasing calculations
- approval routing
- exception management
- auditability
- integration reliability

---

# 2. Functional Requirements

## Inventory and Replenishment

### FR-001 - Identify Replenishment Requirement

The system shall identify a product as requiring replenishment when current inventory is at or below the configured reorder point.

### FR-002 - Calculate Required Quantity

The system shall calculate required replenishment quantity using:

```text
Required Quantity = Target Stock Level - Current Inventory

```
### FR-003 - Prevent Invalid Replenishment Quantity

The system shall not create a procurement request when the calculated replenishment quantity is less than or equal to zero.

---

# 3. Supplier Quote Integration

### FR-004 - Request Supplier Quote

The system shall request supplier quote information for the product requiring replenishment.

The request shall include at minimum:

- SKU
- requested quantity
- supplier identifier

### FR-005 - Validate Supplier Response

The system shall validate that the supplier response contains:

- supplier ID
- SKU
- unit price
- currency
- available quantity
- minimum-order quantity
- lead time
- quote expiration date

### FR-006 - Validate SKU

The system shall verify that the SKU returned by the supplier matches the requested SKU.

### FR-007 - Validate Supplier Availability

The system shall compare supplier available quantity against the required replenishment quantity.

If available quantity is insufficient, the procurement request shall be routed to an exception state.

### FR-008 - Validate Minimum-Order Quantity

The system shall verify that the requested quantity satisfies the supplier minimum-order quantity.

### FR-009 - Validate Lead Time

The system shall compare supplier lead time against the maximum allowable lead time for the procurement request.

### FR-010 - Validate Quote Expiration

The system shall confirm that the supplier quote has not expired before procurement decisioning occurs.

---

# 4. Foreign Exchange Integration

### FR-011 - Identify Currency Conversion Requirement

The system shall determine whether the supplier quote currency differs from the organization's base currency.

The base currency for this project shall be USD.

### FR-012 - Retrieve FX Rate

For non-USD supplier quotes, the system shall retrieve an applicable FX rate from the configured FX service.

### FR-013 - Preserve FX Rate

The system shall retain the FX rate used for the procurement decision.

### FR-014 - Normalize Supplier Price

The system shall calculate normalized unit cost in USD.

```text
Normalized Unit Cost =

Supplier Unit Price ÃƒÆ’Ã¢â‚¬â€ FX Rate

```
### FR-015 - Handle USD Quotes

If the supplier quote is already denominated in USD, the system shall use an FX rate of 1.00 and shall not require an external currency conversion.

### FR-016 - Handle Unsupported Currency

If the supplier quote contains an unsupported currency, the request shall be routed to an exception state.

### FR-017 - Handle FX Service Failure

If the FX service fails or does not return a valid rate, the system shall not automatically approve the procurement request.

The request shall be placed in an exception state.

---

# 5. Pricing and Purchase Calculations

### FR-018 - Calculate Total Purchase Value

The system shall calculate total proposed purchase value using:

```text
Total Purchase Value =

Required Quantity ÃƒÆ’Ã¢â‚¬â€ Normalized Unit Cost

```
### FR-019 - Compare Against Reference Cost

The system shall compare the normalized supplier unit cost against the internal reference unit cost.

### FR-020 - Calculate Price Variance

The system shall calculate price variance percentage using:

```text
Price Variance % =

((Normalized Supplier Cost - Reference Cost)

&#x20;**/ Reference Cost) ÃƒÆ’Ã¢â‚¬â€ 100**

```
### FR-021 - Validate Price Variance

If supplier price variance exceeds the configured tolerance, the procurement request shall be routed to an exception state.

---

# 6. Approval Routing

### FR-022 - Determine Approval Level

The system shall determine the required approval level based on total purchase value and applicable business rules.

### FR-023 - Auto-Approve Eligible Requests

The system shall assign `AUTO_APPROVED` when:

- all supplier validations pass
- FX validation passes when required
- price variance is within tolerance
- purchase value is within the automatic approval threshold
- no blocking exception exists

### FR-024 - Route Manager Approval

The system shall assign `MANAGER_APPROVAL_REQUIRED` when the transaction passes all validations but exceeds the automatic approval threshold and remains within the manager approval range.

### FR-025 - Route Director Approval

The system shall assign `DIRECTOR_APPROVAL_REQUIRED` when the transaction passes all validations but exceeds the manager approval threshold.

### FR-026 - Exception Overrides Approval

A blocking business exception shall prevent automatic or approval-based progression until the exception is resolved.

---

# 7. Duplicate Prevention

### FR-027 - Detect Duplicate Procurement Request

The system shall detect duplicate active procurement requests for the same replenishment requirement.

### FR-028 - Reject Duplicate Processing

A duplicate request shall not be processed as a new procurement transaction.

The system shall return or record a duplicate-request exception.

---

# 8. Exception Management

### FR-029 - Generate Structured Exception

When a validation fails, the system shall generate a structured exception containing:

- procurement request ID
- exception code
- exception description
- severity
- creation timestamp
- exception status

### FR-030 - Support Exception Codes

The solution shall support at minimum:

```text
INVALID_SKU

SUPPLIER_OUT_OF_STOCK

INSUFFICIENT_AVAILABLE_QUANTITY

MOQ_NOT_MET

LEAD_TIME_EXCEEDED

QUOTE_EXPIRED

UNSUPPORTED_CURRENCY

FX_RATE_UNAVAILABLE

PRICE_VARIANCE_EXCEEDED

DUPLICATE_REQUEST

MISSING_REQUIRED_DATA

```
### FR-031 - Preserve Multiple Exceptions

If multiple validations fail for a procurement request, the system shall be capable of recording more than one exception.

---

# 9. Decision and Audit Data

### FR-032 - Generate Procurement Decision

The system shall return a procurement decision containing at minimum:

- procurement request ID
- SKU
- supplier ID
- required quantity
- supplier unit price
- supplier currency
- FX rate
- normalized unit cost
- total purchase value
- price variance percentage
- decision status
- exception information

### FR-033 - Record Decision Timestamp

The system shall record when the procurement decision was generated.

### FR-034 - Preserve Decision Inputs

The system shall preserve sufficient input and calculated values to allow the procurement decision to be reconstructed and reviewed.

---

# 10. Integration Error Handling

### FR-035 - Handle Invalid Supplier Response

If the supplier API returns malformed or incomplete data, the request shall not continue through automated approval.

### FR-036 - Handle Supplier Service Failure

If the supplier service is unavailable, the system shall place the procurement request in an exception state.

### FR-037 - Handle HTTP Error Responses

The integration shall distinguish between successful and unsuccessful HTTP responses.

At minimum, testing shall cover behavior associated with:

- 2xx success responses
- 4xx validation or request errors
- 5xx dependency or service errors

---

# 11. Non-Functional Requirements

### NFR-001 - Data Integrity

The system shall preserve numeric precision for pricing, FX rates, and purchase-value calculations.

### NFR-002 - Traceability

Each procurement decision shall be traceable to:

- original replenishment requirement
- supplier quote
- FX rate when applicable
- business-rule outcome
- generated exception records
- final decision status

### NFR-003 - Security

API credentials, tokens, and secrets shall not be committed to source control.

Environment-specific credentials shall be stored using local environment or Postman environment variables.

### NFR-004 - Maintainability

Business thresholds such as approval limits, price-variance tolerance, and lead-time limits should be configurable rather than hardcoded where practical.

### NFR-005 - Testability

Each functional requirement shall be traceable to at least one test case or UAT scenario.

### NFR-006 - Error Transparency

Integration failures shall return or record an understandable error or exception reason rather than silently failing.

### NFR-007 - Reproducibility

The project shall include sufficient setup documentation for another user to reproduce the integration and tests locally.

### NFR-008 - Performance

For portfolio testing, normal procurement decision requests should complete without unnecessary blocking or repeated external calls.

The project will document measured response behavior where practical rather than claiming an enterprise production SLA.

### NFR-009 - Auditability

Calculations and approval decisions shall retain sufficient data for review and troubleshooting.

### NFR-010 - Idempotency / Duplicate Protection

Repeated submission of the same active procurement request shall not create duplicate purchasing decisions.

---

# 12. Requirements Design Principle

The solution shall separate:

- external API behavior
- business-rule validation
- purchasing calculations
- approval routing
- exception handling

This separation is intended to make the integration easier to test, troubleshoot, and maintain.
