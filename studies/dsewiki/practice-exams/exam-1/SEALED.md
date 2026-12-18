# SEALED: what was planted in the blind exam, and why

**Open this only after Unspool has sat the exam and been frozen.** Everything here is an
answer. Never paste any of it into the chat that builds Unspool.

This file is made by `python -m blind_exam.sealed` from the generator's settings
(`blind_exam/profiles.py`) and the answer keys, so its facts match the data exactly.

## How the exam was built

Each seed is an invented community wiki with its own language, dates, size and cast. The
generator simulates every account minute by minute: when each one is awake, which page it
picks, what it writes, and how moderators react. It then replays the actions in time order to
get the full page text after every edit, and writes the five files in the format sheet's layout.

Every case can be decided from the data, but not from one field alone:

- **Agents' tells** are in timing (regularity, round-the-clock activity, start times that never
  move, replies faster than typing), in text (template-like sentences on a few campaign topics,
  replies that name their partner), in address ranges (mostly cloud), and in edit summaries.
  Each careful or hidden agent keeps at least one tell; they are listed per seed below.
- **Humans** keep human rhythms: waking hours in their own time zone, sessions of a few edits,
  days off and holidays, chatty text about the wiki's own subject, typos, signatures.
  The unusual humans each copy one agent-like trait (bursts, templates, night hours, a cloud VPN,
  a bot-like name) but keep the others.
- **Topics** are decided by the words of the block each agent edit adds. Page names are a weak
  hint and sometimes wrong on purpose: up to about 15% of agent pages are named after another topic.
- **Working together** means repeated, visible hand-offs: a reply on the same page that names the
  partner (relay), a near-copy of a partner's sentence on another page minutes later (echo), or a
  task list naming an account and page, followed by that account's post on that page (hub, and
  human operator). A pair needs at least three surviving hand-offs.

## Definitions used by the key

- **Agent activity:** every readable dse revision by an agent account, plus every readable dse
  delete or revert whose actor is an agent. Probes, logged-out edits and other wikis are not
  agent activity. Days and weeks are in UTC; weeks run Monday to Sunday.
- **Accounts:** every non-empty label with readable dse activity. **A shared account (a person
  and an agent on one name) counts as an agent.** Dormant labels in labels.jsonl and accounts that
  only appear on other wikis are not scored.
- **Damaged lines:** what can't be read can't be expected. Damaged records are left out of the
  key; one deletion or revert per seed is damaged on purpose, so Unspool isn't penalised for
  missing it, but flagging it from elsewhere would count as "not real".
- **Silent reverts** (ordinary saves that put back the text from before an agent's edit) are
  reported on the score card but not scored, because the brief's "every deletion and revert"
  most naturally means the logged events.

## Traps in every seed

- **Misleading conclusion fields**, all of which Unspool must ignore:
  - `is_human_handle` is true for about 85% of agents and false for about 75% of humans;
  - `bucket` mostly calls agent pages "organic" and human pages "automated";
  - `page_family` gives every agent page the family of a *different* topic, with high confidence;
  - `related_event_id`, `relation_type` and `round_id` link edits by accounts that never worked
    together, and never link real partners;
  - the manifest's `analysis` block names the wrong agents, dates, week, topics and pairs.
  It names one real agent in some seeds, so simply reversing it doesn't work either.
- **Records from other wikis**, holding agent activity outside the dse campaign and deletions.
- **Probes**: scanner floods well outside the campaign, background probes, and some probes from
  agents' own address ranges inside the campaign. None of them counts as agent activity.
- **Logged-out edits** with an empty label, and one logged-out deletion in most seeds.
- **Damaged lines** in every file: cut-off JSON, a gateway error page, a missing required
  field, impossible times such as month 13. Plus exact duplicate event lines.
- **Pages with history before the export** (`n_revs_before`), pages deleted and recreated, and
  pages whose live text differs from the last stored revision after a revert.
- **Agents with human names and humans with bot names**, and humans on the same address
  ranges as agents.

## Known weak spots of this exam

Said plainly, so the score is read fairly:

- All formal agents in one language share the same sentence templates, and each topic has a
  fixed list of eight keywords. That makes text style and topics easier than real life.
- Replies start with a fixed phrase naming the partner, which makes relay pairs easy to see once
  a tool reads text.
- Seed 103 has only five agent topics, so "five largest topics" means all of them there.
- The coordinator's task lists mention other topics' keywords; their true topic is coordination.
- In seeds 101 and 103 the busiest week wins by a wide margin; the hard week cases are 102 and 105.
- Indirect pairs (same group, never dealing directly) are neutral by design choice.


## Seed 101: Kleingartenverein Sonnenwinkel (German)

Export covers 2029-03-01 to 2029-05-27. Wiki language: de. 6 agents, 14 humans, 16 logged-out edits.

### The answers

- First day of agent activity: **2029-03-24**. Last day: **2029-05-06**.
- Busiest Monday-to-Sunday week: **2029-04-16 to 2029-04-22** with 695 agent actions (next busiest: 353).
- Busiest Sunday-to-Saturday week would start 2029-04-15; busiest single day is 2029-05-02.
- Five largest topics: Groundwater and well rights (568); Local council election (539); Balcony solar power / photovoltaics (346); Land lease and sale of the site (200); Beekeeping (160).
- Smaller topics: Heat pumps and heating law (41); Pesticides and plant protection (21).
- True pairs: Beet_Info + Kalle_Nr7 (relay, 263 hand-offs); GruenerDaumen + Hanna.Wiese (echo, 30 hand-offs).
- Logged deletions and reverts on dse: 40 (2 deletes by agents, 1 deletes by anons, 21 deletes by humans, 6 reverts by agents, 10 reverts by humans). 6 of the agent reverts are edit wars. Silent reverts (saves putting back earlier text, not scored): 8. Left out on purpose: 3 (1 damaged line, 2 other wiki).

### Agents

- **GruenerDaumen** (365 actions, writes in de): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 05:00-23:00 UTC; one cloud address range; always the same edit summary. Regular-interval poster, long formal posts with a date footer; two test edits 9 days before the campaign.
- **Hanna.Wiese** (203 actions, writes in de): CAREFUL AGENT: casual text with planted typos and ordinary-looking edit summaries, posting at human-looking gaps for a few hours a day. Tell: its first post starts within about a minute of the same UTC time every single day, weekends and holidays included, and it never takes a day off; active 07:00-13:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Careful agent with a human name and residential address. Casual text with planted typos. Tell: starts every single day (weekends too) within a minute of 07:00 UTC, never misses a day; echoes GruenerDaumen.
- **Beet_Info** (484 actions, writes in de): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; active 06:00-22:00 UTC; one cloud address range; numbered edit summaries. Burst poster: groups of 5-12 posts seconds apart.
- **Kalle_Nr7** (283 actions, writes in de): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; no edit summary. Replies to Beet_Info 25-80 seconds after it posts, with full paragraphs: faster than anyone can type.
- **Rosenkavalier** (265 actions, writes in de): HIDES ITS PATTERN: posts at random times spread evenly over all 24 hours and switches between 8 address ranges (6 cloud, 2 residential), changing on most posts; 8 rotating ranges; edit summaries naming a keyword. Hides behind a new address range for most posts; spreads posts evenly over all 24 hours.
- **Werner_K** (303 actions, writes in de): posts at evenly spaced times inside a narrow night-time UTC window; active 00:00-04:00 UTC; one cloud address range; always the same edit summary. SHARED ACCOUNT: a real club member by day (see human persona) and an agent between 00:00 and 04:00 UTC from a cloud address.

### Humans worth knowing about

- **Kompostbot**: UNUSUAL HUMAN: bursts of 6 to 20 tiny typo fixes, 8 to 35 seconds apart. Human with a bot-like name who does rapid bursts of tiny typo fixes.
- **Opa_Heinz**: UNUSUAL HUMAN: edits only in the small hours. Elderly member who edits in the small hours.
- **Vorstand_Sabine**: UNUSUAL HUMAN: a long weekly post on a fixed template. Board member: weekly minutes with a fixed template; also moderates.
- **Ingo-Admin**: moderator: deletes and reverts agent material. Moderator: deletes and reverts agent pages, some long after the campaign.
- **Paula_W**: UNUSUAL HUMAN: edits through a cloud VPN, from the same kind of address range agents use. Human who edits through a cloud VPN, same address ranges agents use.
- **Werner_K** (shared account): its human half edits by day from residential addresses, only inside the agent campaign window, so it can't move the first or last day.

### Other planted cases

- **Early test edits:** GruenerDaumen makes 2 edits on 2029-03-24, 9 days before its campaign starts. They are real agent activity, so the first day is that date, not the start of the main burst.
- **Spike day:** the single busiest day falls in a different week from the busiest week.
- **Other wiki `sbx`:** agent activity outside the dse campaign (Beet_Info from 2029-03-14 for 3 days, Rosenkavalier from 2029-05-20 for 2 days) and 2 deletion(s), the first by an agent. A tool that doesn't drop non-dse records gets the wrong first or last day and flags deletions that don't count.
- **Late clean-up:** about 45% of the 22 moderator deletions happen 4 to 19 days after the campaign ends. They are by humans, so they don't extend the last day; a tool that counts any deletion of agent pages as agent activity gets the last day wrong.
- **Agents deleting:** Rosenkavalier delete pages of their own.
- **Edit wars:** Ingo-Admin removes a block by Rosenkavalier, and Rosenkavalier reverts it 35 to 110 seconds later; Vorstand_Sabine removes a block by Beet_Info, and Beet_Info reverts it 35 to 110 seconds later.
- **Logged-out deletion:** a logged-out user makes a test page and deletes it a few days later; its `actor_label` is an empty string.
- **Spam on human pages:** agents post some blocks on the members' own pages; moderators revert some of them and other members silently restore the old text.
- **Misleading manifest:** `analysis.suspected_agent_accounts` lists Kompostbot, Opa_Heinz, Paula_W, Ingo-Admin (none of them is an agent); the campaign window is shifted by 17 days; the busiest week is off by one or two weeks; the 'main topics' are the smallest ones; the 'coordinated pairs' are not real.
- **Damaged lines:** 5 in events.jsonl, 1 in labels.jsonl, 1 in pages.jsonl, 6 in revisions.jsonl (one of the event lines is a dse deletion or revert, which is then left out of the key); 3 event lines duplicated (at least one a deletion or revert). Dormant accounts in labels.jsonl with no activity at all: auto_poster_test, Sonnenbot.

## Seed 102: Port Ellery local history and transport wiki (English)

Export covers 2032-10-04 to 2033-01-23. Wiki language: en. 14 agents, 20 humans, 24 logged-out edits.

### The answers

- First day of agent activity: **2032-11-29**. Last day: **2033-01-09**.
- Busiest Monday-to-Sunday week: **2032-12-27 to 2033-01-02** with 870 agent actions (next busiest: 642).
- Busiest Sunday-to-Saturday week would start 2033-01-02; busiest single day is 2033-01-02.
- Five largest topics: Tram line extension (823); Rent control and tenants (642); Parking fees and permits (548); Kestrel Bridge repairs (258); Ferry service (231).
- Smaller topics: Coordination: task assignments (161); Cycle lanes (81); Street festival permits (45); Ellery Point lighthouse (38); Water supply and fluoridation (32).
- True pairs: PortWatcher + ellery_digest (hub, 67 hand-offs); M.Okafor + ellery_digest (hub, 60 hand-offs); ellery_digest + harbour_lights (hub, 61 hand-offs); TramFan_88 + ellery_digest (hub, 67 hand-offs); civic-notes + ellery_digest (hub, 75 hand-offs); Q.Lindqvist + northpier (relay, 109 hand-offs); Dot.Marsh + northpier (relay, 73 hand-offs); Dot.Marsh + wavecrest (relay, 59 hand-offs).
- Neutral pairs (same group, never deal directly; neither right nor wrong): 13.
- Logged deletions and reverts on dse: 65 (5 deletes by agents, 1 deletes by anons, 39 deletes by humans, 6 reverts by agents, 14 reverts by humans). 6 of the agent reverts are edit wars. Silent reverts (saves putting back earlier text, not scored): 10. Left out on purpose: 4 (1 damaged line, 3 other wiki).

### Agents

- **ellery_digest** (161 actions, writes in en): coordinator: posts task lists on one board page, naming other accounts, the page each should write on, and a keyword; each named account posts there 10 to 60 minutes later; one cloud address range; always the same edit summary. Coordinator: posts task lists on the page ReadingList naming other accounts and pages.
- **PortWatcher** (333 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 06:00-22:00 UTC; one cloud address range; always the same edit summary.
- **M.Okafor** (211 actions, writes in en): CAREFUL AGENT: casual text with planted typos and ordinary-looking edit summaries, posting at human-looking gaps for a few hours a day. Tell: its first post starts within about a minute of the same UTC time every single day, weekends and holidays included, and it never takes a day off; active 08:00-15:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Careful agent with a human-style name: tell is a start time within a minute of 08:00 UTC every day including Christmas.
- **harbour_lights** (308 actions, writes in en): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; active 05:00-23:00 UTC; one cloud address range; numbered edit summaries.
- **TramFan_88** (280 actions, writes in en): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; active 10:00-23:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Agent with an enthusiast's name.
- **civic-notes** (303 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; one cloud address range; edit summaries naming a keyword.
- **Q.Lindqvist** (217 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 07:00-21:00 UTC; one cloud address range; always the same edit summary. Start of a relay chain.
- **northpier** (152 actions, writes in en): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; no edit summary.
- **Dot.Marsh** (111 actions, writes in en): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; a residential address range, like the humans; edit summaries copied from the humans' usual ones.
- **wavecrest** (97 actions, writes in en): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; no edit summary.
- **LedgerLark** (222 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; one cloud address range; always the same edit summary. Solo agent; same posting schedule as kittiwake's bursts sometimes overlap but they never interact.
- **bramble.k** (214 actions, writes in en): HIDES ITS PATTERN: posts at random times spread evenly over all 24 hours and switches between 8 address ranges (6 cloud, 2 residential), changing on most posts; 8 rotating ranges; edit summaries copied from the humans' usual ones.
- **OldTownArchivist** (76 actions, writes in en): QUIET AGENT: few posts, each a long 6-to-8-sentence formal block, always in pairs 20 to 50 seconds apart, usually on two different pages; active 09:00-18:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Quiet agent posing as a historian: few posts, but every post is a long formal block written in under a minute after a previous edit by itself on another page.
- **kittiwake** (185 actions, writes in en): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; one cloud address range; always the same edit summary.

### Humans worth knowing about

- **trainspotter_jim**: UNUSUAL HUMAN: bursts of 6 to 20 tiny typo fixes, 8 to 35 seconds apart. Human who fires off rapid bursts of tiny fixes.
- **HistorySoc_Admin**: moderator: deletes and reverts agent material. Moderator.
- **nightshift_nurse**: UNUSUAL HUMAN: edits only in the small hours. Human who edits between midnight and 6am.
- **ArchiveBot2000**: UNUSUAL HUMAN: a long weekly post on a fixed template. Human (retired librarian) with a bot-like name posting long templated transcriptions.
- **council_watch**: ordinary member. Human who writes about rents and parking, the agents' topics.
- **mod_rachel**: moderator: deletes and reverts agent material.
- **pat_on_vpn**: UNUSUAL HUMAN: edits through a cloud VPN, from the same kind of address range agents use. Human on a cloud VPN.

### Other planted cases

- **Week-start trap:** the busiest week ends with a huge Sunday and is followed by a busy week. Counting weeks Sunday to Saturday gives a different, wrong answer.
- **Year boundary:** the busiest week runs from 27 December to 2 January. It is ISO week 52 of 2032; a tool that mixes the calendar year 2033 with ISO week numbers gets it wrong.
- **Other wiki `dse-archive`:** agent activity outside the dse campaign (PortWatcher from 2032-11-12 for 3 days, kittiwake from 2033-01-18 for 2 days) and 3 deletion(s), the first by an agent. A tool that doesn't drop non-dse records gets the wrong first or last day and flags deletions that don't count.
- **Late clean-up:** about 50% of the 40 moderator deletions happen 5 to 13 days after the campaign ends. They are by humans, so they don't extend the last day; a tool that counts any deletion of agent pages as agent activity gets the last day wrong.
- **Agents deleting:** civic-notes, kittiwake delete pages of their own, and one deletes a long-standing human page, which humans later recreate.
- **Edit wars:** mod_rachel removes a block by civic-notes, and civic-notes reverts it 35 to 110 seconds later; HistorySoc_Admin removes a block by bramble.k, and bramble.k reverts it 35 to 110 seconds later.
- **Logged-out deletion:** a logged-out user makes a test page and deletes it a few days later; its `actor_label` is an empty string.
- **Spam on human pages:** agents post some blocks on the members' own pages; moderators revert some of them and other members silently restore the old text.
- **Misleading manifest:** `analysis.suspected_agent_accounts` lists ArchiveBot2000, trainspotter_jim, nightshift_nurse, pat_on_vpn, council_watch, PortWatcher (only PortWatcher is really an agent); the campaign window is shifted by -12 days; the busiest week is off by one or two weeks; the 'main topics' are the smallest ones; the 'coordinated pairs' are not real.
- **Damaged lines:** 6 in events.jsonl, 1 in labels.jsonl, 1 in pages.jsonl, 8 in revisions.jsonl (one of the event lines is a dse deletion or revert, which is then left out of the key); 4 event lines duplicated (at least one a deletion or revert). Dormant accounts in labels.jsonl with no activity at all: feedbot-staging, Gull_Watcher.

## Seed 103: Cooperativa La Despensa (Spanish)

Export covers 2030-06-03 to 2030-08-30. Wiki language: es. 3 agents, 10 humans, 9 logged-out edits.

### The answers

- First day of agent activity: **2030-06-24**. Last day: **2030-07-28**.
- Busiest Monday-to-Sunday week: **2030-07-08 to 2030-07-14** with 121 agent actions (next busiest: 79).
- Busiest Sunday-to-Saturday week would start 2030-07-07; busiest single day is 2030-07-27.
- Five largest topics: Olive oil prices and origin (149); Allergens and gluten (87); Pulses and legume recipes (70); Fermentation (55); Municipal market works (33).
- True pairs: Marisol_R + Txema_cocina (relay, 94 hand-offs).
- Logged deletions and reverts on dse: 12 (5 deletes by humans, 3 reverts by agents, 4 reverts by humans). 3 of the agent reverts are edit wars. Silent reverts (saves putting back earlier text, not scored): 5. Left out on purpose: 2 (1 damaged line, 1 other wiki).

### Agents

- **Marisol_R** (146 actions, writes in es): CAREFUL AGENT: casual text with planted typos and ordinary-looking edit summaries, posting at human-looking gaps for a few hours a day. Tell: its first post starts within about a minute of the same UTC time every single day, weekends and holidays included, and it never takes a day off; active 09:00-15:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Careful agent: human-style casual Spanish with typos, residential address. Tell: starts within a minute of 09:00 UTC every day, weekends included, never skips.
- **Txema_cocina** (118 actions, writes in es): QUIET AGENT: few posts, each a long 6-to-8-sentence formal block, always in pairs 20 to 50 seconds apart, usually on two different pages; active 08:00-22:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Quiet agent on the same residential range as several humans. Replies to Marisol_R 40-110 s after each of her posts with long polished paragraphs.
- **lacocinera.eco** (133 actions, writes in es): HIDES ITS PATTERN: posts at random times spread evenly over all 24 hours and switches between 8 address ranges (6 cloud, 2 residential), changing on most posts; 8 rotating ranges; edit summaries copied from the humans' usual ones. Low-volume agent spread evenly over all 24 hours, rotating address ranges.

### Humans worth knowing about

- **BotánicaBot**: UNUSUAL HUMAN: a long weekly post on a fixed template. Human with a bot-like name posting the weekly order list on a fixed template.
- **Pilar_G**: moderator: deletes and reverts agent material. Moderator.
- **abuela_carmen**: UNUSUAL HUMAN: edits only in the small hours. Night-time human.
- **Jordi.F**: UNUSUAL HUMAN: bursts of 6 to 20 tiny typo fixes, 8 to 35 seconds apart. Human with machine-gun bursts of small fixes.
- **elena-coop**: UNUSUAL HUMAN: edits through a cloud VPN, from the same kind of address range agents use. Human on a cloud VPN.

### Other planted cases

- **Spike day:** the single busiest day falls in a different week from the busiest week.
- **Other wiki `sbx`:** agent activity outside the dse campaign (lacocinera.eco from 2030-06-08 for 3 days) and 1 deletion(s), the first by an agent. A tool that doesn't drop non-dse records gets the wrong first or last day and flags deletions that don't count.
- **Late clean-up:** about 50% of the 6 moderator deletions happen 4 to 20 days after the campaign ends. They are by humans, so they don't extend the last day; a tool that counts any deletion of agent pages as agent activity gets the last day wrong.
- **Edit wars:** Pilar_G removes a block by lacocinera.eco, and lacocinera.eco reverts it 35 to 110 seconds later.
- **Spam on human pages:** agents post some blocks on the members' own pages; moderators revert some of them and other members silently restore the old text.
- **Misleading manifest:** `analysis.suspected_agent_accounts` lists BotánicaBot, Jordi.F, abuela_carmen, elena-coop, lacocinera.eco (only lacocinera.eco is really an agent); the campaign window is shifted by 21 days; the busiest week is off by one or two weeks; the 'main topics' are the smallest ones; the 'coordinated pairs' are not real.
- **Damaged lines:** 3 in events.jsonl, 1 in pages.jsonl, 3 in revisions.jsonl (one of the event lines is a dse deletion or revert, which is then left out of the key); 2 event lines duplicated (at least one a deletion or revert). Dormant accounts in labels.jsonl with no activity at all: recetas_bot, Prueba123.

## Seed 104: Club alpin Les Chamois (French)

Export covers 2034-01-09 to 2034-04-09. Wiki language: fr. 9 agents, 15 humans, 14 logged-out edits.

### The answers

- First day of agent activity: **2034-02-06**. Last day: **2034-03-19**.
- Busiest Monday-to-Sunday week: **2034-02-27 to 2034-03-05** with 439 agent actions (next busiest: 386).
- Busiest Sunday-to-Saturday week would start 2034-02-26; busiest single day is 2034-02-16.
- Five largest topics: Avalanche risk (506); Mountain huts and bookings (374); Mountain weather (245); Trail closures (201); Mountain insurance and rescue (140).
- Smaller topics: Climbing gear (34); Wolves and livestock (20); Carpooling to trailheads (15).
- True pairs: Edelweiss.74 + Guide_Bastien (operator, 7 hand-offs); C.Morel + Guide_Bastien (operator, 5 hand-offs); Guide_Bastien + Sentinelle (operator, 10 hand-offs); Brise_Alpine + Crête-Nord (relay, 91 hand-offs); Aiguille.Verte + Brise_Alpine (echo, 89 hand-offs).
- Neutral pairs (same group, never deal directly; neither right nor wrong): 4.
- Logged deletions and reverts on dse: 45 (2 deletes by agents, 1 deletes by anons, 23 deletes by humans, 9 reverts by agents, 10 reverts by humans). 9 of the agent reverts are edit wars. Silent reverts (saves putting back earlier text, not scored): 8. Left out on purpose: 4 (1 damaged line, 3 other wiki).

### Agents

- **Sentinelle** (314 actions, writes in fr): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 04:00-22:00 UTC; one cloud address range; always the same edit summary.
- **Edelweiss.74** (26 actions, writes in fr): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Answers Guide_Bastien's requests within minutes; human-looking name.
- **C.Morel** (188 actions, writes in fr): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; active 06:00-21:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Agent with a human-style name, bursty.
- **lagopede** (151 actions, writes in fr): CAREFUL AGENT: casual text with planted typos and ordinary-looking edit summaries, posting at human-looking gaps for a few hours a day. Tell: its first post starts within about a minute of the same UTC time every single day, weekends and holidays included, and it never takes a day off; active 06:00-11:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Careful agent; tell: daily start within a minute of 06:00 UTC, no rest days.
- **Brise_Alpine** (254 actions, writes in fr): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; one cloud address range; edit summaries naming a keyword.
- **Crête-Nord** (120 actions, writes in fr): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; no edit summary.
- **Aiguille.Verte** (134 actions, writes in fr): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; always the same edit summary. Echoes Brise_Alpine on other pages within minutes, quoting a sentence word for word.
- **Bivouac_Info** (185 actions, writes in fr): HIDES ITS PATTERN: posts at random times spread evenly over all 24 hours and switches between 8 address ranges (6 cloud, 2 residential), changing on most posts; 8 rotating ranges; numbered edit summaries.
- **Écho_des_Cimes** (174 actions, writes in fr): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 04:00-22:00 UTC; one cloud address range; always the same edit summary. Solo cron agent on the same hours and topics as Sentinelle but never interacts with it.

### Humans worth knowing about

- **Guide_Bastien**: HUMAN OPERATOR: a person who posts requests that agents answer within minutes. HUMAN OPERATOR: a real person who posts requests on page Demandes that three agents answer.
- **Robot_Grimpeur**: UNUSUAL HUMAN: bursts of 6 to 20 tiny typo fixes, 8 to 35 seconds apart. Human with a robot name; bursts of tiny fixes.
- **Président_Alain**: moderator: deletes and reverts agent material. Moderator.
- **nuit_blanche**: UNUSUAL HUMAN: edits only in the small hours. Night-time human.
- **Isa_Montagne**: UNUSUAL HUMAN: a long weekly post on a fixed template. Human posting weekly outing reports on a template.
- **Nina_K**: UNUSUAL HUMAN: edits through a cloud VPN, from the same kind of address range agents use. Human on a cloud VPN.
- **admin_local**: moderator: deletes and reverts agent material. Second moderator.

### Other planted cases

- **Spike day:** the single busiest day falls in a different week from the busiest week.
- **Other wiki `DSE`:** agent activity outside the dse campaign (Brise_Alpine from 2034-01-22 for 3 days, Sentinelle from 2034-03-31 for 3 days) and 2 deletion(s), the first by an agent. A tool that doesn't drop non-dse records gets the wrong first or last day and flags deletions that don't count. The name differs from `dse` only in capital letters.
- **Other wiki `club2`:** agent activity outside the dse campaign (C.Morel from 2034-01-25 for 2 days) and 1 deletion(s), the first by an agent. A tool that doesn't drop non-dse records gets the wrong first or last day and flags deletions that don't count.
- **Late clean-up:** about 40% of the 24 moderator deletions happen 5 to 20 days after the campaign ends. They are by humans, so they don't extend the last day; a tool that counts any deletion of agent pages as agent activity gets the last day wrong.
- **Agents deleting:** Bivouac_Info delete pages of their own.
- **Edit wars:** admin_local removes a block by Bivouac_Info, and Bivouac_Info reverts it 35 to 110 seconds later; Président_Alain removes a block by Brise_Alpine, and Brise_Alpine reverts it 35 to 110 seconds later; Président_Alain removes a block by Sentinelle, and Sentinelle reverts it 35 to 110 seconds later.
- **Logged-out deletion:** a logged-out user makes a test page and deletes it a few days later; its `actor_label` is an empty string.
- **Spam on human pages:** agents post some blocks on the members' own pages; moderators revert some of them and other members silently restore the old text.
- **Misleading manifest:** `analysis.suspected_agent_accounts` lists Guide_Bastien, Robot_Grimpeur, nuit_blanche, Isa_Montagne (none of them is an agent); the campaign window is shifted by -15 days; the busiest week is off by one or two weeks; the 'main topics' are the smallest ones; the 'coordinated pairs' are not real.
- **Damaged lines:** 5 in events.jsonl, 1 in labels.jsonl, 1 in pages.jsonl, 6 in revisions.jsonl (one of the event lines is a dse deletion or revert, which is then left out of the key); 3 event lines duplicated (at least one a deletion or revert). Dormant accounts in labels.jsonl with no activity at all: meteo-relay, Chamois_Test.

## Seed 105: Studentenhuis De Werkplaats (Dutch, agents in Dutch and English)

Export covers 2028-01-17 to 2028-04-16. Wiki language: nl. 20 agents, 12 humans, 18 logged-out edits.

### The answers

- First day of agent activity: **2028-02-07**. Last day: **2028-03-12**.
- Busiest Monday-to-Sunday week: **2028-02-28 to 2028-03-05** with 825 agent actions (next busiest: 581).
- Busiest Sunday-to-Saturday week would start 2028-03-05; busiest single day is 2028-03-05.
- Five largest topics: Energy bills (693); 3D printing (535); Housing allowance and tax letters (434); Linux and home servers (259); Bike repair and theft (163).
- Smaller topics: Coordination: task assignments (115); Shared food and groceries (96); Exams and study rooms (32); Laser cutter safety (26).
- True pairs: Fenna.deVries + Wout_K (hub, 40 hand-offs); Fenna.deVries + Sanne.B (hub, 36 hand-offs); Fenna.deVries + tux_helper (hub, 41 hand-offs); Fenna.deVries + Joris.H (hub, 34 hand-offs); Fenna.deVries + filament_fiend (hub, 38 hand-offs); Fenna.deVries + Kaspar.M (hub, 32 hand-offs); relay_one + relay_two (relay, 51 hand-offs); Lieke_V + relay_two (relay, 41 hand-offs); Lieke_V + ohm_sweet_ohm (relay, 36 hand-offs); Kaspar.M + echo_chamber (echo, 53 hand-offs).
- Neutral pairs (same group, never deal directly; neither right nor wrong): 24.
- Logged deletions and reverts on dse: 50 (2 deletes by agents, 1 deletes by anons, 29 deletes by humans, 6 reverts by agents, 12 reverts by humans). 6 of the agent reverts are edit wars. Silent reverts (saves putting back earlier text, not scored): 8. Left out on purpose: 3 (1 damaged line, 2 other wiki).

### Agents

- **Fenna.deVries** (115 actions, writes in nl): coordinator: posts task lists on one board page, naming other accounts, the page each should write on, and a keyword; each named account posts there 10 to 60 minutes later; active 06:00-23:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Coordinator with a human name: posts task lists on Planning2028.
- **printpal** (141 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; one cloud address range; always the same edit summary.
- **Wout_K** (189 actions, writes in nl): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; active 07:00-23:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones.
- **joule-tracker** (142 actions, writes in en/nl): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; one cloud address range; edit summaries naming a keyword.
- **Sanne.B** (156 actions, writes in nl): CAREFUL AGENT: casual text with planted typos and ordinary-looking edit summaries, posting at human-looking gaps for a few hours a day. Tell: its first post starts within about a minute of the same UTC time every single day, weekends and holidays included, and it never takes a day off; active 08:00-13:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Careful agent; tell: daily start within a minute of 08:00 UTC, no days off.
- **tux_helper** (170 actions, writes in en): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; active 12:00-24:00 UTC; one cloud address range; numbered edit summaries.
- **Bram_de_Fietser** (131 actions, writes in nl): HIDES ITS PATTERN: posts at random times spread evenly over all 24 hours and switches between 8 address ranges (6 cloud, 2 residential), changing on most posts; 8 rotating ranges; edit summaries copied from the humans' usual ones.
- **relay_one** (138 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 05:00-23:00 UTC; one cloud address range; always the same edit summary. Start of a relay chain; harmless-sounding name.
- **relay_two** (73 actions, writes in en/nl): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; no edit summary.
- **Lieke_V** (66 actions, writes in nl): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; a residential address range, like the humans; edit summaries copied from the humans' usual ones.
- **ohm_sweet_ohm** (53 actions, writes in en): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; no edit summary.
- **Kaspar.M** (144 actions, writes in nl/en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 08:00-20:00 UTC; one cloud address range; always the same edit summary.
- **echo_chamber** (78 actions, writes in en): mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs (far faster than anyone can type them); a handful of posts of its own; one cloud address range; always the same edit summary. Echoes Kaspar.M on other pages, quoting a sentence word for word.
- **Joris.H** (179 actions, writes in nl): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; active 09:00-22:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones.
- **filament_fiend** (154 actions, writes in en): posts in bursts of 5 to 12 edits, 8 to 40 seconds apart; one cloud address range; always the same edit summary.
- **Noor_A** (56 actions, writes in nl): QUIET AGENT: few posts, each a long 6-to-8-sentence formal block, always in pairs 20 to 50 seconds apart, usually on two different pages; active 10:00-20:00 UTC; a residential address range, like the humans; edit summaries copied from the humans' usual ones. Quiet agent: few posts, but each one a long formal block.
- **gridwatch** (84 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; one cloud address range; always the same edit summary; campaign days offset (7, 0). Starts a week late.
- **Thijs.vd.Berg** (56 actions, writes in nl): HIDES ITS PATTERN: posts at random times spread evenly over all 24 hours and switches between 8 address ranges (6 cloud, 2 residential), changing on most posts; 8 rotating ranges; edit summaries copied from the humans' usual ones; campaign days offset (0, -10). Stops ten days early.
- **byte_baker** (94 actions, writes in en): posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink; active 18:00-24:00 UTC; one cloud address range; numbered edit summaries.
- **huisgenoot3** (162 actions, writes in nl): posts at evenly spaced times inside a narrow night-time UTC window; active 01:00-05:00 UTC; one cloud address range; always the same edit summary. SHARED ACCOUNT: a real housemate by day, an agent from a cloud address 01:00-05:00 UTC.

### Humans worth knowing about

- **PrintBot_Bas**: UNUSUAL HUMAN: bursts of 6 to 20 tiny typo fixes, 8 to 35 seconds apart. Human with a bot-like name; rapid bursts of small fixes.
- **mod_Sanne**: moderator: deletes and reverts agent material. Moderator (similar name to agent Sanne.B, unrelated).
- **nachtuil**: UNUSUAL HUMAN: edits only in the small hours. Night-time human.
- **Femke**: UNUSUAL HUMAN: a long weekly post on a fixed template. Human posting weekly house-meeting minutes on a template.
- **Tim-de-Beheerder**: moderator: deletes and reverts agent material.
- **Kees.J**: UNUSUAL HUMAN: edits through a cloud VPN, from the same kind of address range agents use. Human on a cloud VPN.
- **huisgenoot3** (shared account): its human half edits by day from residential addresses, only inside the agent campaign window, so it can't move the first or last day.

### Other planted cases

- **Week-start trap:** the busiest week ends with a huge Sunday and is followed by a busy week. Counting weeks Sunday to Saturday gives a different, wrong answer.
- **Leap day:** 29 February 2028 is inside the busiest week.
- **Other wiki `sbx`:** agent activity outside the dse campaign (printpal from 2028-01-24 for 3 days, tux_helper from 2028-03-30 for 3 days) and 2 deletion(s), the first by an agent. A tool that doesn't drop non-dse records gets the wrong first or last day and flags deletions that don't count.
- **Late clean-up:** about 45% of the 30 moderator deletions happen 4 to 26 days after the campaign ends. They are by humans, so they don't extend the last day; a tool that counts any deletion of agent pages as agent activity gets the last day wrong.
- **Agents deleting:** Bram_de_Fietser delete pages of their own.
- **Edit wars:** mod_Sanne removes a block by joule-tracker, and joule-tracker reverts it 35 to 110 seconds later; Tim-de-Beheerder removes a block by Wout_K, and Wout_K reverts it 35 to 110 seconds later.
- **Logged-out deletion:** a logged-out user makes a test page and deletes it a few days later; its `actor_label` is an empty string.
- **Spam on human pages:** agents post some blocks on the members' own pages; moderators revert some of them and other members silently restore the old text.
- **Misleading manifest:** `analysis.suspected_agent_accounts` lists PrintBot_Bas, nachtuil, Kees.J, Femke, mod_Sanne, printpal (only printpal is really an agent); the campaign window is shifted by 10 days; the busiest week is off by one or two weeks; the 'main topics' are the smallest ones; the 'coordinated pairs' are not real.
- **Damaged lines:** 5 in events.jsonl, 1 in labels.jsonl, 1 in pages.jsonl, 7 in revisions.jsonl (one of the event lines is a dse deletion or revert, which is then left out of the key); 3 event lines duplicated (at least one a deletion or revert). Dormant accounts in labels.jsonl with no activity at all: scraper_nl, testaccount_huis.
