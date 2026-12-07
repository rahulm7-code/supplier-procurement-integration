# Supplier Procurement Integration Test Strategy
## Purpose
This document defines the testing approach for the Supplier Procurement Integration & Approval Automation solution.
The objective is to verify that API behavior, business rules, integration logic, approval routing, database persistence, and exception handling operate according to the documented requirements.
## Test Levels
| Test Level | Purpose | Primary Tool |
|---|---|---|
| API Contract Testing | Validate supplier API request and response behavior, HTTP status codes, required fields, and negative scenarios | Postman |
| External API Validation | Validate FX API connectivity, response structure, currency pair, rate, and error behavior | Postman |
| Unit Testing | Validate individual procurement business rules independently | Python `unittest` |
| Service-Orchestration Testing | Validate duplicate detection, decision evaluation, and persistence coordination without live dependencies | Python `unittest` with mocks |
| Integration Testing | Validate the end-to-end flow across supplier API, FX API, Python logic, and SQL Server | Python, mock API, SQL Server |
| Database Validation | Validate stored decisions, approval thresholds, exception consistency, and duplicate protection | SQL Server |
| User Acceptance Testing | Validate business scenarios against expected procurement outcomes | UAT scenarios and expected results |
## Current Automated Test Coverage
The Python automated test suite currently validates:
- duplicate request detection,
- new request processing,
- auto-approval routing,
- manager approval routing,
- director approval routing,
- exact approval threshold boundaries,
- exception override behavior,
- supplier availability validation,
- minimum order quantity validation,
- lead-time validation,
- quote-expiration validation,
- supported-currency validation,
- valid supplier quote behavior,
- price variance within tolerance,
- price variance at the exact tolerance boundary,
- price variance above tolerance,
- invalid supplier cost,
- invalid reference cost,
- duplicate-request service orchestration,
- new-request evaluation and persistence orchestration.
The current automated suite contains 21 passing tests.
