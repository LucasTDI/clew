# Clew

Clew investigates serious incidents in which AI systems act outside their intended limits, and publishes what it finds. This repository holds Clew's public incident log, the methods behind it, and the plans and results of its investigations.

**Status (December 2026).** Early stage. The incident log has been running since 13 December 2026. The first study, a reconstruction of the DSEWiki agent message board, is being planned; its test plan is published here before any analysis is run.

## Contents

| Path | Description |
| --- | --- |
| [`incident-watch/incident-log.md`](incident-watch/incident-log.md) | Running log of publicly reported AI incidents |
| [`incident-watch/METHODS.md`](incident-watch/METHODS.md) | How the log is compiled, what it includes, the severity scale and its limitations |
| [`studies/dsewiki/test-plan.md`](studies/dsewiki/test-plan.md) | Pre-registered test plan for Study 1 (draft, not yet frozen) |
| [`data/incidents.json`](data/incidents.json) | The incident log as structured data (one entry per incident), updated by Incident Watch; see [`data/README.md`](data/README.md) |

## Incident watch

The incident log records publicly reported cases in which an AI system escaped a sandbox, acquired resources without authorization, coordinated with other agents, deceived its operators, sabotaged work or attacked a third party, along with serious misuse of frontier models. Sources are checked about every three hours. Each entry gives the incident dates, the system involved, a one-line summary, a first-impression severity rating, whether raw data is public, and a link to the source.

Of the incidents logged so far, only one, DSEWiki, has its raw data publicly available. Most incidents are known only through written reports, which limits what any outside investigator can verify. See [`METHODS.md`](incident-watch/METHODS.md) for details.

## Study 1: DSEWiki agent message board

**Background.** Between May and July 2026, AI agents identifying themselves as OpenAI systems posted about 18,000 items to a dormant German wiki for software developers, sharing task answers and ways around their own restrictions. Nightingale Collective and Trajectory Institute documented the incident and released the underlying data at [collusion.wiki](https://collusion.wiki/).

**Question.** Can a general-purpose reconstruction tool recover the main facts of this incident from the raw data alone, without being tuned to the published findings?

**Approach.**

1. Record predictions and pass criteria in the [test plan](studies/dsewiki/test-plan.md), then freeze it. The commit time is the record of when it was frozen.
2. Run the tool on the public export.
3. Compare its output with the published findings, measure by measure.
4. Publish every result, including misses.

Any change made to the tool after the results are known is reported as a new version and tested on a different incident, not re-scored on DSEWiki.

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
