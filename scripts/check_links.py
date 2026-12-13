"""Asks every source URL in data/state-conformity-long.csv whether it still answers. Needs the network.

    python scripts/check_links.py

Prints one line per URL with the HTTP status. Some state sites refuse automated requests (403) while working in a
browser, so a failure here is a reason to look, not proof that a source is gone. Exit 1 if any URL fails.
"""
import csv, pathlib, sys, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
urls = sorted({r['source_url'] for r in csv.DictReader(open(ROOT / 'data/state-conformity-long.csv', encoding='utf-8')) if r['source_url']})
bad = 0
for u in urls:
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; state-tips-overtime-conformity link check)'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:   # DNS, TLS, timeout
        code = type(e).__name__
    ok = code == 200
    bad += not ok
    print('ok ' if ok else 'BAD', code, u)
print(f'{len(urls) - bad} of {len(urls)} URLs answered 200')
sys.exit(1 if bad else 0)
