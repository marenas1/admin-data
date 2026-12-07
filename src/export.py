"""Export analysis views for one explicitly selected source snapshot."""
from __future__ import annotations
import argparse
import csv
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIEWS = ('agency_budget_totals', 'adopted_benchmarks', 'agency_plan_changes',
         'department_rankings', 'ranking_coverage', 'gross_agency_appropriations')


def export(snapshot, destination, database_url):
    import psycopg
    if len(snapshot) != 64 or any(c not in '0123456789abcdef' for c in snapshot):
        raise ValueError('Provide a valid 64-character snapshot SHA-256')
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT 1 FROM source_snapshots WHERE sha256 = %s', (snapshot,))
            if not cur.fetchone():
                raise ValueError('Snapshot is not loaded')
            cur.execute((ROOT / 'sql/views/002_analysis.sql').read_text(encoding='utf-8'))
            destination.mkdir(parents=True, exist_ok=True)
            for view in VIEWS:
                # View names are constants, snapshot remains a bound parameter.
                cur.execute(f'SELECT * FROM {view} WHERE snapshot_sha256 = %s', (snapshot,))
                with (destination / f'{view}.csv').open('w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow([col.name for col in cur.description])
                    while rows := cur.fetchmany(1000):
                        writer.writerows(rows)
                print(f'Exported {view}.csv')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', help='SHA-256 of an already loaded snapshot')
    parser.add_argument('--output', type=Path, default=ROOT / 'data/exports')
    parser.add_argument('--database-url', default=os.environ.get('DATABASE_URL'))
    args = parser.parse_args()
    if not args.database_url:
        parser.error('set DATABASE_URL or provide --database-url')
    export(args.snapshot, args.output, args.database_url)


if __name__ == '__main__':
    main()
