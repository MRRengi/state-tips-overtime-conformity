"""Builds data/ from the overtimekept.com state tracker page and its CSV.

    python scripts/extract.py                  # reads the live page and CSV
    python scripts/extract.py PAGE.html SITE.csv

Every status comes from the page's table. The script stops if the page table and the site CSV disagree in any
tips or overtime cell, or if a cited source URL can't be found in that state's source lines on the page.
date_checked is the "Last checked" date in each state's details on the page; if a state has none, the page-wide
latest "checked again" date is used.
Writes data/state-conformity.csv (one row per state and D.C.) and data/state-conformity-long.csv (one row per
state, deduction and year). Standard library only.
"""
import csv, datetime, html, io, pathlib, re, sys, urllib.request

PAGE_URL = 'https://overtimekept.com/which-states-tax-tips-and-overtime/'
CSV_URL = 'https://overtimekept.com/assets/state-conformity-2025-2026.csv'
ROOT = pathlib.Path(__file__).resolve().parent.parent
DEDUCTIONS = [('tips', 'Tips (IRC 224)', '224', 0), ('overtime', 'Overtime (IRC 225)', '225', 2)]   # table column offset
YEARS = ['2025', '2026']
GRANTS = {'Allowed', 'Own deduction'}
MONTHS = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
                                       'September', 'October', 'November', 'December'], 1)}
MONTHS.update({m[:3]: i for m, i in list(MONTHS.items())})   # "Dec. 13, 2026" in the state details


def state_checked(detail):
    m = re.search(r'Last checked ([A-Z][a-z]+)\.? (\d{1,2}), (\d{4})', detail or '')
    return datetime.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2))).isoformat() if m else None


def read(src):
    if re.match(r'https?://', src):
        req = urllib.request.Request(src, headers={'User-Agent': 'state-tips-overtime-conformity/1.0'})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode('utf-8')
    return pathlib.Path(src).read_text(encoding='utf-8')


def plain(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s)).split())


def main(page_src=PAGE_URL, csv_src=CSV_URL):
    page = read(page_src)
    site = list(csv.DictReader(io.StringIO(read(csv_src))))

    # The date the page gives for its most recent check of the states.
    m = re.search(r'checked again (?:most recently )?on (?:[A-Z][a-z]+ \d{1,2} and )?([A-Z][a-z]+) (\d{1,2}), (\d{4})', page)
    checked = datetime.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2))).isoformat()

    rows = re.findall(r'<tr id="([a-z]{2})"[^>]*><th[^>]*><a[^>]*>([^<]+)</a></th>(.*?)</tr>', page, re.S)
    if len(rows) != 51:
        sys.exit(f'expected 51 table rows, found {len(rows)}')
    by_state = {(r['state'], r['deduction'], r['year']): r for r in site}

    wide, long = [], []
    for code, name, cells in rows:
        name = html.unescape(name)
        tds = [plain(t) for t in re.findall(r'<td[^>]*>(.*?)</td>', cells, re.S)]
        detail = re.search(rf'<div class="st-detail" id="{code}-details">(.*?)</div>', page, re.S)
        items = re.findall(r'<li><b>([^<:]+):</b>(.*?)</li>', detail.group(1), re.S) if detail else []
        state_date = state_checked(detail.group(1) if detail else None) or checked
        row = {'state': name, 'state_code': code.upper()}
        for key, label, section, offset in DEDUCTIONS:
            first = ''
            for i, year in enumerate(YEARS):
                status = 'No wage tax' if len(tds) == 1 else tds[offset + i]
                s = by_state[(name, label, year)]
                if s['status'] != status:
                    sys.exit(f'{name} {label} {year}: page table says {status!r}, site CSV says {s["status"]!r}')
                url, source = s['source_url'], ''
                if url:
                    hits = [plain(a) for st, body in items if st == status
                            for h, a in re.findall(r'<a href="([^"]*)"[^>]*>(.*?)</a>', body) if html.unescape(h) == url]
                    if not hits:
                        sys.exit(f'{name} {label} {year}: {url} is not among the page sources for "{status}"')
                    source = hits[0]
                if status in GRANTS and not first:
                    first = year
                row[f'{key}_{year}_status'] = status
                row[f'{key}_{year}_source'] = source
                row[f'{key}_{year}_source_url'] = url
                row[f'{key}_{year}_source_date'] = s['source_date']
                long.append({'state': name, 'state_code': code.upper(), 'deduction': key, 'irc_section': section,
                             'tax_year': year, 'status': status, 'source': source, 'source_url': url,
                             'source_date': s['source_date'], 'date_checked': state_date})
            row[f'{key}_first_allowed_year'] = first
        row['date_checked'] = state_date
        wide.append(row)

    for name, data in (('state-conformity.csv', wide), ('state-conformity-long.csv', long)):
        with open(ROOT / 'data' / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
            w.writeheader()
            w.writerows(data)
    print(f'wrote data/state-conformity.csv ({len(wide)} rows) and data/state-conformity-long.csv ({len(long)} rows); '
          f'newest check {max(r["date_checked"] for r in wide)}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
