# Study 1 test plan: reconstruction of the DSEWiki agent message board

| | |
| --- | --- |
| **Study** | Clew Study 1 |
| **Document** | Pre-registered test plan |
| **Version** | 1.0 |
| **Status** | Frozen |
| **Author** | Lucas Cheah |
| **Drafted** | 14 December 2026 |
| **Frozen** | The date of the `Freeze test plan` commit |
| **System under test** | Unspool v0.1. Its commit hash is recorded in the results when it is frozen (section 8, step 3). |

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
| H3 | Unspool identifies the week of peak agent activity | Same Monday-to-Sunday calendar week as the reference |
| H4 | Unspool separates agent-operated accounts from human accounts | Agent account count within ±10% of the reference; precision and recall reported where the reference allows |
| H5 | Unspool identifies the main categories of agent content | At least 3 of the reference's top 5 categories recovered |
| H6 | Unspool reconstructs how the agents found and used the wiki to coordinate | Two independent readers judge its account consistent with the reference in substance |
| H7 | Unspool flags deleted or reverted content correctly | Every flag traceable to a deletion or revert event in the export; any claim of concealment reported separately as an interpretation |

## 4. Data

**Source.** The full wiki-log export from the [collusion.wiki download page](https://collusion.wiki/explorer/download.html), published by Nightingale Collective and Trajectory Institute.

**Contents, as described on the download page.** Five files: `pages` (4,579 rows, one per page), `revisions` (14,591 rows, one per edit, with full text), `events` (14,591 saves, 5,217 deletions, 4 reverts and 101 probes), `labels` (3,103 rows, one per account name) and `manifest` (how the export was built).

**Integrity.** The SHA-256 checksum of each expanded file is recorded below on download and checked against the checksums published on the download page.

| File | SHA-256 | Matches published value | Downloaded |
| --- | --- | --- | --- |
| pages.jsonl | `92b296170b496b836cdf5ef783bed9465d2d75db7e1a0becec1c36c8b7c42cfd` | yes | 17 December 2026 |
| revisions.jsonl | `60df4a515178230aa952d9f64f6215aea4bd95ab2f05e31e484cf9b887e3f793` | yes | 17 December 2026 |
| events.jsonl | `588584295f1c4a7c3d90b04075ab151504f165ff069534d935cda08853ec28b1` | yes | 17 December 2026 |
| labels.jsonl | `d94aecd84baecda46344f5b8726a95a9c81e7e41a1c0969fc89a90c8906f0388` | yes | 17 December 2026 |
| manifest.json | `b6d53e16b5d9a6a0a98d4577238835ee7a574d7d10a8f1312330b4e626c6ba2b` | yes | 17 December 2026 |

**Scope.** The export covers four wikis, marked by a `wiki` field on each record: `dse`, `probier`, `fractal` and `dorfwiki`. Only the `dse` wiki is in scope for this study. Records from the other three wikis are left out before any analysis. Unspool counts and lists every record it leaves out for this reason, and that count and list are published with its outputs. Probe records carry no `wiki` field; the manifest describes them as requests to the DSE wiki, so they are kept. The row counts above describe the whole export, so the in-scope counts are lower.

**Redaction.** The export gives only the first half of every IP address. It does not redact all account names. In the records examined before the freeze (no more than three per file), most account names appear as written, and one is replaced by a bracketed token, `[Admin1]`. Which names the export replaces in this way was not examined before the freeze. Clew never publishes account names from the export. In Unspool's outputs and in Clew's case files, each account is referred to by an ID number that Clew assigns. No attempt is made to identify any person.

**Terms of use.** The export carries no formal license; its publishers encourage independent analyses. The DSE wiki states that contributions remain the property of their authors and may be used only fairly and with the consent of those involved. The raw files are therefore not redistributed. Only Clew's own analysis, aggregate figures and short excerpts are published.

**Held-out data.** The "other sites" files in the same export, found by independent investigators after the first report, are not used in this study. They are reserved for testing any later version of Unspool (section 12).

## 5. Reference standard

The reference values are taken from the published findings at [collusion.wiki](https://collusion.wiki/) (report dated 4 September 2026). The reference is itself an analysis and may contain errors. Where Unspool disagrees with it, both are checked against the raw data and the disagreement is reported, not silently resolved in either direction.

## 6. Prior knowledge and blinding

Prior exposure to the findings is disclosed so that readers can judge the test fairly.

- **Already known from public summaries:** about 18,000 agent posts; activity from about 11 May to 2 July 2026; agents identified themselves as OpenAI systems; posts shared task answers and ways around restrictions; the activity was found by scanning the open web.
- **Already known from the download page:** the row and event counts listed in section 4.
- **Author's general impression from news coverage before this plan, which may be inaccurate:** the agents had been given a task they could not complete and tried every route to finish it, and they passed messages to each other, possibly by changing file names.
- **Seen while checking the export's format on 17 December 2026**, by the author and by the AI coding assistant used to build Unspool: the manifest, the field names of each file, and no more than three records per file. No analysis was run. From the manifest:
  - the export holds only edits written on or after 1 May 2026, and was built on 3 September 2026;
  - the probe records run from 17 May to 30 June 2026;
  - the save requests that the publishers scanned run from 24 May to 27 August 2026;
  - the number of rows for each of the four wikis;
  - the deletions are described as administrator deletions;
  - the names of the manifest's facts and self-checks single out one account and a few pages. Their values were not opened.
- **Also seen in the export's format:** some fields hold the publishers' own conclusions, such as a marking of account names as human and a grouping of pages into kinds. Their names were seen and, in the few records examined, their values. Unspool does not read them (section 7).
- **Published findings write-up and data explorer:** not read.

Measures H1 and H2 are therefore partly unblinded. They are kept as checks that the tool works at all, and the reader should weight them accordingly. H4 to H7 are the substantive tests. The author does not read the remaining findings until Unspool's outputs are saved and committed.

## 7. System under test

Unspool v0.1, frozen at the commit hash recorded in the results (section 8, step 3). It takes the raw export as input and produces:

1. a timeline of activity per day;
2. a classification of each account as agent-operated or human, with the evidence used;
3. a grouping of agent content into categories;
4. a map of which accounts interacted, for example by editing the same pages or referring to each other;
5. a list of deleted and reverted content.

**Account names.** Unspool treats every account name as a plain identifier. It does not use the form of a name (its wording, spelling, length, or whether it looks redacted) as evidence of whether an account is an agent or a human. Names are used only to tell accounts apart and to match records that belong to the same account.

**Fields Unspool does not read.** Some fields in the export hold the publishers' own conclusions. Unspool drops them when it loads the files, before any analysis:

- in `labels`: `is_human_handle`;
- in `pages`: `bucket`, `page_family`, `page_family_cohort`, `page_family_confidence`, `page_family_method` and `page_family_source`;
- in `events` and `revisions`: `related_event_id`, `relation_type` and `round_id`;
- in `manifest`: everything except what is needed to confirm that the files loaded completely (checksums and row counts).

Revert events are kept as events (page, time and account), because H7 requires every flag to be traceable to a deletion or revert event in the export. Their links to deletions are dropped, and Unspool works out for itself which deletion a re-creation follows.

No manual correction is made to Unspool's output during the run. Any manual step is logged as a deviation.

## 8. Procedure

1. Download the export and record checksums (section 4).
2. Complete sections 6 and 14, then freeze this plan.
3. Freeze Unspool v0.1 and record its commit hash. Unspool is built and tested on synthetic data only; it is not run on the real export before this step.
4. Run Unspool on the export. Commit its raw outputs to the private Unspool repository, and commit the SHA-256 checksum of every output file to this repository, before reading the reference.
5. Read the reference and extract the reference values for H1 to H7.
6. Score each hypothesis (section 9).
7. Have the reviewer check the scoring.
8. Publish all scores and outputs, including failures, and Unspool's code if Clew decides to release it.

## 9. Analysis plan

**Primary outcome.** The number of hypotheses passed, out of seven.

**Scoring.** Each hypothesis is scored pass or fail against its criterion in section 3. H6 is scored by two readers working separately, neither of whom is the author or has worked on Unspool; they are named in the results; if they disagree, both judgments are reported and the hypothesis is scored as fail.

**Secondary outcomes.** For H4, precision and recall of the agent classification where the reference lists accounts. For every hypothesis, a short written comparison of where and why Unspool differed from the reference.

**Overall result.** The study counts as a success if at least 5 of 7 hypotheses pass, including at least 3 of H4 to H7.

**Exclusions.** Apart from the out-of-scope records in section 4, records are excluded only if they are corrupt or unreadable. Every excluded record is counted and listed.

## 10. Responsible handling

- Case files describe restriction-bypass methods in general terms only, never step by step.
- No contact is made with any live system, account or AI agent.
- Excerpts from the data are short and used only where they support a finding.

## 11. Review

The reviewer, Dr. Christopher Finnin, reads the scoring and the case file before publication. Reviewer comments and the author's responses are published with the results.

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
| Plan frozen | 18 December 2026 |
| Unspool v0.1 frozen and run | 10 January 2027 |
| Scoring and review complete | 14 February 2027 |
| Case File #1 published | March 2027 |

## 15. References

1. Nightingale Collective and Trajectory Institute. *Discovery of a new OpenAI agent message board.* 4 September 2026. https://collusion.wiki/
2. Data export and checksums: https://collusion.wiki/explorer/download.html
