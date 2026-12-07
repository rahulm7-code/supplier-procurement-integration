# Supplier Procurement Integration & Approval Automation

**Technical Business Systems Analysis | REST API Integration | Business Process Automation | SQL Server | QA & UAT**

An end-to-end portfolio project that translates a procurement business problem into a working systems integration, combining requirements analysis, API design, business-rule automation, database controls and software testing.

The solution retrieves supplier quotes through a REST API, normalizes foreign-currency prices to USD using an external FX API, evaluates purchasing policies, determines the appropriate approval or exception status, and stores procurement decisions in SQL Server for audit and reconciliation.

| 21 automated Python tests | 10 analysis and design documents | 10 UAT scenarios | 2 REST API integrations |
| --- | --- | --- | --- |

[Business requirements](docs/requirements.md) · [Integration design](docs/integration_design.md) · [API specification](api/supplier-api-openapi.yaml) · [Traceability matrix](docs/traceability_matrix.md) · [Run locally](#run-locally)

## Business Problem & Solution

In a manual procurement process, analysts must collect supplier quotes, review inventory replenishment needs, convert currencies, compare prices, identify policy violations and determine approval levels across multiple systems. These manual steps introduce inconsistent decisions, duplicate processing, delays and limited audit visibility.

This project models a future-state procurement process and implements its core decision-making integration.

| AS-IS process | TO-BE solution |
| --- | --- |
| Manual supplier quote retrieval | REST API-based quote retrieval |
| Manual currency conversion and price comparison | FX integration and automated USD price normalization |
| Manual purchasing-policy checks | Consistent, rule-based validation and structured exceptions |
| Manual approval routing | Purchase-value-based approval decisions |
| Duplicate processing risk | SQL-backed duplicate detection and primary-key protection |
| Limited decision traceability | Timestamped SQL audit records and validation queries |

**Expected business value:** Reduced manual effort, consistent application of purchasing policies, earlier exception detection, better financial controls and improved decision traceability. These are intended benefits of the prototype, not measured production outcomes.

## System Architecture

```mermaid
flowchart TD
    A[Procurement request] --> B[Python procurement service]
    B --> C{Existing request ID?}
    C <-->|Duplicate lookup| DB[(SQL Server)]
    C -->|Yes| D[Duplicate exception - stop]
    C -->|No| E[Procurement decision engine]
    E <-->|Supplier quote| F[Local supplier REST API]
    E --> G[Validate supplier quote]
    G --> H{Supported currency?}
    H -->|No| J[Exception decision]
    H -->|Yes| I[Normalize to USD and evaluate price variance]
    I <-->|Non-USD exchange rate| FX[Frankfurter FX API]
    I --> K{Blocking exceptions?}
    K -->|Yes| J
    K -->|No| L[Determine approval tier]
    J --> M[Return decision and persist audit record]
    L --> M
    M --> DB
```

The service accepts a procurement request ID, supplier ID, SKU, requested quantity and reference unit cost in USD. It checks for duplicates before contacting external services, evaluates new requests, and persists successfully evaluated decisions. Existing request IDs return a duplicate exception without another insert.

The decision engine reuses one FX rate for both unit-cost and total purchase-value calculations. USD quotes use a rate of 1; unsupported currencies skip FX conversion. Technical API or database failures are surfaced separately from business-rule exceptions.

## Business Rules & Approval Logic

| Control | Implemented rule |
| --- | --- |
| Requested quantity | Positive integer at the supplier API; positive quantity enforced in SQL |
| Supplier availability | Available quantity must meet requested quantity |
| Minimum order quantity (MOQ) | Requested quantity must meet supplier MOQ |
| Lead time | Maximum 14 days |
| Quote validity | Expiration date must be on or after evaluation date |
| Supported currencies | USD, EUR, GBP, CAD and JPY |
| Pricing | Positive normalized supplier and reference unit costs |
| Price variance | Supplier unit cost must not exceed reference cost by more than 10% |
| Duplicate prevention | Unique procurement request ID |

Approval routing is based on the total purchase value in USD:

| Purchase value / condition | Decision |
| --- | --- |
| Up to and including $10,000 | `AUTO_APPROVED` |
| Above $10,000 through $25,000 | `MANAGER_APPROVAL_REQUIRED` |
| Above $25,000 | `DIRECTOR_APPROVAL_REQUIRED` |
| Any blocking business-rule exception | `EXCEPTION` |

Blocking exceptions take precedence over financial approval thresholds. Multiple exception codes can be returned for a single request, supporting clear business follow-up.

See the complete [business rules](docs/business_rules.md) and [exception management design](docs/error_handling.md).

## Example Procurement Decisions

The following illustrative audit records are included in the [SQL seed data](data/seed_data.sql).

| Request | Scenario | USD purchase value | Decision |
| --- | --- | ---: | --- |
| PR-1001 | 48 laptops; no blocking exceptions | $21,815.14 | Manager approval required |
| PR-2001 | 30 monitors; insufficient quantity and excessive lead time | $7,202.24 | Exception |
| PR-3001 | Unsupported supplier currency | Not calculated | Exception |

Reprocessing any existing request ID produces `DUPLICATE_REQUEST` without a second audit insert. Seed values are fixed demonstration data; live FX calculations may produce different financial values.

## Business & Systems Analysis Deliverables

The documentation connects business objectives to functional and non-functional requirements, system interfaces, implementation components and validation methods.

| Deliverable | What it demonstrates |
| --- | --- |
| [Business case](docs/business_case.md) | Problem definition, stakeholders, scope, objectives and success criteria |
| [AS-IS / TO-BE process](docs/as_is_to_be.md) | Process analysis, pain points and future-state automation design |
| [Functional & non-functional requirements](docs/requirements.md) | Structured requirements, system behavior and quality attributes |
| [Business rules](docs/business_rules.md) | Purchasing policies, decision logic, thresholds and exception precedence |
| [Integration design](docs/integration_design.md) | Component responsibilities, interface specifications and data flow |
| [Data mapping](docs/data_mapping.md) | Source-to-target field mapping, transformations and persistence rules |
| [Error handling](docs/error_handling.md) | Business exceptions, technical failures and operational troubleshooting |
| [Test strategy](docs/test_strategy.md) | API, unit, orchestration, integration, database and acceptance testing approach |
| [Requirements traceability matrix (RTM)](docs/traceability_matrix.md) | Links between requirements, implementation, tests and UAT |
| [UAT scenarios](docs/uat_scenarios.md) | Ten business-facing scenarios, expected outcomes and acceptance criteria |

These artifacts demonstrate the ability to bridge business stakeholders, application developers, integration teams and QA through clear, testable requirements and technical documentation.

## Technical Implementation

| Technology / component | Application |
| --- | --- |
| Python | Procurement decision engine, service orchestration, mock HTTP server and automated tests |
| REST APIs / JSON | Supplier quote retrieval and external FX integration |
| OpenAPI 3.0.3 | Supplier interface contract, parameters, schemas and HTTP responses |
| Frankfurter FX API | Exchange-rate retrieval and USD normalization |
| SQL Server / T-SQL | Decision persistence, data integrity constraints and audit validation |
| pyodbc | Parameterized database queries and inserts |
| Postman | Positive and negative API tests and response assertions |
| unittest / unittest.mock | Automated business-rule and service-orchestration testing |
| Git / GitHub | Version control and project documentation |

Key implementation files: [decision engine](src/procurement_integration.py), [procurement service](src/procurement_service.py), [database layer](src/database.py) and [supplier mock server](mock_api/supplier_mock_server.py).

### API Interfaces

| Service | Endpoint | Purpose |
| --- | --- | --- |
| Supplier Quote API (mock) | `GET /suppliers/{supplierId}/quotes/{sku}?requestedQuantity={quantity}` | Retrieve supplier price, currency, availability, MOQ, lead time and quote expiration |
| Frankfurter FX API (external) | `GET /rate/{baseCurrency}/{quoteCurrency}` | Retrieve the exchange rate used to normalize supplier costs to USD |

The [OpenAPI specification](api/supplier-api-openapi.yaml) documents the supplier contract. The [Postman collection](postman/Supplier%20Procurement%20Integration.postman_collection.json) includes supplier success and error scenarios and FX response assertions.

### SQL Server & Data Controls

The `dbo.procurement_decision` table stores request identifiers, supplier and SKU, requested quantity, normalized financial values, approval status, exception codes and a database-generated decision timestamp.

Database controls include a primary key on the procurement request ID, positive-quantity and allowed-status constraints, parameterized queries and duplicate checks before processing. [SQL validation queries](sql/validation_queries.sql) support audit review, exception analysis, approval-threshold reconciliation, logical consistency checks and duplicate detection.

## Testing & Quality Assurance

The [test strategy](docs/test_strategy.md) records **21 passing automated Python tests**: 19 business-rule tests and 2 service-orchestration tests.

| Test layer | Coverage / evidence |
| --- | --- |
| Business-rule unit tests | Approval thresholds and exact boundaries, exception precedence, duplicate detection, supplier validation, price variance and invalid costs — [tests](tests/test_business_rules.py) |
| Service orchestration | Duplicate short-circuiting and new-request evaluation/persistence using mocks — [tests](tests/test_procurement_service.py) |
| API testing | Supplier HTTP 200, 400, 404 and 500 responses; missing, zero and non-integer quantities; response fields; FX success and invalid currency — [Postman](postman/Supplier%20Procurement%20Integration.postman_collection.json) |
| Integration testing | Local supplier service, external FX service, Python processing and SQL Server — [integration design](docs/integration_design.md) |
| Database validation | Audit, exception consistency, approval thresholds and duplicate records — [SQL queries](sql/validation_queries.sql) |
| User acceptance testing | Ten documented scenarios with expected business outcomes — [UAT](docs/uat_scenarios.md) |

The automated suite does not require running the mock API, an internet connection or a live SQL Server instance. UAT scenarios are documented acceptance tests, not a claim of stakeholder sign-off. The [traceability matrix](docs/traceability_matrix.md) maps key requirements to implementation and corresponding validation methods.

## Repository Structure

```text
supplier-procurement-integration/
├── api/          # OpenAPI supplier interface contract
├── data/         # SQL demonstration records
├── docs/         # Business analysis, design, testing and UAT artifacts
├── mock_api/     # Local supplier REST API
├── postman/      # Exported API test collection
├── sql/          # Table definition and database validation queries
├── src/          # Decision engine, service and database integration
├── tests/        # Automated unit and orchestration tests
├── requirements.txt # Python dependency
└── README.md        # Project overview and setup guide
```

## Run Locally

Prerequisites: Python 3, Git and the `pyodbc` package. For the full database-backed workflow, install SQL Server and a compatible Microsoft ODBC Driver for SQL Server. Postman is optional for API testing. Live non-USD conversion requires internet access.

### 1. Clone and install the Python dependency

```bash
git clone https://github.com/rahulm7-code/supplier-procurement-integration.git
cd supplier-procurement-integration
python -m pip install -r requirements.txt
```

On Windows, use `py` in place of `python` if needed. Run the commands from the repository root.

### 2. Run the automated test suite

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Expected: `Ran 21 tests` followed by `OK`.

### 3. Start the supplier mock API

```bash
python mock_api/supplier_mock_server.py
```

Keep the server running at `http://127.0.0.1:4010`. In another terminal, try:

```bash
curl "http://127.0.0.1:4010/suppliers/SUP-102/quotes/LAP-100?requestedQuantity=48"
```

For Postman, import the collection from `postman/` and set its collection variables:

| Variable | Value |
| --- | --- |
| `baseUrl` | `http://127.0.0.1:4010` |
| `fxBaseUrl` | `https://api.frankfurter.dev/v2` |

### 4. Evaluate a procurement request without a database

From the repository root, open a Python interpreter and run the following while the supplier mock API is running:

```python
from datetime import date
from pprint import pprint
from src.procurement_integration import evaluate_procurement_request

pprint(evaluate_procurement_request(
    procurement_request_id="PR-DEMO-001",
    supplier_id="SUP-102",
    sku="LAP-100",
    requested_quantity=48,
    reference_unit_cost_usd=500,
    processed_request_ids=set(),
    as_of_date=date(2026, 12, 10),
))
```

The result contains normalized unit cost, purchase value, approval status and exception codes. The sample uses a fixed evaluation date because the mock supplier quotes have fixed December 2026 expiration dates. The FX rate is retrieved live and is not historical as of the evaluation date.

### 5. Set up SQL Server and run the full integration

Create a database named `SupplierProcurementIntegration` in SQL Server, then execute [sql/create_tables.sql](sql/create_tables.sql) in that database as a user whose default schema is `dbo`. Optionally execute [data/seed_data.sql](data/seed_data.sql) once to load the demonstration records.

With the mock API running, open Python and execute:

```python
from datetime import date
from pprint import pprint
from src.procurement_service import process_procurement_request

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=YOUR_SQL_SERVER_INSTANCE;"
    "DATABASE=SupplierProcurementIntegration;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

pprint(process_procurement_request(
    procurement_request_id="PR-DEMO-002",
    supplier_id="SUP-102",
    sku="LAP-100",
    requested_quantity=48,
    reference_unit_cost_usd=500,
    connection_string=connection_string,
    as_of_date=date(2026, 12, 10),
))
```

Replace the server name and adapt the connection settings to your local SQL Server environment. The example assumes Windows integrated authentication and a trusted local development instance; use appropriate certificate validation for non-local environments. Do not commit credentials to the repository.

Execute [sql/validation_queries.sql](sql/validation_queries.sql) to review the persisted result. Run the same request again to demonstrate duplicate protection, or use a new request ID for a fresh evaluation.

## Project Scope & Future Enhancements

This is a standalone portfolio prototype using simulated supplier data and a live public FX service. Inventory replenishment and ERP interactions are modeled in the business requirements; the implemented workflow starts with an existing procurement request. Manager and director statuses represent approval routing decisions, not a deployed human approval workflow.

Production deployment, real ERP connectivity, supplier authentication, automated retry and monitoring, full response-schema validation, additional FX and quote metadata persistence, and a user-facing approval interface are potential extensions rather than completed features.

---

**Author:** [Rahul Meruga](https://github.com/rahulm7-code)

**Portfolio focus:** Business Systems Analysis · Technical Business Analysis · Systems Integration · Requirements Engineering · Process Improvement · API Testing · Data Validation · UAT
