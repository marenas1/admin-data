-- Every view retains snapshot_sha256. Consumers MUST filter to one snapshot.
-- Recreate dependent views transactionally when their output columns change.
DROP VIEW IF EXISTS department_rankings;
DROP VIEW IF EXISTS ranking_coverage;
DROP VIEW IF EXISTS agency_plan_changes;
DROP VIEW IF EXISTS adopted_benchmarks;
DROP VIEW IF EXISTS gross_agency_appropriations;
DROP VIEW IF EXISTS agency_budget_totals;
CREATE OR REPLACE VIEW agency_budget_totals AS
SELECT m.snapshot_sha256, m.publication_date, m.release_fiscal_year,
       m.measure_fiscal_year, m.measure, m.plan_stage, m.stage_status,
       m.publishing_administration, m.agency_number, m.agency_name,
       COALESCE(c.classification, 'unresolved') AS classification,
       CASE WHEN count(m.amount) = count(*) THEN sum(m.amount) ELSE NULL END AS amount,
       count(*) AS source_row_count, count(*) - count(m.amount) AS missing_amount_count,
       CASE WHEN m.measure = 'adopted_budget' THEN
          (SELECT CASE WHEN count(*) <> 1 THEN NULL
               WHEN min(i.publication_date) >= DATE '2026-01-01' THEN 'Mamdani'
               WHEN min(i.publication_date) >= DATE '2022-01-01' THEN 'Adams'
               ELSE 'Prior administration' END
           FROM release_inventory i WHERE i.release_fiscal_year = m.measure_fiscal_year
             AND i.stage='adopted' AND i.stage_status='documented')
        WHEN m.measure='financial_plan' AND m.plan_stage='adopted' AND m.stage_status='documented'
          THEN m.publishing_administration ELSE NULL END AS adopted_baseline_administration
FROM budget_measures m
LEFT JOIN agency_classification c ON c.agency_number = m.agency_number
 AND c.source_agency_name = m.agency_name AND c.scope = to_char(m.publication_date, 'YYYYMMDD')
GROUP BY m.snapshot_sha256, m.publication_date, m.release_fiscal_year,
 m.measure_fiscal_year, m.measure, m.plan_stage, m.stage_status,
 m.publishing_administration, m.agency_number, m.agency_name, c.classification;

CREATE OR REPLACE VIEW gross_agency_appropriations AS
SELECT snapshot_sha256, publication_date, release_fiscal_year, measure_fiscal_year,
 measure, plan_stage, stage_status, publishing_administration,
 CASE WHEN count(amount) = count(*) THEN sum(amount) ELSE NULL END AS gross_amount,
 count(*) AS agency_count, count(*) FILTER (WHERE amount IS NULL) AS missing_agency_count
FROM agency_budget_totals
GROUP BY snapshot_sha256, publication_date, release_fiscal_year, measure_fiscal_year,
 measure, plan_stage, stage_status, publishing_administration;

CREATE OR REPLACE VIEW adopted_benchmarks AS
SELECT * FROM agency_budget_totals
WHERE measure = 'financial_plan' AND plan_stage = 'adopted' AND stage_status = 'documented';

-- Pair documented releases first, then include agencies present in either release.
CREATE OR REPLACE VIEW agency_plan_changes AS
WITH releases AS (
 SELECT DISTINCT snapshot_sha256, publication_date, measure_fiscal_year, plan_stage
 FROM agency_budget_totals
 WHERE measure = 'financial_plan' AND stage_status = 'documented'
), pairs AS (
 SELECT *, lag(publication_date) OVER (PARTITION BY snapshot_sha256, measure_fiscal_year ORDER BY publication_date) AS previous_date,
 lag(plan_stage) OVER (PARTITION BY snapshot_sha256, measure_fiscal_year ORDER BY publication_date) AS previous_stage
 FROM releases
), keys AS (
 SELECT p.snapshot_sha256, p.measure_fiscal_year, p.publication_date, p.previous_date, p.plan_stage, p.previous_stage, a.agency_number, a.agency_name
 FROM pairs p JOIN agency_budget_totals a ON a.snapshot_sha256=p.snapshot_sha256
 AND a.measure_fiscal_year=p.measure_fiscal_year AND a.measure='financial_plan'
 AND a.publication_date IN (p.publication_date,p.previous_date)
 WHERE p.previous_date IS NOT NULL
 GROUP BY p.snapshot_sha256,p.measure_fiscal_year,p.publication_date,p.previous_date,p.plan_stage,p.previous_stage,a.agency_number,a.agency_name
)
SELECT k.*, COALESCE(cur.classification, prev.classification, 'unresolved') AS classification,
 prev.amount AS previous_amount, cur.amount AS current_amount,
 cur.amount - prev.amount AS absolute_change,
 100 * (cur.amount - prev.amount) / NULLIF(prev.amount, 0) AS percentage_change,
 'financial_plan'::text AS measure,
 prev.publishing_administration AS previous_publishing_administration,
 cur.publishing_administration AS current_publishing_administration
FROM keys k
LEFT JOIN agency_budget_totals cur ON cur.snapshot_sha256=k.snapshot_sha256 AND cur.measure_fiscal_year=k.measure_fiscal_year AND cur.measure='financial_plan' AND cur.publication_date=k.publication_date AND cur.agency_number=k.agency_number AND cur.agency_name=k.agency_name
LEFT JOIN agency_budget_totals prev ON prev.snapshot_sha256=k.snapshot_sha256 AND prev.measure_fiscal_year=k.measure_fiscal_year AND prev.measure='financial_plan' AND prev.publication_date=k.previous_date AND prev.agency_number=k.agency_number AND prev.agency_name=k.agency_name;

CREATE OR REPLACE VIEW ranking_coverage AS
SELECT snapshot_sha256, publication_date, measure_fiscal_year, measure,
 count(*) FILTER (WHERE classification='unresolved') AS unresolved_count,
 CASE WHEN count(*) FILTER (WHERE classification='unresolved' AND amount IS NULL)>0 THEN NULL
 ELSE COALESCE(sum(amount) FILTER (WHERE classification='unresolved'),0) END AS unresolved_amount,
 count(*) FILTER (WHERE classification='central_account') AS central_account_count,
 CASE WHEN count(*) FILTER (WHERE classification='central_account' AND amount IS NULL)>0 THEN NULL
 ELSE COALESCE(sum(amount) FILTER (WHERE classification='central_account'),0) END AS central_account_amount
FROM agency_budget_totals GROUP BY snapshot_sha256,publication_date,measure_fiscal_year,measure;

CREATE OR REPLACE VIEW department_rankings AS
SELECT a.*, rank() OVER (PARTITION BY snapshot_sha256, publication_date, measure_fiscal_year, measure ORDER BY amount DESC NULLS LAST) AS department_rank,
 'Partial: only reviewed departments'::text AS coverage_note,
 c.unresolved_count, c.unresolved_amount, c.central_account_count, c.central_account_amount
FROM agency_budget_totals a JOIN ranking_coverage c USING (snapshot_sha256, publication_date, measure_fiscal_year, measure) WHERE classification='department' AND amount IS NOT NULL;

