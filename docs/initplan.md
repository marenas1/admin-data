# Concept of Operations — NYC Fiscal Analytics

## 1. Project Overview

**Project Name:** NYC Fiscal Analytics  
**Repository Name:** `nyc-fiscal-analytics`  
**Project Type:** Financial Analytics, Data Engineering, and Business Intelligence  
**Estimated Initial Development Time:** 1–2 weeks  
**Technology Stack:** Python, Pandas, PostgreSQL, SQL, Tableau, Excel

### 1.1 Purpose

NYC Fiscal Analytics is a data analytics project designed to investigate the evolution of New York City's municipal budget, government expenditures, revenue projections, and funding priorities across mayoral administrations, with a particular focus on the transition from the Eric Adams administration to the Zohran Mamdani administration.

The project will use publicly available government financial datasets to establish a historical baseline, identify changes in budget allocations, track financial plan revisions, and evaluate shifts in spending priorities.

The primary deliverables will be interactive Tableau dashboards supported by a reproducible data ingestion pipeline, a relational database, analytical SQL queries, and a documented financial analysis.

### 1.2 Motivation

The project is intended to strengthen a professional portfolio targeting:

- Data Analyst
- Financial Data Analyst
- Business Analyst
- Business Intelligence Analyst
- Systems Analyst
- Government Budget Analyst

The emphasis should be on demonstrating analytical capabilities rather than developing another full-stack web application.

The project should demonstrate proficiency in data cleaning, financial analysis, relational databases, SQL, business intelligence, data visualization, and communicating actionable findings.

## 2. Project Objectives

1. Collect and consolidate publicly available NYC financial datasets.
2. Establish a historical financial baseline for the Adams administration.
3. Track budget revisions and funding changes throughout the Mamdani administration.
4. Compare agency-level and citywide budget allocations across administrations.
5. Identify significant spending trends, funding changes, and financial anomalies.
6. Analyze differences between adopted budgets, modified budgets, and actual expenditures.
7. Develop interactive Tableau dashboards for exploring financial data.
8. Produce a written analytical report documenting findings and limitations.
9. Establish a reproducible workflow for incorporating future NYC financial plan releases.

## 3. Scope of Analysis

### 3.1 Temporal Scope

The initial project will cover NYC financial data beginning in 2022 and extending through the most recently available financial plan.

Future-year projections should also be incorporated when available.

The project must distinguish between:

- Calendar year
- Fiscal year
- Mayoral administration
- Financial plan publication date
- Financial plan type
- Historical actual expenditures
- Future financial projections

NYC's fiscal year begins July 1 and ends June 30. Because mayoral transitions occur independently of fiscal years, financial decisions must not be attributed to an administration solely based on fiscal year.

### 3.2 Administration Comparison

The analysis will focus on two administrations:

- Eric Adams administration
- Zohran Mamdani administration

Financial plans released during the Adams administration will establish a historical baseline.

Financial plans released during the Mamdani administration will be compared against this baseline and against previous plans released during the same administration.

The project should support both cross-administration comparisons and incremental budget revision analysis.

For the initial comparison, aggregate detail rows to agency totals. Assign the administration based on the plan's publication date, not the fiscal year alone. Retain citywide budget accounts (for example, Miscellaneous and Pension Contributions) in citywide totals, but exclude them from department rankings.

### 3.3 Data Availability Decision

The MVP will be scoped to official financial plan releases available in the selected machine-readable NYC Open Data sources. In the December 5, 2026 discovery check, the OMB Expense Budget dataset included Preliminary, Executive, and Adopted release vintages through June 30, 2026, but did not include a separate November 2026 vintage.

Do not block the MVP while waiting for November data, and do not extract November plan PDFs as part of the initial scope. Compare only releases represented in the selected data sources, matching fiscal years and plan stages where possible. Revisit this scope if NYC Open Data later adds November snapshots or if a future project phase explicitly takes on those source documents.

Document this limitation in the project README, methodology, and dashboard notes: the analysis covers the available machine-readable releases; the November 2026 update is not represented as a separate snapshot in the OMB Expense Budget dataset checked for this project.

### 3.4 Financial Scope

The initial scope will focus on:

- Citywide expense budgets
- Agency-level budget allocations
- Actual expenditures
- Revenue projections
- Funding sources
- Budget modifications
- Projected budget gaps
- Year-over-year financial changes

Capital budgets, procurement contracts, and vendor-level spending may be incorporated during later development phases.

## 4. Primary Analytical Questions

### 4.1 Administration-Level Analysis

- How have total budget allocations changed between administrations?
- Which agencies have experienced the largest absolute and percentage changes in funding?
- How have agencies' shares of the total city budget changed?
- Which funding changes represent departures from historical trends?
- How have revenue projections and future budget gaps evolved?

### 4.2 Budget Revision Analysis

- How has the Mamdani administration modified inherited budget allocations?
- Which agencies receive additional or reduced funding between consecutive financial plans?
- How do preliminary, executive, adopted, and modified budgets differ?
- Which financial changes persist across multiple budget revisions?
- What documented policy initiatives or financial obligations explain significant changes?

### 4.3 Expenditure Analysis

- How do actual expenditures compare with adopted and modified budgets?
- Which agencies consistently experience significant budget variances?
- Which expenditure categories are growing most rapidly?
- How have expenditure patterns changed over time?
- Are changes in spending primarily driven by a small number of agencies?

## 5. Data Sources

The project should prioritize authoritative, publicly available government datasets.

### Primary Sources

| Source | URL | Purpose |
|---|---|---|
| NYC Office of Management and Budget | https://www.nyc.gov/site/omb/index.page | Official budgets and financial plans |
| NYC Open Data | https://opendata.cityofnewyork.us/ | Machine-readable government datasets |
| NYC Comptroller | https://comptroller.nyc.gov/ | Financial reports and independent budget assessments |
| Checkbook NYC | https://www.checkbooknyc.com/ | Actual expenditures and financial transactions |
| NYC Independent Budget Office | https://www.ibo.nyc.gov/ | Independent financial analysis and contextual research |

### Supplemental Sources

- Official mayoral budget announcements
- NYC Council budget documents
- Annual Comprehensive Financial Reports
- Historical financial plan publications
- Bureau of Labor Statistics inflation data

Before implementation, investigate the available datasets, schemas, historical coverage, file formats, and update schedules.

Prioritize CSV, Excel, and API-accessible datasets over PDF extraction where equivalent machine-readable data is available.

For the MVP, use the verified publication vintages available in the selected NYC Open Data datasets. Do not add a separate PDF extraction workflow solely to capture the November 2026 financial plan; disclose that missing vintage and compare the release stages that are available. The initial source is the OMB Expense Budget dataset (`mwzb-yiwb`), with data from FY2022 through the latest comparable fiscal year available.

Do not assume that dataset identifiers, column names, or historical records are available until verified.

## 6. System Architecture

The project will implement a batch-oriented analytical pipeline.

```text
NYC Open Data / OMB / Comptroller
                |
                v
       Raw Data Collection
       CSV / Excel / API
                |
                v
       Python ETL Pipeline
                |
                v
       Cleaning and Validation
                |
                v
          PostgreSQL
                |
                v
       Analytical SQL Views
                |
                v
      Curated Analytical Data
          /             \
         v               v
      Tableau           Excel
    Dashboards       Validation
          \             /
           v           v
       Analytical Report
```

The architecture should remain lightweight and suitable for local execution.

A custom frontend, authentication system, cloud infrastructure, and production API are not required for the initial release.

## 7. Functional Requirements

### FR-01: Data Ingestion

The system shall support importing government financial datasets from downloadable files and publicly available APIs.

The ingestion process shall:

- Download or import source datasets.
- Preserve original source files where practical.
- Record the source URL and retrieval date.
- Identify the financial plan publication date.
- Associate each dataset with its corresponding fiscal period.
- Support repeated execution without introducing duplicate records.
- Preserve historical financial plan snapshots.

### FR-02: Data Cleaning and Transformation

The system shall transform heterogeneous financial datasets into a consistent analytical format.

Transformations shall include:

- Standardizing column names.
- Normalizing agency identifiers and names.
- Converting financial values into consistent dollar units.
- Parsing fiscal years and publication dates.
- Handling missing and invalid values.
- Identifying duplicate records.
- Standardizing budget classifications.
- Distinguishing actual expenditures from projected amounts.

Missing financial values must not automatically be interpreted as zero.

### FR-03: Data Validation

The system shall implement automated data quality checks.

Validation shall include:

- Required field validation.
- Duplicate detection.
- Financial data type validation.
- Agency identifier consistency.
- Referential integrity.
- Aggregate financial reconciliation.
- Identification of unexpected discrepancies between source totals and transformed totals.

Validation failures should be logged and documented.

Financial totals should be reconciled against published government figures wherever possible.

### FR-04: Financial Plan Versioning

The system shall preserve the available publication vintages rather than overwriting previous allocations. The analysis shall aggregate expense detail to agency totals and retain the publication date and fiscal year separately.

Each financial plan shall be associated with:

- Publication date
- Publishing administration
- Plan type
- Target fiscal year or years
- Original source
- Applicable financial measures

Retain the dataset's adopted, current modified, and financial plan amount measures. In the verified OMB release layout tagged with target fiscal year Y, `adopted_budget_amount` and `current_modified_budget_amount` describe FY Y-1; `financial_plan_amount` describes FY Y. In the June Adopted release, `financial_plan_amount` for FY Y is the adopted budget for FY Y. Therefore, track Preliminary-to-Executive-to-Adopted changes in `financial_plan_amount` for the same target fiscal year, and use the June value as the approved adopted reference. Use `current_modified_budget_amount` for changes to the prior/current fiscal year, with the publication date retained. This mapping was reconciled to an OMB FY2027 agency report; implementation must also reconcile citywide totals and multiple agencies. Preserve dollar units.

Supported plan types should include, when available in the selected source:

- Preliminary budget
- Executive budget
- Adopted budget
- Modified budget
- November financial plan, only when represented in the selected machine-readable source data
- Other official financial plan updates

The MVP does not require extracting off-cycle plan documents that are absent from the selected datasets. Citywide budget accounts remain available for citywide reconciliation and totals, but shall be classified separately from operating departments and excluded from department rankings.

This functionality is essential for tracking how budget allocations evolve over time.

### FR-05: Financial Analysis

The system shall provide SQL queries and analytical views supporting:

- Citywide budget totals
- Agency-level budget totals
- Year-over-year changes
- Plan-to-plan changes
- Administration comparisons
- Budget utilization
- Budget variance analysis
- Spending concentration
- Agency funding share
- Revenue and expenditure comparisons
- Historical trend analysis

SQL implementations should demonstrate appropriate use of joins, aggregations, CTEs, window functions, and analytical views.

### FR-06: Dashboard Data Export

The system shall support exporting curated analytical datasets into formats compatible with Tableau and Excel.

The initial implementation should not depend on a publicly accessible PostgreSQL instance.

CSV or extract-based workflows are acceptable for publishing dashboards through Tableau Public.

### FR-07: Repeatable Updates

The system shall support incorporating newly released financial plans without deleting historical data.

A new financial plan should be ingestible, validated, and incorporated into existing analytical datasets using a documented workflow.

## 8. Conceptual Database Design

The final database schema should be determined after inspecting actual source datasets.

A preliminary relational model is outlined below.

### `administrations`

- administration_id
- mayor_name
- start_date
- end_date

### `agencies`

- agency_id
- agency_code
- agency_name
- agency_category

### `financial_plans`

- plan_id
- administration_id
- plan_name
- plan_type
- publication_date
- source_id

### `fiscal_years`

- fiscal_year
- start_date
- end_date

### `budget_allocations`

- allocation_id
- plan_id
- fiscal_year
- agency_id
- expense_category
- funding_source
- amount

### `actual_expenditures`

- expenditure_id
- fiscal_year
- agency_id
- expense_category
- amount
- source_id

### `revenue_projections`

- revenue_id
- plan_id
- fiscal_year
- revenue_category
- projected_amount

### `source_metadata`

- source_id
- source_name
- source_url
- retrieval_date
- file_name
- file_checksum

The database should preserve the natural granularity of the source datasets. Avoid introducing joins or aggregations that could result in financial double counting.

Database indexes, constraints, and unique identifiers should be established after determining the appropriate grain of each dataset.

## 9. Financial Metrics

### 9.1 Core Metrics

| Metric | Calculation |
|---|---|
| Absolute budget change | New budget − Previous budget |
| Percentage budget change | (New budget − Previous budget) / Previous budget × 100 |
| Year-over-year growth | (Current year − Previous year) / Previous year × 100 |
| Budget utilization | Actual expenditure / Applicable budget × 100 |
| Expenditure variance | Actual expenditure − Applicable budget |
| Expenditure variance percentage | Expenditure variance / Applicable budget × 100 |
| Agency budget share | Agency budget / Total comparable budget × 100 |
| Change in agency budget share | Current share − Previous share, in percentage points |
| Projected fiscal balance | Comparable projected revenue − projected expenditure |

Official reported budget gaps should be stored separately where available, rather than assuming that a simplified revenue-minus-expenditure calculation reproduces the government's reported gap.

All percentage calculations must handle zero or missing denominators appropriately.

### 9.2 Advanced Metrics

Additional metrics may include:

- Inflation-adjusted spending growth
- Per-capita spending
- Compound annual growth rates
- Historical variance averages
- Spending volatility
- Agency contribution to total budget growth
- Statistical outlier detection

Advanced metrics should only be introduced when the required data is available and the methodology is defensible.

## 10. Tableau Dashboard Requirements

### Dashboard 1: NYC Financial Overview

**Purpose:** Provide a high-level overview of NYC's financial position and historical budget trends.

Visualizations:

- Total adopted budget KPI
- Latest modified budget KPI
- Actual expenditure KPI
- Annual budget growth KPI
- Historical budget and expenditure line chart
- Agency spending distribution
- Revenue composition
- Projected future budget gaps

Filters:

- Fiscal year
- Administration
- Financial plan
- Financial measure

### Dashboard 2: Mayoral Administration Comparison

**Purpose:** Identify changes in financial allocations between administrations.

Visualizations:

- Side-by-side agency budget comparisons
- Absolute funding changes by agency
- Percentage funding changes by agency
- Changes in agency budget share
- Historical agency spending trends
- Department-level funding comparisons

Filters:

- Baseline financial plan
- Comparison financial plan
- Target fiscal year
- Agency
- Expense category

Where possible, compare equivalent financial plan stages and target fiscal years.

### Dashboard 3: Budget Revision Tracker

**Purpose:** Track incremental financial changes throughout an administration.

Visualizations:

- Timeline of financial plan releases
- Changes in total budget across revisions
- Waterfall chart of agency contributions to budget changes
- Largest allocation increases and decreases
- Agency-level budget revision history
- Changes in projected future-year financial balances

Filters:

- Administration
- Financial plan publication date
- Baseline plan
- Comparison plan
- Target fiscal year
- Agency

This dashboard should serve as the project's primary differentiating feature.

### Dashboard 4: Expenditure and Variance Analysis (Stretch Goal)

**Purpose:** Evaluate differences between planned allocations and actual expenditures.

Visualizations:

- Budget versus actual expenditure
- Agency budget utilization
- Historical expenditure variances
- Largest positive and negative variances
- Spending trends by expense category

## 11. Analytical Methodology

The project must maintain an objective, nonpartisan approach to financial analysis.

An observed budget change does not necessarily indicate a new policy decision or a change in an administration's priorities.

Changes may result from:

- Inflation
- Collective bargaining agreements
- Previously underbudgeted expenses
- Changes in federal or state funding
- Population and service demand changes
- Existing contractual obligations
- Economic conditions
- Emergency expenditures
- New policy initiatives
- Accounting or classification changes

Where possible, significant financial changes should be contextualized using official publications and independent financial assessments.

The project must distinguish between:

- Proposed spending and authorized spending
- Adopted budgets and modified budgets
- Planned expenditures and actual expenditures
- Operating budgets and capital budgets
- Nominal and inflation-adjusted dollar values
- Observed financial changes and documented explanations

Avoid assigning causal explanations without supporting evidence.

## 12. Proposed Repository Structure

```text
nyc-fiscal-analytics/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── docker-compose.yml
│
├── config/
│   └── data_sources.yaml
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── exports/
│
├── src/
│   ├── ingestion/
│   ├── transformation/
│   ├── validation/
│   └── pipeline.py
│
├── sql/
│   ├── schema/
│   ├── views/
│   └── analysis/
│
├── notebooks/
│   ├── data_exploration.ipynb
│   └── financial_analysis.ipynb
│
├── dashboards/
│   ├── screenshots/
│   └── README.md
│
├── reports/
│   └── financial_analysis.md
│
├── docs/
│   ├── concept_of_operations.md
│   ├── data_dictionary.md
│   ├── methodology.md
│   └── source_inventory.md
│
└── tests/
    ├── test_ingestion.py
    ├── test_transformation.py
    └── test_validation.py
```

Large raw datasets and database credentials should not be committed to GitHub.

The repository should include instructions for reproducing the datasets and analytical outputs.

## 13. Development Phases

### Phase 1: Data Discovery and Feasibility

Estimated duration: 1–2 days.

- Identify available official financial datasets.
- Verify historical coverage.
- Investigate financial plan publication schedules.
- Download representative datasets from both administrations.
- Inspect dataset schemas and granularity.
- Determine compatible datasets for financial comparisons.
- Document available and missing data.
- Establish an initial data dictionary.

**Deliverable:** Verified source inventory and feasibility assessment.

### Phase 2: Data Engineering

Estimated duration: 2–3 days.

- Initialize the repository.
- Configure a local PostgreSQL database.
- Design the relational schema.
- Implement Python ingestion scripts.
- Implement transformation and normalization logic.
- Implement financial data validation.
- Load historical financial plan snapshots.

**Deliverable:** Reproducible ETL pipeline and populated PostgreSQL database.

### Phase 3: Financial Analysis

Estimated duration: 2–3 days.

- Conduct exploratory data analysis.
- Implement analytical SQL views.
- Calculate core financial metrics.
- Compare administrations and financial plan revisions.
- Identify significant financial changes.
- Reconcile selected results using Excel.
- Document preliminary findings.

**Deliverable:** Validated analytical datasets and SQL analysis.

### Phase 4: Business Intelligence and Visualization

Estimated duration: 2–3 days.

- Export curated datasets.
- Develop Tableau calculated fields.
- Create interactive dashboards.
- Implement dashboard filters.
- Validate dashboard calculations against SQL results.
- Publish dashboards to Tableau Public where supported.

**Deliverable:** Three interactive financial analytics dashboards.

### Phase 5: Documentation and Portfolio Publication

Estimated duration: 1–2 days.

- Write the financial analysis report.
- Document findings, methodology, and limitations.
- Complete the project README.
- Include dashboard screenshots and public links.
- Document the data refresh workflow.
- Develop quantified resume bullets using verified project results.

**Deliverable:** Completed public portfolio project.

## 14. Minimum Viable Product

The MVP will be considered complete when:

- Historical financial data from both administrations has been collected.
- At least two comparable financial plan snapshots are available.
- Multiple comparable Mamdani administration release vintages are included where available in the selected sources, using financial-plan amounts for target-year changes and current-modified amounts for prior/current-year changes; the June financial-plan amount is the adopted reference for its target year. The November 2026 plan is documented as unavailable as a separate vintage in the OMB Expense Budget dataset checked for this project.
- The ingestion and transformation pipeline is reproducible.
- Financial data is stored in PostgreSQL.
- Core financial metrics are calculated using SQL.
- Selected financial totals are reconciled against official publications.
- Three interactive Tableau dashboards are completed.
- An analytical report documents substantive findings.
- The repository contains sufficient documentation for another developer or analyst to reproduce the project.

The MVP should prioritize analytical correctness and meaningful insights over infrastructure complexity.

## 15. Future Enhancements

Potential future enhancements include:

- Automated ingestion of newly released financial plans.
- GitHub Actions for data validation and periodic updates.
- Additional historical mayoral administrations.
- Capital budget analysis.
- Vendor and procurement analysis.
- Borough-level spending analysis.
- Inflation-adjusted historical comparisons.
- Population-adjusted spending comparisons.
- Revenue forecasting.
- Statistical anomaly detection.
- Integration of agency performance indicators.
- Expansion into other municipal government financial datasets.

These enhancements should remain outside the initial MVP unless necessary for the core analysis.

## 16. Project Success Criteria

The completed project should demonstrate:

- Practical experience working with real-world financial datasets.
- Strong SQL and relational database capabilities.
- Data engineering and ETL proficiency.
- Financial reporting and variance analysis.
- Data quality assurance and reconciliation.
- Tableau dashboard development.
- Excel-based financial analysis.
- Critical thinking and independent research.
- Clear communication of analytical findings.

The project should enable a recruiter or hiring manager to understand the analytical questions, methodology, findings, and technical implementation without needing to inspect the entire codebase.

## 17. Initial Instructions for Codex

Use this document as the project specification.

Begin with Phase 1: Data Discovery and Feasibility.

Do not immediately implement the entire architecture or database schema.

First:

1. Investigate the official NYC government financial data sources.
2. Identify specific datasets and downloadable financial plan files.
3. Verify that historical snapshots are available for both administrations.
4. Inspect actual schemas, columns, financial units, and dataset granularity.
5. Determine how agency identifiers can be consistently mapped across datasets.
6. Evaluate whether adopted budgets, financial plan revisions, and actual expenditures can be reliably compared.
7. Identify potential double-counting risks and methodological limitations.
8. Produce a source inventory with verified URLs.
9. Recommend an initial dataset selection and database schema based on the findings.
10. Document the proposed implementation approach before proceeding to Phase 2.

Do not fabricate dataset URLs, schemas, financial figures, or analytical findings.

Favor simplicity, reproducibility, financial accuracy, and analytical value throughout development.

The ultimate goal is not merely to build a functioning data pipeline or dashboard, but to use real financial data to answer meaningful questions about the evolution of New York City's budget.
