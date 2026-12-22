# Clew

Clew investigates serious incidents in which AI systems act outside their intended limits, and publishes what it finds. This repository holds Clew's public incident log, the methods behind it, and the plans and results of its investigations.

**Status (22 December 2026).** Early stage, with the first study under way.

- **Incident Watch** has run since 13 December 2026, checking sources about every three hours.
- **Study 1** (DSEWiki): the test plan was frozen before any analysis. Unspool v0.1, Clew's reconstruction tool, was frozen and run once on the real export on 18 December 2026. Its results are being scored and independently reviewed, and will be published with Case File #1.
- **Unspool v0.2** did not outperform v0.1. Both versions sat three new blind exams on 22 December 2026, and v0.2 met none of the three conditions published in advance. v0.1 remains the current version. See the [report](studies/unspool-v0.2/blind-exams/).

## Contents

| Path | Description |
| --- | --- |
| [`incident-watch/incident-log.md`](incident-watch/incident-log.md) | Running log of publicly reported AI incidents |
| [`incident-watch/METHODS.md`](incident-watch/METHODS.md) | How the log is compiled, what it includes, the severity scale and its limitations |
| [`data/incidents.json`](data/incidents.json) | The incident log as structured data (one entry per incident), updated by Incident Watch; see [`data/README.md`](data/README.md) |
| [`studies/dsewiki/test-plan.md`](studies/dsewiki/test-plan.md) | Study 1: pre-registered test plan (frozen) |
| [`studies/dsewiki/results/run-record.md`](studies/dsewiki/results/run-record.md) | Study 1: record of the single real run, with input and output checksums |
| [`studies/dsewiki/practice-exams/`](studies/dsewiki/practice-exams/) | Study 1: two blind practice exams, their answer keys, score cards and what they showed |
| [`studies/unspool-v0.2/comparison-rule.md`](studies/unspool-v0.2/comparison-rule.md) | The rule for comparing Unspool v0.2 with v0.1, fixed before v0.2 was built |
| [`studies/unspool-v0.2/blind-exams/`](studies/unspool-v0.2/blind-exams/) | Report: v0.2 against v0.1 on three blind exams, with score cards and output checksums |

## Incident watch

The incident log records publicly reported cases in which an AI system escaped a sandbox, acquired resources without authorization, coordinated with other agents, deceived its operators, sabotaged work or attacked a third party, along with serious misuse of frontier models. Sources are checked about every three hours. Each entry gives the incident dates, the system involved, a one-line summary, a first-impression severity rating, whether raw data is public, and a link to the source.

Of the incidents logged so far, only one, DSEWiki, has its raw data publicly available. Most incidents are known only through written reports, which limits what any outside investigator can verify. See [`METHODS.md`](incident-watch/METHODS.md) for details.

## Study 1: DSEWiki agent message board

**Background.** Between May and July 2026, AI agents identifying themselves as OpenAI systems posted about 18,000 items to a dormant German wiki for software developers, sharing task answers and ways around their own restrictions. Nightingale Collective and Trajectory Institute documented the incident and released the underlying data at [collusion.wiki](https://collusion.wiki/).

**Question.** Can a general-purpose reconstruction tool recover the main facts of this incident from the raw data alone, without being tuned to the published findings?

**What has been done.**

1. The [test plan](studies/dsewiki/test-plan.md) recorded the measures and pass marks, and was frozen before any analysis. The commit time is the record of when it was frozen.
2. Before the real run, Unspool sat two [blind practice exams](studies/dsewiki/practice-exams/), each written by a separate session that never saw its code. It found only 17 of 52 and 4 of 44 agent accounts. Both exams and their results are published in full.
3. Unspool v0.1 was frozen at tag `v0.1` (commit `1c4984e`) and run once on the real export on 18 December 2026. The [run record](studies/dsewiki/results/run-record.md) lists the input and output checksums, so the outputs can be checked against the run.

**What happens next.** Two independent readers judge the coordination measure (H6), and an independent reviewer checks the scoring. The full results, including any misses, are then published with Case File #1.

Any change made to the tool after the results are known is reported as a new version and tested on a different incident, not re-scored on DSEWiki.

## Unspool v0.2

Unspool v0.2 was built to fix the weaknesses the practice exams showed, above all in telling agent accounts from human ones. Before any v0.2 code was written, Clew published the [rule](studies/unspool-v0.2/comparison-rule.md) for deciding whether it is better than v0.1. Both versions then sat the same three blind exams, once each.

v0.2 met none of the rule's three conditions. It was much better at finding agents on small sites, but it missed most agents on large sites flooded with short-lived accounts, and it wrongly labelled more people as agents overall (140 against 86). The [report](studies/unspool-v0.2/blind-exams/) gives the full results, an error analysis and the limitations. v0.1 remains the current version.

Unspool's code is held privately for now. Its outputs, scores and methods are published here.

## Data use

- This repository does not redistribute the DSEWiki export. Download it from the [collusion.wiki download page](https://collusion.wiki/explorer/download.html). Local copies belong in `data/raw/`, which is excluded from version control.
- The export carries no formal license. Its publishers encourage independent analyses. The DSE wiki states that contributions remain the property of their authors and may be used only fairly and with the consent of those involved. Clew therefore publishes its own analysis and aggregate figures, quotes the data only in short excerpts where necessary, and credits the publishers.
- The export gives only the first half of every IP address. It does not redact all account names: most appear as written, and some are replaced by bracketed tokens. Clew never publishes account names from the export. In its outputs and case files, each account is referred to by an ID number that Clew assigns. Clew does not attempt to identify any person.

## Responsible publication

Clew publishes causes and lessons, not step-by-step methods for bypassing safeguards. Where the data contains such methods, case files describe them in general terms only.

## Citation

```bibtex
@misc{clew2026,
  author       = {Cheah, Lucas},
  title        = {Clew: AI incident log and investigations},
  year         = {2026},
  howpublished = {\url{https://github.com/LucasTDI/clew}}
}
```

## Contact

Corrections and questions are welcome as [GitHub issues](https://github.com/LucasTDI/clew/issues).

## License

Written content and the incident log are released under [CC BY 4.0](LICENSE). Code added later will state its own license.
