CREATE TABLE IF NOT EXISTS source_snapshots (
    sha256 text PRIMARY KEY,
    dataset_id text NOT NULL,
    source_url text NOT NULL,
    retrieved_at_utc timestamptz NOT NULL,
    row_count bigint NOT NULL CHECK (row_count >= 0),
    manifest jsonb NOT NULL,
    loaded_at timestamptz NOT NULL DEFAULT now()
);

-- The source identifier is unique within a downloaded snapshot, not a guessed
-- business key; its other dimensions and all original values remain in payload.
CREATE TABLE IF NOT EXISTS expense_rows (
    snapshot_sha256 text NOT NULL REFERENCES source_snapshots(sha256),
    source_row_id text NOT NULL,
    publication_date date NOT NULL,
    release_fiscal_year integer NOT NULL,
    agency_number text NOT NULL,
    agency_name text NOT NULL,
    adopted_budget_amount numeric,
    current_modified_budget_amount numeric,
    financial_plan_amount numeric,
    payload jsonb NOT NULL,
    PRIMARY KEY (snapshot_sha256, source_row_id)
);
CREATE INDEX IF NOT EXISTS expense_rows_release_agency_idx
    ON expense_rows (snapshot_sha256, publication_date, release_fiscal_year, agency_number);

CREATE TABLE IF NOT EXISTS release_inventory (
    publication_date date NOT NULL,
    release_fiscal_year integer NOT NULL,
    stage text NOT NULL,
    stage_status text NOT NULL,
    stage_evidence text NOT NULL,
    PRIMARY KEY (publication_date, release_fiscal_year)
);

CREATE TABLE IF NOT EXISTS agency_classification (
    agency_number text NOT NULL,
    source_agency_name text NOT NULL,
    classification text NOT NULL CHECK (classification IN ('department', 'central_account', 'unresolved')),
    evidence text NOT NULL,
    scope text NOT NULL,
    PRIMARY KEY (agency_number, source_agency_name, scope)
);

CREATE OR REPLACE VIEW budget_measures AS
SELECT r.snapshot_sha256, r.source_row_id, r.publication_date,
       r.release_fiscal_year, m.measure_fiscal_year, m.measure, m.amount,
       r.agency_number, r.agency_name,
       COALESCE(i.stage, 'unknown') AS plan_stage,
       COALESCE(i.stage_status, 'unknown') AS stage_status,
       CASE WHEN r.publication_date >= DATE '2026-01-01' THEN 'Mamdani'
            WHEN r.publication_date >= DATE '2022-01-01' THEN 'Adams'
            ELSE 'Prior administration' END AS publishing_administration
FROM expense_rows r
LEFT JOIN release_inventory i ON i.publication_date = r.publication_date
 AND i.release_fiscal_year = r.release_fiscal_year
CROSS JOIN LATERAL (VALUES
    ('adopted_budget', r.release_fiscal_year - 1, r.adopted_budget_amount),
    ('current_modified_budget', r.release_fiscal_year - 1, r.current_modified_budget_amount),
    ('financial_plan', r.release_fiscal_year, r.financial_plan_amount)
) AS m(measure, measure_fiscal_year, amount);
