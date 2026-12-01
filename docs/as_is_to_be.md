# AS-IS / TO-BE Process ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Â Supplier Procurement Integration

## 1. AS-IS Process

The current procurement workflow is primarily manual and requires the procurement analyst to move between inventory records, supplier communications, currency conversion sources, and internal approval processes.

```text
Inventory Falls Below Reorder Point

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Inventory / Operations Identifies Need

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Procurement Analyst Reviews SKU and Quantity

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Analyst Requests Supplier Quote

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Supplier Returns Price / Availability / Lead Time

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Analyst Reviews MOQ and Availability

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Analyst Manually Converts Currency if Required

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Analyst Compares Quote Against Reference Cost

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Analyst Calculates Total Purchase Value

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Analyst Determines Approval Level

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Manual Approval / Exception Follow-Up

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Purchase Decision Recorded

```
## 2. AS-IS Pain Points

### Manual Data Collection

Procurement analysts must obtain information from multiple sources before making a purchasing decision.

### Manual Currency Conversion

Foreign-currency supplier quotes require manual rate lookup and calculation, increasing the risk of using an incorrect rate or date.

### Inconsistent Rule Application

MOQ, availability, lead-time, price-variance, and approval rules may be interpreted differently by different analysts.

### Slow Exception Detection

Issues such as insufficient availability, expired quotes, or unacceptable lead times may not be identified until late in the process.

### Limited Traceability

The reason a purchase was approved, escalated, or rejected may not be consistently captured in a structured format.

### Duplicate Work

The same request may be evaluated multiple times if duplicate replenishment requests are created.

### Manual Approval Routing

Analysts must determine which approval level is required based on purchase value and exception conditions.

## 3. TO-BE Process

The proposed solution introduces an integration and rules-based decision workflow.

```text
Inventory Falls Below Reorder Point

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

System Calculates Replenishment Requirement

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Procurement Integration Creates Request

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Supplier Quote API Called

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Quote Response Received

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Availability / MOQ / Lead-Time Validation

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Quote Expiration Validation

&#x20;           **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Is Currency USD?

&#x20;      **ÃƒÂ¢Ã¢â‚¬ÂÃ…â€™ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ‚Â´ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ‚Â**

&#x20;     **Yes        No**

&#x20;      **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“          ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

Use Quote     Call FX API

Price             ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“

&#x20;      **ÃƒÂ¢Ã¢â‚¬ÂÃ¢â‚¬ÂÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ Convert Price to USD**

&#x20;                   **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

&#x20;         **Compare Against Reference Cost**

&#x20;                   **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

&#x20;          **Calculate Purchase Value**

&#x20;                   **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

&#x20;            **Apply Approval Rules**

&#x20;                   **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

&#x20;       **ÃƒÂ¢Ã¢â‚¬ÂÃ…â€™ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ‚Â¼ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ¢â€šÂ¬ÃƒÂ¢Ã¢â‚¬ÂÃ‚Â**

&#x20;       **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“           ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“              ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

&#x20;**AUTO_APPROVED   APPROVAL       EXCEPTION**

&#x20;                 **REQUIRED**

&#x20;       **ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“           ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“              ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬Å“**

&#x20;**Decision Log   Approval Queue  Exception Queue**

```
## 4. TO-BE Automation Opportunities

The proposed process automates or standardizes the following activities:

- replenishment requirement evaluation
- supplier quote retrieval
- supplier availability validation
- minimum-order quantity validation
- lead-time validation
- quote-expiration validation
- FX-rate retrieval
- USD price normalization
- reference-cost comparison
- total purchase-value calculation
- approval-level determination
- exception classification
- decision logging

## 5. Decision Outcomes

### AUTO_APPROVED

The request satisfies all purchasing rules and falls within the automatic approval threshold.

### MANAGER_APPROVAL_REQUIRED

The request passes validation but exceeds the automatic approval threshold.

### DIRECTOR_APPROVAL_REQUIRED

The request passes validation but exceeds the manager approval threshold.

### EXCEPTION

One or more business validations fail and the request must be reviewed before purchasing can continue.

Possible exception reasons include:

- supplier inventory insufficient
- MOQ not met
- supplier lead time exceeds requirement
- quote expired
- unsupported currency
- FX rate unavailable
- price variance exceeds tolerance
- invalid SKU
- duplicate request
- missing required data

## 6. AS-IS vs TO-BE Comparison

| Area | AS-IS | TO-BE |

|---|---|---|

| Replenishment review | Manual | Rules driven |

| Supplier quote retrieval | Manual communication / lookup | API based |

| Availability validation | Analyst review | Automated validation |

| MOQ validation | Analyst review | Automated rule |

| Lead-time validation | Analyst review | Automated rule |

| Currency conversion | Manual calculation | FX API integration |

| Price comparison | Manual | Automated variance check |

| Approval routing | Analyst determines approver | Rule-based routing |

| Exceptions | Free-form follow-up | Structured exception codes |

| Traceability | Limited | Structured decision record |

| Duplicate detection | Manual | System validation |

| Testing | Primarily user validation | API + integration + UAT coverage |

## 7. Business Impact

The TO-BE process is designed to reduce repetitive analyst effort while preserving human review for purchases that carry higher financial or operational risk.

The automation is intended to allow procurement analysts to focus on exceptions rather than routine transactions.

## 8. Control Principle

The solution does not remove human approval where business policy requires it.

Automation is limited to:

- validating objective business rules
- performing repeatable calculations
- routing transactions
- identifying exceptions
- recording decision context

Purchases requiring managerial judgment remain subject to human approval.

## 9. Future-State Design Principle

The integration should follow an exception-based operating model:

> Routine transactions should flow through standardized rules, while analysts focus their attention on transactions that fail validation or exceed approval thresholds.

This principle will guide the functional requirements, API design, testing strategy, and exception-management workflow developed in later project phases.
