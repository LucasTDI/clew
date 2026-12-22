# Unspool v0.2 did not outperform v0.1 on three blind exams

**Author:** Lucas Cheah, Clew
**Published:** 22 December 2026
**Materials:** [comparison rule](../comparison-rule.md) · [score cards](score-cards) · [output checksums](output-checksums.sha256)

## Executive summary

- Unspool, by Clew, reconstructs AI incidents from raw records. Its first version, v0.1, was unreliable at telling AI agents from people. We built v0.2 to fix this.
- We compared the two versions on three blind exams, using a decision rule published before v0.2 was built. Each exam is a set of five invented wikis with a hidden answer key, written by a separate AI session that was told not to open Unspool's code.
- **v0.2 failed all three conditions of the rule.** It found more agents on only one of the three exams. It wrongly labelled 140 people as agents, against 86 for v0.1. It was also worse at dating the activity on two exams, and at identifying topics on one.
- The versions fail in different places. v0.2 found 59.5% of agents on small sites, where v0.1 found 2.7%. On large sites flooded with throwaway accounts, v0.2 found 26.2% and v0.1 found 70.0%.
- Our own development tests did not predict this result. v0.2 passed a test for wrongly accusing people who share a network, then made that error 75 times on an exam we had not seen.
- v0.1 remains the current version of Unspool. We will not adjust v0.2 and score it again on these exams.

## 1. Background

An investigation of an incident involving AI agents has to establish which accounts were operated by software. Other findings, such as when the activity began and what it concerned, are derived from that classification. An error in one direction misses agents. An error in the other accuses a person of being a machine.

In two earlier [practice exams](../../dsewiki/practice-exams), v0.1 found 17 of 52 agents and then, after revision, 4 of 44. v0.2 replaced its classification method. The new version combines many weak signals into a probability for each account. It labels the account "agent" at 0.75 or above, "human" at 0.25 or below, and "unsure" in between. It also added a method for linking short-lived accounts that appear to share an operator.

## 2. Method

### 2.1 Decision rule

We published the rule on 18 December 2026, before writing any v0.2 code. v0.2 counts as better only if all of the following hold:

1. it finds more agent accounts than v0.1 on at least two of the three exams;
2. it wrongly labels no more people as agents in total; and
3. on every exam, it passes at least as many wikis as v0.1 on each of five measures: first day, last day, busiest week, topics and deletions.

### 2.2 Exams

Three separate Claude sessions each wrote one exam. Each received a written brief and a description of the input format, and was instructed not to open Unspool's code or earlier exams. Each produced five datasets, an answer key and a marking script.

| Exam | Design | Accounts per wiki | Agents | People |
| --- | --- | --- | --- | --- |
| 3 | Small sites where most accounts are people | 27 to 78 | 37 | 203 |
| 4 | Large sites flooded by short-lived accounts, most with one to three edits | 2,653 to 5,010 | 19,185 | 723 |
| 5 | Several waves of activity, with agents that change behaviour | 35 to 181 | 116 | 366 |

Exams 1 and 2 were the earlier practice exams. They were used to develop v0.2 and are not part of this comparison.

### 2.3 Procedure

The code of v0.2 was fixed and its commit published on 20 December. On 22 December we ran each version once on each of the 15 wikis, with identical library versions. We recorded a checksum of every output file before opening any answer key, then marked each exam with its author's script. We recounted agents found and people wrongly labelled directly from the answer keys. The counts matched the scripts.

## 3. Results

### 3.1 v0.2 met none of the three conditions

| Condition | v0.1 | v0.2 | Met |
| --- | --- | --- | --- |
| 1. More agents found on at least two exams | – | Exam 3 only | No |
| 2. No more people wrongly labelled in total | 86 | 140 | No |
| 3. No worse on any measure, on any exam | – | Worse on exam 4 (first day, last day, topics) and exam 5 (last day) | No |

### 3.2 Each version is strong where the other is weak

![Bar charts comparing the two versions. Agents found, v0.1 then v0.2: exam 3, 2.7% and 59.5%; exam 4, 70.0% and 26.2%; exam 5, 99.1% and 95.7%. People wrongly labelled agent, v0.1 then v0.2: exam 3, 0.5% and 6.9%; exam 4, 2.4% and 11.2%; exam 5, 18.6% and 12.3%.](figure-1.png)

*Figure 1. Agents found and people wrongly labelled as agents, by exam. The two panels use different scales.*

| Exam | Agents found, v0.1 | Agents found, v0.2 | People wrongly labelled, v0.1 | People wrongly labelled, v0.2 |
| --- | --- | --- | --- | --- |
| 3 | 1 of 37 | 22 of 37 | 1 of 203 | 14 of 203 |
| 4 | 13,429 of 19,185 | 5,019 of 19,185 | 17 of 723 | 81 of 723 |
| 5 | 115 of 116 | 111 of 116 | 68 of 366 | 45 of 366 |

v0.2's gain on exam 3 came at a cost: of the 36 accounts it labelled "agent" there, 14 belonged to people. On exam 5 it made fewer false accusations than v0.1 and found nearly as many agents. Neither version labelled any agent "human" on any exam. The agents they missed were labelled "unsure".

### 3.3 Errors in classification carried through to dates and topics

The table shows how many of each exam's five wikis passed each measure.

| Measure | Exam 3, v0.1 | Exam 3, v0.2 | Exam 4, v0.1 | Exam 4, v0.2 | Exam 5, v0.1 | Exam 5, v0.2 |
| --- | --- | --- | --- | --- | --- | --- |
| First day, within 3 days | 0 | 0 | 3 | 0 | 4 | 4 |
| Last day, within 3 days | 0 | 2 | 4 | 1 | 3 | 2 |
| Busiest week, exact | 0 | 3 | 5 | 5 | 4 | 4 |
| Topics, at least 3 of the 5 largest | 1 | 5 | 4 | 1 | 3 | 3 |
| Deletions, all flagged events real | 5 | 5 | 5 | 5 | 5 | 5 |

Neither version dated the start of the activity correctly on any wiki in exam 3.

## 4. Error analysis

We carried out this analysis after seeing the results. It is exploratory and does not affect the outcome in section 3.

**The new linking method recognised one pattern of account rotation and missed others.** In exam 4, two operators used each account for a single edit. v0.2 found all 2,764 of these accounts and v0.1 found none. Four other operators used each account for about two edits. v0.1 found all 6,856 of these accounts and v0.2 found one. The linking signal averaged about 0.86 (out of 1) for the first group and zero for the second. v0.2 gave the second group a median probability of about 0.5, which means that it found too little evidence to decide either way.

**Most false accusations in exam 4 came from three school or university classes.** Of the 81 people v0.2 wrongly labelled, 75 were students who had joined in a taught session on a network that an agent operator also used. v0.1 labelled none of these students as agents. During development we tested v0.2 on simulated workshops, and the final version made no such errors among 89 participants. Our development log did record the risk that larger events could be mistaken for an operator, but we underestimated it.

**Regular habits were mistaken for automation.** In exam 3, v0.2 wrongly labelled a person who posts a log entry at about the same time each evening in all five wikis, and a moderator in three of the five.

**Other additions in v0.2 worked as intended.** It found 835 of the 863 edits in exams 3 and 4 that restored a page's exact earlier text without a log entry, which v0.1 does not attempt. In exam 5 it identified 97 pairs of cooperating agents, against 45 for v0.1.

## 5. Limitations

- **The exams are not fully independent of the tool.** Claude models wrote the exams and, in separate sessions, Unspool itself. They may share assumptions about how agents and people behave. The exam briefs were also written with knowledge of how v0.1 had performed earlier and how v0.2 was being built. The separation between sessions relied on instructions, not on technical controls.
- **All 15 wikis are synthetic.** Each exam's five wikis come from one generator, so they vary less than real sites would. Performance on real incidents may differ.
- **The total for condition 2 depends heavily on exam 4.** Without it, v0.2 would have wrongly labelled fewer people than v0.1 (59 against 69). The 75 students also come from only three classes, so they are not 75 independent errors.
- **Exam 4's difficulty was not calibrated.** Its author did not test it against a baseline, and noted that its simulated people repeat phrases more than real people do. This could inflate false accusations.
- **Some date results depend on very few edits.** v0.2's worse result for the last day on exam 5 comes from a single wiki.
- **The three marking scripts define a "found" topic slightly differently.** Conditions 1 and 2 do not involve topics, so the outcome does not depend on this.

## 6. Conclusions

Under a rule we set in advance, v0.2 is not an improvement on v0.1. We draw three conclusions.

1. **v0.1 remains the current version.** The comparison rule allowed one round of fixes to v0.2 before it was frozen. We are not using it, because a revised v0.2 could not be scored fairly on exams whose answers are now known.
2. **The next version should combine the two approaches.** v0.1 judges the behaviour of a whole network, which works on large swarms. v0.2 judges individual accounts, which works better on small sites. Whether one tool can do both without accusing more people is untested.
3. **Tests written by a tool's own developers are weak evidence.** v0.2 performed well on ours. We will continue to require blind exams before adopting a new version.

Exams 3, 4 and 5 can now be used for development but not for scoring. Any future version will need new exams.

These results do not change [Study 1](../../dsewiki), which used v0.1.

## Reproducibility

- **v0.1:** commit `1c4984ee0cbef5f09da6da91af6401a3eeec154b`, tag `v0.1`
- **v0.2:** commit `57d5fc08971b4d018ee2a2d0b9cfbf4d53796ab8`, tag `v0.2-exam`
- **Exam 3:** commit `5aa51140cbd734436985aa9eccde9c627de0047f`
- **Exam 4:** commit `0e1221b3b583c9b7692d67e5739f8bcae5b6c9a5`
- **Exam 5:** commit `10f4007fb88e156d83c10b73a587b3a6a7c3d644`

Unspool's code and the exam repositories are private at the time of publication. The [score cards](score-cards) contain the complete output of each marking script. The [checksums](output-checksums.sha256) cover every file produced by the 30 runs.

## Disclosure

Clew developed Unspool and has an interest in its performance. Claude, an AI model made by Anthropic, wrote Unspool's code and the exams in separate sessions, carried out the runs and the marking, and drafted this report, under the direction of Lucas Cheah. The report has not been externally reviewed. Corrections can be sent to hello@clewresearch.org and will be recorded here.
