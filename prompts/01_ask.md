# 01 — Ask: Prompt Templates

> DRAFT — for review. Generalised from the Ask phase; no transcripts.

## 1. Challenge the business question
**Phase / task:** Ask — test whether the question fits my role and the data.
**Used for:** [charter §1 Business task](../docs/project_charter.md#1-business-task) · [Decision Log](../docs/MASTER_PLAN.md#8-decision-log) (North Star, trips not riders) · [ai_log](../ai_log.md) rows 1–2

**Prompt template**
```
Act as a sceptical senior analyst. My role: <role and who I report to>.
Stakeholder goal: <stakeholder's goal>. My draft question: "<question>".
Data available: <dataset, grain, key columns, what is NOT included>.
1. Is this question mine to answer, or a decision for <stakeholder/execs>?
2. Can the data actually answer it? Name any unit-of-analysis mismatch.
3. Rewrite it as a question I own that the data can answer.
Label every claim [E] evidence / [A] assumption / [U] unknown.
```
**What to check in the output:** every [E] traced to the case brief or a data column; the rewrite stays inside my role; I make the final wording decision.

## 2. Surface hidden assumptions
**Phase / task:** Ask — list what must be true for the recommendation to work.
**Used for:** [charter §9 Limitations & risks](../docs/project_charter.md#9-limitations--risks) (behaviour ≠ intent, no $ value) · [ai_log](../ai_log.md) row 4

**Prompt template**
```
Here is my plan: <question, levels, intended recommendation>.
List the hidden assumptions that, if false, would make the recommendation
wrong or unusable. For each: why it matters, how it could be checked,
and who must confirm it (me / <stakeholder> / data).
Rank by impact. Max 8.
```
**What to check:** separates behaviour from intent; flags anything needing stakeholder sign-off; no assumption silently treated as fact.

## 3. Stress-test hypotheses
**Phase / task:** Ask — keep only hypotheses that change a decision.
**Used for:** [charter §6 Hypotheses](../docs/project_charter.md#6-hypotheses-written-before-data-each-will-be-confirmed-or-rejected) (H4 dropped, H5 moved, thresholds) · [ai_log](../ai_log.md) rows 3, 5

**Prompt template**
```
Hypotheses: <list>. Stakeholder decision: <e.g. where/when to focus a campaign>.
For each hypothesis:
- Does a true/false result change what <stakeholder> does? If not, drop or merge.
- Is it testable with <data>? If it needs data we lack, move it to "data needed".
- Does it overlap another hypothesis?
Return keep / merge / drop with one-line reasons.
```
**What to check:** each kept hypothesis has a decision attached and a measurable threshold; dropped ones are logged in the Decision Log.
