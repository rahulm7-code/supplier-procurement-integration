# Supplier Procurement Integration Design
## Purpose
This document describes the technical integration design for the Supplier Procurement Integration & Approval Automation solution.
The solution receives procurement request data, retrieves supplier quote information, obtains foreign exchange rates when required, applies procurement and approval business rules, and persists the final decision to SQL Server for audit and validation.
## High-Level Architecture
```text
Procurement Request
        |
        v
Procurement Service
        |
        +--> SQL Server
        |    Duplicate Request Check
        |
        v
Procurement Decision Engine
        |
        +--> Supplier Quote API
        |
        +--> FX Rate API
        |
        v
Business Rule Evaluation
        |
        v
Approval / Exception Decision
        |
        v
SQL Server Audit Persistence
```
## Component Responsibilities
| Component | Responsibility |
|---|---|
| Procurement Service | Coordinates the end-to-end request flow, checks SQL Server for duplicate request IDs, invokes the decision engine, and persists new decisions. |
| Supplier Quote API | Provides supplier pricing, currency, available quantity, MOQ, lead time, and quote expiration information. |
| FX Rate API | Provides the exchange rate required to normalize supplier prices into USD. |
| Procurement Decision Engine | Applies supplier validation, currency conversion, price variance, and approval-routing rules. |
| SQL Server | Stores procurement decisions, provides duplicate-request history, and supports audit and validation queries. |
| Automated Tests | Validate business rules and service orchestration without requiring live external dependencies for every test run. |
## Request Processing Sequence
1. The procurement service receives a procurement request containing the request ID, supplier ID, SKU, requested quantity, and reference unit cost.
2. The service checks SQL Server to determine whether the `procurement_request_id` already exists.
3. If the request already exists:
   - Processing stops.
   - The service returns `DUPLICATE_REQUEST`.
   - The approval status is set to `EXCEPTION`.
   - No second database record is inserted.
4. If the request is new, the procurement decision engine requests a supplier quote from the Supplier Quote API.
5. The supplier quote is evaluated for:
   - available quantity,
   - minimum order quantity,
   - lead time,
   - quote expiration,
   - supported currency.
6. If the supplier currency is unsupported:
   - FX processing is skipped,
   - USD financial values remain unavailable,
   - the request is routed to `EXCEPTION`.
7. For supported currencies, the decision engine retrieves the applicable USD exchange rate. If the supplier currency is already USD, the rate is treated as `1`.
8. The same FX rate is reused to calculate:
   - normalized supplier unit cost in USD,
   - total purchase value in USD.
9. The normalized supplier unit cost is compared with the reference unit cost to determine whether the positive price variance exceeds the 10% tolerance.
10. If any blocking exception exists, the final approval status is `EXCEPTION`.
11. If no blocking exception exists, the purchase value determines the approval path:
   - up to and including $10,000: `AUTO_APPROVED`
   - greater than $10,000 and up to and including $25,000: `MANAGER_APPROVAL_REQUIRED`
   - greater than $25,000: `DIRECTOR_APPROVAL_REQUIRED`
12. The procurement service persists the final decision to SQL Server for audit, reconciliation, and reporting.
## Interface Details
### Supplier Quote API
The Supplier Quote API is represented by a local Python mock service during development and testing.
\*\*Base URL\*\*
```text
http://127.0.0.1:4010
```
\*\*Endpoint\*\*
```text
GET /suppliers/{supplierId}/quotes/{sku}?requestedQuantity={quantity}
```
\*\*Purpose\*\*
Retrieves supplier quote information required for procurement evaluation.
\*\*Successful Response Data\*\*
| Field | Purpose |
|---|---|
| `quote_id` | Identifies the supplier quote |
| `supplier_id` | Identifies the supplier |
| `sku` | Identifies the requested item |
| `unit_price` | Supplier price per unit |
| `currency` | Currency of the supplier price |
| `available_quantity` | Quantity currently available from the supplier |
| `minimum_order_quantity` | Supplier minimum order quantity |
| `lead_time_days` | Expected supplier lead time |
| `quote_expiration_date` | Date through which the quote remains valid |
\*\*HTTP Responses\*\*
| Status | Meaning |
|---|---|
| `200` | Supplier quote returned successfully |
| `400` | Invalid request, such as a missing or invalid requested quantity |
| `404` | Supplier or SKU could not be found |
| `500` | Supplier service error |
The local mock API is used to create deterministic supplier scenarios for development, negative testing, and integration validation.
### FX Rate API
The integration uses the Frankfurter API as the external foreign exchange rate source.
\*\*Base URL\*\*
```text
https://api.frankfurter.dev/v2
```
\*\*Endpoint\*\*
```text
GET /rate/{baseCurrency}/{quoteCurrency}
```
For procurement normalization, the target currency is USD.
Example:
```text
GET /rate/EUR/USD
```
\*\*Successful Response Data\*\*
| Field | Purpose |
|---|---|
| `date` | Date associated with the exchange rate |
| `base` | Source currency |
| `quote` | Target currency |
| `rate` | Exchange rate used for currency normalization |
When the supplier currency is already USD, the integration does not call the FX API and instead uses an exchange rate of `1`.
The retrieved FX rate is reused for both supplier unit-cost conversion and total purchase-value conversion within the same procurement evaluation.
## SQL Server Persistence
The final procurement decision is persisted to the SQL Server database after the request has been evaluated.
\*\*Database\*\*
```text
SupplierProcurementIntegration
```
\*\*Target Table\*\*
```text
dbo.procurement_decision
```
The procurement service uses Python `pyodbc` with a parameterized SQL `INSERT` statement to persist the decision.
### Persisted Decision Fields
| Field | Description |
|---|---|
| `procurement_request_id` | Unique procurement request identifier and primary key |
| `supplier_id` | Supplier associated with the request |
| `sku` | Requested item |
| `requested_quantity` | Quantity requested |
| `supplier_unit_cost_usd` | Supplier unit cost normalized to USD |
| `purchase_value_usd` | Total normalized purchase value |
| `approval_status` | Final approval or exception status |
| `exception_codes` | Comma-separated blocking exception codes, when applicable |
| `decision_timestamp` | SQL Server-generated audit timestamp |
### Duplicate Protection
Duplicate protection is implemented at two levels.
The procurement service first queries SQL Server to determine whether the `procurement_request_id` already exists.
If the request already exists, the service returns:
```text
DUPLICATE_REQUEST
```
and does not attempt another insert.
SQL Server also defines `procurement_request_id` as the table primary key. This provides an additional database-level safeguard against duplicate records.
### Database Validation Controls
SQL Server also enforces selected business controls through constraints:
- `requested_quantity` must be greater than zero.
- `approval_status` must contain one of the approved status values.
- `procurement_request_id` must be unique.
Additional validation queries are maintained in `sql/validation_queries.sql` to identify inconsistent decisions, approval-threshold mismatches, exception-data issues, and duplicate request IDs.
