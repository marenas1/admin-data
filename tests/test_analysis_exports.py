"""Validate published OMB examples and comparison safeguards on real exports."""
import csv
from pathlib import Path
import unittest

EXPORTS = Path('data/exports')


def read(name):
    with (EXPORTS / (name + '.csv')).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


@unittest.skipUnless((EXPORTS / 'agency_budget_totals.csv').exists(), 'requires real exported snapshot')
class ExportChecks(unittest.TestCase):
    def test_official_agency_totals(self):
        totals = read('agency_budget_totals')
        for code, amount in [('810', '233104951'), ('260', '1801365094')]:
            self.assertTrue(any(r['publication_date'] == '2026-06-30' and r['agency_number'] == code
                and r['measure'] == 'financial_plan' and r['measure_fiscal_year'] == '2027'
                and r['amount'] == amount for r in totals))

    def test_change_arithmetic_and_missing_baseline(self):
        for r in read('agency_plan_changes'):
            self.assertEqual(r['measure'], 'financial_plan')
            if r['previous_amount'] and r['current_amount']:
                self.assertEqual(int(r['absolute_change']), int(r['current_amount']) - int(r['previous_amount']))
            else:
                self.assertEqual(r['absolute_change'], '')
            if r['previous_amount'] in ('', '0'):
                self.assertEqual(r['percentage_change'], '')

    def test_adopted_baseline_issuer_differs_from_later_publisher(self):
        row = next(r for r in read('agency_budget_totals')
                   if r['publication_date'] == '2026-06-30'
                   and r['measure'] == 'adopted_budget' and r['agency_number'] == '810')
        self.assertEqual(row['publishing_administration'], 'Mamdani')
        self.assertEqual(row['adopted_baseline_administration'], 'Adams')

    def test_partial_rankings_disclose_exclusions(self):
        rankings = read('department_rankings')
        self.assertTrue(rankings)
        for r in rankings:
            self.assertEqual(r['classification'], 'department')
            self.assertIn('Partial', r['coverage_note'])
            self.assertNotEqual(r['unresolved_count'], '')
            self.assertNotEqual(r['central_account_count'], '')

    def test_every_file_uses_one_snapshot(self):
        for name in ('agency_budget_totals', 'adopted_benchmarks', 'agency_plan_changes',
                     'department_rankings', 'ranking_coverage', 'gross_agency_appropriations'):
            self.assertEqual(len({r['snapshot_sha256'] for r in read(name)}), 1)


if __name__ == '__main__':
    unittest.main()
