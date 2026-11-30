# 03 — Process: Prompt Templates

> Generalised from the Process phase; no transcripts. Each template lists what it was used for and what to check in the AI's answer.

## 1. Turn raw-check findings into cleaning rules
**Phase / task:** Process — decide every cleaning rule before writing code.
**Used for:** [`sql/03_clean.sql`](../sql/03_clean.sql) rules C1–C8, [`scripts/03_clean.py`](../scripts/03_clean.py) · [ai_log](../ai_log.md) row 11

**Prompt template**
```
Raw-check findings: <list of issues with counts, e.g. negative durations, duplicates across files,
blank stations, re-coded IDs>. Analysis question: <question>. Hypotheses: <list>.
Propose ONE table of cleaning rules. For each rule: what it does, which finding it comes from,
expected rows removed, and whether it could bias <group A> vs <group B>.
Rules:
- raw data is never changed; excluded rows stay inspectable with their reason
- each removed row is counted once (state the order rules are applied)
- prefer flagging over removing when removal could bias a hypothesis
Do not write code until I approve the table.
```
**What to check:** every rule traces to a measured finding; the reconciliation must balance (raw = removed + kept) in total **and per group**; removals that hit one group harder are reported, not hidden.

## 2. Review for gaps before running
**Phase / task:** Process — catch what the plan missed across data, stakeholders, objectives and role.
**Used for:** operational stations found (C8), H2 definition fixed in [charter §6](../docs/project_charter.md#6-hypotheses-written-before-data-each-will-be-confirmed-or-rejected) · [ai_log](../ai_log.md) row 12

**Prompt template**
```
Before I run the cleaning, review the plan against: the data (<findings>), the stakeholders
(<who decides what>), the objectives (<hypotheses + thresholds>) and my role (<what I own>).
List gaps only. For each: why it matters, whether it must be fixed BEFORE running or can be
recorded as a limitation, and the smallest check or decision that closes it.
Flag any metric definition that can be read more than one way.
```
**What to check:** "fix before running" items are settled first; any definition that is ambiguous is fixed before data is seen.

## 3. Store corrections as reference data, not code
**Phase / task:** Process — handle name fixes and exclusions so they are traceable and reusable.
**Used for:** [`sql/02_ref_station_map.sql`](../sql/02_ref_station_map.sql) (`ref.station_map`) · [ai_log](../ai_log.md) row 13

**Prompt template**
```
I need to exclude or correct some values of <column> (e.g. depot stations, temporary names).
Design this so that: raw is never changed; every decision is a row with reason, evidence and date;
the cleaning code contains no hard-coded values; re-running never duplicates decisions;
and new suspicious values are LISTED for review, never excluded automatically.
Before proposing any merge of two names, give me a query that tests whether they are the same thing.
```
**What to check:** merges are backed by evidence (e.g. distance), not by similar names; keyword matches are only review flags (they produce false positives).

## 4. Guard against duplicate loads
**Phase / task:** Process — make repeated or accidental loads harmless.
**Used for:** file-name guard in [`scripts/02_load_raw.py`](../scripts/02_load_raw.py), unique index in [`sql/01_load.sql`](../sql/01_load.sql) · [ai_log](../ai_log.md) row 14

**Prompt template**
```
Data enters <database> through: <loader script>, <manual queries>, <setup seeds>.
For each entry point, how could the same records be inserted twice (re-run, renamed file copy,
manual INSERT)? Propose the smallest guard for each, preferring guards in the database itself
over guards in code. Keep legitimate source duplicates (<example>) in raw and handle them in clean.
Then give tests that prove each guard.
```
**What to check:** the database refuses duplicates even when the script is bypassed; real source duplicates are not silently lost.
