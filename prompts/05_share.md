# 05 — Share: Prompt Templates

> Generalised from the Share phase (dashboard pages 1 and 2); no transcripts. Each template lists what it was used for and what to check in the AI's answer.

## 1. Export for a tool that cannot connect to the database
**Phase / task:** Share — feed a dashboard tool that only reads files.
**Used for:** [`scripts/04_export_l1.py`](../scripts/04_export_l1.py), [`exports/`](../exports/) · [ai_log](../ai_log.md) row 17

**Prompt template**
```
<tool> can only read files. Write a saved export script for <summary tables>:
read-only; refuse to export if the summary no longer matches <reconciliation table>;
export counts, not percentages; add readable columns using <definitions doc>;
sort rows so an unchanged re-export gives an identical file; write to temporary files
and replace the old files only after checking the new ones add up.
Then show that <verdict values> can be recomputed exactly from the exported files.
```
**What to check:** re-export is identical; stale tables are refused; the verdict values come back exactly from the files; any size or count the AI claims is checked against the real file.

## 2. Build guide for a first-time user of a tool
**Phase / task:** Share — get a chart built correctly by someone new to the tool.
**Used for:** [`docs/tableau_build_guide.md`](../docs/tableau_build_guide.md) · [ai_log](../ai_log.md) rows 18, 24

**Prompt template**
```
I have never used <tool> (<version>, desktop or browser). Give steps for ONE chart only.
Group steps by the tab I am on, restart numbering at 1 for each tab, start each step with
a short bold label, mark optional steps "optional, only if …". Say what each menu should
show, so I can tell you when my screen differs. End with a check value from <results doc>
that I can hover to confirm, and an "if something looks wrong" table.
Show the text here before writing it into any file.
```
**What to check:** every check value matches; when a step doesn't match the screen, the step is rewritten from the user's screenshot, not re-guessed.

## 3. Review a published dashboard as the stakeholder
**Phase / task:** Share — find what stops a stranger from reading the dashboard.
**Used for:** Part G fixes in [`docs/tableau_build_guide.md`](../docs/tableau_build_guide.md) · [ai_log](../ai_log.md) row 19

**Prompt template**
```
Open <public link> at desktop width. Review it as <stakeholder>: does the headline land
in 5 seconds; can every chart be read without me in the room (legend, plain-word axis
titles, units, what each % is "of"); is anything misleading (denominators, axis ranges,
repeated labels)? List problems by severity with the smallest fix for each.
For phone width, say whether your view is simulated and ask me to confirm on a real phone.
```
**What to check:** the critical problems (e.g. missing legend) are fixed first; phone results are confirmed on a real device.

## 4. Change shared files only after review
**Phase / task:** All phases — keep control of what goes into the repo.
**Used for:** working rule after [ai_log](../ai_log.md) row 20

**Prompt template**
```
For any change to files in <repo>: show me the exact text in the chat first; write the
file only after I approve; commit only when I say "commit". Treat "save", "record",
"update" and "sync" as edit-only. After writing, show me what changed.
```
**What to check:** nothing is committed without the word "commit"; the file matches the approved draft.

## 5. Write dashboard text for the real reader
**Phase / task:** Share — make every page readable in seconds by the people who will actually look at it.
**Used for:** text standard in [`docs/tableau_build_guide.md`](../docs/tableau_build_guide.md) (top) and Part G · [ai_log](../ai_log.md) row 25

**Prompt template**
```
The readers are <stakeholder> and <second audience>; they skim. For each page give:
a headline of ≤ 12 words built as "<number> <subject> <fact>", where the number is
visible on the page; chart titles "<what> by <dimension>"; a one-line footnote in the
order how to read · scope · definitions · data credit · link. Replace every internal
code (field names, hypothesis IDs, method terms) with plain words. Apply the same
standard to every page, and list what each existing page must change.
```
**What to check:** a non-data person can say the point after a 5-second look; no raw field name is visible; every page meets the same standard.

## 6. Publish a multi-page workbook without duplicates
**Phase / task:** Share — publish several dashboard pages behind one stable link.
**Used for:** Part N in [`docs/tableau_build_guide.md`](../docs/tableau_build_guide.md) · [ai_log](../ai_log.md) row 26

**Prompt template**
```
Before I publish <workbook> to <platform>: tell me which action replaces an existing
publication and which creates a new one; which settings exist only on the website
(e.g. showing pages as tabs); and how to hide working sheets. Put each of these as a
numbered step, not in troubleshooting. Fix the final name once.
```
**What to check:** the profile has exactly one viz; every page is reachable from the link.
