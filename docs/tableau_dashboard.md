# Build the Tableau Public dashboard

The dashboard uses the generated CSV exports from the project, which cover NYC OMB expense plans rather than actual spending. Publishing makes the workbook and its data public. This guide describes manual steps: no Tableau workbook has yet been created or verified by this project.

## Prepare the data

Follow the root [README](../README.md) to download and load a source snapshot and run `python -m src.export <snapshot-sha256>`. Use the files in `data/exports/` from the same run. Do not combine different snapshots, releases or measures by summing them together.

1. Open [Tableau Public](https://public.tableau.com/) in a browser and sign in. Choose **Create a Viz**, then upload `agency_budget_totals.csv`.
2. Open **Sheet 1**. If Tableau asks to create an extract, accept it. Confirm `publication_date` is a date; `measure_fiscal_year` is a dimension; `amount` is a numeric measure; and `agency_number` is text, preserving leading zeros. Rename fields if helpful without changing the data.

## Sheet 1: Agency budget overview

1. Drag `agency_name` to Rows and `amount` to Columns to create a bar chart.
2. Drag `measure` to Filters and select **financial_plan**. Drag `measure_fiscal_year` to Filters and select one fiscal year. Drag `publication_date` to Filters and select one release date belonging to that year. Show the fiscal-year and publication-date filters.
3. Drag `agency_name` to Filters and show it. Sort by amount. Use **Single Value** or another single-select filter for the year and release to prevent adding different snapshots together.
4. Title the sheet **Agency financial plan — select one year and release**. These rows include central and unresolved accounts; this overview is not a department-only ranking. Optionally filter `classification` to `department` only, but label it **Partial — reviewed departments only** and show the excluded counts and amounts from `ranking_coverage.csv` for the same year, release and measure. As of the reviewed FY2027 June release, 116 accounts were unresolved and three were classified central; the numbers may change after refresh.

## Sheet 2: Changes between releases

1. Add `agency_plan_changes.csv` as a second data source using **Add data**. Create a new worksheet and select that data source.
2. Drag `agency_name` to Rows and `absolute_change` to Columns. Show filters for `measure_fiscal_year`, `publication_date` (the later release), and `agency_name`. Select one fiscal year and one later release; the file compares it with `previous_date` for the same agency. Show `previous_date`, `publication_date`, `previous_amount`, `current_amount`, and `absolute_change` in the tooltip.
3. Name the chart **Change from previous available plan release**. `percentage_change` is already expressed in percentage points (for example, `8.3` means 8.3%); if displayed as a Tableau percentage, divide by 100 in a calculated field first. Blank percentages mean the baseline was zero or missing.
4. Records without an exact agency code and name match between releases have a blank previous or current amount and a blank change; Tableau may not draw a bar for them. A missing comparison does not mean zero change.

## Assemble and check

1. Click **New Dashboard** at the bottom and drag both sheets into it. Each sheet has its own data source; check and set its filters independently. Confirm they display the same fiscal year and intended later release before publishing. Separate filters avoid assuming that Tableau has linked the two sources.
2. Add a text box: **Source: NYC OMB Expense Budget, NYC Open Data (`mwzb-yiwb`). Plans are not actual spending. Comparisons cover available Preliminary, Executive and Adopted releases. No separate November 2026 snapshot was present in the dataset checked December 5, 2026. Agency totals include central accounts and may include intra-city transactions; they are not net citywide spending.**
3. Check FY2027 Department of Buildings: February plan **$213,651,608**; May plan **$224,877,849**; June adopted plan **$233,104,951**. The May-to-June change should be **+$8,227,102**. These values are from the checked snapshot and can change if the source is updated; compare against the current CSV before using them as a validation check. The June value also matches [OMB's FY2027 report, page 178](https://www.nyc.gov/assets/omb/downloads/pdf/adopt26/cbgeo6-26.pdf#page=181).
4. Try both filters and verify values against the CSVs. Save or publish to Tableau Public from your account. Open the published link in a private browser tab and verify the filters and notes, then add the link and screenshot to the README. Do not put a placeholder URL in the README.

The `financial_plan` measure is the target fiscal year's plan. In the June Adopted release, it becomes that year's adopted budget. The `adopted_budget` and `current_modified_budget` fields in the same release refer to the preceding fiscal year; see the [data dictionary](data_dictionary.md).
