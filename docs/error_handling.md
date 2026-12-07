# Error Handling and Exception Management
## Purpose
This document defines how the Supplier Procurement Integration & Approval Automation solution handles technical failures, business-rule exceptions, and persistence errors.
The solution distinguishes between:
- technical integration errors,
- business-rule exceptions,
- database persistence errors.
This separation helps ensure that operational issues are diagnosed correctly and that business exceptions are not confused with system failures.
## Error Categories
| Category | Example | Handling Approach |
|---|---|---|
| Supplier API Error | HTTP 400, 404, or 500 | Convert the API failure into a Python runtime error with the HTTP status and response body for troubleshooting. |
| Supplier Connectivity Error | Supplier mock API is unavailable | Raise a runtime error indicating that the supplier API could not be reached. |
| FX API Error | Invalid currency or external API failure | Raise a runtime error with the HTTP status and response body. |
| FX Connectivity Error | External FX service cannot be reached | Raise a runtime error indicating that the FX API connection failed. |
| Business Rule Exception | MOQ not met, lead time exceeded, quote expired | Add the applicable business exception code and set the final status to `EXCEPTION`. |
| Duplicate Request | Request ID already exists in SQL Server | Return `DUPLICATE_REQUEST`, stop further processing, and do not insert another audit record. |
| Database Constraint Error | Duplicate primary key or invalid constrained value | SQL Server rejects the write, preserving database integrity. |
| Database Connectivity Error | SQL Server unavailable or connection fails | The Python database layer raises the connection error so the failure can be investigated. |
## Technical Error vs Business Exception
A technical error means the integration cannot complete a required system operation.
Examples include:
- supplier API unavailable,
- FX API unavailable,
- malformed external API response,
- SQL Server connection failure.
A business exception means the systems are functioning correctly, but the procurement request violates a defined business rule.
Examples include:
- supplier quantity is insufficient,
- MOQ is not met,
- lead time exceeds 14 days,
- quote is expired,
- currency is unsupported,
- price variance exceeds tolerance.
Business exceptions are returned as structured exception codes and result in an `EXCEPTION` approval status.
Technical errors are surfaced separately because they require operational or technical investigation rather than business approval handling.
## Handling by Integration Step
### Supplier Quote Retrieval
If the Supplier Quote API returns an HTTP error, the integration captures the HTTP status and response body and raises a runtime error.
Examples include:
- `400 INVALID_REQUEST`
- `404 RESOURCE_NOT_FOUND`
- `500 SUPPLIER_SERVICE_ERROR`
If the supplier service cannot be reached, the integration raises a connectivity-related runtime error.
The procurement request is not evaluated further because supplier quote data is required for downstream business-rule processing.
### FX Rate Retrieval
If the supplier currency is USD, the integration uses an FX rate of `1` and does not call the external FX API.
If the supplier currency is supported and not USD, the integration calls the FX API.
If the FX API returns an HTTP error or cannot be reached, the integration raises a runtime error because USD normalization cannot be completed.
If the supplier currency is not supported by business policy, the integration does not call the FX API. Instead, it returns:
```text
UNSUPPORTED_CURRENCY
```
and routes the request to `EXCEPTION`.
### Business Rule Evaluation
Business-rule failures do not raise technical runtime errors.
Instead, the applicable exception codes are collected and returned as part of the procurement decision.
Multiple business exceptions may be returned for the same request.
Example:
```text
INSUFFICIENT_AVAILABLE_QUANTITY
LEAD_TIME_EXCEEDED
```
When one or more blocking exceptions exist, the final approval status is:
```text
EXCEPTION
```
### Duplicate Request Handling
Before evaluating a new request, the procurement service checks SQL Server for an existing `procurement_request_id`.
If the request already exists:
- processing stops,
- supplier and FX evaluation are skipped,
- no new database insert is attempted,
- `DUPLICATE_REQUEST` is returned,
- the final status is `EXCEPTION`.
SQL Server also enforces uniqueness through the primary key on `procurement_request_id`.
### SQL Persistence
If the procurement decision is successfully evaluated, the service attempts to persist the result to SQL Server.
If the database write fails, the error is surfaced to the calling process.
The current implementation does not silently retry failed database writes. This avoids creating uncertainty about whether the audit record was persisted successfully.
## Current Design Considerations
The current implementation intentionally keeps technical failures separate from business exceptions.
A future production implementation could extend the design with:
- structured application logging,
- retry policies for transient network failures,
- dead-letter or retry queues,
- centralized monitoring and alerting,
- correlation IDs for cross-system tracing,
- separate audit records for duplicate submission attempts,
- standardized technical error codes.
These items are outside the current project scope but are documented as potential production-hardening enhancements.
## Handling by Integration Step
### Supplier Quote Retrieval
If the Supplier Quote API returns an HTTP error, the integration captures the HTTP status and response body and raises a runtime error.
Examples include:
- `400 INVALID_REQUEST`
- `404 RESOURCE_NOT_FOUND`
- `500 SUPPLIER_SERVICE_ERROR`
If the supplier service cannot be reached, the integration raises a connectivity-related runtime error.
The procurement request is not evaluated further because supplier quote data is required for downstream business-rule processing.
### FX Rate Retrieval
If the supplier currency is USD, the integration uses an FX rate of `1` and does not call the external FX API.
If the supplier currency is supported and not USD, the integration calls the FX API.
If the FX API returns an HTTP error or cannot be reached, the integration raises a runtime error because USD normalization cannot be completed.
If the supplier currency is not supported by business policy, the integration does not call the FX API. Instead, it returns:
```text
UNSUPPORTED_CURRENCY
```
and routes the request to `EXCEPTION`.
### Business Rule Evaluation
Business-rule failures do not raise technical runtime errors.
Instead, the applicable exception codes are collected and returned as part of the procurement decision.
Multiple business exceptions may be returned for the same request.
Example:
```text
INSUFFICIENT_AVAILABLE_QUANTITY
LEAD_TIME_EXCEEDED
```
When one or more blocking exceptions exist, the final approval status is:
```text
EXCEPTION
```
### Duplicate Request Handling
Before evaluating a new request, the procurement service checks SQL Server for an existing `procurement_request_id`.
If the request already exists:
- processing stops,
- supplier and FX evaluation are skipped,
- no new database insert is attempted,
- `DUPLICATE_REQUEST` is returned,
- the final status is `EXCEPTION`.
SQL Server also enforces uniqueness through the primary key on `procurement_request_id`.
### SQL Persistence
If the procurement decision is successfully evaluated, the service attempts to persist the result to SQL Server.
If the database write fails, the error is surfaced to the calling process.
The current implementation does not silently retry failed database writes. This avoids creating uncertainty about whether the audit record was persisted successfully.
## Current Design Considerations
The current implementation intentionally keeps technical failures separate from business exceptions.
A future production implementation could extend the design with:
- structured application logging,
- retry policies for transient network failures,
- dead-letter or retry queues,
- centralized monitoring and alerting,
- correlation IDs for cross-system tracing,
- separate audit records for duplicate submission attempts,
- standardized technical error codes.
These items are outside the current project scope but are documented as potential production-hardening enhancements.
