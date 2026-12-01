# 05 — Share: Prompt Templates

> Generalised from the Share phase (Level 1 dashboard); no transcripts. Each template lists what it was used for and what to check in the AI's answer.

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
**Used for:** [`docs/tableau_build_guide.md`](../docs/tableau_build_guide.md) · [ai_log](../ai_log.md) row 18

**Prompt template**
```
I have never used <tool> (<version>, desktop or browser). Give steps for ONE chart only.
Group steps by the tab I am on, restart numbering at 1 for each tab, start each step with
a short bold label, mark optional steps "optional, only if …". Say what each menu should
show, so I can tell you when my screen differs. End with a check value from <results doc>
that I can hover to confirm, and an "if something looks wrong" table.
Show the text here before writing it into any file.
```
**What to check:** every check value matches; when a step doesn't match the screen, the step is rewritten from what the user actually saw, not re-guessed.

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
