import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from decimal import Decimal

from src.load import validated_rows


class ValidateRows(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'rows.jsonl'
        self.row = {':id': 'one', 'publication_date': '20260630', 'fiscal_year': '2027',
                    'agency_number': '002', 'agency_name': 'MAYORALTY',
                    'adopted_budget_amount': '10', 'current_modified_budget_amount': None,
                    'financial_plan_amount': '-2'}

    def write(self):
        data = (json.dumps(self.row) + '\n').encode()
        self.path.write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    def test_preserves_null_signed_amount_and_text_codes(self):
        digest = self.write()
        totals = {}
        rows = list(validated_rows(self.path, digest, 1, totals))
        self.assertEqual(rows[0][3], '002')
        self.assertIsNone(rows[0][6])
        self.assertEqual(rows[0][7], Decimal('-2'))
        self.assertEqual(next(iter(totals.values()))[1][1], 0)

    def test_rejects_corruption_or_incomplete_input(self):
        digest = self.write()
        with self.assertRaisesRegex(ValueError, 'count or SHA-256'):
            list(validated_rows(self.path, digest, 2, {}))
        with self.assertRaisesRegex(ValueError, 'count or SHA-256'):
            list(validated_rows(self.path, '0' * 64, 1, {}))

    def test_rejects_invalid_amount(self):
        self.row['financial_plan_amount'] = 'NaN'
        digest = self.write()
        with self.assertRaisesRegex(ValueError, 'not finite'):
            list(validated_rows(self.path, digest, 1, {}))

if __name__ == '__main__':
    unittest.main()
