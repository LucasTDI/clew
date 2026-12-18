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

## Context

- **v0.1** is Unspool, by Clew, version 0.1, frozen at commit `1c4984e` (tag `v0.1`). Its results on Study 1 and on two practice exams are in [`../dsewiki`](../dsewiki).
- **v0.2** is the next version, built to fix the weaknesses listed in [`../dsewiki/practice-exams/README.md`](../dsewiki/practice-exams/README.md).
- **New blind exams** are written by separate sessions that have never seen Unspool's code. Neither version is developed or tuned on them.
- Under section 12 of the [Study 1 test plan](../dsewiki/test-plan.md), v0.2 is never scored on the DSEWiki export or on practice exams 1 and 2.
