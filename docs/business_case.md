# Business Case ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â Supplier Procurement Integration & Approval Automation

## 1. Business Problem

The procurement team currently relies on a largely manual process to evaluate replenishment purchases when inventory falls below required levels.

Procurement analysts must review inventory requirements, obtain supplier pricing and availability, evaluate minimum-order quantities and lead times, convert foreign-currency quotes into USD, compare supplier pricing against internal reference costs, and determine the appropriate approval path.

Because these activities are performed across multiple systems and manual steps, the process can result in:

- slow purchasing decisions
- inconsistent application of purchasing rules
- manual currency-conversion errors
- expired supplier quotes being used
- insufficient supplier availability being discovered late
- purchases being routed to the wrong approval level
- limited traceability of procurement decisions
- increased effort for routine purchases that could be evaluated automatically

## 2. Proposed Solution

Implement a procurement integration workflow that connects inventory requirements with supplier quote information and an external foreign-exchange service.

The solution will:

1. Identify products requiring replenishment.

2. Determine the required purchase quantity.

3. Request supplier quote information.

4. Validate supplier availability.

5. Validate minimum-order quantity requirements.

6. Validate supplier lead time.

7. Validate quote expiration.

8. Retrieve the applicable FX rate when the supplier quote is not in USD.

9. Normalize supplier pricing into USD.

10. Compare normalized pricing against internal reference cost.

11. Calculate the total proposed purchase value.

12. Apply purchasing and approval business rules.

13. Return an automated procurement decision.

14. Route failed validations to an exception workflow.

15. Preserve sufficient information for audit and troubleshooting.

## 3. Target Business Outcome

The proposed workflow is intended to reduce manual effort while making procurement decisions more consistent, traceable, and technically verifiable.

Expected business benefits include:

- faster replenishment decisions
- standardized purchasing-rule enforcement
- reduced manual currency-conversion effort
- earlier identification of supplier constraints
- clearer approval routing
- improved exception visibility
- improved auditability of purchasing decisions
- reduced risk of duplicate or invalid purchase requests

## 4. In-Scope Process

The project covers the workflow from an identified inventory replenishment requirement through procurement decisioning.

```text
Inventory Replenishment Requirement

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Supplier Quote Request

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Supplier Availability / MOQ / Lead Time / Price

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Quote Validation

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

FX Rate Retrieval

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

USD Price Normalization

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Price Variance Validation

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Purchase Value Calculation

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Approval Rules

&#x20;             **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Approve / Approval Required / Exception

```
## 5. Systems in Scope

### ERP / Inventory System

Acts as the system of record for:

- product / SKU
- current inventory
- reorder point
- target stock level
- required replenishment quantity
- internal reference cost

### Supplier Quote Service

Provides:

- supplier identifier
- SKU
- quoted unit price
- quote currency
- available quantity
- minimum-order quantity
- lead time
- quote expiration date

The project will define this interface using an API contract.

### Foreign Exchange Service

Provides currency-conversion rates required to normalize non-USD supplier quotes into USD.

### Procurement Decision Component

Applies business rules and produces the final purchasing decision.

Possible outcomes include:

- `AUTO_APPROVED`
- `MANAGER_APPROVAL_REQUIRED`
- `DIRECTOR_APPROVAL_REQUIRED`
- `EXCEPTION`

### Procurement Exception Process

Captures requests that cannot continue through the normal automated workflow because one or more validation rules failed.

## 6. Initial Business Rules

The exact thresholds will be documented separately, but the solution will support rules covering:

- inventory below reorder point
- required replenishment quantity
- supplier stock availability
- minimum-order quantity
- supplier lead-time limits
- quote expiration
- supported currencies
- FX conversion
- purchase-value approval thresholds
- supplier-price variance against internal reference cost
- duplicate procurement requests

## 7. Primary Stakeholders

### Procurement Analyst

Reviews supplier quotes, investigates exceptions, and supports purchasing decisions.

### Procurement Manager

Approves purchases that exceed automatic approval thresholds or require manual review.

### Inventory / Operations Team

Maintains inventory requirements and depends on timely replenishment.

### Finance

Requires consistent currency conversion, purchase valuation, and financial controls.

### Application / Integration Team

Maintains system interfaces, API integrations, data mappings, and technical error handling.

### QA / UAT Participants

Validate that requirements and business rules are correctly implemented.

## 8. Project Objectives

This portfolio project will demonstrate the ability to:

- translate a business problem into system requirements
- document AS-IS and TO-BE workflows
- define functional and non-functional requirements
- write user stories and acceptance criteria
- define REST API contracts
- work with JSON request and response payloads
- perform source-to-target data mapping
- use Postman for API testing
- design positive, negative, and boundary test scenarios
- apply purchasing business rules
- validate integration results with SQL
- document system exceptions and error handling
- produce UAT scenarios
- maintain requirements traceability
- communicate technical findings in business terms

## 9. Scope Boundaries

The project will focus on:

\*\*Inventory requirement ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ Supplier quote ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ FX conversion ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ Procurement validation ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ Approval / Exception\*\*

The following areas are outside the initial scope:

- supplier onboarding
- contract negotiation
- purchase-order transmission to the supplier
- goods receipt
- invoice matching
- accounts payable
- payment processing
- warehouse execution
- supplier performance scorecards

These capabilities could be future extensions but are intentionally excluded to keep the project focused and interview-defensible.

## 10. Success Criteria

The project will be considered successful when it demonstrates that:

- procurement requirements are documented and traceable
- supplier quote data can be represented through a defined API contract
- foreign-currency quotes can be normalized to USD
- purchasing rules produce consistent decision outcomes
- validation failures generate understandable exceptions
- API behavior can be verified using Postman
- technical results can be validated against system data
- requirements can be traced through tests and UAT scenarios
- the complete workflow can be explained clearly from both business and technical perspectives
