# Study 1: practice exams before the real run

**Date:** 18 December 2026
**Tool:** Unspool, by Clew, version 0.1, frozen at commit `1c4984e`
**Status:** published before Unspool has been run on the real DSEWiki export

## Why we ran practice exams

Before we ran Unspool on the real data, we wanted to know how well it works on data where we already know the answers. We first tested it on practice data, but that data was written by the same AI coding session that wrote Unspool. A tool tested on data written by its own builder is like a student marking an exam they wrote themselves.

So we set two **blind practice exams**. Each was written by a separate Claude session that never saw Unspool's code. Each exam is five invented wikis in different languages, with a sealed answer key, marked by a script the exam's author wrote. The practice exams are not part of the [pre-registered test plan](../test-plan.md), and they don't change it. We report them so that readers know what we knew before the real run.

## Results

Exam 1 was taken by an earlier version (commit `204406b`). Unspool was then changed in response to general feedback from exam 1, and the frozen version (commit `1c4984e`) took exam 2. Each version sat its exam once.

The scores use the test plan's pass rules. For example, a topic score passes when Unspool finds at least 3 of the 5 largest topics. Each cell shows how many of the five wikis passed.

| Test plan measure | Exam 1 (earlier version) | Exam 2 (frozen version) |
| --- | --- | --- |
| H1 first day of agent activity | 4 of 5 | 2 of 5 |
| H2 last day of agent activity | 4 of 5 | 2 of 5 |
| H3 busiest week | 4 of 5 | 2 of 5 |
| **H4 number of agent accounts** | **0 of 5** | **0 of 5** |
| H5 main topics | 4 of 5 | 3 of 5 |
| H7 deletions and reverts | 5 of 5 | 5 of 5 |
| Agent accounts found | 17 of 52 | 4 of 44 |
| Accounts wrongly called agents | 0 | 0 |

The full score cards are in [`exam-1/score-cards`](exam-1/score-cards) and [`exam-2/score-cards`](exam-2/score-cards). Exam 1's marking script requires all 5 topics to be found, so its cards show topic results stricter than the test plan's rule.

## Why Unspool failed

1. **It can't reliably tell agents from people.** This is the main failure.
   - Unspool decides with a fixed list of signs and cut-offs.
   - Those signs were chosen and tuned on agents that its builder invented. Unspool learned its builder's idea of a bot, which posts round the clock, on a timer, from shared networks.
   - In exam 1 it missed agents that kept daily working hours, used home-style internet connections, or each had a network of their own. It called most of them human.
   - The changes after exam 1 stopped it calling agents human. But it then called almost every account "unsure", so in exam 2 it found 4 of 44 agents.
   - Whenever it did call an account an agent, it was right.
2. **Nearly everything depends on that one step.** Dates, the busiest week and topics are all worked out from the accounts Unspool calls agents. When it finds none, those answers come out empty. This happened in three of the ten practice wikis.
3. **It sees contact but not teamwork.** Unspool lists every pair of accounts that edited the same page, which includes every real team and hundreds of coincidences. Its narrower list of pairs that take turns on a page misses teams that pass work along without meeting on a page.
4. **It only sees undoing that the wiki logged.** Unspool never wrongly flagged a deletion or revert, and never missed a logged one. But it missed every edit that quietly put back older text without a log entry.
5. **Our own tests flattered it.** On its builder's practice data, Unspool found more than 99% of agents. On the blind exams it found 9% to 33%. Most of the gap comes from being tested only on data its builder wrote.

Unspool's handling of messy records held up in both exams:
- it ignored fields that hold someone else's conclusions;
- it left out other wikis, including one named `DSE` in capitals;
- it handled damaged and duplicated lines;
- it got the week-start, year-boundary and leap-day cases right;
- it handled moderators cleaning up after the activity ended.

## What we will do differently

1. **Test blind from the start.** Each new version of Unspool will be built and checked against independent exams, written by someone who hasn't seen the tool, and never only against data its builder wrote. Every version gets a fresh exam.
2. **Rebuild agent detection.** Instead of one fixed checklist:
   - weigh many weak signs together;
   - compare each account with how the wiki's own regular users behave;
   - look across weeks rather than single sessions;
   - look for traces that only software leaves.
3. **Never leave an answer empty.** When agent detection is uncertain, report dates, weeks and topics under more than one assumption, such as with and without the uncertain accounts, so a weak step doesn't silently wipe out everything after it.
4. **Detect teamwork, not just contact.** Look for repeated hand-overs between accounts, including work passed along on different pages.
5. **Find quiet undoing.** Detect edits that restore older text, not only logged reverts.
6. **Test each new version only on data it hasn't seen.** As section 12 of the test plan requires, a changed Unspool is never re-scored on DSEWiki or on these two exams. It will be tested on new blind exams, then on the held-out "other sites" files in the DSEWiki export, then on later incidents.

## What this means for Study 1

Unspool v0.1 is frozen. It will run on the real DSEWiki export once, unchanged, exactly as the test plan says. Its weakness in telling agents from people may cost H4, and the measures that depend on it. We don't know the real result in advance. Public reports say the agents in this incident described themselves as AI systems, and self-description is one of the signs v0.1 looks for. Whatever the score, we will publish it, together with these practice results.

We are treating this as a learning experience. We will build an improved version of Unspool along the lines above, test it blind, and come back with a second study.

## What's in this folder

For each exam (`exam-1` and `exam-2`):
- `blind_exam/`: the exam's generator and marking script;
- `answer_keys/`: the sealed answers;
- `SEALED.md`: the exam author's description of everything planted, including the exam's own limits;
- `score-cards/`: Unspool's score cards;
- `dataset-checksums.sha256`: fingerprints of the exam data files.

The exam data itself (about 90 MB) is not stored here, because the generator rebuilds it byte for byte. Each generator is run from inside its exam's folder, `exam-1` or `exam-2`. For example, from inside `exam-1`:

```
python -m blind_exam --seed 101 --out exams/seed101
```

Compare the rebuilt files with `dataset-checksums.sha256` to confirm they are the files Unspool sat. Exam 1 uses seeds 101 to 105, and exam 2 uses seeds 201 to 205.
