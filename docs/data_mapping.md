# Procurement Integration Data Mapping
## Purpose
This document defines the source-to-target data mappings used by the Supplier Procurement Integration & Approval Automation solution.
The integration combines procurement request data, supplier quote data, foreign exchange rates, business-rule calculations, and approval decisions before persisting the final decision to SQL Server.
## System Flow
Procurement Request
â†’ Supplier Quote API
â†’ FX Rate API
â†’ Procurement Decision Engine
â†’ SQL Server Audit Table
## Field-Level Data Mapping
| Source System | Source Field | Target / Usage | Transformation or Rule |
|---|---|---|---|
| Procurement Request | `procurement_request_id` | `procurement_decision.procurement_request_id` | Passed through unchanged. Used as the unique request identifier and for duplicate detection. |
| Procurement Request | `supplier_id` | Supplier Quote API path and `procurement_decision.supplier_id` | Passed through unchanged. |
| Procurement Request | `sku` | Supplier Quote API path and `procurement_decision.sku` | Passed through unchanged. |
| Procurement Request | `requested_quantity` | Supplier Quote API query parameter and `procurement_decision.requested_quantity` | Must be greater than zero. Used for availability, MOQ, and total purchase-value calculations. |
| Procurement Request | `reference_unit_cost_usd` | Price-variance validation | Converted to `Decimal` and compared with the normalized supplier unit cost. Not currently persisted to the audit table. |
| Supplier Quote API | `quote_id` | Quote reference | Returned by the supplier service. Used as supplier quote context but not currently persisted to the audit table. |
| Supplier Quote API | `unit_price` | Supplier unit cost calculation | Converted to `Decimal`, then normalized to USD using the applicable FX rate. |
| Supplier Quote API | `currency` | FX Rate API input and currency validation | Must be one of the supported currencies: USD, EUR, GBP, CAD, or JPY. Unsupported currencies produce `UNSUPPORTED_CURRENCY`. |
| Supplier Quote API | `available_quantity` | Availability validation | Compared with `requested_quantity`. If available quantity is lower, the integration produces `INSUFFICIENT_AVAILABLE_QUANTITY`. |
| Supplier Quote API | `minimum_order_quantity` | MOQ validation | Compared with `requested_quantity`. If requested quantity is below MOQ, the integration produces `MOQ_NOT_MET`. |
| Supplier Quote API | `lead_time_days` | Lead-time validation | Must not exceed 14 calendar days. Otherwise the integration produces `LEAD_TIME_EXCEEDED`. |
| Supplier Quote API | `quote_expiration_date` | Quote-expiration validation | Parsed as a date and compared with the evaluation date. Expired quotes produce `QUOTE_EXPIRED`. |
| FX Rate API | `rate` | Currency normalization | Converted to `Decimal` and reused for unit-cost and purchase-value conversion within the same procurement evaluation. |
| Decision Engine | `supplier_unit_cost_usd` | `procurement_decision.supplier_unit_cost_usd` | Supplier unit price multiplied by the FX rate and rounded to two decimal places. May be `NULL` when currency normalization cannot proceed. |
| Decision Engine | `purchase_value_usd` | `procurement_decision.purchase_value_usd` | Requested quantity multiplied by supplier unit price and normalized to USD using the same FX rate. Rounded to two decimal places. |
| Decision Engine | `exceptions` | `procurement_decision.exception_codes` | Python exception list is joined into a comma-separated string before database persistence. No exceptions are stored as `NULL`. |
| Decision Engine | `approval_status` | `procurement_decision.approval_status` | Set to `AUTO_APPROVED`, `MANAGER_APPROVAL_REQUIRED`, `DIRECTOR_APPROVAL_REQUIRED`, or `EXCEPTION` based on business rules. |
| SQL Server | System timestamp | `procurement_decision.decision_timestamp` | Populated automatically by SQL Server using `SYSDATETIME()`. |
## Exception Mapping
| Exception Code | Trigger Condition | Final Approval Status |
|---|---|---|
| `DUPLICATE_REQUEST` | Procurement request ID already exists in SQL Server | `EXCEPTION` |
| `INSUFFICIENT_AVAILABLE_QUANTITY` | Supplier available quantity is lower than requested quantity | `EXCEPTION` |
| `MOQ_NOT_MET` | Requested quantity is below the supplier minimum order quantity | `EXCEPTION` |
| `LEAD_TIME_EXCEEDED` | Supplier lead time exceeds 14 calendar days | `EXCEPTION` |
| `QUOTE_EXPIRED` | Supplier quote expiration date is before the evaluation date | `EXCEPTION` |
| `UNSUPPORTED_CURRENCY` | Supplier currency is not USD, EUR, GBP, CAD, or JPY | `EXCEPTION` |
| `INVALID_SUPPLIER_PRICE` | Normalized supplier unit cost is zero or negative | `EXCEPTION` |
| `INVALID_REFERENCE_COST` | Reference unit cost is zero or negative | `EXCEPTION` |
| `PRICE_VARIANCE_EXCEEDED` | Supplier unit cost exceeds the reference unit cost by more than 10% | `EXCEPTION` |
## Approval Routing
When no blocking exception exists, the normalized purchase value in USD determines the approval path:
| Purchase Value in USD | Approval Status |
|---|---|
| Up to and including $10,000 | `AUTO_APPROVED` |
| Greater than $10,000 and up to and including $25,000 | `MANAGER_APPROVAL_REQUIRED` |
| Greater than $25,000 | `DIRECTOR_APPROVAL_REQUIRED` |
Any blocking exception overrides the purchase-value approval tier and results in `EXCEPTION`.
