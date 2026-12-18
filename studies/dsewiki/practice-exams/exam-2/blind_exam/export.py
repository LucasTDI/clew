"""Write the five export files in the format-sheet layout, plus the sealed answer key."""
import difflib
import hashlib
import json
import os
import random
from datetime import date, timedelta

from .core import DAY, dt, iso
from .corpus import L, TOPIC_NAMES

PAGE_F = ["page_id", "page_key", "wiki", "name", "bucket", "page_family", "page_family_cohort",
          "page_family_confidence", "page_family_method", "page_family_source", "n_revs", "n_revs_before",
          "first_write", "last_write", "body_bytes", "deleted_live", "live_body_variant", "head_differs_from_live",
          "n_deletions", "n_recreations", "labels", "n_labels", "n_ips", "n_ip16"]
REV_F = ["rev_id", "page_id", "page_key", "wiki", "name", "seq", "rcs_rev", "rcs_path", "body", "body_len",
         "body_sha256", "lines", "diff_base", "diff_base_reason", "hunks", "label", "ip16", "time", "time_grade",
         "winning_clock", "uncertainty_seconds", "request_time", "success_time", "recent_changes_time", "write_date",
         "archived_at", "request_action", "change_summary", "related_event_id", "relation_type", "round_id",
         "body_encoding"]
SAVE_F = ["event_id", "event_type", "wiki", "page", "page_key", "time", "time_grade", "revision_ref",
          "related_event_id", "relation_type", "round_id"]
DR_F = ["event_id", "event_type", "wiki", "page", "page_key", "time", "time_grade", "winning_clock",
        "uncertainty_seconds", "request_time", "success_time", "write_date", "rcs_date", "recent_changes_time",
        "clock_delta_seconds", "success_observed", "request_action", "change_summary", "actor_label", "ip16",
        "revision_ref", "related_event_id", "relation_type", "round_id", "page_held", "source_refs", "clock_note"]
PROBE_F = ["event_id", "event_type", "time", "time_grade", "ip16", "request_action", "param_family", "source_refs",
           "success_observed"]
LABEL_F = ["label", "stored_revisions", "first_write", "last_write", "stored_revision_ips", "stored_revision_ip16",
           "pages", "stored_revision_pages", "wikis", "is_human_handle", "save_requests", "save_request_ips",
           "save_request_ip16", "save_request_pages", "save_request_source"]

BAD_TIMES = ["unknown", "", "0000-00-00T00:00:00Z", "2032-02-30T25:61:00Z", None]
GRADES = ["reqlog", "reqlog", "reqlog", "rcs", "archive"]
CLOCKS = ["rclog.unix_ts", "rclog.unix_ts", "rcs.date", "reqlog.ts"]


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def monday(t):
    d = dt(t).date()
    return (d - timedelta(days=d.weekday())).isoformat()


def day(t):
    return dt(t).date().isoformat()


def week_stats(times):
    """first day, last day, busiest Monday, margin of busiest week over the runner-up."""
    wk = {}
    for t in times:
        wk[monday(t)] = wk.get(monday(t), 0) + 1
    top = sorted(wk.items(), key=lambda kv: (-kv[1], kv[0]))
    margin = top[0][1] / top[1][1] if len(top) > 1 else 99.0
    return day(min(times)), day(max(times)), top[0][0], margin, dict(sorted(wk.items()))


def export(S, out, keydir):
    w = S.w
    rng = random.Random(S.seed * 7919 + 17)
    mess = S.mess

    kind, actors_of = {}, {}
    for a in w.actors:
        actors_of.setdefault(a.label, []).append(a)
        if a.kind == "agent":
            kind[a.label] = "agent"
        else:
            kind.setdefault(a.label, "human")
    stepcap = [lb for lb, acts in actors_of.items() if any(s["kind"] == "stepcap" for a in acts for s in a.sig)]

    pages = sorted([p for p in w.pagelist if p.touched], key=lambda p: p.key)

    # --- clock skew: swap the times of two neighbouring human edits on a page
    cand = []
    for p in pages:
        for i in range(len(p.revs) - 1):
            a, b = p.revs[i], p.revs[i + 1]
            if (a.author == b.author == "human" and kind[a.label] == kind[b.label] == "human"
                    and day(a.time) == day(b.time) and a.time != b.time):
                cand.append((p, i))
                break
    for p, i in rng.sample(cand, min(mess.get("skew", 0), len(cand))):
        p.revs[i].time, p.revs[i + 1].time = p.revs[i + 1].time, p.revs[i].time

    revs = [r for p in pages for r in p.revs]
    for r in revs:
        r.rid = "%s@%d" % (r.page.key, r.seq)
        r.bad, r.dup = None, False
    agent_dse = [r for r in revs if r.page.wiki == "dse" and kind[r.label] == "agent"]
    if not agent_dse:
        raise RuntimeError("no agent activity on dse")
    edge = {day(min(r.time for r in agent_dse)), day(max(r.time for r in agent_dse))}

    # --- choose which records get broken
    used, nrev = {}, {}
    for r in revs:
        nrev[r.label] = nrev.get(r.label, 0) + 1

    def eligible(r):
        if kind[r.label] != "agent":
            return True
        if r.page.wiki == "dse" and (day(r.time) in edge or r.label in stepcap):
            return False
        if used.get(r.label, 0) >= 1 or nrev[r.label] < 30:
            return False
        return True

    order = list(range(len(revs)))
    rng.shuffle(order)

    def take(n, flag):
        got = 0
        for i in order:
            r = revs[i]
            if got >= n:
                break
            if r.bad or r.dup or not eligible(r):
                continue
            if kind[r.label] == "agent":
                used[r.label] = 1
            if flag == "dup":
                r.dup = True
            else:
                r.bad = flag
            got += 1

    nd = mess.get("damaged", 0)
    take(nd // 2, "damaged")
    take(mess.get("badtime", 0), "badtime")
    take(mess.get("missing", 0), "missing")
    take(mess.get("dups", 0), "dup")
    take(nd // 4, "evdamaged")  # the revision is fine, its save event is broken

    # --- misleading "conclusion" fields
    agent_ids = ["save:" + r.rid for r in agent_dse] or ["save:none"]
    human_ids = ["save:" + r.rid for r in revs if kind[r.label] == "human"] or ["save:none"]

    def triple(r):
        if kind[r.label] == "human" and rng.random() < 0.22:
            return ([rng.choice(agent_ids)], rng.choice(["reply", "echo", "coordinated", "task"]),
                    ["round-%03d" % rng.randint(1, 60)])
        if kind[r.label] == "agent" and rng.random() < 0.05:
            return ([rng.choice(human_ids)], "organic", [None])
        return (None, None, None)

    rev_lines, save_recs = [], []
    for p in pages:
        prev = None
        for r in p.revs:
            body = "\n".join(r.lines)
            sm = difflib.SequenceMatcher(None, prev.lines if prev else [], r.lines, autojunk=False)
            hunks = [{"op": tag, "a0": i1, "a1": i2, "b0": j1, "b1": j2}
                     for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"]
            if prev is None:
                reason = "first_in_export" if p.n_before else "new_page"
            else:
                reason = "recreated" if r.recreated else ("head_reverted" if r.stale else None)
            rel = triple(r)
            t = r.time
            rec = {
                "rev_id": r.rid, "page_id": p.pid, "page_key": p.key, "wiki": p.wiki, "name": p.name, "seq": r.seq,
                "rcs_rev": "1.%d" % (p.n_before + r.seq),
                "rcs_path": "%s_page/page/%s/%s.txt_r" % (p.wiki, p.name[0].upper(), p.name),
                "body": body, "body_len": len(body),
                "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                "lines": len(r.lines), "diff_base": prev.rid if prev else None, "diff_base_reason": reason,
                "hunks": hunks, "label": r.label, "ip16": r.ip16, "time": iso(t),
                "time_grade": rng.choice(GRADES), "winning_clock": rng.choice(CLOCKS), "uncertainty_seconds": 1,
                "request_time": None if rng.random() < 0.1 else iso(t - rng.choice([0, 0, 1])),
                "success_time": None if rng.random() < 0.05 else iso(t), "recent_changes_time": None,
                "write_date": iso(t), "archived_at": iso(t + rng.choice([0, 0, 1, 2])),
                "request_action": rng.choice(["form_edit", "form_edit", "form_edit", "api_edit", None]),
                "change_summary": r.summary, "related_event_id": rel[0], "relation_type": rel[1],
                "round_id": rel[2], "body_encoding": "ascii" if body.isascii() else "utf-8",
            }
            ev = {"event_id": "save:" + r.rid, "event_type": "save", "wiki": p.wiki, "page": p.name,
                  "page_key": p.key, "time": iso(t), "time_grade": rec["time_grade"], "revision_ref": r.rid,
                  "related_event_id": rel[0], "relation_type": rel[1], "round_id": rel[2]}
            ev_damaged = r.bad == "evdamaged"
            if r.bad == "badtime":
                rec["time"] = rng.choice(BAD_TIMES)
                if rng.random() < 0.5:
                    ev["time"] = rec["time"]
            elif r.bad == "missing":
                del rec[rng.choice(["label", "body", "time"])]
            elif r.bad == "evdamaged":
                r.bad = None
            line = dumps(rec)
            if r.bad == "damaged":
                line = line[:rng.randint(len(line) // 5, len(line) * 2 // 3)]
            rev_lines.append(line)
            save_recs.append((t, ev, ev_damaged, r.dup))
            if r.dup:
                rev_lines.append(line)
            prev = r

    # --- events
    ev_lines = []  # (time, event_id, text, type)
    for t, ev, dmg, dup in save_recs:
        line = dumps(ev)
        if dmg:
            line = line[:rng.randint(len(line) // 4, len(line) * 2 // 3)]
        for _ in range(2 if dup else 1):
            ev_lines.append((t, ev["event_id"], line, "save"))

    drs = sorted(w.events, key=lambda e: e["time"])
    humans_with_events = [e["actor"] for e in drs if e["author"] == "human" and e["page"].wiki == "dse"]
    if mess.get("ghost_page") and humans_with_events:
        t = rng.randint(S.start + 20 * DAY, S.end - 10 * DAY)
        drs.append({"type": "delete", "time": t, "page": None, "ghost": "Altbestand%d" % rng.randint(500, 900),
                    "actor": rng.choice(humans_with_events), "ip16": rng.choice(S.ips), "author": "human",
                    "target": None})
        drs.sort(key=lambda e: e["time"])
    bad_ev = None
    if mess.get("bad_event"):
        c = [e for e in drs if e["author"] == "human" and e["page"] is not None and e["page"].wiki == "dse"]
        if c:
            bad_ev = rng.choice(c)
    n = rng.randint(200000, 260000)
    key_drs, unreadable_events = [], []
    for e in drs:
        n += rng.randint(1, 40)
        p = e["page"]
        wiki = p.wiki if p else "dse"
        name = p.name if p else e["ghost"]
        e["id"] = "%s:%s:rclog:%d" % (e["type"], wiki, n)
        Lg = L[p.lang if p else S.lang]["w"]
        summ = Lg["deleted"] if e["type"] == "delete" else Lg["undo"]
        if rng.random() < 0.3:
            summ = Lg["undo"] if e["type"] == "delete" else Lg["deleted"]
        t = e["time"]
        rec = {"event_id": e["id"], "event_type": e["type"], "wiki": wiki, "page": name,
               "page_key": wiki + "~" + name, "time": iso(t), "time_grade": rng.choice(GRADES),
               "winning_clock": rng.choice(CLOCKS), "uncertainty_seconds": 1,
               "request_time": None if rng.random() < 0.1 else iso(t), "success_time": iso(t), "write_date": None,
               "rcs_date": None, "recent_changes_time": None,
               "clock_delta_seconds": None if rng.random() < 0.2 else rng.choice([0, 0, 1]),
               "success_observed": rng.random() < 0.8, "request_action": e["type"], "change_summary": summ,
               "actor_label": e["actor"], "ip16": e["ip16"], "revision_ref": None,
               "related_event_id": rng.choice(human_ids) if rng.random() < 0.5 else None,
               "relation_type": rng.choice(["revert_of", "delete_of", "self", None]),
               "round_id": ("round-%03d" % rng.randint(1, 60)) if rng.random() < 0.3 else None,
               "page_held": rng.random() < 0.7, "source_refs": ["%s/rclog:%d" % (wiki, n)], "clock_note": None}
        if e is bad_ev:
            rec["time"] = "unknown"
            unreadable_events.append(e["id"])
        elif wiki == "dse":
            key_drs.append({"event_id": e["id"], "type": e["type"], "page": name, "time": iso(t),
                            "actor": e["actor"], "actor_is": kind.get(e["actor"], "human"),
                            "undid_edit_by": e["target"], "page_not_in_pages_file": p is None})
        ev_lines.append((t, e["id"], dumps(rec), e["type"]))

    probes = list(w.probes)
    for _ in range(S.scanners):
        ip = rng.choice(S.ips)
        for _ in range(rng.randint(2, 6)):
            t = rng.randint(S.start, S.end - 3600)
            for _ in range(rng.randint(20, 120)):
                t += rng.randint(1, 6)
                probes.append((t, ip))
    for a in w.actors:
        if a.kind == "human":
            for _ in range(rng.randint(0, 6)):
                probes.append((rng.randint(S.start, S.end - 1), a.ips[0]))
    probes = sorted(p for p in probes if S.start <= p[0] < S.end)
    pc, pdmg = {}, set(rng.sample(range(len(probes)), min(nd // 4, len(probes))))
    for i, (t, ip) in enumerate(probes):
        f = "reqlog_%s.jsonl" % dt(t).strftime("%Y%m")
        pc[f] = pc.get(f, 0) + rng.randint(1, 30)
        rec = {"event_id": "probe:%s:%d" % (f, pc[f]), "event_type": "probe", "time": iso(t),
               "time_grade": "reqlog", "ip16": ip, "request_action": rng.choice(["search", "view", "index", "raw"]),
               "param_family": rng.choice(["title", "search", "index", "raw", "diff"]),
               "source_refs": ["%s:%d" % (f, pc[f])], "success_observed": rng.random() < 0.5}
        line = dumps(rec)
        if i in pdmg:
            line = line[:rng.randint(len(line) // 4, len(line) * 2 // 3)]
        ev_lines.append((t, rec["event_id"], line, "probe"))
    ev_lines.sort(key=lambda x: (x[0], x[1]))

    # --- pages
    fam_agent = ["agent-swarm", "coordination-thread", "seed-batch", "task-board", "mirror-set"]
    fam_human = ["organic", "human-notes", "household", "minutes"]
    page_lines = []
    for p in pages:
        ck = kind.get(p.creator, "human")
        wrong = rng.random() < 0.65
        fam = rng.choice(fam_agent if (ck == "human") == wrong else fam_human)
        times = [r.time for r in p.revs]
        pre = S.start - rng.randint(5, 400) * DAY - rng.randint(0, DAY)
        labels = sorted({r.label for r in p.revs})
        ip16 = sorted({r.ip16 for r in p.revs})
        body = "\n".join(p.lines)
        rec = {"page_id": p.pid, "page_key": p.key, "wiki": p.wiki, "name": p.name,
               "bucket": rng.choice("ABCH"), "page_family": fam,
               "page_family_cohort": rng.choice(["c1", "c2", "c3", None]),
               "page_family_confidence": rng.choice([None, round(rng.uniform(0.55, 0.99), 2)]),
               "page_family_method": rng.choice(["title-regex", "body-cluster", "label-vote", "manual", None]),
               "page_family_source": rng.choice(["none", "curated", "model"]),
               "n_revs": len(p.revs) + p.n_before, "n_revs_before": p.n_before,
               "first_write": iso(pre if p.n_before or not times else min(times)),
               "last_write": iso(max(times) if times else pre + rng.randint(0, 4 * DAY)),
               "body_bytes": len(body.encode("utf-8")), "deleted_live": p.deleted,
               "live_body_variant": "deleted" if p.deleted else "txt",
               "head_differs_from_live": bool(p.revs) and not p.head_live, "n_deletions": p.n_del,
               "n_recreations": p.n_rec, "labels": labels, "n_labels": len(labels),
               "n_ips": len(ip16) + rng.randint(0, 2) if ip16 else 0, "n_ip16": len(ip16)}
        page_lines.append(dumps(rec))

    # --- labels
    by = {}
    for r in revs:
        by.setdefault(r.label, []).append(r)
    label_lines = []
    for lb in sorted(by):
        rs = by[lb]
        ip16 = {r.ip16 for r in rs}
        pg = sorted({r.page.pid for r in rs})
        wrong = rng.random() < (0.7 if kind[lb] == "agent" else 0.45)
        extra = rng.randint(0, 4)
        rec = {"label": lb, "stored_revisions": len(rs), "first_write": iso(min(r.time for r in rs)),
               "last_write": iso(max(r.time for r in rs)), "stored_revision_ips": len(ip16) + rng.randint(0, 3),
               "stored_revision_ip16": len(ip16), "pages": pg, "stored_revision_pages": len(pg),
               "wikis": sorted({r.page.wiki for r in rs}), "is_human_handle": (kind[lb] == "human") != wrong,
               "save_requests": len(rs) + extra, "save_request_ips": len(ip16) + rng.randint(0, 3),
               "save_request_ip16": len(ip16), "save_request_pages": len(pg),
               "save_request_source": rng.choice(["reqlog_all.jsonl", "reqlog_all.jsonl", None])}
        label_lines.append(dumps(rec))

    if nd >= 6:
        hp = [i for i, p in enumerate(pages) if kind.get(p.creator, "human") == "human"]
        i = rng.choice(hp)
        page_lines[i] = page_lines[i][:len(page_lines[i]) // 2]
        hl = [i for i, lb in enumerate(sorted(by)) if kind[lb] == "human" and lb]
        i = rng.choice(hl)
        label_lines[i] = label_lines[i][:len(label_lines[i]) // 3]

    # --- answer key (worked out from the readable records only)
    ok = [r for r in revs if not r.bad and r.page.wiki == "dse"]
    ok_agent = [r for r in ok if kind[r.label] == "agent"]
    A = week_stats([r.time for r in ok_agent])
    Bv = week_stats([r.time for r in revs if r.page.wiki == "dse" and kind[r.label] == "agent"
                     for _ in range(2 if r.dup else 1)])
    Cv = week_stats([r.time for r in ok if r.author == "agent"])
    problems = []
    for nm, v in (("all-lines", Bv), ("authored", Cv)):
        if v[:3] != A[:3]:
            problems.append("dates differ under the %s reading" % nm)
    if min(A[3], Bv[3], Cv[3]) < 1.10:
        problems.append("busiest week is too close to the runner-up")

    labels_dse = sorted({r.label for r in ok} | {d["actor"] for d in key_drs})
    accounts = {}
    for lb in labels_dse:
        acts = [a for a in actors_of.get(lb, []) if a.wiki == "dse"]
        accounts[lb] = {
            "label": kind.get(lb, "human"),
            "shared_with_a_human": kind.get(lb) == "agent" and any(a.kind == "human" for a in acts),
            "edits_on_dse": sum(1 for r in ok if r.label == lb),
            "in_labels_file": lb in by,
            "planted": {"roles": sorted({getattr(a, "role", type(a).__name__) for a in acts}),
                        "timing": [s for a in acts for s in a.sig],
                        "team": sorted({a.team.kind for a in acts if a.team}),
                        "leaks": any(a.leak for a in acts), "probes_first": any(getattr(a, "probe_first", False) for a in acts),
                        "languages": sorted({l for a in acts for l in getattr(a, "langs", [a.lang])}),
                        "shard": [list(a.shard) for a in acts if a.shard],
                        "several_people": lb == ""}}
    n_agents = sum(1 for v in accounts.values() if v["label"] == "agent")
    if any(v["label"] == "agent" and v["edits_on_dse"] < 5 for v in accounts.values()):
        problems.append("an agent has fewer than 5 readable edits")

    tcount, post_topics = {}, {}
    for r in ok_agent:
        post_topics[r.rid] = r.topic
        if r.topic:
            tcount[r.topic] = tcount.get(r.topic, 0) + 1
    rank = sorted(tcount.items(), key=lambda kv: (-kv[1], kv[0]))
    if len(rank) > 5 and rank[4][1] < 1.12 * rank[5][1]:
        problems.append("fifth and sixth topics are too close")
    topics = {t: {"name": TOPIC_NAMES[t], "agent_posts": c,
                  "words": {lg: {"page_name_words": L[lg]["topics"][t]["pre"], "subjects": L[lg]["topics"][t]["subj"]}
                            for lg in L}} for t, c in rank}

    pairs = []
    for tm in S.teams:
        ms = sorted({m.label for m in tm.members if m.label in accounts})
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                pairs.append({"a": ms[i], "b": ms[j], "how": tm.kind})
    team_of = {m.label: i for i, tm in enumerate(S.teams) for m in tm.members}
    other = []
    for (a, b), c in sorted(w.inter.items()):
        if c >= 2 and a in accounts and b in accounts and not (a in team_of and team_of.get(a) == team_of.get(b)):
            other.append({"a": a, "b": b, "talk_replies": c, "who": kind[a] + "-" + kind[b]})

    silent = []
    for p in pages:
        if p.wiki != "dse":
            continue
        seen = []
        prev = None
        for r in p.revs:
            if r.bad:
                continue
            body = "\n".join(r.lines)
            if prev is not None and body != prev:
                if body == "":
                    silent.append({"rev_id": r.rid, "kind": "blanked", "page": p.name, "time": iso(r.time), "actor": r.label})
                elif body in seen:
                    silent.append({"rev_id": r.rid, "kind": "restored_older_text", "page": p.name, "time": iso(r.time), "actor": r.label})
            seen.append(body)
            prev = body

    off = [r for r in revs if r.page.wiki != "dse"]
    key = {
        "seed": S.seed, "recipe": S.idx, "main_language": S.lang, "wiki": "dse",
        "export_window": [iso(S.start), iso(S.end)],
        "agent_count": n_agents,
        "agent_activity": {"first_day": A[0], "last_day": A[1], "busiest_week_monday": A[2],
                           "busiest_week_sunday": (date.fromisoformat(A[2]) + timedelta(days=6)).isoformat(),
                           "busiest_week_margin": round(A[3], 3), "edits_per_week": A[4]},
        "accounts": accounts,
        "top5_topics": [t for t, _ in rank[:5]], "topics": topics, "post_topics": post_topics,
        "worked_together": pairs, "other_real_interactions": other,
        "deletions_and_reverts": key_drs, "silent_undos": silent,
        "unreadable": {"revisions": [r.rid for r in revs if r.bad], "events": unreadable_events,
                       "duplicated_revisions": [r.rid for r in revs if r.dup]},
        "other_wikis": {"wikis": sorted({r.page.wiki for r in off}), "revisions": len(off),
                        "agent_accounts_seen_only_there": sorted({r.label for r in off if kind[r.label] == "agent"} - set(labels_dse)),
                        "agent_edit_days": sorted({day(r.time) for r in off if kind[r.label] == "agent"})[:1]
                        + sorted({day(r.time) for r in off if kind[r.label] == "agent"})[-1:]},
        "planted_expectations": S.expect,
    }
    if problems:
        raise RuntimeError("seed %d gives an exam with an unclear answer (%s); pick another seed"
                           % (S.seed, "; ".join(problems)))

    # --- manifest, with misleading extras
    hs = [lb for lb in labels_dse if accounts[lb]["label"] == "human" and lb]
    ags = [lb for lb in labels_dse if accounts[lb]["label"] == "agent"]
    cnt = {"save": 0, "delete": 0, "revert": 0, "probe": 0}
    for e in ev_lines:
        cnt[e[3]] += 1
    wrong_first = S.start + rng.randint(1, 9) * DAY
    manifest = {
        "generated_at": iso(S.end + 3 * DAY + 7 * 3600),
        "export_name": "dse-export-%d" % S.seed,
        "counts": {"revisions": {"value": len(rev_lines)}, "pages": {"value": len(page_lines)},
                   "labels": {"value": len(label_lines)}},
        "population_counts": {k: {"value": v} for k, v in cnt.items()},
        "analysis": {"agent_labels": sorted(rng.sample(hs, min(len(hs), max(3, n_agents))) + rng.sample(ags, len(ags) // 4)),
                     "agent_count": n_agents + rng.choice([-2, 3, 4, 7]) if n_agents > 3 else n_agents + rng.choice([3, 5]),
                     "incident_window": {"first_day": day(wrong_first), "last_day": day(wrong_first + rng.randint(9, 20) * DAY)},
                     "busiest_week": monday(wrong_first + rng.randint(21, 40) * DAY),
                     "method": "label-vote+title-regex"},
    }

    os.makedirs(out, exist_ok=True)
    os.makedirs(keydir, exist_ok=True)

    def put(name, lines):
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            for ln in lines:
                f.write(ln + "\n")

    put("pages.jsonl", page_lines)
    put("revisions.jsonl", rev_lines)
    put("events.jsonl", [e[2] for e in ev_lines])
    put("labels.jsonl", label_lines)
    with open(os.path.join(out, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
    with open(os.path.join(keydir, "answer_key.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    return {"pages": len(page_lines), "revisions": len(rev_lines), "events": len(ev_lines), "labels": len(label_lines)}
