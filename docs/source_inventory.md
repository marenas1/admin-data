# NYC Fiscal Analytics — Phase 1 Source Inventory

**Discovery checked:** December 5, 2026  
**Status:** Initial feasibility review plus read-only Socrata API and OMB report checks. Dataset schemas below come from publisher metadata and API results unless explicitly marked otherwise. Whole-dollar units and fiscal-year field mapping were confirmed against an FY2027 OMB agency comparison; broader total reconciliation and agency-ID continuity remain implementation validation items.

## Initial recommendation

Use NYC OMB's **Expense Budget** (`mwzb-yiwb`) as the initial source for agency expense allocations. It is an official OMB dataset with a fine-grained agency, unit-of-appropriation, and object-code structure; its description says it carries adopted, financial-plan, and modified conditions. Use the **Expense Budget Funding - All Source** dataset (`39g5-gbp3`) as an optional second source when funding-source breakdown is needed. Do not add it to Expense Budget and sum both: they are alternate breakdowns of expense amounts and would double-count if combined.

For actual spending, evaluate **Expense Actuals By Funding Source** (`nrik-v7ws`) as a separate fact source. Its stated grain and unit differ from the expense-budget dataset, so it should not be joined or compared at detailed line level until the grain and time basis are reconciled.

For current revisions such as November updates, use the specific OMB publication package and its plan-to-plan reconciliation reports as an authoritative validation source. The open-data datasets' stated update schedules do not establish that they retain each November plan snapshot.

## Source inventory

| Source | Publisher / format | Verified scope and structure | Frequency / current status | Proposed use |
|---|---|---|---|---|
| [Expense Budget (`mwzb-yiwb`)](https://data.cityofnewyork.us/City-Government/Expense-Budget/mwzb-yiwb) | OMB via NYC Open Data; Socrata dataset/API, CSV export, OData | Publisher describes expense agency data by unit of appropriation and object code, with adopted, financial plan, and modified conditions. Metadata lists publication date, fiscal year, agency number/name, unit of appropriation, budget code, object class, object code, and amounts. About 1.14M rows and 26 columns at last metadata update. | Publisher says updated about three times a year after preliminary, executive, and adopted budgets; last updated July 8, 2026. | **Primary MVP source** for agency allocations and expenditure classification. Verify vintage dates and units from rows/data dictionary before designing keys or aggregations. |
| [Expense Budget Funding - All Source (`39g5-gbp3`)](https://data.cityofnewyork.us/City-Government/Expense-Budget-Funding-All-Source/39g5-gbp3) | OMB via NYC Open Data; Socrata, CSV, OData | Agency and unit-of-appropriation grain. Includes publication date, fiscal year, agency and appropriation identifiers, plan/adopted/current amounts, and separate funding-source amounts. About 21.2K rows and 31 columns. | Same approximate Jan/Apr/Jun update cadence; last updated July 8, 2026. | Optional funding-source analysis. Keep separate from Expense Budget's object-code fact to avoid double-counting. |
| [Expense Financial Plan - Exec (`x5tk-fa54`)](https://data.cityofnewyork.us/City-Government/Expense-Financial-Plan-Exec/x5tk-fa54) | OMB via NYC Open Data; Socrata, CSV, OData | Agency summary by PS, OTPS, total, and fund type. Includes prior-year actual, executive budget, actual/forecast, and four-year estimates; dollar fields rounded to thousands. About 24K rows, 15 columns. | Annual, tied to Executive Budget; last updated May 15, 2026. | Cross-check and plan context; not a substitute for detailed agency appropriation data or a sequence of all revisions. |
| [Expense Actuals By Funding Source (`nrik-v7ws`)](https://data.cityofnewyork.us/City-Government/Expense-Actuals-By-Funding-Source/nrik-v7ws) | OMB via NYC Open Data; Socrata, CSV, OData | Publisher says actual spending shown in Mayor's Message Agency Financial tables, by agency and funding type; amount is in thousands. | Annual; last updated May 19, 2026. | Candidate actuals source. Confirm its year field and row grain, then compare at agency/fiscal-year/funding level only where definitions line up. |
| [Revenue Budget & Financial Plan—Qtr1 (`vf4p-p8ui`)](https://data.cityofnewyork.us/City-Government/Revenue-Budget-Financial-Plan-Qtr1/vf4p-p8ui) | OMB via NYC Open Data; Socrata, CSV, OData | Agency revenue data for adopted, modified, and four years of financial plan by revenue class/category/source or FPS group; 16.2K rows, 22 columns in metadata. | Annual; last updated November 20, 2025. | Defer for MVP until checked for current FY27/FY30 values and reconciliation with latest plan. Its metadata date precedes current November 2026 plan. |
| [OMB November 2026 plan release](https://www.nyc.gov/site/omb/index.page) and [Financial Plan Reconciliation PDF](https://www.nyc.gov/assets/omb/downloads/pdf/nov26/nov26-fprecon.pdf) | Official OMB publication package; PDF reports | OMB says the November update revises the current-year budget and three subsequent fiscal years. Reconciliation report presents plan changes and financial amounts by agency/expense category. | November plan released November 12, 2026. | Authoritative reference for latest plan changes and reconciliation. PDF may require extraction unless OMB provides a corresponding machine-readable file. |
| [NYC Comptroller ACFR](https://comptroller.nyc.gov/services/financial-matters/annual-comprehensive-financial-reports-acfr/) | Comptroller; annual reports and downloadable data | Audited annual financial statements and statistical tables; citywide fiscal reporting basis differs from OMB appropriation planning. | Annual; FY2026 report posted October 30, 2026. | External reconciliation/context, not an agency budget line source. |
| [Checkbook NYC](https://www.checkbooknyc.com/) | Comptroller transparency portal | Portal supports spending and contract exploration; machine-readable extraction format, stable endpoints, and exact expenditure grain have not yet been verified in this review. | To be checked if transactional actual spending is needed. | Defer from MVP pending a concrete question requiring transaction-level spending. |

## Key feasibility findings

1. **Useful machine-readable sources exist.** The OMB Expense Budget and Expense Budget Funding datasets are directly accessible through NYC Open Data, with Tableau-friendly OData and downloadable formats. The OMB Expense Budget has detailed appropriation/object-code classification.
2. **A single dataset will not answer every question.** Budgeted/plan amounts, actual expenditures, revenues, and detailed transaction spending come from different products and are published at different grains and time bases.
3. **The November-plan revision gap is real.** OMB's November 2026 page says this update revises the current year and three out-years. The Expense Budget open-data description promises updates after preliminary, executive, and adopted releases, while Expense Financial Plan - Exec is annual. Thus, current metadata alone does not prove that the open-data tables preserve November vintages. Save each official release used and record the retrieval date/publication date; verify historical publication-date rows before claiming full snapshot history.
4. **Use fiscal year and publication date independently.** A fiscal year is a target budget period; publication date identifies the version of the plan. Administration attribution should follow plan publication/issuer, not the fiscal year alone.
5. **Don't sum parallel breakdowns.** Object-code budget detail and funding-source budget detail are alternative views of expense allocations. They should be separate facts linked through shared dimensions, not combined in totals.
6. **Agency IDs are promising, but mapping is unverified.** OMB datasets expose agency numbers and names. Confirm whether numbers are stable across the chosen releases and across actuals/revenues. Use agency number as a source key when verified, and retain source name/version; don't join on names alone.
7. **Amount units differ by dataset.** Expense Actuals metadata says thousands and Exec Financial Plan says rounded to thousands. A tested Expense Budget agency total matched an OMB report at whole-dollar precision; normalize units per source before joining or comparing.

## Snapshot coverage test (run December 5, 2026)

Queried the official Socrata API for distinct `publication_date` values among rows where `fiscal_year` is 2022–2030, then grouped FY2027 expense amounts for the latest available publication date.

- The FY2022–FY2030 subset returned publication dates from January 14, 2021 through June 30, 2026. For 2026 it contains `20260217`, `20260512`, and `20260630` (Preliminary, Executive, and Adopted cycle releases), with **no November 2026 publication date**.
- The latest FY2027 row vintage in this dataset is therefore `publication_date = 20260630`; it cannot, by itself, supply a November 12, 2026 snapshot.
- For the June 30 vintage tagged FY2027, API aggregation returned `adopted_budget_amount` **$117,791,473,676**, `current_modified_budget_amount` **$129,228,819,136**, and `financial_plan_amount` **$128,425,895,111**. These fields span two fiscal years; see the verified mapping below.

**Result:** The core risk is now confirmed for the current OMB Expense Budget dataset: it does not contain a November 2026 publication-date vintage in the relevant fiscal-year rows. The MVP decision is to use the in-cycle publication dates represented in this dataset and disclose the missing November snapshot; separate PDF extraction is deferred.

## Barebones sample check (run December 5, 2026)

The live API returns the expected detail fields: `publication_date`, `fiscal_year`, `agency_number`, `agency_name`, `unit_appropriation_number`, `object_code`, and the three amount fields. A single agency appears on many rows at appropriation/object-code level, so agency totals must be calculated by summing the amount across all included detail rows and grouping by publication date, release fiscal year, and agency identifier/name. The Socrata metadata endpoint provides field names and types but no per-field descriptions or data-dictionary attachment.

### Verified fiscal-year mapping for amount fields

The release's `fiscal_year` names the target year Y, but not every amount in that record is for Y:

- `adopted_budget_amount`: adopted budget for FY Y-1.
- `current_modified_budget_amount`: FY Y-1 budget as modified, as of that release.
- `financial_plan_amount`: financial plan for FY Y; in the June Adopted release this is FY Y adopted budget.

This mapping is evidenced by OMB's printed FY2027 Adopted Budget comparison, which labels FY2026 Current Modified Budget and FY2027 Adopted Budget in the same release. For Department of Buildings (agency 810), the FY2027-tagged June Open Data aggregation returned adopted **$230,868,731**, modified **$202,325,920**, and financial plan **$233,104,951**. The OMB report gives FY2026 current modified **$202,325,920** and FY2027 adopted **$233,104,951**; the earlier FY2026-tagged June record has financial plan **$230,868,731**, matching the prior-year adopted amount. These exact matches confirm both fiscal-year mapping and whole-dollar units for the tested agency.

For FY2027, `financial_plan_amount` across the available 2026 publication dates is **$128,947,090,537** (February), **$126,895,279,798** (May), and **$128,425,895,111** (June). The June value is the FY2027 adopted reference. The identical **$117,791,473,676** `adopted_budget_amount` total under FY2027 is FY2026 adopted, not FY2027 adopted. Current-modified totals under the FY2027 tag also describe FY2026, not FY2027.

**Analysis rule:** compare `financial_plan_amount` across available publication dates for the same target fiscal year; in June, use it as that year's adopted budget reference. Treat `current_modified_budget_amount` as the prior/current-year modified budget in the tagged release. Do not label the `adopted_budget_amount` sum under fiscal year Y as the adopted total for Y; it is Y-1's adopted baseline.

### Short validation results

On December 5, 2026, a second agency reconciliation compared the June 2026 API aggregates with the [OMB FY2027 adopted budget report](https://www.nyc.gov/assets/omb/downloads/pdf/adopt26/cbgeo6-26.pdf#page=138). Department of Youth and Community Development (260) matched exactly: FY2026 modified **$1,525,821,077** and FY2027 adopted **$1,801,365,094**. Department of Buildings (810) also matched both values, as described above. Both checks use the same release; they do not validate every year or release type.

The API also returned June 2025 financial-plan totals of **$1,514,141,442** for agency 260 and **$230,868,731** for agency 810; only the latter has been cross-checked against the subsequent release, not an independent FY2026 OMB report. A query to inspect all agency code/name pairs across the June 2022–2026 releases timed out, so agency identity continuity and classification remain unverified. Retain raw codes as text, review the classification list, and flag ambiguous changes rather than assuming continuity.

Citywide totals remain unreconciled: a sum of agency appropriations may include intra-city transactions, so do not label it as the published net citywide budget until the inclusion and elimination rules match OMB's figure. The user-selected rule to include central accounts and exclude them from department rankings still applies; the exact list requires review.

The agency field also includes citywide budget entities such as **MISCELLANEOUS** and **PENSION CONTRIBUTIONS**. The project decision is to retain those records in citywide totals while classifying them separately from operating agencies and excluding them from department rankings.

**Repeatable read-only API queries:**

```text
https://data.cityofnewyork.us/resource/mwzb-yiwb.json?$select=publication_date,count(*)&$where=fiscal_year%20between%202022%20and%202030&$group=publication_date&$order=publication_date
https://data.cityofnewyork.us/resource/mwzb-yiwb.json?$select=publication_date,fiscal_year,sum(adopted_budget_amount)%20as%20adopted,sum(current_modified_budget_amount)%20as%20modified,sum(financial_plan_amount)%20as%20plan&$where=publication_date%3D%2720260630%27%20AND%20fiscal_year%3D%272027%27&$group=publication_date,fiscal_year
```

## Recommended first dataset pull

Before schema design, download a limited sample from `mwzb-yiwb` covering publication vintages for FY2022–FY2027, plus the matching `39g5-gbp3` records and a small `nrik-v7ws` actuals sample. Inspect:

- distinct publication dates, fiscal years, and budget condition fields;
- whether historical publication-date rows remain available after updates;
- amounts, units, nulls, and duplicated business keys;
- whether row totals aggregate to OMB publication totals, using the verified Y-1/Y field mapping;
- agency-number continuity and name changes;
- availability of November 2026 and other off-cycle plan vintages.

If the Open Data history doesn't retain the required vintage set, archive the official release files ourselves as immutable raw snapshots and use OMB reconciliation reports to validate each one. Keep the MVP's direct comparison at agency/fiscal-year/plan/fund measure level until the detailed sources reconcile.

## Sources checked

- [NYC OMB budget cycle and November release](https://www.nyc.gov/site/omb/index.page)
- [NYC Open Data Expense Budget metadata](https://data.cityofnewyork.us/City-Government/Expense-Budget/mwzb-yiwb)
- [OMB FY2027 adopted budget publication, including agency comparisons](https://www.nyc.gov/assets/omb/downloads/pdf/adopt26/cbgeo6-26.pdf)
- [NYC Open Data Expense Budget Funding metadata](https://data.cityofnewyork.us/City-Government/Expense-Budget-Funding-All-Source/39g5-gbp3)
- [NYC Open Data Expense Financial Plan - Exec metadata](https://data.cityofnewyork.us/City-Government/Expense-Financial-Plan-Exec/x5tk-fa54)
- [NYC Open Data Expense Actuals metadata](https://data.cityofnewyork.us/City-Government/Expense-Actuals-By-Funding-Source/nrik-v7ws)
- [NYC Open Data Revenue Budget & Financial Plan—Qtr1 metadata](https://data.cityofnewyork.us/City-Government/Revenue-Budget-Financial-Plan-Qtr1/vf4p-p8ui)
- [NYC Comptroller ACFR page](https://comptroller.nyc.gov/services/financial-matters/annual-comprehensive-financial-reports-acfr/)

