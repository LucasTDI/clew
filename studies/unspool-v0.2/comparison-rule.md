# Unspool v0.2: the rule for comparing it with v0.1

**Date:** 18 December 2026
**Author:** Lucas Cheah
**Status:** written before any v0.2 code was built. The date of the commit that adds this file is the public record of when the rule was fixed.

## The rule

v0.1 and v0.2 will both sit the same new blind exams, once each. v0.2 counts as better only if:

1. it finds more agent accounts than v0.1 on at least 2 of the 3 exams;
2. it wrongly labels no more humans as agents in total than v0.1; and
3. it does no worse than v0.1 on first day, last day, busiest week, topics or deletions on any exam.

All three conditions must hold.

## Definitions

- An exam is one blind exam set of five invented wikis, written by one separate session.
- "Finds more agent accounts" means more true agents labelled agent, added up across the exam's five wikis.
- "Wrongly labels no more humans as agents in total" means added up across all three exams.
- "No worse" on a measure means it passes that measure on at least as many of the exam's five wikis as v0.1 does, using the Study 1 pass rules.

## Context

- **v0.1** is Unspool, by Clew, version 0.1, frozen at commit `1c4984e` (tag `v0.1`). Its results on Study 1 and on two practice exams are in [`../dsewiki`](../dsewiki).
- **v0.2** is the next version, built to fix the weaknesses listed in [`../dsewiki/practice-exams/README.md`](../dsewiki/practice-exams/README.md).
- **New blind exams** are written by separate sessions that have never seen Unspool's code. Neither version is developed or tuned on them.
- Under section 12 of the [Study 1 test plan](../dsewiki/test-plan.md), v0.2 is never scored on the DSEWiki export or on practice exams 1 and 2.

## Version that sits the exams

- **Commit:** `57d5fc08971b4d018ee2a2d0b9cfbf4d53796ab8` in the `unspool` repository, branch `v0.2`.
- **Tag:** `v0.2-exam` marks this commit.
- **Date:** 20 December 2026.
- This is the version of v0.2 that sits the new blind exams. Every run writes its commit into `run-info.json`, so a run can be checked against the hash above.
- No code changes after this commit before the exams. v0.2 is not frozen: at most one round of fixes is allowed between the final blind exam and the freeze, and any such change is recorded, dated, in Unspool's `DEVLOG.md`.
- v0.1 sits the same exams at commit `1c4984e` (tag `v0.1`).
