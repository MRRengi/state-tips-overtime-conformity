"""The data passes the validator, and the validator catches each kind of error. Run: python -m unittest discover -s tests -v"""
import csv, datetime, io, pathlib, shutil, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from validate import validate, STATES, STATUSES  # noqa: E402


def load(name):
    with open(ROOT / 'data' / name, newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


class Data(unittest.TestCase):
    def test_passes(self):
        self.assertEqual(validate(), [])

    def test_counts(self):
        _, rows = load('state-conformity.csv')
        self.assertEqual(len(rows), 51)
        self.assertEqual({r['state_code'] for r in rows}, set(STATES))
        _, long = load('state-conformity-long.csv')
        self.assertEqual(len(long), 204)

    def test_no_wage_tax_states(self):
        _, rows = load('state-conformity.csv')
        none = sorted(r['state_code'] for r in rows if r['tips_2025_status'] == 'No wage tax')
        self.assertEqual(none, ['AK', 'FL', 'NH', 'NV', 'SD', 'TN', 'TX', 'WA', 'WY'])


class Catches(unittest.TestCase):
    """Copy data/, break one thing, and expect an error that names it."""

    def broken(self, change, file='state-conformity.csv', changelog=None, today=None):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            shutil.copytree(ROOT / 'data', tmp / 'data')
            head, rows = load(file)
            rows = change(rows) or rows
            with open(tmp / 'data' / file, 'w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=head, lineterminator='\n')
                w.writeheader()
                w.writerows(rows)
            log = tmp / 'CHANGELOG.md'
            log.write_text(changelog if changelog is not None else (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'), encoding='utf-8')
            return validate(tmp / 'data', log, today)

    def expect(self, errors, text):
        self.assertTrue(any(text in e for e in errors), f'no error containing {text!r} in {errors}')

    def test_row_missing(self):
        self.expect(self.broken(lambda rows: rows[:-1]), '50 rows, expected 51')

    def test_row_repeated(self):
        self.expect(self.broken(lambda rows: rows[:-1] + [rows[0]]), 'once each')

    def test_unknown_status(self):
        def f(rows): rows[3]['overtime_2026_status'] = 'Maybe'
        self.expect(self.broken(f), "status 'Maybe' is not one of")

    def test_missing_url(self):
        def f(rows):
            r = next(r for r in rows if r['overtime_2026_status'] == 'Allowed')
            r['overtime_2026_source_url'] = ''
        self.expect(self.broken(f), 'needs a source URL')

    def test_bad_url(self):
        def f(rows):
            r = next(r for r in rows if r['tips_2025_status'] == 'Not allowed')
            r['tips_2025_source_url'] = 'see the state website'
        self.expect(self.broken(f), 'is not a web address')

    def test_source_on_unsourced_status(self):
        def f(rows):
            r = next(r for r in rows if r['tips_2026_status'] == 'Not said yet')
            r['tips_2026_source_url'] = 'https://example.gov/'
        self.expect(self.broken(f), 'means no source')

    def test_partial_source_on_no_wage_tax(self):
        def f(rows):
            r = next(r for r in rows if r['tips_2025_status'] == 'No wage tax' and r['tips_2025_source_url'])
            r['tips_2025_source'] = ''
        self.expect(self.broken(f), 'partial source')

    def test_no_wage_tax_without_source_is_allowed(self):
        def f(rows):
            r = next(r for r in rows if r['tips_2025_status'] == 'No wage tax' and r['tips_2025_source_url'])
            for y in ('2025', '2026'):
                for k in ('tips', 'overtime'):
                    for x in ('source', 'source_url', 'source_date'):
                        r[f'{k}_{y}_{x}'] = ''
        errors = [e for e in self.broken(f) if 'state-conformity.csv line' in e and 'long' not in e]
        self.assertEqual(errors, [])

    def test_bad_date(self):
        def f(rows): rows[0]['date_checked'] = '2026-13-01'
        self.expect(self.broken(f), 'date_checked')

    def test_future_date(self):
        def f(rows): rows[0]['date_checked'] = '2099-01-01'
        self.expect(self.broken(f), 'date_checked')

    def test_first_allowed_year(self):
        def f(rows):
            r = next(r for r in rows if r['overtime_first_allowed_year'])
            r['overtime_first_allowed_year'] = ''
        self.expect(self.broken(f), 'first_allowed_year')

    def test_name_and_code(self):
        def f(rows): rows[0]['state'] = 'Alaska'
        self.expect(self.broken(f), 'does not match code')

    def test_long_file_disagrees(self):
        def f(rows): rows[5]['status'] = 'Allowed' if rows[5]['status'] != 'Allowed' else 'Not allowed'
        self.expect(self.broken(f, file='state-conformity-long.csv'), 'differs from state-conformity.csv')

    def test_changelog_order(self):
        self.expect(self.broken(lambda rows: None, changelog='## 2026-11-07\n\n## 2026-12-13\n'), 'newest first')

    def test_changelog_date(self):
        self.expect(self.broken(lambda rows: None, changelog='## December 13\n'), 'CHANGELOG.md')

    def test_all_statuses_known(self):
        self.assertEqual(len(STATUSES), 8)


if __name__ == '__main__':
    unittest.main()
