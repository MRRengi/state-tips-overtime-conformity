"""Checks data/ and CHANGELOG.md. Exit 1 and list every problem found.

    python scripts/validate.py [DATA_DIR]

Standard library only. No network.
"""
import csv, datetime, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATES = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California', 'CO': 'Colorado',
    'CT': 'Connecticut', 'DE': 'Delaware', 'DC': 'District of Columbia', 'FL': 'Florida', 'GA': 'Georgia',
    'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky',
    'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota',
    'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire',
    'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota',
    'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island',
    'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
    'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming',
}
# A status that states an answer needs a source; the others mean there is none to cite.
SOURCED = {'Allowed', 'Not allowed', 'Own deduction', 'Own rule', 'Not confirmed yet'}
UNSOURCED = {'Not said yet', 'Not checked'}
OPTIONAL = {'No wage tax'}   # a source if we could open one; then name, URL and date are all needed
STATUSES = SOURCED | UNSOURCED | OPTIONAL
GRANTS = {'Allowed', 'Own deduction'}
DEDUCTIONS = {'tips': '224', 'overtime': '225'}
YEARS = ('2025', '2026')
WIDE = ['state', 'state_code']
for _d in DEDUCTIONS:
    for _y in YEARS:
        WIDE += [f'{_d}_{_y}_status', f'{_d}_{_y}_source', f'{_d}_{_y}_source_url', f'{_d}_{_y}_source_date']
    WIDE.append(f'{_d}_first_allowed_year')
WIDE.append('date_checked')
LONG = ['state', 'state_code', 'deduction', 'irc_section', 'tax_year', 'status', 'source', 'source_url', 'source_date',
        'date_checked']
EARLIEST = datetime.date(2025, 7, 4)   # Public Law 119-21, which created both deductions, was signed that day


def url_ok(u):
    p = urllib.parse.urlparse(u)
    return p.scheme in ('http', 'https') and '.' in p.netloc and ' ' not in u


def date_ok(s, today):
    try:
        d = datetime.date.fromisoformat(s)
    except ValueError:
        return False
    return EARLIEST <= d <= today and s == d.isoformat()


def read(path):
    with open(path, newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def validate(data_dir=ROOT / 'data', changelog=ROOT / 'CHANGELOG.md', today=None):
    today = today or datetime.date.today()
    data_dir = pathlib.Path(data_dir)
    errors = []
    err = errors.append

    head, rows = read(data_dir / 'state-conformity.csv')
    if head != WIDE:
        err(f'state-conformity.csv: columns should be {WIDE}, found {head}')
        return errors
    if len(rows) != 51:
        err(f'state-conformity.csv: {len(rows)} rows, expected 51 (50 states and D.C.)')
    codes = [r['state_code'] for r in rows]
    if sorted(codes) != sorted(STATES) or len(set(codes)) != len(codes):
        err(f'state-conformity.csv: state codes are not the 50 states and D.C. once each: missing '
            f'{sorted(set(STATES) - set(codes))}, extra or repeated {sorted(c for c in set(codes) if codes.count(c) != 1 or c not in STATES)}')
    for n, r in enumerate(rows, 2):
        where = f'state-conformity.csv line {n} ({r["state"]})'
        if STATES.get(r['state_code']) != r['state']:
            err(f'{where}: name {r["state"]!r} does not match code {r["state_code"]!r}')
        if not date_ok(r['date_checked'], today):
            err(f'{where}: date_checked {r["date_checked"]!r} is not a date (YYYY-MM-DD) between {EARLIEST} and today')
        statuses = []
        for d in DEDUCTIONS:
            first = ''
            for y in YEARS:
                st, src, url, sd = (r[f'{d}_{y}_{f}'] for f in ('status', 'source', 'source_url', 'source_date'))
                statuses.append(st)
                cell = f'{where} {d} {y}'
                if st not in STATUSES:
                    err(f'{cell}: status {st!r} is not one of {sorted(STATUSES)}')
                elif st in SOURCED:
                    if not url:
                        err(f'{cell}: status {st!r} needs a source URL')
                    elif not url_ok(url):
                        err(f'{cell}: source URL {url!r} is not a web address')
                    if not src:
                        err(f'{cell}: status {st!r} needs the source name')
                    if not sd:
                        err(f'{cell}: status {st!r} needs the source date')
                elif st in OPTIONAL:
                    if (url or src or sd) and not (url and src and sd):
                        err(f'{cell}: status {st!r} has a partial source: give the URL, the source name and its date, or none')
                    elif url and not url_ok(url):
                        err(f'{cell}: source URL {url!r} is not a web address')
                elif url or src or sd:
                    err(f'{cell}: status {st!r} means no source, but source fields are filled')
                if st in GRANTS and not first:
                    first = y
            if r[f'{d}_first_allowed_year'] != first:
                err(f'{where}: {d}_first_allowed_year is {r[f"{d}_first_allowed_year"]!r}, the statuses give {first!r}')
        if 'No wage tax' in statuses and set(statuses) != {'No wage tax'}:
            err(f'{where}: "No wage tax" must apply to every cell of the state')

    lhead, lrows = read(data_dir / 'state-conformity-long.csv')
    if lhead != LONG:
        err(f'state-conformity-long.csv: columns should be {LONG}, found {lhead}')
    elif len(lrows) != 51 * len(DEDUCTIONS) * len(YEARS):
        err(f'state-conformity-long.csv: {len(lrows)} rows, expected {51 * len(DEDUCTIONS) * len(YEARS)}')
    else:
        wide = {r['state_code']: r for r in rows}
        for n, l in enumerate(lrows, 2):
            w = wide.get(l['state_code'])
            if w is None or l['deduction'] not in DEDUCTIONS or l['tax_year'] not in YEARS:
                err(f'state-conformity-long.csv line {n}: unknown state, deduction or year')
                continue
            if DEDUCTIONS[l['deduction']] != l['irc_section']:
                err(f'state-conformity-long.csv line {n}: irc_section {l["irc_section"]} is wrong for {l["deduction"]}')
            for f in ('status', 'source', 'source_url', 'source_date'):
                if l[f] != w[f'{l["deduction"]}_{l["tax_year"]}_{f}']:
                    err(f'state-conformity-long.csv line {n}: {f} differs from state-conformity.csv')
            if l['state'] != w['state'] or l['date_checked'] != w['date_checked']:
                err(f'state-conformity-long.csv line {n}: state or date_checked differs from state-conformity.csv')

    text = pathlib.Path(changelog).read_text(encoding='utf-8')
    dates = re.findall(r'^## (\S+)', text, re.M)
    if not dates:
        err('CHANGELOG.md: no "## YYYY-MM-DD" entries')
    for s in dates:
        if not date_ok(s, today):
            err(f'CHANGELOG.md: {s!r} is not a date (YYYY-MM-DD) between {EARLIEST} and today')
    if dates != sorted(dates, reverse=True):
        err('CHANGELOG.md: entries must run newest first')
    checked = max((r['date_checked'] for r in rows), default='')
    if dates and checked and dates[0] < checked:
        err(f'CHANGELOG.md: newest entry {dates[0]} is older than the newest date_checked {checked}')
    return errors


if __name__ == '__main__':
    problems = validate(*sys.argv[1:2])
    for p in problems:
        print('ERROR', p)
    print('validate:', 'PASS' if not problems else f'{len(problems)} problem(s)')
    sys.exit(1 if problems else 0)
