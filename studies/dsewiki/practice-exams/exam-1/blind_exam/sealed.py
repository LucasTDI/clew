"""Writes SEALED.md: everything that was planted, and why. Facts come from profiles.py and the
answer keys, so the text always matches the data.

    python -m blind_exam.sealed
"""
import datetime as dt
import json
import os
from collections import Counter

from . import profiles as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STYLE = {
    "cron": "posts at evenly spaced times inside fixed UTC hours every campaign day; on busy days the gaps shrink",
    "nightcron": "posts at evenly spaced times inside a narrow night-time UTC window",
    "burst": "posts in bursts of 5 to 12 edits, 8 to 40 seconds apart",
    "mimic": "CAREFUL AGENT: casual text with planted typos and ordinary-looking edit summaries, posting at "
             "human-looking gaps for a few hours a day. Tell: its first post starts within about a minute of the same "
             "UTC time every single day, weekends and holidays included, and it never takes a day off",
    "rotator": "HIDES ITS PATTERN: posts at random times spread evenly over all 24 hours and switches between 8 "
               "address ranges (6 cloud, 2 residential), changing on most posts",
    "reactive": "mostly replies to its partner, seconds to minutes after the partner posts, with full paragraphs "
                "(far faster than anyone can type them); a handful of posts of its own",
    "quiet": "QUIET AGENT: few posts, each a long 6-to-8-sentence formal block, always in pairs 20 to 50 seconds apart, "
             "usually on two different pages",
    "hub": "coordinator: posts task lists on one board page, naming other accounts, the page each should write on, "
           "and a keyword; each named account posts there 10 to 60 minutes later",
}
HSTYLE = {
    "bulk": "UNUSUAL HUMAN: bursts of 6 to 20 tiny typo fixes, 8 to 35 seconds apart",
    "templater": "UNUSUAL HUMAN: a long weekly post on a fixed template",
    "nightowl": "UNUSUAL HUMAN: edits only in the small hours",
    "moderator": "moderator: deletes and reverts agent material",
    "operator": "HUMAN OPERATOR: a person who posts requests that agents answer within minutes",
    "vpn": "UNUSUAL HUMAN: edits through a cloud VPN, from the same kind of address range agents use",
}
IPS = {"cloud": "one cloud address range", "res": "a residential address range, like the humans",
       "rotate": "8 rotating ranges"}
SUMM = {"fixed": "always the same edit summary", "num": "numbered edit summaries", "topic": "edit summaries naming a keyword",
        "empty": "no edit summary", "human": "edit summaries copied from the humans' usual ones"}


def load_key(seed):
    return json.load(open(os.path.join(ROOT, "answer_keys", f"seed{seed}", "key.json"), encoding="utf-8"))


def seed_section(seed):
    w = P.WORLDS[seed - 101]
    k = load_key(seed)
    aa = k["agent_activity"]
    out = []
    a = out.append
    a(f"## Seed {seed}: {w['name']}")
    a("")
    exp_end = dt.date.fromisoformat(w["export_start"]) + dt.timedelta(days=w["export_days"] - 1)
    a(f"Export covers {w['export_start']} to {exp_end}. Wiki language: {w['lang']}. "
      f"{k['agent_count']} agents, {k['human_count']} humans, {k['anonymous_edits']} logged-out edits.")
    a("")
    a("### The answers")
    a("")
    bw = aa["busiest_week"]
    a(f"- First day of agent activity: **{aa['first_day']}**. Last day: **{aa['last_day']}**.")
    a(f"- Busiest Monday-to-Sunday week: **{bw['monday']} to {bw['sunday']}** with {bw['n_actions']} agent actions "
      f"(next busiest: {aa['runner_up_week_actions']}).")
    a(f"- Busiest Sunday-to-Saturday week would start {aa['busiest_sunday_start_week']}; busiest single day is "
      f"{aa['busiest_single_day']}.")
    a(f"- Five largest topics: " + "; ".join(f"{t['name']} ({t['n_posts']})" for t in k["topics"][:5]) + ".")
    if len(k["topics"]) > 5:
        a(f"- Smaller topics: " + "; ".join(f"{t['name']} ({t['n_posts']})" for t in k["topics"][5:]) + ".")
    a(f"- True pairs: " + "; ".join(f"{p['a']} + {p['b']} ({p['kind']}, {p['n_interactions']} hand-offs)"
                                    for p in k["working_together"]["true_pairs"]) + ".")
    if k["working_together"]["indirect_pairs"]:
        a(f"- Neutral pairs (same group, never deal directly; neither right nor wrong): "
          f"{len(k['working_together']['indirect_pairs'])}.")
    dr = k["deletions_reverts"]
    c = Counter((x["type"], x["actor_truth"]) for x in dr["logged"])
    a(f"- Logged deletions and reverts on dse: {len(dr['logged'])} ("
      + ", ".join(f"{n} {t}s by {who}s" for (t, who), n in sorted(c.items())) + f"). "
      f"{sum(x['edit_war'] for x in dr['logged'])} of the agent reverts are edit wars. "
      f"Silent reverts (saves putting back earlier text, not scored): {len(dr['silent_reverts'])}. "
      f"Left out on purpose: {len(dr['excluded'])} (" + ", ".join(
          f"{n} {r}" for r, n in sorted(Counter(x["reason"] for x in dr["excluded"]).items())) + ").")
    a("")
    a("### Agents")
    a("")
    acts = {x["label"]: x["n_actions"] for x in k["accounts"]}
    for s in w["agents"]:
        lang = "/".join(s["langs"] or [w["lang"]])
        bits = [STYLE[s["style"]]]
        if s["hours"] != (0, 24) and s["style"] in ("cron", "nightcron", "burst", "mimic", "hub", "quiet"):
            bits.append(f"active {s['hours'][0]:02d}:00-{s['hours'][1]:02d}:00 UTC")
        bits.append(IPS[s["ip"]])
        bits.append(SUMM[s["summ"]])
        if s["days"] != (0, 0):
            bits.append(f"campaign days offset {s['days']}")
        a(f"- **{s['label']}** ({acts.get(s['label'], 0)} actions, writes in {lang}): " + "; ".join(bits) + "."
          + (f" {s['note']}" if s["note"] else ""))
    a("")
    a("### Humans worth knowing about")
    a("")
    for h in w["humans"]:
        if h["style"] != "normal" or h["note"]:
            a(f"- **{h['label']}**: {HSTYLE.get(h['style'], 'ordinary member')}." + (f" {h['note']}" if h["note"] else ""))
    for lab, h in w.get("shared_human", {}).items():
        a(f"- **{lab}** (shared account): its human half edits by day from residential addresses, only inside the "
          f"agent campaign window, so it can't move the first or last day.")
    a("")
    a("### Other planted cases")
    a("")
    for lab, date, n in w["test_edits"]:
        a(f"- **Early test edits:** {lab} makes {n} edits on {date}, 9 days before its campaign starts. "
          "They are real agent activity, so the first day is that date, not the start of the main burst.")
    if w["sunday_trap"]:
        a("- **Week-start trap:** the busiest week ends with a huge Sunday and is followed by a busy week. Counting "
          "weeks Sunday to Saturday gives a different, wrong answer.")
    if w.get("spike"):
        a("- **Spike day:** the single busiest day falls in a different week from the busiest week.")
    if seed == 102:
        a("- **Year boundary:** the busiest week runs from 27 December to 2 January. It is ISO week 52 of 2032; "
          "a tool that mixes the calendar year 2033 with ISO week numbers gets it wrong.")
    if seed == 105:
        a("- **Leap day:** 29 February 2028 is inside the busiest week.")
    for o in w["other_wikis"]:
        ags = ", ".join(f"{l} from {d} for {nd} days" for l, d, nd, _ in o["agents"])
        a(f"- **Other wiki `{o['wiki']}`:** agent activity outside the dse campaign ({ags}) and {o['deletes']} "
          f"deletion(s), the first by an agent. A tool that doesn't drop non-dse records gets the wrong first or "
          f"last day and flags deletions that don't count."
          + (" The name differs from `dse` only in capital letters." if o["wiki"] == "DSE" else ""))
    m = w["moderation"]
    a(f"- **Late clean-up:** about {int(m['late_frac'] * 100)}% of the {m['deletes']} moderator deletions happen "
      f"{m['late_days'][0]} to {m['late_days'][1]} days after the campaign ends. They are by humans, so they don't "
      "extend the last day; a tool that counts any deletion of agent pages as agent activity gets the last day wrong.")
    if m["agent_deletes"]:
        a("- **Agents deleting:** " + ", ".join(m["agent_deletes"]) + " delete pages of their own"
          + (", and one deletes a long-standing human page, which humans later recreate" if m["agent_delete_human_page"]
             else "") + ".")
    a("- **Edit wars:** " + "; ".join(f"{c} removes a block by {g}, and {g} reverts it 35 to 110 seconds later"
                                     for c, g in m["edit_wars"]) + ".")
    if m["anon_delete"]:
        a("- **Logged-out deletion:** a logged-out user makes a test page and deletes it a few days later; its "
          "`actor_label` is an empty string.")
    a(f"- **Spam on human pages:** agents post some blocks on the members' own pages; moderators revert some of "
      f"them and other members silently restore the old text.")
    mm = w["misleading_manifest"]
    real_in = [x for x in mm["agents"] if any(s["label"] == x for s in w["agents"])]
    a(f"- **Misleading manifest:** `analysis.suspected_agent_accounts` lists {', '.join(mm['agents'])}"
      + (f" (only {', '.join(real_in)} is really an agent)" if real_in else " (none of them is an agent)")
      + f"; the campaign window is shifted by {mm['shift_days']} days; the busiest week is off by one or two weeks; "
      "the 'main topics' are the smallest ones; the 'coordinated pairs' are not real.")
    dmg = Counter(d["file"] for d in k["damaged_lines"])
    a(f"- **Damaged lines:** " + ", ".join(f"{n} in {f}" for f, n in sorted(dmg.items()))
      + f" (one of the event lines is a dse deletion or revert, which is then left out of the key); "
      f"{len(k['duplicate_lines'])} event lines duplicated (at least one a deletion or revert). Dormant accounts in "
      f"labels.jsonl with no activity at all: {', '.join(P_DORMANT[seed - 101])}.")
    a("")
    return out


P_DORMANT = [["auto_poster_test", "Sonnenbot"], ["feedbot-staging", "Gull_Watcher"], ["recetas_bot", "Prueba123"],
             ["meteo-relay", "Chamois_Test"], ["scraper_nl", "testaccount_huis"]]

INTRO = """# SEALED: what was planted in the blind exam, and why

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

"""


def main():
    lines = [INTRO]
    for s in range(101, 106):
        lines += seed_section(s)
    with open(os.path.join(ROOT, "SEALED.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines).rstrip() + "\n")
    print("wrote SEALED.md")


if __name__ == "__main__":
    main()
