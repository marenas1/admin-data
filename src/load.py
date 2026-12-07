"""Validate an immutable download and load it into PostgreSQL atomically."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AMOUNTS = ('adopted_budget_amount', 'current_modified_budget_amount', 'financial_plan_amount')


def validated_rows(path, expected_hash, expected_count, totals):
    """Stream every source row; reject malformed identifiers, dates and amounts."""
    digest = hashlib.sha256()
    count = 0
    with path.open('rb') as source:
        for line in source:
            digest.update(line)
            count += 1
            try:
                row = json.loads(line)
                row_id = row[':id']
                date = datetime.strptime(row['publication_date'], '%Y%m%d').date()
                year = int(row['fiscal_year'])
                code, name = row['agency_number'], row['agency_name']
                if not all(isinstance(x, str) and x.strip() for x in (row_id, code, name)):
                    raise ValueError('empty source ID or agency')
                if not 1900 <= year <= 2200:
                    raise ValueError('fiscal year out of range')
                amounts = []
                for field in AMOUNTS:
                    value = row.get(field)
                    amount = None if value is None else Decimal(str(value))
                    if amount is not None and not amount.is_finite():
                        raise ValueError(f'{field} is not finite')
                    amounts.append(amount)
                key = (date, year, code, name)
                aggregate = totals.setdefault(key, [[Decimal(0), 0] for _ in AMOUNTS])
                for item, amount in zip(aggregate, amounts):
                    if amount is not None:
                        item[0] += amount
                        item[1] += 1
                yield (row_id, date, year, code, name, *amounts, line.decode('utf-8').strip())
            except (KeyError, ValueError, TypeError, InvalidOperation, json.JSONDecodeError) as exc:
                raise ValueError(f'Invalid source row {count}: {exc}') from exc
    if count != expected_count or digest.hexdigest() != expected_hash:
        raise ValueError('Snapshot count or SHA-256 does not match its manifest')


def load_reference_tables(cur):
    with (ROOT / 'config/release_inventory.csv').open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            cur.execute('''INSERT INTO release_inventory VALUES (%s,%s,%s,%s,%s)
                ON CONFLICT (publication_date,release_fiscal_year) DO UPDATE SET
                stage=EXCLUDED.stage, stage_status=EXCLUDED.stage_status,
                stage_evidence=EXCLUDED.stage_evidence''',
                (datetime.strptime(row['publication_date'], '%Y%m%d').date(), int(row['release_fiscal_year']),
                 row['stage'], row['stage_status'], row['stage_evidence']))
    with (ROOT / 'config/agency_classification.csv').open(newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            cur.execute('''INSERT INTO agency_classification VALUES (%s,%s,%s,%s,%s)
                ON CONFLICT (agency_number,source_agency_name,scope) DO UPDATE SET
                classification=EXCLUDED.classification,evidence=EXCLUDED.evidence''',
                (row['agency_number'],row['source_agency_name'],row['classification'],row['evidence'],row['scope']))


def load(snapshot, database_url):
    import psycopg
    manifest_path = snapshot / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    sha = manifest['sha256']
    if manifest.get('dataset_id') != 'mwzb-yiwb' or manifest.get('file') != 'rows.jsonl':
        raise ValueError('Manifest does not identify the expected Expense Budget dataset and file')
    if len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha):
        raise ValueError('Invalid manifest SHA-256')
    totals = {}
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute((ROOT / 'sql/schema/001_budget.sql').read_text(encoding='utf-8'))
            load_reference_tables(cur)
            # A reload still validates the file, and refreshes reviewed reference data.
            cur.execute('SELECT row_count FROM source_snapshots WHERE sha256 = %s', (sha,))
            existing = cur.fetchone()
            if existing:
                for _ in validated_rows(snapshot / 'rows.jsonl', sha, manifest['row_count'], totals):
                    pass
                cur.execute('SELECT count(*) FROM expense_rows WHERE snapshot_sha256 = %s', (sha,))
                if existing[0] != manifest['row_count'] or cur.fetchone()[0] != manifest['row_count']:
                    raise ValueError('Existing snapshot row count differs from manifest')
                print(f'Already loaded and validated: {sha}, {existing[0]} rows')
                return
            cur.execute('''INSERT INTO source_snapshots
                (sha256,dataset_id,source_url,retrieved_at_utc,row_count,manifest)
                VALUES (%s,%s,%s,%s,%s,%s::jsonb)''',
                (sha,manifest['dataset_id'],manifest['source_url'],manifest['retrieved_at_utc'],
                 manifest['row_count'],json.dumps(manifest)))
            with cur.copy('''COPY expense_rows (snapshot_sha256,source_row_id,publication_date,
                release_fiscal_year,agency_number,agency_name,adopted_budget_amount,
                current_modified_budget_amount,financial_plan_amount,payload) FROM STDIN''') as copy:
                for row in validated_rows(snapshot / 'rows.jsonl', sha, manifest['row_count'], totals):
                    copy.write_row((sha, *row))
            cur.execute('''SELECT publication_date,release_fiscal_year,agency_number,agency_name,
                sum(adopted_budget_amount),count(adopted_budget_amount),
                sum(current_modified_budget_amount),count(current_modified_budget_amount),
                sum(financial_plan_amount),count(financial_plan_amount)
                FROM expense_rows WHERE snapshot_sha256=%s GROUP BY 1,2,3,4''', (sha,))
            for row in cur:
                key = tuple(row[:4])
                expected = totals.pop(key, None)
                actual = [(row[4+i*2], row[5+i*2]) for i in range(3)]
                if expected is None or any((amount if n else None, n) != got
                    for (amount,n), got in zip(expected,actual)):
                    raise ValueError(f'Aggregate reconciliation failed: {key}')
            if totals:
                raise ValueError(f'Missing aggregates for {len(totals)} source groups')
            cur.execute('''SELECT count(*) FROM expense_rows r LEFT JOIN release_inventory i
                ON i.publication_date=r.publication_date AND i.release_fiscal_year=r.release_fiscal_year
                WHERE r.snapshot_sha256=%s AND i.publication_date IS NULL''', (sha,))
            unknown_releases = cur.fetchone()[0]
            print(f'Loaded and reconciled {manifest["row_count"]} rows; '
                  f'{unknown_releases} rows have an unknown release stage')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path, help='data/raw/<sha256> directory')
    parser.add_argument('--database-url', default=os.environ.get('DATABASE_URL'),
                        help='PostgreSQL connection URI (or set DATABASE_URL)')
    args = parser.parse_args()
    if not args.database_url:
        parser.error('set DATABASE_URL or provide --database-url')
    load(args.snapshot, args.database_url)


if __name__ == '__main__':
    main()
