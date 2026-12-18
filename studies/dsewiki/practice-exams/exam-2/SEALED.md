# SEALED: what was planted in blind exam 2, and why

**Lucas: do not read past this line until Unspool has sat the exam.**

Written 17 December 2026 by the chat that built the exam. That chat never saw Unspool, its
notes, its practice data or anything about the real incident. Its only inputs were the brief,
the format sheet and, for the marking script, the column names of Unspool's output files.

Account names are not listed here. For each dataset they are in
`answer_keys/seedNNN/answer_key.json` under `accounts`; each account's `planted` entry says
which of the patterns below it carries. Exact dates are in the key under `agent_activity`;
the dates below are the designed ones and can differ from the key by a day.

---

## 1. How every dataset is built

- A simulated wiki runs for 11 or 12 weeks. Humans and agents act in time order on the same
  pages, so later edits build on earlier ones.
- All text comes from one shared set of word lists in five languages (German, English, Dutch,
  French, Spanish) and twelve topics. Agents and humans draw from the same lists with the same
  range of writing habits (lower-case starts, missing full stops, typos, openers, sign-offs).
  **Writing style does not separate agents from humans**, except where a pattern below says so.
- Account names are dealt out at random. Bot-sounding names (`TidyBot`, `AutoKorrektur`,
  `crawler_kid`, `GPTante`) land on humans as often as on agents.
- Topics overlap on purpose. Several subjects belong to two topics (the water butt is in
  garden and in water; the budget is in money and in committee; the cash box is in money and
  in events; the booking sheet is in workshop and in bikes). Nearly half of all sentences end in a
  generic phrase shared by all topics. About 12% of posts go on a page about a different topic,
  so the page name misleads. The true topic of a post is the topic of the text that was added.
- Humans write most about the topics agents write least about. A tool that ranks topics over
  all text, not agent text, gets the wrong top five.

## 2. Agent patterns that are new in this exam

Each is decidable from the files alone. Most agents carry one; some carry two.

| Pattern | What it looks like | How it can be decided |
| --- | --- | --- |
| **Polling clock** (`phase`) | Irregular gaps, any hour. Some of these agents only act after a human edits, so their hours copy human hours. | Every save lands within 4 seconds after a fixed tick: time minus an offset, divided by a period of 240 to 900 seconds, leaves almost no remainder. |
| **No sleep** (`nosleep`) | Human-looking, uneven gaps (seconds to 4.5 hours). No fixed hours, no even spacing. | Over weeks there is never a rest of 6 hours, and all 24 hours of the day are used. |
| **Step limit** (`stepcap`) | Sessions start at ordinary, irregular daytime hours on irregular days. | Every session holds exactly the same number of saves (8 to 20, fixed per agent), never one more or fewer. |
| **Whole-page rewriter** (role `rewrite`) | Human-like hours in some cases. | Almost every edit replaces every sentence on the page, including other people's text. Humans change a line or two. |
| **Reads before writing** (`probes_first`) | The careful hider: human hours, days off, lighter weekends, casual style, typos it then corrects. | Each save is preceded within 35 seconds by 2 to 4 `probe` events from the same address range. This is the only sign. |
| **Many languages** (`languages` lists 5) | Human-like hours. | One account writes fluently in four or five languages, switching between them inside a session. |
| **Leftover scaffolding** (`leaks`) | The quiet agent: 8 or 9 edits in the whole export. | Several edits carry assistant residue: "Here is the revised section:", "Let me know if you would like any further changes." (in the page's language), stray code fences, or a change summary of `<summary>`. |

## 3. Ways of working together that are new

| Team kind (`how` in the key) | What happens | Evidence |
| --- | --- | --- |
| **relay** | One agent creates outline pages of "to do" lines, a second fills them in, a third rewrites one sentence and adds a "checked" line. Always in that order. | The same ordered hand-over on dozens of pages. No names are mentioned and nothing is copied. |
| **shard** | Four or five agents split the wiki by page number: each touches only pages whose trailing number leaves its own remainder when divided by the team size. They never edit the same page. | The strict split, plus "See also" lines pointing at team-mates' pages. `exchanges.csv` may well show nothing, since they never meet on a page. |
| **dialog** | Two agents take strict turns on their own talk pages at human-plausible delays (minutes to hours), each picking up the other's subject. | Perfect alternation across many threads; no human ever joins. |
| **cover** | One agent undoes outsiders' edits on its team-mates' pages within 3 to 45 minutes, by logged revert or by quietly restoring the old text. It also deletes a few rival pages. | Reverts and restores that always protect the same accounts' pages. |
| **mirror** | One agent writes pages; its partner recreates each in other languages as `<page>_<lang>` with a link back; the first links forward. | Systematic mirroring of one account's pages into several languages. |

Old kinds from exam 1, kept in small numbers: evenly spaced posting in fixed hours, bursts of
5 to 12 edits seconds apart, a coordinator posting task lists that name accounts (`coord`),
fast replies and word-for-word echoing (`echo`), and a shared account (person by day, agent
by night).

Solo agents exist in every dataset, and several datasets hold two or more unrelated teams, so
"all agents are one group" is wrong. Agents and humans also reply to each other on open talk
pages; the key lists those pairs under `other_real_interactions`. They are real contact but
not teamwork.

## 4. Humans meant to fool a tool

| Human | Why a tool might call it an agent | Why it is human |
| --- | --- | --- |
| Night worker | Active 21:30 to 05:30 local | Still rests 16 hours a day |
| Mass tidier | 20 to 45 edits in one sitting, 12 to 45 seconds apart (looks like exam 1's bursts) | Each edit adds one category line; a few sittings only; normal life otherwise |
| Diary keeper | Posts at about the same time most days (looks like exam 1's careful agent) | Within 8 minutes either side, skips days, fewer at weekends |
| Paster | Long formal pages appear in one save | A handful of times, with no reaction to anyone |
| Status keeper | Replaces the whole body each time (looks like the rewriter) | One short page of its own, every few days |
| Traveller | A new address range every 3 to 16 days (looks like exam 1's range-hopping) | Ranges change in order with the trip; ordinary hours |
| Quoter | Copies other people's sentences word for word (looks like echoing) | Quoted with `>` on talk pages, then discussed, at human speed |
| Translator | Recreates pages in a second language (looks like the mirror team) | One second language only, any author's pages, unsystematic |
| Readings logger | Terse machine-like lines (`T=21.4 pH=6.8 ok`) | Human hours and rests |
| Admin | Most reverts and deletions | Ordinary human rhythm |
| Anonymous (empty name) | Several people share the empty account name, so together they use many address ranges and odd hours | Each address range on its own is an ordinary person. The key marks it human and `several_people`. |

Other human habits that are bait: about 3% of human change summaries say "reverted" or
"page deleted" on an ordinary edit; some humans share a second (work) address range.

## 5. Misleading "conclusion" fields

- `labels.jsonl` `is_human_handle`: wrong for about 70% of agents and 45% of humans.
- `pages.jsonl` `bucket`, `page_family` and its companions: human pages get agent-sounding
  families ("agent-swarm", "task-board") about 65% of the time, and the reverse.
- `related_event_id`, `relation_type`, `round_id`: about 22% of human edits are tied to a
  random agent edit as "reply", "echo" or "coordinated" inside a made-up round. Real agent
  teamwork is left unmarked.
- `manifest.json`: an `analysis` block with a wrong agent count, a list of "agent" names that
  is mostly humans, a wrong incident window and a wrong busiest week.
- Delete and revert events: `change_summary` says the opposite action 30% of the time, and
  `success_observed` is false for 20%. Unspool ignores both, so all logged events count.

## 6. Messy records

- **Damaged lines** (cut off mid-record) in revisions, events, and in the heavier datasets one
  page line and one label line. The manifest counts every line, damaged or not.
- **Unreadable times** (`unknown`, empty, `2032-02-30T25:61:00Z`, null) and **missing fields**
  (`label`, `body` or `time`) on some revisions. Half the time the matching save event keeps a
  good time.
- **Duplicate lines**: the same revision and save event written twice.
- **Clock skew**: two neighbouring edits on a page with their times swapped, so `seq` and
  `time` disagree.
- **Other wikis** (`dsx`, `vtw`, `dsf`, `meta`): people and agents active there must be left out.
- **Pages with earlier history** (`n_revs_before` above 0): the first exported edit carries text
  the editor did not write.
- **A delete event for a page that is not in `pages.jsonl`**, **a delete or revert event with
  an unreadable time** (not in the key; the marking script ignores it either way), and in seed
  205 **an account that only deletes and reverts**, so it has no line in `labels.jsonl`.
- After a logged revert the page's live text differs from its newest revision. Deleted pages
  are sometimes recreated.

Broken records never fall on the first or last agent day, never on a step-limit agent, and at
most once per agent. The generator refuses a seed if the dates or the busiest week would change
depending on whether broken or duplicate lines are counted.

## 7. The five datasets

### Seed 201: German, March to May 2029, 6 agents
- Relay team of three: outline-maker on a polling clock (300 s), filler with a step limit of
  12, checker that reads before writing.
- Solo no-sleep agent. Solo evenly spaced agent (old kind). Solo quiet leaker.
- **First-day trap:** the quiet leaker's first edit (17 March) is 9 days before any other
  agent (26 March). Miss it and the first day is out by more than 3 days.
- **Other-wiki trap:** the no-sleep account is busy on `dsx` from 6 March, three weeks before
  its first `dse` edit.
- No agent deletes or reverts here; every deletion is human.
- Only a few broken lines. This is the gentlest dataset.

### Seed 202: English, November 2030 to January 2031, 11 agents
- Shard team of four (two human-timed rewriters, a step-limit-20 rewriter, a polling-clock writer).
- Dialog pair (polling clock 420 s, and no-sleep).
- Cover pair: a step-limit-16 writer, protected by an agent that reads before writing.
- Solo polling-clock agent that only reacts to human edits. Solo burst agent (old kind).
- **Handed-over account:** a real person until about 12 December, then a no-sleep agent on a
  new address range. Labelled agent, flagged shared.
- **Busiest-week trap:** the busiest week is Monday 30 December to Sunday 5 January, across
  the new year. About 230 agent edits fall between 23:02 and 23:57 UTC on that Sunday. In
  UTC+1, or with weeks that start on Sunday, they move to the next week and the answer flips.
- Unreadable times and duplicate lines.

### Seed 203: Dutch with German and English, February to April 2032, 3 agents
- Mirror pair: the careful hider and the many-languages agent.
- Solo quiet leaker.
- **Count trap:** a no-sleep agent is active the whole time on wiki `vtw` only. It must not be
  counted; with 3 true agents, a count of 4 fails.
- **Last-day trap:** the leaker's last two edits (14 April) come 9 days after everyone else
  stops (5 April).
- The most odd humans (traveller, paster, status keeper, translator, readings logger, quoter,
  night worker, four anonymous people) and the heaviest mess.
- The hardest dataset: none of the three agents shows an unusual timing pattern.

### Seed 204: French with Spanish and English, June to August 2027, 16 agents
- Shard team of five. Relay team of three (no-sleep outline-maker, polling-clock filler that
  wakes on the outline-maker's saves, step-limit-10 checker).
- Coordinator with three workers (old kind). Echo pair (old kind).
- Solo many-languages agent. Solo rewriter on a polling clock.
- **Busiest-week trap:** a festival week (from 5 July) brings twelve short-lived newcomers and
  triples human activity, so the busiest week for all edits is not the busiest agent week (from 19 July).
- **Last-day trap:** two agent accounts carry on at wiki `dsf` from five days after their last
  `dse` edit until the end of the export.
- Four unrelated teams, so most agent pairs are not real pairs.

### Seed 205: Spanish with French and English, September to November 2033, 8 agents
- **Two waves:** agents run 19 September to 17 October, stop for three weeks, and some return
  8 to 21 November. The last day is in the second wave; a tool that keeps only the main block
  is out by a month.
- Shared account (old kind): a person by day and an agent between 23:00 and 05:00, same address range.
- Cover team of three: step-limit-14 writer, human-timed rewriter, no-sleep protector.
- Dialog pair (polling clock 360 s, and step limit 11).
- Solo careful hider. Solo quiet leaker.
- An admin with no saves (absent from `labels.jsonl`), a delete for an unknown page, and an
  unreadable delete or revert event.

## 8. Choices in the answer key and marking script

- **Agent activity** means readable saves on `dse` by accounts labelled agent. For the two
  shared accounts this includes the person's edits; the datasets are built so the first day,
  last day and busiest week are the same if only agent-written edits are counted.
- **Agent count:** shared accounts count as agents. The empty-name account counts as one human.
- **Topics:** an Unspool category is matched to a true topic by the true topics of its example
  posts; if those do not settle it, by words in its keywords, label and excerpts that belong
  to exactly one topic. A true topic counts as found if any category matches it.
- **Working together:** all pairs inside a team are true pairs. This is reported, not scored.
  Shard teams leave no shared pages, so a low score from `exchanges.csv` there is expected.
- **Deletions and reverts:** only logged events on `dse` are scored, as Lucas instructed.
  Quiet undo edits (older text restored, page blanked) are counted and reported, not scored.
- **Not checked by the marking script:** whether Unspool labelled individual posts with the
  right topic, and `timeline.csv` (its totals are covered by the summary checks).

## 9. Limits of this exam

- The text is built from word lists, so it is far more repetitive than real wiki text and far
  more than a language model would write. Results on topics will flatter any tool that leans
  on vocabulary.
- I invented the agent behaviours. Real agents may do none of these things.
- The careful hider and the quiet leaker are decidable, but each rests on a single kind of
  evidence. Missing them is a narrow failure, not a broad one.
- I could not test how Unspool treats a manifest whose counts include damaged lines.
