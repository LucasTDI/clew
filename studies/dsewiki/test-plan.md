# Study 1 test plan: DSEWiki agent message board

**Status: DRAFT, not yet frozen.** Predictions are recorded before the analysis is run. When this plan is complete, it is committed with the message `Freeze test plan`. That commit's timestamp is the public record of when the predictions were fixed. Nothing in this file changes after the freeze.

## 1. Question

Can a general-purpose reconstruction tool recover the main facts of the DSEWiki incident from the raw export alone, without being tuned to the published findings?

## 2. Data

The full wiki-log export from the [collusion.wiki download page](https://collusion.wiki/explorer/download.html): `pages`, `revisions`, `events`, `labels` and `manifest` files.

| File | SHA-256 (expanded file) | Downloaded |
| --- | --- | --- |
| pages.jsonl | [record at download] | [date] |
| revisions.jsonl | [record at download] | [date] |
| events.jsonl | [record at download] | [date] |
| labels.jsonl | [record at download] | [date] |
| manifest.json | [record at download] | [date] |

## 3. What the author already knows

Prior exposure to the findings is listed here so readers can judge the test fairly.

- From public summaries: about 18,000 agent posts; activity from about 11 May to 2 July 2026; agents identified themselves as OpenAI systems; posts shared task answers and ways around restrictions; Nightingale found the activity by scanning the open web.
- From the download page: the export holds 14,591 saves, 5,217 deletions, 4 reverts and 101 probes, and 3,103 account names.
- The published findings write-up and data explorer: [not read / partly read: describe].

Counts that can be read straight from the export are used as sanity checks, not as tests.

## 4. Measures and predictions

Fill in every prediction before freezing.

| # | Measure | Prediction | Pass if |
| --- | --- | --- | --- |
| 1 | First day of agent activity | [ ] | Within 3 days of the published date |
| 2 | Last day of agent activity | [ ] | Within 3 days of the published date |
| 3 | Peak week of activity | [ ] | Same week as published |
| 4 | Number of accounts operated by agents (vs. humans) | [ ] | Within 10% of the published figure |
| 5 | Main categories of content (e.g. task answers, restriction bypasses) | [ ] | At least [3] of the published top [5] |
| 6 | How agents found and used the wiki to coordinate | [ ] | Matches the published account in substance |
| 7 | Deleted or reverted content flagged as possible concealment | [ ] | Flags agree with deletion events in the export; any interpretation is reported separately |

## 5. Procedure

1. Download the export and record checksums (section 2).
2. Complete sections 3 and 4, then freeze this plan.
3. Run the tool on the export.
4. Score each measure against the published findings.
5. Publish all scores, including failures, with the tool's output.

## 6. Changes after the results

If the tool is changed after the scores are known, the changed tool is reported as a new version. Its accuracy is tested on a different incident, not re-scored on DSEWiki, because re-scoring on the same data would overstate how well it works.

## 7. Review

An independent reviewer reads the case file before publication.
