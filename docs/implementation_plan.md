# NYC Fiscal Analytics — Implementation Plan

**Status:** Draft for review  
**Scope:** First working release using the NYC Open Data OMB Expense Budget dataset (`mwzb-yiwb`), FY2022 onward.  
**Context:** [Project specification](initplan.md) and [source inventory and validation](source_inventory.md).

## Outcome

Produce a reproducible local pipeline that loads available budget releases into PostgreSQL, calculates agency-level changes between Preliminary, Executive, and Adopted plans, and exports documented data for Tableau Public. Include an understandable portfolio README and a short analysis based on reconciled results.

The initial source is the Expense Budget dataset. Actual spending, revenue, funding-source breakdowns, and November PDF extraction are future work. The November 2026 plan has no separate publication-date vintage in the checked dataset; disclose that limitation. Include central accounts in the gross agency appropriation sum, but exclude classified central accounts from department rankings. Label any published citywide total according to its reconciled accounting basis.

## Rules that shape the implementation

- In a release tagged fiscal year Y, `financial_plan_amount` represents FY Y. Compare this field across that year's releases; its June Adopted release value is the adopted reference. `adopted_budget_amount` and `current_modified_budget_amount` represent FY Y-1. Retain the original release year and derive the measure's fiscal year explicitly.
- A publication is a snapshot. Never sum amounts across publication dates or measures. A change compares the same fiscal year, agency and measure across two identified releases.
- Assign the publishing administration by actual publication date; preserve the source date and identify the issuer of the underlying adopted baseline separately where relevant. FY2022 begins before the Adams administration.
- Preserve agency codes as text, including their original formatting. Retain source names and flag ambiguous code changes for review; do not silently merge agencies by name.
- Treat missing records and nulls as missing, not zero. Preserve negative amounts, including savings adjustments. Define percentage change as null when the baseline is zero or missing.
- Preserve raw source data and retrieval metadata. Do not claim a sum of agency appropriations equals a net citywide budget until intra-city and other adjustments reconcile with OMB.

## Phase 0 — Confirm source and accounting rules

**Objective:** Establish which releases and totals can be compared before building views.

**Deliverables:**

- A data dictionary identifying source columns, units, grain, the fiscal-year mapping above, and known nulls or duplicate-key concerns.
- An inventory of release dates and plan stages from FY2022 onward, with source evidence for stage labels.
- A reviewed agency classification table or file identifying operating departments, central accounts, and unresolved entries. Include evidence for classifications and retain unknowns visibly.
- Reconciliation notes for multiple agencies and more than one fiscal year, plus a citywide gross-to-published-total investigation documenting intra-city and other adjustments. If exact reconciliation is not possible, identify the difference and restrict output labels accordingly.

**Go criteria:** Field-to-year mapping and release labels have documented evidence; reviewed agency examples reconcile to official publications; unresolved classification or citywide differences are visible and have a defined treatment.  
**No-go criteria:** Required comparison fields cannot be assigned a fiscal year or publication stage, or an unexplained mismatch makes agency comparisons unreliable.  
**Dependencies:** Discovery notes.

## Phase 1 — Set up the local project and preserve source data

**Objective:** Make it straightforward to acquire the same source and run the project locally.

**Deliverables:** Python project dependencies, configuration and command instructions; local PostgreSQL setup using Docker Compose; a source download workflow that handles pagination, stores an immutable raw copy, and records dataset ID, source URL, retrieval time, row count and content hash. Keep credentials and large raw files out of version control.

**Go criteria:** A fresh local setup can acquire and identify the source snapshot, and another run does not silently overwrite a different snapshot or duplicate a previously loaded one.  
**No-go criteria:** Incomplete downloads cannot be detected, source provenance is lost, or setup depends on undocumented credentials.  
**Dependencies:** Phase 0.

## Phase 2 — Load and validate PostgreSQL data

**Objective:** Store source rows and their publication context reliably.

**Deliverables:** SQL schema and a repeatable Python load process; raw or staging records with source lineage; curated release, agency and budget-measure structures that retain source release year, measure fiscal year, plan stage, publication date and amount in dollars. Define row identity from verified source fields or a documented stable source identifier; preserve legitimate repeated detail rows. Include validation for required fields, duplicate loading, amounts, fiscal-year mapping and aggregate reconciliation.

**Go criteria:** Reloading a snapshot does not duplicate it; aggregate totals match the source for selected releases and the documented OMB agency checks; invalid or unresolved records are reported with enough detail to investigate.  
**No-go criteria:** Load changes totals silently, treats missing values as zero, conflates publication versions, or drops legitimate records.  
**Dependencies:** Phases 0–1.

## Phase 3 — Create analysis views and exports

**Objective:** Provide reliable agency comparisons for Tableau.

**Deliverables:** SQL views for agency totals by release and target fiscal year, adopted benchmarks, consecutive release changes, and classified department rankings. Include absolute change and percentage change where defined. Provide a gross citywide appropriation view and a published-basis total only if reconciled. Export flat CSV files with clear measure, fiscal year, release date, stage, agency, classification, amount and comparison labels.

**Go criteria:** Sample agency results match the Phase 0 reconciliations; changes compare like fiscal years and measures; central accounts are retained in gross totals and excluded from department rankings; missing and zero baselines are handled correctly.  
**No-go criteria:** Views double-count release snapshots, mix fiscal years, silently omit unknown classifications, or mislabel a gross sum as a reconciled net budget.  
**Dependencies:** Phases 0–2.

## Phase 4 — Tableau and portfolio documentation

**Objective:** Turn the data into an accessible portfolio project.

**Deliverables:** A Tableau Public dashboard built from the exported CSV with an agency budget overview and release-to-release change view; filters for fiscal year, agency and release; visible source, measure and coverage notes; README with local setup and refresh instructions; a short written analysis with citations and limitations. Keep comparisons factual and avoid attributing causes without evidence. Document how to build and publish the workbook; publication requires the user's Tableau account.

**Go criteria:** Dashboard values can be traced to SQL exports, filters work, an outside reader can understand the comparison and reproduce the outputs, and the November 2026 limitation is stated.  
**No-go criteria:** Dashboard figures cannot be reconciled to exports, published labels imply unavailable data or unsupported causation, or reproduction instructions omit required steps.  
**Dependencies:** Phases 0–3.

## Final acceptance

The project is complete when an analyst can follow the README to acquire a documented source snapshot, load it into PostgreSQL, reproduce agency comparisons and Tableau-ready CSVs, and understand the dashboard's fiscal-year and publication-date definitions. Any unresolved citywide reconciliation or agency classification is explicitly reported rather than hidden.
