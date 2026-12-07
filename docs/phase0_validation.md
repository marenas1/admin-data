# Phase 0 validation and unresolved decisions

Checked December 5, 2026. API: `https://data.cityofnewyork.us/resource/mwzb-yiwb.json`. The [release inventory](../config/release_inventory.csv) lists all 18 publication dates returned for source fiscal years 2022–2027. Each stage is matched by date and fiscal year to the linked official publication or proceeding. These links establish the release stage, while individual agency totals still need reconciliation to establish data accuracy. Future dates absent from this inventory must be marked unknown until independently documented. Preserve the source release date separately from the day an adopted budget was legally approved.

The [agency classification file](../config/agency_classification.csv) inventories 141 agency codes/names observed in the FY2027 June snapshot. It classifies clearly named operating departments and central accounts 095 (pensions), 098 (miscellaneous), and 099 (debt service); all other rows are explicitly unresolved. Only reviewed `department` rows enter department rankings. Unresolved agencies must remain in gross totals and be reported with their amounts and counts; do not present rankings as complete. Older and new snapshot codes default to unresolved until reviewed. The snapshot is not a full historical crosswalk; code/name continuity and zero-padding differences must be reviewed rather than auto-merged.

## Agency reconciliation

| Release | Agency | API amount | OMB published amount | Outcome |
|---|---|---:|---:|---|
| June 2025 FY2026 | Buildings (810), FY2025 modified | $186,520,762 | $186,520,762 | exact |
| June 2025 FY2026 | Buildings (810), FY2026 adopted | $230,868,731 | $230,868,731 | exact |
| June 2026 FY2027 | Buildings (810), FY2026 modified | $202,325,920 | $202,325,920 | exact |
| June 2026 FY2027 | Youth and Community Development (260), FY2027 adopted | $1,801,365,094 | $1,801,365,094 | exact |

Sources: [FY2026 Expense, Revenue and Contract Budget](https://home4.nyc.gov/assets/omb/downloads/pdf/adopt25/erc6-25.pdf#page=14) and [FY2027 OMB agency report](https://www.nyc.gov/assets/omb/downloads/pdf/adopt26/cbgeo6-26.pdf#page=138). The API aggregate uses `sum(current_modified_budget_amount)` or `sum(financial_plan_amount)` filtered to the release date and agency number.

## Gross versus net reconciliation

The June 2025 API snapshot sums to $117,791,473,676 for `financial_plan_amount` (FY2026 adopted). [OMB's summary](https://home4.nyc.gov/assets/omb/downloads/pdf/adopt25/erc6-25.pdf#page=1) shows $60,009,651,649 personal service + $52,907,367,552 other than personal service + $4,874,454,475 debt service = the same $117,791,473,676 gross. It subtracts $1,884,163,949 intra-city expenditures to reach published net $115,907,309,727 exactly. For FY2025 modified, the API gross $123,844,584,236 less OMB intra-city $2,246,226,804 equals its published $121,598,357,432 net exactly.

This validates the distinction for one release only. The Expense Budget fields alone have not been proven to calculate OMB's intra-city elimination for every release. Publish the gross sum clearly labeled; do not publish a net value unless its elimination and total reconcile against a corresponding official plan. FY2027 net remains unreconciled here: $128,425,895,111 gross versus approximately $125.84 billion reported by the [Comptroller](https://comptroller.nyc.gov/reports/comments-on-new-york-citys-fiscal-year-2027-adopted-budget/); a rounded comparison cannot establish the exact elimination or remaining differences.

## Gates for next phases

- Match newly encountered release stages to individual official documents; an unlisted date stays unknown until confirmed.
- Keep unresolved agency classifications out of department rankings and prominently report the excluded amount and count. Review broader historical agency identities.
- Reconcile agency totals across additional releases and years; do not assume the two tested years validate all rows.
- Preserve source data and row identity; snapshot and field completeness checks must be repeated on actual download. Record missing values and preserve signed savings.
