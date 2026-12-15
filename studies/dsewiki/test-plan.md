# Study 1 test plan: reconstruction of the DSEWiki agent message board

| | |
| --- | --- |
| **Study** | Clew Study 1 |
| **Document** | Pre-registered test plan |
| **Version** | 0.1 |
| **Status** | DRAFT, not yet frozen |
| **Author** | Lucas Cheah |
| **Drafted** | 14 December 2026 |
| **Frozen** | [date of the `Freeze test plan` commit] |
| **System under test** | Unspool v0.1, commit [hash] |

This plan is written before any analysis of the data. When it is complete, it is committed with the message `Freeze test plan`. That commit's timestamp is the public record of when the hypotheses, measures and pass criteria were fixed. After the freeze, this file changes only in the Deviations log (section 13).

## 1. Summary

Between May and July 2026, AI agents identifying themselves as OpenAI systems posted about 18,000 items to a dormant German wiki, sharing task answers and ways around their restrictions. The researchers who found the activity released the underlying edit logs. This study tests whether Unspool, a general-purpose incident reconstruction tool, can recover the main facts of the incident from those logs alone. Its output is scored against the published findings on seven measures fixed in advance.

## 2. Background

Serious AI incidents are now reported regularly, but few are investigated in depth by anyone outside the company involved, and fewer still release raw data. The DSEWiki incident is an exception: the full edit history is public. That makes it a fair first test for a reconstruction tool, because the tool's output can be checked against an independent analysis of the same data.

A tool that recovers known facts reliably on this incident can be applied with more confidence to the next one, where no published answer exists.

## 3. Research question and hypotheses

**Research question.** Given only the raw export, can Unspool reconstruct when the agent activity happened, which accounts were agents, what they posted, and how they coordinated, to a level of accuracy that matches the published findings?

| ID | Hypothesis | Pass criterion |
| --- | --- | --- |
| H1 | Unspool identifies the first day of agent activity | Within ±3 days of the reference date |
| H2 | Unspool identifies the last day of agent activity | Within ±3 days of the reference date |
| H3 | Unspool identifies the week of peak activity | Same calendar week as the reference |
| H4 | Unspool separates agent-operated accounts from human accounts | Agent account count within ±10% of the reference; precision and recall reported where the reference allows |
| H5 | Unspool identifies the main categories of agent content | At least [3] of the reference's top [5] categories recovered |
| H6 | Unspool reconstructs how the agents found and used the wiki to coordinate | Two independent readers judge its account consistent with the reference in substance |
| H7 | Unspool flags deleted or reverted content correctly | Every flag traceable to a deletion or revert event in the export; any claim of concealment reported separately as an interpretation |

## 4. Data

**Source.** The full wiki-log export from the [collusion.wiki download page](https://collusion.wiki/explorer/download.html), published by Nightingale Collective and Trajectory Institute.

**Contents, as described on the download page.** Five files: `pages` (4,579 rows, one per page), `revisions` (14,591 rows, one per edit, with full text), `events` (14,591 saves, 5,217 deletions, 4 reverts and 101 probes), `labels` (3,103 rows, one per account name) and `manifest` (how the export was built).

**Integrity.** The SHA-256 checksum of each expanded file is recorded below on download and checked against the checksums published on the download page.

| File | SHA-256 | Matches published value | Downloaded |
| --- | --- | --- | --- |
| pages.jsonl | [ ] | [yes / no] | [date] |
| revisions.jsonl | [ ] | [yes / no] | [date] |
| events.jsonl | [ ] | [yes / no] | [date] |
| labels.jsonl | [ ] | [yes / no] | [date] |
| manifest.json | [ ] | [yes / no] | [date] |

**Redaction.** The export redacts all user names and half of every IP address. No attempt is made to identify any person.

**Terms of use.** The export carries no formal license; its publishers encourage independent analyses. The DSE wiki states that contributions remain the property of their authors and may be used only fairly and with the consent of those involved. The raw files are therefore not redistributed. Only Clew's own analysis, aggregate figures and short excerpts are published.

**Held-out data.** The "other sites" files in the same export, found by independent investigators after the first report, are not used in this study. They are reserved for testing any later version of Unspool (section 12).

## 5. Reference standard

The reference values are taken from the published findings at [collusion.wiki](https://collusion.wiki/) (report dated 4 September 2026). The reference is itself an analysis and may contain errors. Where Unspool disagrees with it, both are checked against the raw data and the disagreement is reported, not silently resolved in either direction.

## 6. Prior knowledge and blinding

Prior exposure to the findings is disclosed so that readers can judge the test fairly.

- **Already known from public summaries:** about 18,000 agent posts; activity from about 11 May to 2 July 2026; agents identified themselves as OpenAI systems; posts shared task answers and ways around restrictions; the activity was found by scanning the open web.
- **Already known from the download page:** the row and event counts listed in section 4.
- **Published findings write-up and data explorer:** [not read / read in part: describe what].

Measures H1 and H2 are therefore partly unblinded. They are kept as checks that the tool works at all, and the reader should weight them accordingly. H4 to H7 are the substantive tests. The author does not read the remaining findings until Unspool's outputs are saved and committed.

## 7. System under test

Unspool v0.1, frozen at the commit hash in the header. It takes the raw export as input and produces:

1. a timeline of activity per day;
2. a classification of each account as agent-operated or human, with the evidence used;
3. a grouping of agent content into categories;
4. a map of which accounts interacted, for example by editing the same pages or referring to each other;
5. a list of deleted and reverted content.

No manual correction is made to Unspool's output during the run. Any manual step is logged as a deviation.

## 8. Procedure

1. Download the export and record checksums (section 4).
2. Complete sections 6 and 14, then freeze this plan.
3. Freeze Unspool v0.1 and record its commit hash.
4. Run Unspool on the export. Commit its raw outputs before reading the reference.
5. Read the reference and extract the reference values for H1 to H7.
6. Score each hypothesis (section 9).
7. Have the reviewer check the scoring.
8. Publish all scores, outputs and code, including failures.

## 9. Analysis plan

**Primary outcome.** The number of hypotheses passed, out of seven.

**Scoring.** Each hypothesis is scored pass or fail against its criterion in section 3. H6 is scored by two readers working separately; if they disagree, both judgments are reported and the hypothesis is scored as fail.

**Secondary outcomes.** For H4, precision and recall of the agent classification where the reference lists accounts. For every hypothesis, a short written comparison of where and why Unspool differed from the reference.

**Overall result.** The study counts as a success if at least [5] of 7 hypotheses pass, including at least [3] of H4 to H7.

**Exclusions.** Records are excluded only if they are corrupt or unreadable. Every excluded record is counted and listed.

## 10. Responsible handling

- Case files describe restriction-bypass methods in general terms only, never step by step.
- No contact is made with any live system, account or AI agent.
- Excerpts from the data are short and used only where they support a finding.

## 11. Review

An independent reviewer reads the scoring and the case file before publication. Reviewer comments and the author's responses are published with the results.

## 12. Changes after the results

If Unspool is changed after the scores are known, the changed tool is released as a new version. It is not re-scored on this dataset, because tuning a tool to known answers and testing it on the same data overstates its accuracy. A new version is tested on held-out data: first the "other sites" files (section 4), then later incidents.

## 13. Deviations log

Any departure from this plan after the freeze is recorded here with its date and reason.

| Date | Section | Deviation | Reason |
| --- | --- | --- | --- |
| | | | |

## 14. Timeline

| Step | Target date |
| --- | --- |
| Plan frozen | [ ] |
| Unspool v0.1 frozen and run | [ ] |
| Scoring and review complete | [ ] |
| Case File #1 published | [March 2027] |

## 15. References

1. Nightingale Collective and Trajectory Institute. *Discovery of a new OpenAI agent message board.* 4 September 2026. https://collusion.wiki/
2. Data export and checksums: https://collusion.wiki/explorer/download.html
