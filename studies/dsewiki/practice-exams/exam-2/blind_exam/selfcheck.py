"""Check a seed without revealing its answers: prints PASS or FAIL lines only.

    python -m blind_exam.selfcheck --seed 201
"""
import argparse
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timedelta, timezone

from .export import DR_F, LABEL_F, PAGE_F, PROBE_F, REV_F, SAVE_F, export
from .scenarios import build

TIME = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
FILES = ["pages.jsonl", "revisions.jsonl", "events.jsonl", "labels.jsonl", "manifest.json"]


def ptime(s):
    if not isinstance(s, str) or not TIME.match(s):
        return None
    try:
        return int(datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
    except ValueError:
        return None


def read(path):
    good, bad, n = [], 0, 0
    with open(path, encoding="utf-8", newline="") as f:
        for line in f:
            n += 1
            try:
                good.append(json.loads(line))
            except ValueError:
                bad += 1
    return good, bad, n


def digest(folder, names):
    h = hashlib.sha256()
    for nm in names:
        with open(os.path.join(folder, nm), "rb") as f:
            h.update(f.read())
    return h.hexdigest()


def monday(t, shift=0, sunday_start=False):
    d = datetime.fromtimestamp(t + shift, timezone.utc).date()
    return d - timedelta(days=(d.weekday() + 1) % 7 if sunday_start else d.weekday())


def busiest(times, **kw):
    c = {}
    for t in times:
        c[monday(t, **kw)] = c.get(monday(t, **kw), 0) + 1
    return max(sorted(c), key=lambda k: c[k])


def check(seed):
    res = []

    def say(name, ok):
        res.append(ok)
        print("  %s  %s" % ("PASS" if ok else "FAIL", name))

    tmp = tempfile.mkdtemp(prefix="be2check_")
    o1, k1, o2, k2 = [os.path.join(tmp, x) for x in ("a", "ka", "b", "kb")]
    export(build(seed), o1, k1)
    export(build(seed), o2, k2)
    say("same seed gives identical files", digest(o1, FILES) == digest(o2, FILES)
        and digest(k1, ["answer_key.json"]) == digest(k2, ["answer_key.json"]))

    pages, bp, npg = read(os.path.join(o1, "pages.jsonl"))
    revs, br, nrv = read(os.path.join(o1, "revisions.jsonl"))
    evs, be, nev = read(os.path.join(o1, "events.jsonl"))
    labels, bl, nlb = read(os.path.join(o1, "labels.jsonl"))
    man = json.load(open(os.path.join(o1, "manifest.json"), encoding="utf-8"))
    key = json.load(open(os.path.join(k1, "answer_key.json"), encoding="utf-8"))
    raw = b"".join(open(os.path.join(o1, f), "rb").read() for f in FILES)
    say("files are UTF-8 with plain line endings", b"\r" not in raw and raw.decode("utf-8") is not None)

    def fields(recs, want, slack=0):
        return all(list(r) == want or (slack and len(r) == len(want) - 1 and [k for k in want if k in r] == list(r))
                   for r in recs)

    say("pages.jsonl fields match the format sheet", fields(pages, PAGE_F))
    say("revisions.jsonl fields match the format sheet", fields(revs, REV_F, 1))
    say("labels.jsonl fields match the format sheet", fields(labels, LABEL_F))
    by_type = {"save": SAVE_F, "delete": DR_F, "revert": DR_F, "probe": PROBE_F}
    say("events.jsonl fields match the format sheet", all(list(e) == by_type[e["event_type"]] for e in evs))
    c, pc = man["counts"], man["population_counts"]
    say("manifest counts match the files", (c["revisions"]["value"], c["pages"]["value"], c["labels"]["value"])
        == (nrv, npg, nlb) and sum(pc[k]["value"] for k in pc) == nev)
    say("pages sorted by page_key", [p["page_key"] for p in pages] == sorted(p["page_key"] for p in pages))
    rk = [(r["page_key"], r["seq"]) for r in revs]
    say("revisions sorted by page then seq", rk == sorted(rk))
    ek = [(ptime(e["time"]), e["event_id"]) for e in evs if ptime(e["time"]) is not None]
    say("events sorted by time then id", ek == sorted(ek))
    say("labels sorted by label", [x["label"] for x in labels] == sorted(x["label"] for x in labels))
    say("every readable time is in the sheet's format",
        all(TIME.match(r["time"]) for r in revs if ptime(r.get("time")) is not None))

    acc = key["accounts"]
    ok = [r for r in revs if r["wiki"] == "dse" and "label" in r and "body" in r and ptime(r.get("time")) is not None]
    seen, uniq = set(), []
    for r in ok:
        if r["rev_id"] not in seen:
            seen.add(r["rev_id"])
            uniq.append(r)
    by = {}
    for r in uniq:
        by.setdefault(r["label"], []).append(r)
    for lb in by:
        by[lb].sort(key=lambda r: ptime(r["time"]))
    probes = {}
    for e in evs:
        if e["event_type"] == "probe":
            probes.setdefault(e["ip16"], []).append(ptime(e["time"]))
    prevbody = {}
    for r in sorted(uniq, key=lambda r: (r["page_key"], r["seq"])):
        prevbody[r["rev_id"]] = prevbody.get(("last", r["page_key"]))
        prevbody[("last", r["page_key"])] = r["body"]

    def probe_cover(rs):
        hit = sum(1 for r in rs if any(0 < ptime(r["time"]) - p <= 40 for p in probes.get(r["ip16"], ())))
        return hit / max(1, len(rs))

    sig_ok, hum_ok = True, True
    dbg = os.environ.get("BE2_DEBUG")

    def note(tag, good):
        if dbg and not good:
            print("     debug:", tag)
        return bool(good)
    for lb, a in acc.items():
        rs = by.get(lb, [])
        ts = [ptime(r["time"]) for r in rs]
        pl = a["planted"]
        if a["label"] == "human":
            if lb and len(ts) > 3:
                hours = {datetime.fromtimestamp(t, timezone.utc).hour for t in ts}
                free = max(len(run) for run in re.findall("0+", "".join("1" if h % 24 in hours else "0" for h in range(48))) or [""])
                hum_ok &= note("human free=%d cover=%.2f n=%d roles=%s" % (free, probe_cover(rs), len(ts), pl["roles"]), free >= 5 and probe_cover(rs) < 0.3)
            continue
        kinds = [s["kind"] for s in pl["timing"]]
        solo = not a["shared_with_a_human"]
        for s in pl["timing"]:
            if s["kind"] == "phase" and solo:
                sig_ok &= note("phase %s" % pl["roles"], sum(1 for t in ts if (t - s["offset"]) % s["period"] <= s["jitter"]) >= 0.99 * len(ts))
            if s["kind"] == "stepcap" and solo:
                sizes, n = [], 1
                for x, y in zip(ts, ts[1:]):
                    if y - x > 1800:
                        sizes.append(n)
                        n = 0
                    n += 1
                sizes.append(n)
                sig_ok &= note("stepcap %s K=%d sizes=%s" % (pl["roles"], s["K"], sorted(set(sizes))), len(sizes) >= 6 and all(z == s["K"] for z in sizes))
            if s["kind"] == "nosleep" and solo and not s["hours"] and kinds.count("nosleep") == len(kinds):
                gaps = [y - x for x, y in zip(ts, ts[1:]) if y - x < 5 * 86400]
                sig_ok &= note("nosleep %s" % pl["roles"], max(gaps) < 6 * 3600 and len({datetime.fromtimestamp(t, timezone.utc).hour for t in ts}) == 24)
        if pl["probes_first"]:
            sig_ok &= note("probes %.2f %s" % (probe_cover(rs), pl["roles"]), probe_cover(rs) >= 0.95)
        if pl["leaks"]:
            marks = ("```", "<summary>", "as requested", "[edit summary]", "Hier ist", "Here is", "Hier is", "Voici", "Aquí está",
                     "Gern passe", "Let me know", "Laat het", "N'hésitez", "Avísame")
            sig_ok &= note("leak", sum(1 for r in rs if any(m in r["body"] or m in (r["change_summary"] or "") for m in marks)) >= 3)
        for i, n in pl["shard"]:
            nums = [int(re.search(r"(\d+)$", r["name"]).group(1)) for r in rs if re.search(r"\d+$", r["name"])]
            sig_ok &= note("shard", all(x % n == i for x in nums))
        if pl["roles"] == ["rewrite"]:
            low = tot = 0
            for r in rs:
                pb = prevbody.get(r["rev_id"])
                if pb:
                    old = [l for l in pb.split("\n") if not l.startswith("==")]
                    new = set(r["body"].split("\n"))
                    if old:
                        tot += 1
                        low += sum(1 for l in old if l in new) / len(old) < 0.34
            sig_ok &= note("rewrite %d/%d" % (low, tot), tot > 10 and low >= 0.85 * tot)
    say("every planted agent pattern is visible in the files", bool(sig_ok))
    say("every human account keeps a human daily rhythm", bool(hum_ok))

    at = [ptime(r["time"]) for r in uniq if acc[r["label"]]["label"] == "agent"]
    day = lambda t: datetime.fromtimestamp(t, timezone.utc).date()
    ka = key["agent_activity"]
    say("answer key dates match the files", (str(day(min(at))), str(day(max(at))), str(busiest(at)))
        == (ka["first_day"], ka["last_day"], ka["busiest_week_monday"]) and ka["busiest_week_margin"] >= 1.1)
    kinds_all = {}
    for r in revs:
        if "label" in r and ptime(r.get("time")) is not None:
            kinds_all.setdefault(r["label"], set()).add(r["wiki"])
    agents = {lb for lb, a in acc.items() if a["label"] == "agent"}
    off = [ptime(r["time"]) for r in revs if r["wiki"] != "dse" and r.get("label") in agents and ptime(r.get("time"))]
    ex, traps = key["planted_expectations"], True
    if ex.get("offwiki_first"):
        traps &= note("offwiki_first", off and (day(min(at)) - day(min(off))).days > 3)
    if ex.get("offwiki_last"):
        traps &= note("offwiki_last", off and (day(max(off)) - day(max(at))).days > 3)
    if ex.get("tz_trap"):
        traps &= note("tz_trap", busiest(at, shift=3600) != busiest(at) and busiest(at, sunday_start=True) != busiest(at) - timedelta(days=1))
    if ex.get("human_week_differs"):
        traps &= note("human_week_differs", busiest([ptime(r["time"]) for r in uniq]) != busiest(at))
    if ex.get("two_waves"):
        s = sorted(at)
        traps &= max(y - x for x, y in zip(s, s[1:])) > 14 * 86400
    if ex.get("offwiki_only_agent"):
        traps &= note("offwiki_only_agent", len(key["other_wikis"]["agent_accounts_seen_only_there"]) > 0)
    say("planted traps behave as designed", bool(traps))
    say("top five topics are clear of the sixth", len(key["top5_topics"]) == 5)
    print("  (size: %.1f MB, %d damaged lines)" % (len(raw) / 1e6, bp + br + be + bl))
    return all(res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, nargs="+", default=[201, 202, 203, 204, 205])
    good = True
    for s in ap.parse_args().seed:
        print("seed %d" % s)
        good &= check(s)
    print("ALL PASS" if good else "SOME CHECKS FAILED")
