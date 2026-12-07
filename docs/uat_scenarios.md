# Supplier Procurement Integration UAT Scenarios
## Purpose
This document defines business-facing User Acceptance Testing scenarios for the Supplier Procurement Integration & Approval Automation solution.
The objective is to confirm that procurement requests are evaluated according to the documented business rules and routed to the correct approval or exception outcome.
## UAT Scenarios
| UAT ID | Scenario | Test Data / Condition | Expected Result |
|---|---|---|---|
| UAT-01 | Valid request requiring manager approval | Valid supplier quote, no exceptions, purchase value between $10,000 and $25,000 | `MANAGER_APPROVAL_REQUIRED` |
| UAT-02 | Automatic approval | Valid request with purchase value at or below $10,000 | `AUTO_APPROVED` |
| UAT-03 | Director approval | Valid request with purchase value above $25,000 | `DIRECTOR_APPROVAL_REQUIRED` |
| UAT-04 | Insufficient supplier quantity | Available quantity is lower than requested quantity | `INSUFFICIENT_AVAILABLE_QUANTITY` and final status `EXCEPTION` |
| UAT-05 | MOQ not met | Requested quantity is below supplier minimum order quantity | `MOQ_NOT_MET` and final status `EXCEPTION` |
| UAT-06 | Lead time exceeded | Supplier lead time is greater than 14 days | `LEAD_TIME_EXCEEDED` and final status `EXCEPTION` |
| UAT-07 | Expired supplier quote | Quote expiration date is before the evaluation date | `QUOTE_EXPIRED` and final status `EXCEPTION` |
| UAT-08 | Unsupported currency | Supplier quote uses a currency outside USD, EUR, GBP, CAD, and JPY | `UNSUPPORTED_CURRENCY` and final status `EXCEPTION` |
| UAT-09 | Price variance exceeded | Normalized supplier unit cost exceeds reference cost by more than 10% | `PRICE_VARIANCE_EXCEEDED` and final status `EXCEPTION` |
| UAT-10 | Duplicate procurement request | Procurement request ID already exists in SQL Server | `DUPLICATE_REQUEST`, no second database insert |
## Business Validation Steps
For each UAT scenario, the tester should:
1. Submit or simulate the procurement request using the defined test data.
2. Confirm the supplier quote data used by the integration.
3. Confirm the expected business rule is triggered or passed.
4. Verify the final approval status returned by the integration.
5. Verify the SQL Server audit record matches the returned decision.
6. Confirm exception codes are stored correctly when applicable.
7. Confirm no duplicate database record is created for duplicate requests.
## UAT Acceptance Criteria
The solution is considered acceptable for the current project scope when:
- valid procurement requests are routed to the correct approval tier,
- blocking business-rule failures result in `EXCEPTION`,
- duplicate requests are detected before a second database insert,
- supported currencies are normalized to USD correctly,
- unsupported currencies do not proceed through FX conversion,
- persisted SQL records match the decisions returned by the integration,
- approval thresholds are applied correctly at boundary values,
- business exceptions are distinguishable from technical integration failures.
## UAT Sign-Off
UAT sign-off indicates that the implemented procurement rules, approval routing, exception handling, and audit persistence behave according to the documented requirements and business rules for the defined project scope.
