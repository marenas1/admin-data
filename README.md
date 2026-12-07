# NYC Fiscal Analytics

A reproducible analysis of NYC expense budgets using OMB's public Expense Budget data. Explore the [NYC Budget Explorer dashboard on Tableau Public](https://public.tableau.com/app/profile/matthew.arenas/viz/NYCBudgetExplorerAgencyPlansandRevisions/Dashboard1) and read the [initial analysis](docs/initial_analysis.md). See the [Tableau dashboard guide](docs/tableau_dashboard.md), [implementation plan](docs/implementation_plan.md), and [source notes](docs/source_inventory.md) for reproduction instructions, scope, and evidence.

## Local setup

Requires Python 3.11 or newer, Docker with the Compose plugin, and internet access. Run commands from the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
cp .env.example .env
```

Edit `.env` and choose a local database password, then start PostgreSQL:

```bash
docker compose up -d
docker compose ps
```

The database listens only on localhost, using the port and credentials from `.env`. Data persists in the Compose `postgres_data` volume. `.env` and downloaded data are ignored by Git.

## Download the source

```bash
python -m src.download
```

The downloader retrieves all available release rows tagged FY2022 onward using ordered, paginated API requests. It checks the source row count and update timestamp before and after, and rejects duplicate source IDs or an incomplete download. It writes `data/raw/<sha256>/rows.jsonl` and a `manifest.json` with retrieval time, source, filter, count, and hash. A repeated identical snapshot keeps the original files and manifest. A changed source receives a new directory. Count and update-time checks detect common mid-download changes; Socrata does not provide a transactional snapshot guarantee here.

The downloader requires only Python's standard library. Its source and page size are configured in `config/source.json`. See [the data dictionary](docs/data_dictionary.md) for the budget year mapping.

## Load the database

Start PostgreSQL as described above, then set `DATABASE_URL` to a PostgreSQL URI using the credentials and port in `.env`. Use a URL-encoded password if it contains reserved URI characters. For example, with the sample credentials only:

```bash
export DATABASE_URL='postgresql://nyc_budget:change_me_locally@localhost:5432/nyc_budget'
python -m src.load data/raw/<snapshot-sha256>
```

Replace `<snapshot-sha256>` with the snapshot directory printed by the downloader, and use the password you actually chose. The loader verifies the snapshot hash, row count and source identifiers; preserves every row and its original JSON; and compares database sums and non-null counts to the source per release and agency before committing. Loading an existing snapshot validates its file and row count without inserting it again. Any error rolls back the load. Unknown release dates are retained with an `unknown` stage. `budget_measures` records the target fiscal year separately from the release fiscal year; raw codes and names are preserved without assuming identities across years.

The database can contain multiple source snapshots. When querying `budget_measures`, always filter to one `snapshot_sha256`; otherwise releases present in multiple downloads will be counted more than once. Agency classifications cover the reviewed FY2027 entries only; other codes or names remain unresolved until reviewed.

## Source coverage

NYC Open Data did not have a separate November 2026 publication vintage when checked on December 5, 2026. The initial analysis covers releases available from the selected dataset. Financial plan values represent budget plans rather than actual expenditures. Agency totals may include intra-city spending; published net citywide figures require reconciliation.

## Export for Tableau

After loading a snapshot, select its SHA-256 explicitly and run:

```bash
python -m src.export <snapshot-sha256>
```

The CSVs in `data/exports/` include agency totals, adopted benchmarks, release-to-release changes, partial department rankings and their coverage, and gross agency appropriations. The SHA-256 keeps each export tied to one source snapshot. Never add different release dates or measures together. FY2027 June `financial_plan` is FY2027 adopted, while the `adopted_budget` and `current_modified_budget` measures in that release describe FY2026. Empty amounts mean unavailable, not zero. Changes do not match renamed or reformatted agency identities automatically. Gross agency appropriations include intra-city transactions and are not labeled as the published net budget. Rankings are partial: each ranked row includes excluded unresolved and central account counts and amounts; other releases have unreviewed classifications and no department ranking until reviewed. The data contain plans, not actual spending.

The `publishing_administration` field identifies the publisher of the source release. For an adopted baseline, `adopted_baseline_administration` identifies the issuer using the uniquely documented adopted release for the measure's fiscal year; it is blank when that release has not been verified. Change exports identify the financial-plan measure and each release's publishing administration separately.
