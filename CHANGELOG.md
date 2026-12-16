# Changelog

Dated changes to the data, newest first. A status change names the state, the deduction, the year, the old and new
status and the source. Wording changes on the source page that leave every status as it was are listed too, so the
history matches the page's.

## 2026-12-16

- Virginia, tips and overtime, 2025 and 2026: Not said yet -> Not allowed. Source: Virginia Tax, "H.R. 1 and its Impact
  on Virginia Tax Conformity", Sept. 16, 2025, slide 10
  (https://sfac.virginia.gov/pdf/committee_meeting_presentations/2025/Interim/09162025_No2_Tax%20Presentation.pdf).
  This corrects an error: the statement was already public when the row said "Not said yet".
- West Virginia, tips and overtime, 2025 and 2026: Not said yet -> Not allowed. Source: West Virginia Tax and Revenue
  Department, fiscal note on SB 492, requested Jan. 19, 2026
  (https://www.wvlegislature.gov/Fiscalnotes/FN(2)/fnsubmit_recordview1.cfm?RecordID=954517488). Also a correction.
- Louisiana, Maine, Nebraska, North Dakota and Texas: checked again, every status unchanged; `date_checked` is now
  2026-12-16. Texas now has a source (Texas.gov).
- The other 14 states listed under 2026-12-13 still keep 2026-11-07.

## 2026-12-13

- Second check of every state, against primary sources only. Rows whose sources opened carry `date_checked`
  2026-12-13; rows whose sources were blocked or timed out (Alaska, Connecticut, Delaware, Idaho, Indiana, Kansas,
  Kentucky, Louisiana, Maine, Mississippi, Missouri, Montana, Nebraska, New Mexico, North Carolina, North Dakota,
  Pennsylvania, Texas, Vermont, Virginia, West Virginia) keep 2026-11-07. `extract.py` now reads each state's own
  "Last checked" date from the page.
- District of Columbia, tips 2026: Not said yet -> Allowed. Source: D.C. Law 26-189, Fiscal Year 2027 Budget Support
  Act of 2026, D.C. Code 47-1803.03(e)(3), effective Oct. 2, 2026
  (https://code.dccouncil.gov/us/dc/council/laws/26-189).
- District of Columbia, overtime 2026: Not said yet -> Allowed. Same source, 47-1803.03(e)(4).
- Massachusetts, tips 2025 and 2026: Not checked -> Not allowed. Source: Massachusetts Department of Revenue, TIR 26-4,
  June 23, 2026 (https://www.mass.gov/technical-information-release/tir-26-4-massachusetts-conformity-to-certain-provisions-in-public-law-no-119-21).
- Massachusetts, overtime 2025 and 2026: Not checked -> Not allowed. Same source.
- Utah, tips and overtime 2025: status unchanged (Not allowed); the January 2026 webinar PDF cited before now returns
  404, so the source is now the Utah State Tax Commission's 2025 TC-40 line-by-line instructions
  (https://incometax.utah.gov/line-by-line/).
- No wage tax states: primary sources added for Florida, Nevada, New Hampshire, South Dakota, Tennessee, Washington and
  Wyoming. None could be opened for Alaska and Texas, so those rows still have no source. The validator now allows a
  full source (name, URL and date) on "No wage tax" rows and rejects a partial one.
- Minnesota, Wisconsin, Ohio, Oregon: notes on the page updated; tips and overtime stay Not said yet for 2026.

- First release on GitHub: 51 rows, tips and overtime, tax years 2025 and 2026, copied from the table on
  [overtimekept.com/which-states-tax-tips-and-overtime](https://overtimekept.com/which-states-tax-tips-and-overtime/)
  and its CSV. No status changed. Sources as last checked on November 7, 2026.

## 2026-11-09

- Idaho, Kansas and Wisconsin: the notes on the page were cut back to what the sources confirm. No status changed.

## 2026-11-07

- First published on overtimekept.com: all 50 states and D.C., four deductions, 2025 and 2026, with the source and its
  date for each answer. Every state checked in November 2026, most recently on November 7.
