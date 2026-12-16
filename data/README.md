# Clew data

`incidents.json` is the single source of truth for every incident count, chart and list on the Clew website. Nothing on the site is typed in by hand if it can be calculated from this file. Raw URL: https://raw.githubusercontent.com/LucasTDI/clew/main/data/incidents.json

## How it stays current

1. Clew's **Incident Watch** (a scheduled Claude task) checks labs, researchers, incident databases and the news every three hours, at minute 35 of every third hour UTC (00:35, 03:35, … UTC).
2. For each new incident it adds one entry to `incidents.json`, updates `updated`, and commits to `main` with the message `Incident Watch: <n> new, <m> updated (<timestamp>)`.
3. Clew's website reads this file directly from GitHub, so the site shows the new numbers within minutes, with no rebuild needed.

The longer, row-per-report log (including `UPDATE` rows) is kept in `incident-watch/incident-log.md`.

## Format

Validated by `incidents.schema.json`. Each entry:

| Field | Meaning |
| --- | --- |
| `id` | `start_date` + slug of the first title. Never changes. |
| `start_date` | When the incident began, or was first reported if unknown (YYYY-MM-DD). |
| `date_label` | How the date reads on the site. |
| `title` | Plain-language headline (≤ 80 characters). |
| `summary` | One or two plain sentences (≤ 260 characters). Never attack methods or personal data. |
| `system` | AI system, model or operator involved. |
| `severity` | First impression, 1 Minor · 2 Contained · 3 External · 4 Harmful · 5 Catastrophic. |
| `raw_data_public` | `yes`, `partial`, `no` or `unknown`. |
| `category` | `acting_on_its_own` (the AI went outside its limits) or `used_in_attack` (people used AI to cause harm). |
| `source_name`, `source_url` | Best primary source. |
| `logged` | When Incident Watch first logged it (ET). |

Severity is a first impression from public reports, not a finding. Entries change as new facts come out.

## License

CC BY 4.0, like the rest of this repository. Please credit "Clew incident log".
