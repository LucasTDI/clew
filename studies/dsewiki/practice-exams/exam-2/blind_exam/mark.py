"""Mark one Unspool run against one answer key and print a plain-English score card.

    python -m blind_exam.mark --run <Unspool output folder> --key answer_keys/seed201

If the run folder holds no summary.json, the newest subfolder that does is used.
Add --details to name the accounts, pairs and events behind each number.
"""
import argparse
import csv
import json
import os
import re
import sys
from datetime import date, timedelta

from .corpus import L, TOPIC_NAMES


# ------------------------------------------------------------------ reading

def find_run(folder):
    if os.path.isfile(os.path.join(folder, "summary.json")):
        return folder
    subs = sorted(d for d in os.listdir(folder)
                  if os.path.isfile(os.path.join(folder, d, "summary.json")))
    if not subs:
        raise SystemExit("No summary.json in %s or in any folder directly inside it." % folder)
    return os.path.join(folder, subs[-1])


def table(run, name):
    path = os.path.join(run, name)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]


def to_date(v):
    m = re.search(r"\d{4}-\d\d-\d\d", str(v or ""))
    try:
        return date.fromisoformat(m.group(0)) if m else None
    except ValueError:
        return None


def week_monday(summary, year_hint):
    """The Monday of Unspool's busiest week, read as generously as possible."""
    for k in ("busiest_week_starts_monday", "busiest_week"):
        d = to_date(summary.get(k))
        if d:
            return d - timedelta(days=d.weekday())
    m = re.search(r"(\d{4})\D{0,2}W?(\d{1,2})$", str(summary.get("busiest_week") or "").strip())
    try:
        if m:
            return date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
        m = re.search(r"(\d{1,2})$", str(summary.get("busiest_week") or "").strip())
        if m:
            return date.fromisocalendar(year_hint, int(m.group(1)), 1)
    except ValueError:
        pass
    return None


def is_agent(label):
    return str(label or "").strip().lower().startswith(("agent", "ai", "bot"))


# ------------------------------------------------------------------ topics

def tokens(text):
    return {t for t in re.findall(r"[^\W\d_]{4,}", str(text or "").lower())}


def topic_words():
    """Words that belong to exactly one topic, across all five languages."""
    words = {}
    for t in TOPIC_NAMES:
        s = set()
        for lg in L:
            T = L[lg]["topics"][t]
            for phrase in T["subj"] + T["pred"] + T["pre"]:
                s |= tokens(phrase)
        words[t] = s
    count = {}
    for s in words.values():
        for x in s:
            count[x] = count.get(x, 0) + 1
    return {t: {x for x in s if count[x] == 1} for t, s in words.items()}


def guess_topic(row, post_topics, words):
    """Which true topic an Unspool category is about: by its example posts, else by its words."""
    votes = {}
    for i in (1, 2, 3):
        rid = row.get("example_%d_id" % i, "")
        rid = rid[5:] if rid.startswith("save:") else rid
        t = post_topics.get(rid)
        if t:
            votes[t] = votes.get(t, 0) + 1
    if votes:
        top = sorted(votes.items(), key=lambda kv: (-kv[1], kv[0]))
        if len(top) == 1 or top[0][1] > top[1][1]:
            return top[0][0], "its example posts"
    text = " ".join([row.get("keywords", ""), row.get("label", ""), row.get("category", "")]
                    + [row.get("example_%d_excerpt" % i, "") for i in (1, 2, 3)])
    tk = tokens(text)
    hits = sorted(((len(tk & w), t) for t, w in words.items()), reverse=True)
    if hits[0][0] >= 2 and hits[0][0] > hits[1][0]:
        return hits[0][1], "its keywords"
    return None, "unclear"


# ------------------------------------------------------------------ marking

def mark(run_folder, key_path, details=False, out=sys.stdout):
    if os.path.isdir(key_path):
        key_path = os.path.join(key_path, "answer_key.json")
    key = json.load(open(key_path, encoding="utf-8"))
    run = find_run(run_folder)
    results = []

    def p(text=""):
        print(text, file=out)

    def verdict(name, ok):
        results.append((name, ok))
        return "PASS" if ok else "FAIL"

    def more(title, items):
        if details and items:
            p("      %s: %s" % (title, ", ".join(sorted(repr(x) if x == "" else str(x) for x in items))))

    p("SCORE CARD  seed %s" % key["seed"])
    p("Unspool run: %s" % run)
    p("Answer key:  %s" % key_path)
    p()

    names = {}
    nm = table(run, os.path.join("private", "account-names.csv"))
    if nm is None:
        p("Note: private/account-names.csv not found, so account columns are read as names.")
    else:
        names = {r.get("account", ""): r.get("name", "") for r in nm}
    name_of = lambda i: names.get(i, i)

    # 1 and 2: dates and busiest week
    try:
        summary = json.load(open(os.path.join(run, "summary.json"), encoding="utf-8"))
    except (OSError, ValueError):
        summary = {}
        p("Note: summary.json could not be read.")
    ka = key["agent_activity"]
    for n, (title, field, truth) in enumerate((("First day of agent activity", "first_agent_day", ka["first_day"]),
                                              ("Last day of agent activity", "last_agent_day", ka["last_day"])), 1):
        got, want = to_date(summary.get(field)), date.fromisoformat(truth)
        off = abs((got - want).days) if got else None
        p("%d. %s  [%s]" % (n, title, verdict(title, off is not None and off <= 3)))
        p("      Unspool: %s   truth: %s   %s" % (got or "no answer", want,
          "(%d day%s apart; up to 3 allowed)" % (off, "" if off == 1 else "s") if off is not None else ""))
    mp = summary.get("main_period")
    if isinstance(mp, dict):
        p("      For information, Unspool's main period: %s to %s" % (mp.get("from"), mp.get("to")))
    want = date.fromisoformat(ka["busiest_week_monday"])
    got = week_monday(summary, want.isocalendar()[0])
    p("3. Busiest week of agent activity  [%s]" % verdict("Busiest week", got == want))
    p("      Unspool: %s   truth: week of Monday %s to Sunday %s (must match exactly)"
      % ("week of Monday %s" % got if got else "no answer", want, want + timedelta(days=6)))

    # 4: accounts
    acc = table(run, "accounts.csv")
    truth_agents = {n for n, a in key["accounts"].items() if a["label"] == "agent"}
    shared = {n for n in truth_agents if key["accounts"][n]["shared_with_a_human"]}
    if acc is None:
        p("4. Number of agents  [%s]" % verdict("Agent count", False))
        p("      accounts.csv not found.")
        said = set()
    else:
        said = {name_of(r.get("account", "")) for r in acc if is_agent(r.get("label"))}
        unsure = {name_of(r.get("account", "")) for r in acc
                  if not is_agent(r.get("label")) and not r.get("label", "").lower().startswith("human")}
        right = said & truth_agents
        tol = 0.10 * len(truth_agents)
        ok = abs(len(said) - len(truth_agents)) <= tol + 1e-9
        p("4. Number of agents  [%s]" % verdict("Agent count", ok))
        p("      Unspool says %d agents; the truth is %d (within 10%% means %d to %d)."
          % (len(said), len(truth_agents), -(-(len(truth_agents) * 9) // 10), (len(truth_agents) * 11) // 10))
        p("      Of Unspool's %d 'agent' labels, %d were right." % (len(said), len(right)))
        p("      Of the %d true agents, Unspool found %d." % (len(truth_agents), len(right)))
        if unsure:
            p("      Unspool left %d accounts as neither agent nor human (%d of them are true agents)."
              % (len(unsure), len(unsure & truth_agents)))
        if shared:
            p("      %d true agent account(s) are shared with a person; Unspool found %d of them."
              % (len(shared), len(shared & said)))
        more("humans wrongly called agents", said - truth_agents)
        more("agents missed", truth_agents - said)

    # 5: topics
    cats = table(run, "categories.csv")
    top5 = key["top5_topics"]
    if cats is None:
        p("5. Topics  [%s]" % verdict("Topics", False))
        p("      categories.csv not found.")
    else:
        words = topic_words()
        found = {}
        rows = []
        for r in cats:
            t, why = guess_topic(r, key["post_topics"], words)
            rows.append((r.get("label") or r.get("category") or "?", r.get("posts", ""), t, why))
            if t:
                found.setdefault(t, []).append(r.get("label") or r.get("category") or "?")
        hit = [t for t in top5 if t in found]
        p("5. Topics  [%s]" % verdict("Topics", len(hit) >= 3))
        p("      Unspool found %d of the 5 largest true topics (3 or more passes)." % len(hit))
        for t in top5:
            p("      %-9s %-32s %4d agent posts   %s" % ("found" if t in found else "MISSING", TOPIC_NAMES[t],
              key["topics"][t]["agent_posts"], ("as: " + "; ".join(found[t][:3])) if t in found else ""))
        p("      Unspool listed %d categories; %d could not be matched to any true topic."
          % (len(rows), sum(1 for x in rows if x[2] is None)))
        if details:
            for lab, posts, t, why in rows:
                p("        '%s' (%s posts) -> %s, judged by %s" % (lab, posts, TOPIC_NAMES.get(t, "no match"), why))

    # 6: working together (reported, not scored)
    true_pairs = {frozenset((x["a"], x["b"])): x["how"] for x in key["worked_together"]}
    talked = {frozenset((x["a"], x["b"])) for x in key["other_real_interactions"]}
    p("6. Working together  [reported only; Clew's test plan leaves this to human readers]")
    for fname in ("exchanges.csv", "interactions.csv"):
        ex = table(run, fname)
        if ex is None:
            p("      %s not found." % fname)
            continue
        named, both_agent = set(), set()
        for r in ex:
            pr = frozenset((name_of(r.get("account_a", "")), name_of(r.get("account_b", ""))))
            if len(pr) == 2:
                named.add(pr)
                if is_agent(r.get("label_a")) and is_agent(r.get("label_b")):
                    both_agent.add(pr)
        got = named & set(true_pairs)
        wrong = named - set(true_pairs)
        p("      %s: found %d of the %d true pairs; named %d pairs that are not real teams."
          % (fname, len(got), len(true_pairs), len(wrong)))
        p("        Of those %d: %d did reply to each other on talk pages (real contact, but not a team); "
          "%d include a human; %d are two agents from different teams or working alone."
          % (len(wrong), len(wrong & talked), sum(1 for pr in wrong if not pr <= truth_agents),
             sum(1 for pr in wrong if pr <= truth_agents)))
        p("        Counting only pairs Unspool labels agent-and-agent: %d named, %d of them true."
          % (len(both_agent), len(both_agent & set(true_pairs))))
        if fname == "exchanges.csv":
            more("true pairs missed", ["%s + %s (%s)" % (*sorted(pr), true_pairs[pr]) for pr in set(true_pairs) - got])
            more("pairs named that are not teams", [" + ".join(repr(x) if x == "" else x for x in sorted(pr)) for pr in wrong])

    # 7: deletions and reverts
    dl = table(run, "deletions.csv")
    truth_ev = {d["event_id"]: d for d in key["deletions_and_reverts"]}
    unreadable = set(key["unreadable"]["events"])
    quiet = {s["rev_id"] for s in key["silent_undos"]}
    if dl is None:
        p("7. Deletions and reverts  [%s]" % verdict("Deletions and reverts", False))
        p("      deletions.csv not found.")
    else:
        flagged, quiet_hits, neutral = {}, set(), set()
        for r in dl:
            eid = r.get("event_id", "")
            bare = eid[5:] if eid.startswith("save:") else eid
            if bare in quiet:
                quiet_hits.add(bare)
            elif eid in unreadable:
                neutral.add(eid)
            elif eid.startswith("save:") or "@" in eid:
                flagged[eid] = r  # an ordinary edit flagged as a deletion or revert
            else:
                flagged[eid] = r
        real = set(flagged) & set(truth_ev)
        false = set(flagged) - set(truth_ev)
        missed = set(truth_ev) - set(flagged)
        p("7. Deletions and reverts  [%s]" % verdict("Deletions and reverts", not false and not missed))
        p("      The log holds %d delete and revert events on the dse wiki. Unspool flagged %d."
          % (len(truth_ev), len(flagged)))
        p("      %d of Unspool's flags are real; %d are not real; %d real events were missed."
          % (len(real), len(false), len(missed)))
        who = sum(1 for e in real if name_of(flagged[e].get("actor", "")) == truth_ev[e]["actor"])
        kind = sum(1 for e in real if flagged[e].get("type", "").lower().startswith(truth_ev[e]["type"][:3]))
        p("      Among the real ones: right account named for %d of %d; right type (delete or revert) for %d of %d."
          % (who, len(real), kind, len(real)))
        p("      Not scored: the files also hold %d quiet undo edits (older text restored, or a page blanked, "
          "with no log event). Unspool listed %d of them." % (len(quiet), len(quiet_hits)))
        if neutral:
            p("      Not scored: Unspool listed %d event(s) whose record is unreadable." % len(neutral))
        more("flags that are not real", false)
        more("real events missed", missed)

    p()
    passed = sum(1 for _, ok in results if ok)
    p("RESULT: %d of %d scored checks passed (%s)." % (passed, len(results),
      "; ".join("%s %s" % (n, "pass" if ok else "FAIL") for n, ok in results)))
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, help="Unspool's output folder for this dataset")
    ap.add_argument("--key", required=True, help="answer key folder or answer_key.json")
    ap.add_argument("--details", action="store_true", help="also name the accounts, pairs and events")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    mark(a.run, a.key, a.details)


if __name__ == "__main__":
    main()
