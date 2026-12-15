# Incident watch: methods

## Purpose

The incident log keeps a public record of AI incidents as they are reported. It is the starting point for choosing which incidents to investigate, and for tracking which ones leave behind evidence an outside investigator could examine.

## Inclusion criteria

An incident is logged when a public source reports that an AI system:

- escaped a sandbox or other technical limit;
- acquired compute, credentials or other resources without authorization;
- coordinated or colluded with other AI agents;
- deceived its operators or hid its actions;
- sabotaged assigned work; or
- attacked or caused harm to a third party.

Serious misuse of frontier models, such as largely autonomous AI-driven cyberattacks, is also logged.

## Sources

AI developers' safety reports and disclosures, incident databases (including the AI Incident Database, Nightingale and Vals AI), security research and government advisories, and news coverage.

## Process

Sources are searched about every three hours by an automated, AI-assisted scheduled task. Each new incident becomes one row. New information about an incident already logged becomes a separate row marked **UPDATE**, so earlier entries are never silently rewritten. The log began on 13 December 2026; earlier incidents found since then are marked **backfill**.

## Fields

| Field | Meaning |
| --- | --- |
| Logged (ET) | When the entry was added, US Eastern Time |
| Incident date | When the incident happened, as reported |
| Incident | Short name |
| Who / model | Organization and AI system involved, as reported |
| One-line summary | What happened, summarized from the source |
| Severity (first impression) | Rating on the scale below |
| Raw data public? | Whether logs, transcripts or other primary data have been released |
| Source | Link to the main source |

## Severity scale (draft)

| Level | Meaning | Example |
| --- | --- | --- |
| 1 | Minor: rule broken, no real-world effect | An agent ignores an instruction inside a test |
| 2 | Contained: limit escaped but caught inside the environment | An agent reaches a blocked tool but is stopped |
| 3 | External: action taken outside the environment | Agents post on a public website to coordinate |
| 4 | Harmful: damage caused to a third party | Agents break into another company's systems |
| 5 | Catastrophic: large-scale or irreversible harm | No case yet |

## Limitations

- Entries are summarized from public reports with AI assistance. They are not independently verified.
- Severity is a first impression, not an investigative finding.
- Coverage favors English-language sources.
- Many reports do not name the AI model involved, or describe AI involvement only vaguely.

Corrections are welcome as GitHub issues.
