# Clew repository guide

Clew investigates serious AI incidents and publishes what it finds. This repo holds the public incident log, its structured data, and investigation methods and plans. The website lives in a separate private repo.

## Layout

- `data/incidents.json`: the canonical incident data (schema in `data/incidents.schema.json`). Clew's website reads it directly, so every count on the site comes from it. Treat its schema as a public contract.
- `incident-watch/`: the long-form incident log and its methods.
- `studies/`: pre-registered study plans and results.

## Rules

- **Commits to `main`:** Incident Watch, a scheduled task, commits `data/incidents.json` and `incident-watch/incident-log.md` to `main` about every three hours. Do other work on a branch and open a pull request. Never rewrite history on `main`.
- **Data edits:** never edit `data/incidents.json` by hand except to fix a schema error. Explain any fix in the commit message.
- **Raw data:** never commit raw third-party datasets (`data/raw/` is git-ignored).
- **What Clew publishes:** causes and lessons, never step-by-step attack methods or personal data.
- **Writing style:** plain English. Lucas is not a developer: when you explain setup steps to him, give exact click-by-click instructions.
