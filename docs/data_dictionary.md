# Expense Budget data dictionary

Source: [OMB Expense Budget (`mwzb-yiwb`)](https://data.cityofnewyork.us/City-Government/Expense-Budget/mwzb-yiwb), metadata and API checked December 5, 2026. Metadata describes rows by agency, unit of appropriation and object code; additional budget code, responsibility center, intra-city purchase and savings dimensions can distinguish otherwise similar rows. No unique business key has been verified. Preserve every raw row and a source row identifier or snapshot-relative row number; do not deduplicate by agency/appropriation/object alone.

| Fields | Source type | Meaning / treatment |
|---|---|---|
| `publication_date` | text | Eight-digit YYYYMMDD source release date; retain as source and parse as date. |
| `fiscal_year` | number | Release target fiscal year Y; not the year of every amount. |
| `agency_number`, `agency_name` | text | Source agency code and label; preserve original string and leading zeroes. Names and identifiers can change. |
| `unit_appropriation_number`, `unit_appropriation_name` | text | Appropriation code and label. |
| `budget_code_number`, `budget_code_name` | text | Budget code and label. |
| `object_class_number`, `object_class_name`, `object_code`, `object_code_name` | text | Expense classification codes and labels. |
| `intra_city_purchase_code` | text | Source intra-city purchase code; do not assume it alone supplies a complete citywide elimination without reconciliation. |
| `responsibility_center_code`, `responsibility_center_name` | text | Responsibility center identifier and label. |
| `personal_service_other_than_personal_service_indicator` | text | Personal services versus other than personal services source flag. |
| `financial_plan_savings_flag` | text | Source savings indicator; preserve signed amounts. |
| `adopted_budget_amount` | number | FY Y−1 adopted budget, in dollars. |
| `current_modified_budget_amount` | number | FY Y−1 modified budget as of publication, in dollars. |
| `financial_plan_amount` | number | FY Y plan in dollars; June Adopted release gives FY Y adopted amount. |
| `adopted_budget_position`, `current_modified_budget_position`, `financial_plan_position` | number | Position values for the respective budget condition; unused in MVP. |
| `adopted_budget_number_of_contracts`, `current_modified_budget_number_of_contracts`, `financial_plan_number_of_contracts` | number | Contract counts for the respective condition; unused in MVP. |

The amount/year mapping and dollar precision were checked against the [FY2026 OMB agency summary](https://home4.nyc.gov/assets/omb/downloads/pdf/adopt25/erc6-25.pdf#page=14) and [FY2027 agency report](https://www.nyc.gov/assets/omb/downloads/pdf/adopt26/cbgeo6-26.pdf#page=181). The API expresses numeric values as JSON strings; parse to exact decimal. As a limited completeness check, all 33,653 records in the 20260630 snapshot had agency code, name and all three amount fields populated. This does not establish completeness for other releases or columns. Null is unknown, not zero; zero is a valid value.

Aggregate separately by source release and measure; never sum across release vintages. Snapshot totals can include intra-city spending. The [release inventory](../config/release_inventory.csv) identifies the 18 dated stages and links their supporting evidence. Releases missing from the inventory remain unknown until verified. Unknown classifications remain visible and excluded from department-only rankings pending review; rankings must disclose the excluded amount and count. See [Phase 0 validation](phase0_validation.md).
