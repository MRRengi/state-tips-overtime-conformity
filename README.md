# State conformity to the federal tips and overtime deductions

Does a state's income tax allow the new federal deductions for tips and overtime? One row for each of the 50 states and
D.C., for tax years 2025 and 2026, with the state law, bill or guidance behind each answer, its web address and date.

The federal deductions are "no tax on tips" (26 U.S.C. 224) and "no tax on overtime" (26 U.S.C. 225), added by Public
Law 119-21 in July 2025. They lower federal taxable income. Many states start from federal adjusted gross income, which
these deductions don't change, so each state decides on its own whether to follow them.

The data is the table on [Which states tax tips and overtime?](https://overtimekept.com/which-states-tax-tips-and-overtime/)
on overtimekept.com, in a form that is easy to reuse and cite. Every change is a dated commit and a line in
[CHANGELOG.md](CHANGELOG.md).

## The answers at a glance

How the 51 jurisdictions answer, as of the check of December 16, 2026 (each row's `date_checked` gives the date its
sources were last opened):

| Deduction and year | Allowed | Own deduction | Not allowed | Not said yet | No wage tax |
|---|---|---|---|---|---|
| Tips, 2025 | 7 | 0 | 25 | 10 | 9 |
| Tips, 2026 | 9 | 1 | 14 | 18 | 9 |
| Overtime, 2025 | 7 | 0 | 25 | 10 | 9 |
| Overtime, 2026 | 6 | 2 | 15 | 19 | 9 |

## Files

| File | Rows |
|---|---|
| `data/state-conformity.csv` | one per state and D.C. (51) |
| `data/state-conformity-long.csv` | one per state, deduction and tax year (204) |

Both are UTF-8 CSV with a header line and hold the same facts.

### `data/state-conformity.csv`

| Column | Meaning |
|---|---|
| `state` | state name, or District of Columbia |
| `state_code` | two-letter postal code |
| `tips_2025_status` | the state's answer for the tips deduction in tax year 2025, one of the statuses below |
| `tips_2025_source` | the law, bill or guidance behind the answer, named as on the source page |
| `tips_2025_source_url` | its web address |
| `tips_2025_source_date` | its date as the source gives it (a signing date, an effective date, a form's revision date) |
| `tips_2026_*` | the same four columns for 2026 |
| `tips_first_allowed_year` | the effective tax year: the first of 2025 and 2026 in which the state allows the deduction or has its own; empty if neither |
| `overtime_2025_*`, `overtime_2026_*`, `overtime_first_allowed_year` | the same for the overtime deduction |
| `date_checked` | the date the sources were last checked, YYYY-MM-DD |

### `data/state-conformity-long.csv`

`state`, `state_code`, `deduction` (`tips` or `overtime`), `irc_section` (`224` or `225`), `tax_year`, `status`,
`source`, `source_url`, `source_date`, `date_checked`, with the meanings above.

### Statuses

| Status | Meaning | Source given? |
|---|---|---|
| Allowed | the state says the federal deduction applies on its return, or a state law gives a deduction equal to it | yes |
| Own deduction | the state has its own deduction with a different cap or rules (Alabama and Georgia) | yes |
| Not allowed | the state says the federal deduction doesn't apply | yes |
| Not said yet | no statement found either way; this doesn't mean the income is taxed | no |
| Not checked | the state's site couldn't be read yet; no row uses it since Massachusetts was added on December 13, 2026 | no |
| No wage tax | the state doesn't tax wages, so the question doesn't arise | when one could be opened: the constitution, statute or revenue department page (none yet for Alaska and Texas) |

The source page also uses "Own rule" and "Not confirmed yet" for the senior and car loan deductions. The validator
accepts them in case a tips or overtime answer ever needs them.

## Where the answers come from

Only primary sources: state revenue department guidance and forms, statutes, bills as enacted, and official reports of
a state's own legislature or auditor. `scripts/extract.py` reads the page and its CSV
(`https://overtimekept.com/assets/state-conformity-2025-2026.csv`), checks that the two agree in every tips and overtime
cell and that each cited address is among the sources the page names for that state, and writes `data/`. Nothing is
typed by hand. The page explains the split and unusual states (Colorado, Hawaii, Arizona, Georgia, Alabama, Michigan,
Indiana, New York, Kentucky, South Carolina, D.C.) in more detail.

`date_checked` is the "Last checked" date in the state's details on the page. Every state was checked in November 2026,
most recently on November 7. The states were checked again on December 13 and 16, 2026; where a state's sources wouldn't
open on those days (bot blocks or timeouts), its row keeps 2026-11-07 and the page says so. Laws change: check the source for the
year you file before relying on a row.

## Checks

```
python scripts/validate.py
python -m unittest discover -s tests -v
```

The validator fails if there aren't exactly 51 rows (the 50 states and D.C. once each), if a status isn't one of the
list above, if an answer that needs a source lacks a name, a web address or a date (or an answer without one has
them, or a "No wage tax" answer has only part of a source), if a date isn't a real YYYY-MM-DD date, if the effective year doesn't follow from the statuses, if the two files
disagree, or if the changelog isn't dated newest first. The tests break each of these on purpose and expect the
validator to catch it. GitHub Actions runs both on every push, on Python 3.12 and 3.14.

`python scripts/check_links.py` asks every source address whether it still answers. It needs the network, so it runs
only when started by hand.

## Limits

- State answers only. The federal deductions apply on the federal return in every state; see
  [no-tax-on-overtime](https://github.com/MRRengi/no-tax-on-overtime) for the federal overtime arithmetic.
- Tax years 2025 and 2026. Several states that allow a deduction limit it to certain years; the source says which.
- "Allowed" means the federal amount, after the federal caps and phase-outs, or a state amount equal to it.
- Not tax advice. The author is a software developer, not a tax adviser.

## Cite

See [CITATION.cff](CITATION.cff), or: Maksym Zhuk, *State conformity to the federal tips and overtime deductions, 2025
and 2026*, overtimekept.com, https://github.com/MRRengi/state-tips-overtime-conformity.

## Licence

Data: [CC BY 4.0](LICENSE-DATA). Scripts: [MIT](LICENSE).

Found an answer that has changed? Please open an issue with the state, the year and the official source.
