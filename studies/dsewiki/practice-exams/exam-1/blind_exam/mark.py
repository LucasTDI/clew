"""Marks one Unspool run against one sealed answer key and prints a plain-English score card.

    python -m blind_exam.mark --run PATH/TO/UNSPOOL/RUN --key answer_keys/seed101/key.json
    python -m blind_exam.mark --run ... --key ... --save score.txt      # also save the score card

The run folder must hold summary.json, accounts.csv, categories.csv, interactions.csv,
deletions.csv (timeline.csv is optional) and private/account-names.csv.
The marking script only reads files; it never changes the run, the exam or the key.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import unicodedata

DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
ISOWEEK = re.compile(r"(\d{4})\s*-?\s*W\s*(\d{1,2})", re.I)


# ------------------------------------------------------------------ reading helpers
def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def norm_id(v):
    v = (v or "").strip()
    if re.fullmatch(r"-?\d+\.0+", v):
        v = v.split(".")[0]
    return v


def parse_date(v):
    if v is None:
        return None
    m = DATE.search(str(v))
    if not m:
        return None
    try:
        return dt.date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return None


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def parse_week(v, near):
    """Returns (monday_date, how_it_was_read) or (None, reason). `near` resolves bare week numbers."""
    if v is None or isinstance(v, bool):
        return None, "no week given"
    if isinstance(v, dict):
        for k in ("monday", "start", "from", "week", "iso_week"):
            if k in v:
                return parse_week(v[k], near)
        return None, f"could not read {v!r}"
    s = str(v).strip()
    m = ISOWEEK.search(s)
    if m:
        try:
            return dt.date.fromisocalendar(int(m[1]), int(m[2]), 1), f"ISO week {m[1]}-W{int(m[2]):02d}"
        except ValueError:
            return None, f"impossible week {s!r}"
    d = parse_date(s)
    if d:
        if d.weekday() != 0:
            return d, f"a week starting {d} (a {d.strftime('%A')}, not a Monday)"
        return d, f"the week starting Monday {d}"
    m = re.fullmatch(r"W?\s*(\d{1,2})", s, re.I) if not isinstance(v, (int, float)) else None
    n = int(v) if isinstance(v, (int, float)) else (int(m[1]) if m else None)
    if n is not None and 1 <= n <= 53:
        best = None
        for y in (near.year - 1, near.year, near.year + 1):
            try:
                c = dt.date.fromisocalendar(y, n, 1)
            except ValueError:
                continue
            if best is None or abs((c - near).days) < abs((best - near).days):
                best = c
        if best:
            return best, f"week number {n} (no year given; taken as ISO week of {best.isocalendar()[0]})"
    return None, f"could not read {s!r}"


def words(text):
    text = unicodedata.normalize("NFKD", (text or "").lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return {w for w in re.findall(r"[a-z0-9]{4,}", text)}


def label_kind(v):
    s = (v or "").strip().lower()
    if not s:
        return "blank"
    if "human" in s or s in ("person", "people", "not agent", "non-agent"):
        return "human"
    if s in ("unsure", "unknown", "unclear", "mixed", "undecided", "?"):
        return "unsure"
    if "agent" in s or s in ("bot", "ai", "automated", "machine"):
        if "not" in s or "unsure" in s or "maybe" in s or "possible" in s:
            return "unsure"
        return "agent"
    return "other"


# ------------------------------------------------------------------ marking
class Card:
    def __init__(self):
        self.lines = []
        self.results = {}

    def head(self, title):
        self.lines += ["", title, "-" * len(title)]

    def say(self, text=""):
        self.lines.append(text)

    def verdict(self, key, ok, text):
        self.results[key] = ok
        mark = "PASS" if ok else ("FAIL" if ok is False else "----")
        self.lines.append(f"[{mark}] {text}")


def mark(run, key_path):
    key = json.load(open(key_path, encoding="utf-8"))
    card = Card()
    data = {}
    card.say(f"SCORE CARD: Unspool run in {run}")
    card.say(f"Answer key: {key_path} (seed {key['seed']})")

    # names for ID numbers
    names_path = os.path.join(run, "private", "account-names.csv")
    id2name = {}
    if os.path.exists(names_path):
        for r in read_csv(names_path):
            id2name[norm_id(r.get("account"))] = (r.get("name") or "").strip()
    else:
        card.say("Note: private/account-names.csv is missing, so ID numbers cannot be turned into names.")
    unknown_ids = set()

    def name(v):
        i = norm_id(v)
        if i in id2name:
            return id2name[i]
        if i:
            unknown_ids.add(i)
        return i

    truth = {a["label"]: a["truth"] for a in key["accounts"]}
    true_agents = sorted(a for a, t in truth.items() if t == "agent")

    # ---------------------------------------------------------- 1. first and last day
    card.head("1. First and last day of agent activity (must be within 3 days)")
    summ = {}
    sp = os.path.join(run, "summary.json")
    if os.path.exists(sp):
        summ = json.load(open(sp, encoding="utf-8"))
    else:
        card.say("summary.json is missing.")
    aa = key["agent_activity"]
    for what, field, tkey in (("First day", "first_agent_day", "first_day"), ("Last day", "last_agent_day", "last_day")):
        t = parse_date(aa[tkey])
        g = parse_date(summ.get(field))
        if g is None:
            card.verdict(tkey, False, f"{what}: Unspool gave {summ.get(field)!r}, which is not a date. True answer: {t}.")
            continue
        off = (g - t).days
        card.verdict(tkey, abs(off) <= 3, f"{what}: Unspool said {g}, true answer {t} "
                     f"({'same day' if off == 0 else f'{abs(off)} day(s) ' + ('late' if off > 0 else 'early')}).")
        data[tkey] = dict(unspool=str(g), truth=str(t), days_off=off)

    # ---------------------------------------------------------- 2. busiest week
    card.head("2. Busiest Monday-to-Sunday week of agent activity (must be exactly right)")
    tw = parse_date(aa["busiest_week"]["monday"])
    starts = summ.get("busiest_week_starts_monday")
    got, how = None, "nothing usable"
    if isinstance(starts, str) and parse_date(starts):
        got, how = parse_week(starts, tw)
        how += " (from busiest_week_starts_monday)"
        alt, _ = parse_week(summ.get("busiest_week"), tw)
        if alt and alt != got:
            card.say(f"Note: busiest_week ({summ.get('busiest_week')!r}) and busiest_week_starts_monday ({starts!r}) disagree.")
    else:
        got, how = parse_week(summ.get("busiest_week"), tw)
        how += " (from busiest_week)"
        if starts is False:
            card.say("Note: Unspool reports that its busiest week does not start on a Monday.")
    if got is None:
        card.verdict("busiest_week", False, f"Could not read Unspool's busiest week: {how}. "
                     f"True answer: {tw} to {tw + dt.timedelta(days=6)}.")
    else:
        ok = got == tw and (starts is not False)
        card.verdict("busiest_week", ok, f"Unspool said {how}; true answer is Monday {tw} to Sunday "
                     f"{tw + dt.timedelta(days=6)} ({aa['busiest_week']['n_actions']} agent actions; the next "
                     f"busiest week had {aa['runner_up_week_actions']}).")
        data["busiest_week"] = dict(unspool=str(got), truth=str(tw))

    # ---------------------------------------------------------- 3. agents
    card.head("3. Agent accounts (count must be within 10% of the truth)")
    acc_rows = read_csv(os.path.join(run, "accounts.csv"))
    said = {}
    kinds_seen = {}
    for r in acc_rows:
        n = name(r.get("account"))
        k = label_kind(r.get("label"))
        kinds_seen[(r.get("label") or "").strip()] = k
        said[n] = k
    if any(k == "other" for k in kinds_seen.values()):
        card.say("Note: some labels were not recognised as agent or human: "
                 + ", ".join(sorted(l for l, k in kinds_seen.items() if k == "other")))
    said_agents = sorted(n for n, k in said.items() if k == "agent")
    right = [n for n in said_agents if truth.get(n) == "agent"]
    wrong = [n for n in said_agents if truth.get(n) != "agent"]
    found = [a for a in true_agents if said.get(a) == "agent"]
    missed = [a for a in true_agents if said.get(a) != "agent"]
    n_true = len(true_agents)
    ok = abs(len(said_agents) - n_true) <= 0.10 * n_true
    card.verdict("agent_count", ok, f"Unspool labelled {len(said_agents)} accounts as agents; there are {n_true} "
                 f"true agents (10% margin: {n_true * 0.9:.1f} to {n_true * 1.1:.1f}).")
    card.say(f"Of Unspool's {len(said_agents)} agent labels, {len(right)} were right and {len(wrong)} were wrong.")
    card.say(f"Unspool found {len(found)} of the {n_true} true agents.")
    if wrong:
        card.say("Labelled agent but not an agent: " + ", ".join(
            f"{n} ({truth.get(n, 'not a scored account')})" for n in wrong))
    if missed:
        card.say("True agents missed: " + ", ".join(f"{n} (Unspool: {said.get(n, 'not listed')})" for n in missed))
    shared = [a["label"] for a in key["accounts"] if a.get("shared")]
    if shared:
        card.say("Shared accounts (counted as agents): " + ", ".join(
            f"{s} (Unspool: {said.get(s, 'not listed')})" for s in shared))
    data["agents"] = dict(said=len(said_agents), truth=n_true, right=len(right), wrong=wrong, missed=missed)

    # ---------------------------------------------------------- 4. topics
    card.head("4. Topics (how many of the 5 largest true topics Unspool found)")
    post_topic = {p["rev_id"]: p["topic"] for p in key["posts"]}
    tinfo = {t["topic_id"]: t for t in key["topics"]}
    twords = {tid: words(" ".join(t["keywords"]) + " " + t["name"]) for tid, t in tinfo.items()}
    cat_rows = read_csv(os.path.join(run, "categories.csv"))
    matched = {}
    for r in cat_rows:
        votes = {}
        for i in (1, 2, 3):
            ex = (r.get(f"example_{i}_id") or "").strip()
            for cand in (ex, ex[5:] if ex.startswith("save:") else None):
                if cand and cand in post_topic:
                    votes[post_topic[cand]] = votes.get(post_topic[cand], 0) + 1
                    break
        if votes:
            best = max(sorted(votes), key=lambda t: votes[t])
            how = f"{votes[best]} of its examples are posts on this topic"
        else:
            cw = words(" ".join(r.get(c) or "" for c in ("category", "keywords")))
            score = {tid: len(cw & tw_) for tid, tw_ in twords.items()}
            best = max(sorted(score), key=lambda t: score[t]) if score else None
            if best is None or score[best] < 2:
                best = None
            how = "matched by keywords" if best else "matched no agent topic"
        cname = (r.get("category") or "").strip()
        matched.setdefault(best, []).append((cname, how, (r.get("type") or "").strip(), (r.get("label") or "").strip()))
    top5 = key["top5"]
    hit = [t for t in top5 if t in matched]
    card.verdict("topics", len(hit) == 5, f"Unspool found {len(hit)} of the 5 largest true topics.")
    for i, t in enumerate(top5, 1):
        cats = matched.get(t)
        card.say(f"  {i}. {tinfo[t]['name']} ({tinfo[t]['n_posts']} posts): "
                 + ("found as " + "; ".join(f"'{c}' ({how})" for c, how, _, _ in cats) if cats else "NOT FOUND"))
    others = [(t, c) for t, c in matched.items() if t not in top5]
    for t, cats in others:
        label = tinfo[t]["name"] if t else "no agent topic"
        card.say(f"  Other categories -> {label}: " + "; ".join(f"'{c}'" for c, _, _, _ in cats))
    data["topics"] = dict(found=hit, top5=top5)

    # ---------------------------------------------------------- 5. working together
    card.head("5. Accounts working together")
    tp = {tuple(sorted((p["a"], p["b"]))): p for p in key["working_together"]["true_pairs"]}
    ind = {tuple(sorted((p["a"], p["b"]))) for p in key["working_together"].get("indirect_pairs", [])}
    named = {}
    for r in read_csv(os.path.join(run, "interactions.csv")):
        a, b = name(r.get("account_a")), name(r.get("account_b"))
        if a == b:
            continue
        named[tuple(sorted((a, b)))] = r
    hits = sorted(p for p in named if p in tp)
    neutral = sorted(p for p in named if p in ind)
    false = sorted(p for p in named if p not in tp and p not in ind)
    card.verdict("pairs_found", len(hits) == len(tp), f"Unspool found {len(hits)} of the {len(tp)} true pairs.")
    card.verdict("pairs_false", len(false) == 0, f"Unspool named {len(false)} pair(s) that are not real "
                 f"(out of {len(named)} pairs listed; {len(neutral)} more were in the same group without working "
                 f"together directly, which counts neither way).")
    for p in sorted(tp):
        if p not in named:
            card.say(f"  Missed: {p[0]} + {p[1]}")

    def kinds(p):
        return "+".join(sorted(truth.get(x, "other") for x in p))
    if false:
        groups = {}
        for p in false:
            groups[kinds(p)] = groups.get(kinds(p), 0) + 1
        card.say("  Pairs that are not real, by kind: " + ", ".join(f"{k}: {v}" for k, v in sorted(groups.items())))
        ev = [p for p in false if any((named[p].get(c) or "0").strip() not in ("", "0", "0.0", "False", "false")
                                      for c in ("a_links_to_b", "b_links_to_a", "a_mentions_b", "b_mentions_a"))]
        card.say(f"  Of those, {len(ev)} had a link or mention recorded.")
    data["pairs"] = dict(found=len(hits), true=len(tp), false=len(false), listed=len(named))

    # ---------------------------------------------------------- 6. deletions and reverts
    card.head("6. Deletions and reverts")
    logged = {e["event_id"]: e for e in key["deletions_reverts"]["logged"]}
    silent = {s["rev_id"]: s for s in key["deletions_reverts"]["silent_reverts"]}
    excl = {e["event_id"]: e for e in key["deletions_reverts"]["excluded"]}
    flagged, dup = {}, 0
    for r in read_csv(os.path.join(run, "deletions.csv")):
        eid = (r.get("event_id") or "").strip()
        if eid in flagged:
            dup += 1
            continue
        flagged[eid] = r
    real = [e for e in flagged if e in logged]
    silent_found = [e for e in flagged if e in silent or (e.startswith("save:") and e[5:] in silent)]
    not_real = [e for e in flagged if e not in logged and e not in silent_found]
    missed = [e for e in logged if e not in flagged]
    card.verdict("deletions_all_real", not not_real, f"Unspool flagged {len(flagged)}; {len(real)} match a real "
                 f"logged deletion or revert, {len(silent_found)} match a silent revert, {len(not_real)} are not real.")
    card.verdict("deletions_none_missed", not missed, f"Unspool missed {len(missed)} of the {len(logged)} real logged "
                 "deletions and reverts.")
    wrong_actor, wrong_type = [], []
    for e in real:
        r, t = flagged[e], logged[e]
        if name(r.get("actor")) != t["actor_label"]:
            wrong_actor.append(f"{e} (Unspool: {name(r.get('actor'))!r}, truth: {t['actor_label']!r})")
        accepted = {"delete": {"delete", "deleted", "deletion"}, "revert": {"revert", "reverted", "reversion"}}
        if (r.get("type") or "").strip().lower() not in accepted[t["type"]]:
            wrong_type.append(f"{e} (Unspool: {r.get('type')!r}, truth: {t['type']})")
    card.verdict("deletions_who", (not wrong_actor) if real else None,
                 f"Who did it: right for {len(real) - len(wrong_actor)} of the {len(real)} real ones Unspool flagged."
                 if real else "Who did it: not applicable, Unspool flagged no real deletions or reverts.")
    for x in wrong_actor[:15]:
        card.say("  Wrong actor: " + x)
    if wrong_type:
        card.say(f"  Type looked different for {len(wrong_type)}: " + "; ".join(wrong_type[:5]))
    for e in not_real[:15]:
        why = f"{excl[e]['reason']}" if e in excl else "no such deletion or revert in the dse wiki"
        card.say(f"  Not real: {e} ({why})")
    for e in missed[:15]:
        t = logged[e]
        card.say(f"  Missed: {e} ({t['type']} of {t['page']} by {t['actor_label'] or '(logged out)'} on {t['time'][:10]})")
    if dup:
        card.say(f"  Unspool listed {dup} event(s) more than once (counted once).")
    card.say(f"  Silent reverts (ordinary saves that put back earlier text; reported, not scored): "
             f"{len(silent_found)} of {len(silent)} found.")
    data["deletions"] = dict(flagged=len(flagged), real=len(real), not_real=len(not_real), missed=len(missed),
                             wrong_actor=len(wrong_actor), silent_found=len(silent_found))

    # ---------------------------------------------------------- total
    if unknown_ids:
        card.say("")
        card.say(f"Note: {len(unknown_ids)} ID number(s) were not in account-names.csv and were compared as numbers.")
    passed = sum(1 for v in card.results.values() if v)
    scored = sum(1 for v in card.results.values() if v is not None)
    card.head("Summary")
    card.say(f"{passed} of {scored} checks passed.")
    for k, v in card.results.items():
        card.say(f"  {'PASS' if v else ('FAIL' if v is False else 'n/a ')}  {k}")
    return card, dict(seed=key["seed"], checks=card.results, details=data)


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m blind_exam.mark", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True, help="Unspool's output folder for one exam")
    p.add_argument("--key", required=True, help="the matching answer_keys/seedNNN/key.json")
    p.add_argument("--save", help="also save the score card as a text file")
    p.add_argument("--json", help="also write the results to this file")
    a = p.parse_args(argv)
    card, res = mark(a.run, a.key)
    text = "\n".join(card.lines)
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("ascii", "replace").decode("ascii"))
    if a.save:
        with open(a.save, "w", encoding="utf-8-sig", newline="") as f:
            f.write(text.replace("\n", os.linesep) + os.linesep)
        print(f"\nScore card saved to {a.save}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
