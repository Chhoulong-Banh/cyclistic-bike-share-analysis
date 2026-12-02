# 04 — Analyse: Prompt Templates

> Generalised from the Analyse phase (Level 1); no transcripts. Each template lists what it was used for and what to check in the AI's answer.

## 1. Choose metrics that drive a decision
**Phase / task:** Analyse — pick 4–6 core metrics before writing any query.
**Used for:** metrics M1–M6 in [`docs/analysis_results.md`](../docs/analysis_results.md) §1 · [ai_log](../ai_log.md) row 15

**Prompt template**
```
Question: <business question>. Hypotheses with pre-set thresholds: <list>.
Available fields: <list>. Unit of analysis: <e.g. trips, not people>.
Propose 4–6 metrics. For each: which hypothesis verdict or next-step decision it feeds —
if none, drop it. Use medians and quartiles for skewed measures, not means.
State the denominator of every share. Flag any definition that can be read more than one
way at the level the data is stored (e.g. a time window vs whole hours).
```
**What to check:** every metric links to a hypothesis or a decision; every share says "% of what"; ambiguous definitions are settled and logged **before** the results are seen.

## 2. Summary tables with checks that stop the run
**Phase / task:** Analyse — compute all metrics from a large table cheaply and safely.
**Used for:** [`sql/04_analyse_l1.sql`](../sql/04_analyse_l1.sql) · [ai_log](../ai_log.md) row 15

**Prompt template**
```
Source: <table>, <n> rows, on <server size>. Metrics needed: <list>.
Design: read the big table once into small summary table(s); exact medians in their own
table; derived fields (weekend, season, …) computed at query time, not stored.
Add checks that STOP the run if: totals differ from <independent reconciliation table>;
any grouping key is NULL; a stored median fails a test by a different method (counting,
not sorting). Every check must FAIL when comparison rows are missing — no vacuous pass.
Run everything in one transaction. Then give a test on synthetic data with planted
answers and one planted fault per check.
```
**What to check:** each planted fault stops the run; a **missing** row or group is caught, not silently skipped; the previous tables survive a failed run.

## 3. Can a check pass without testing anything?
**Phase / task:** Analyse — review your own checks before trusting them.
**Used for:** fixes to checks 3a, 3c, 3d in [`sql/04_analyse_l1.sql`](../sql/04_analyse_l1.sql) · [ai_log](../ai_log.md) row 15

**Prompt template**
```
Here are my checks: <SQL or code>. For each one: under what data would it pass without
comparing anything — an empty join, a missing row, a NULL, an empty table?
For each weakness, give a planted fault that proves the problem, then the fix, then
prove the fixed check catches the fault.
```
**What to check:** the weakness is demonstrated (the old check passes the fault), not just described.

## 4. Record results so every number is traceable
**Phase / task:** Analyse — turn raw output into the results record.
**Used for:** [`docs/analysis_results.md`](../docs/analysis_results.md) §1 · [ai_log](../ai_log.md) row 15

**Prompt template**
```
Raw output of <file>, run on <date>: <output>. Write the results section:
verdict table against the pre-set thresholds (record a FAIL as a FAIL — never re-score),
metric tables copied exactly, interpretation in a separate part marked [A],
limits, and open questions. Use no number that is not in this output.
Then give a script that compares every number in the section to the raw output.
```
**What to check:** the comparison script reports zero mismatches; interpretation is clearly separated from evidence; thresholds were not touched.

## 5. Pin a definition before it decides a verdict
**Phase / task:** Analyse — settle wording that is ambiguous at data level.
**Used for:** H1 hour window, open in [`docs/analysis_results.md`](../docs/analysis_results.md) §1.5

**Prompt template**
```
Before I test <hypothesis>, list every term in its definition that can be read more than
one way at the data's granularity (e.g. "07:00–09:00" = whole hours 7–8 or 7–9).
For each: which reading follows the written text literally, and whether I have already
seen data that shows which reading passes. I decide and log the choice before running.
```
**What to check:** if the data was already seen, the Decision Log says so; the literal reading wins unless there is a reason given **before** looking at the result.

## 6. Size segments without double counting
**Phase / task:** Analyse — size overlapping segments and their combined share.
**Used for:** `clean.l2_segment_counts` in [`sql/05_analyse_l2.sql`](../sql/05_analyse_l2.sql), [`docs/analysis_results.md`](../docs/analysis_results.md) §2.2 · [ai_log](../ai_log.md) row 21

**Prompt template**
```
Segments: <list of rules>. One item can fall in several segments.
Build ONE summary table: the count of items for every combination of yes/no flags
(one flag per segment), per <year × group>. From it report each segment, every pairwise
overlap, the combined total (in any segment, each item counted once) and the combination
that gives both <where> and <when>. As a check, show that the combined total equals the
inclusion–exclusion of the parts.
```
**What to check:** the combined total is not the sum of the segments; inclusion–exclusion reproduces it exactly; a segment combining place and time exists if the decision needs one.

## 7. Find contradictions in the plan before running
**Phase / task:** Analyse — catch definitions the documents state two ways.
**Used for:** H2 denominator decision (MASTER_PLAN Decision Log, 2026-12-02) · [ai_log](../ai_log.md) row 21

**Prompt template**
```
Before I run <analysis>, compare how <charter / plan / data notes> define each measure it
uses: <paste the relevant sections>. List every place where two documents could be read to
mean different things (denominators, time windows, thresholds, which records count).
For each: both readings, which one the hypothesis text states literally, and whether the
choice could change a verdict. I decide and log each one before the run.
```
**What to check:** every contradiction is decided and logged before results exist; the results then say whether the choice mattered (here H2 failed under both readings).
