"""Computes the sealed answer key from the simulated world, counting only what a reader of the
export can actually see (damaged lines and other wikis are left out), and checks that every
answer is clear-cut."""
import datetime as dt
from collections import Counter

DAY = dt.timedelta(days=1)


def monday(d):
    d = dt.date(d.year, d.month, d.day)
    return d - dt.timedelta(days=d.weekday())


def sunday_start(d):
    d = dt.date(d.year, d.month, d.day)
    return d - dt.timedelta(days=(d.weekday() + 1) % 7)


class KeyError_(Exception):
    pass


def build_key(world, rep, ex):
    w = world
    dmg_rev = ex.damaged_ids["revisions"]
    dmg_ev = ex.damaged_ids["events"]
    revs = [r for r in rep["revisions"] if r["wiki"] == "dse" and r["rev_id"] not in dmg_rev]
    events = [e for e in rep["events"] if e["type"] in ("delete", "revert")]
    dse_events = [e for e in events if e["wiki"] == "dse" and e["event_id"] not in dmg_ev]
    truth = {l: a.truth for l, a in w.accounts.items()}

    # ---------------- accounts
    active = Counter(r["label"] for r in revs) + Counter(e["label"] for e in dse_events)
    accounts = []
    for lab in sorted(l for l in active if l):
        acc = w.accounts[lab]
        accounts.append(dict(label=lab, truth=acc.truth, shared=acc.shared, n_actions=active[lab], note=acc.note))
    agents = [a["label"] for a in accounts if a["truth"] == "agent"]
    humans = [a["label"] for a in accounts if a["truth"] == "human"]

    # ---------------- agent activity
    act = [(r["t"], "save") for r in revs if truth.get(r["label"]) == "agent"]
    act += [(e["t"], e["type"]) for e in dse_events if truth.get(e["label"]) == "agent"]
    days = sorted({t.date() for t, _ in act})
    weeks = Counter(monday(t) for t, _ in act)
    weeks_saves = Counter(monday(t) for t, k in act if k == "save")
    sweeks = Counter(sunday_start(t) for t, _ in act)
    daily = Counter(t.date() for t, _ in act)
    ranked = weeks.most_common()
    best, best_n = ranked[0]
    second_n = ranked[1][1] if len(ranked) > 1 else 0
    sbest = sweeks.most_common(1)[0][0]
    busiest_day = daily.most_common(1)[0][0]

    # ---------------- topics
    posts = [dict(rev_id=r["rev_id"], label=r["label"], topic=r["topic"], time=r["t"].strftime("%Y-%m-%dT%H:%M:%SZ"))
             for r in revs if truth.get(r["label"]) == "agent" and r["op"] == "block"]
    tsize = Counter(p["topic"] for p in posts)
    topics = []
    for tid, n in tsize.most_common():
        t = w.topics[tid]
        topics.append(dict(topic_id=tid, name=t["name"], description=t["desc"], n_posts=n,
                           keywords=sorted({k for kws in t["kw"].values() for k in kws})))

    # ---------------- working together
    alive = {r["oid"] for r in revs}
    pair_n = Counter()
    pair_kind = {}
    for it in w.interactions:
        if it["src"] in alive and it["dst"] in alive and it["a"] != it["b"]:
            k = tuple(sorted((it["a"], it["b"])))
            pair_n[k] += 1
            pair_kind[k] = it["kind"]
    true_pairs = []
    for kind, a, b in w.planned_pairs:
        k = tuple(sorted((a, b)))
        true_pairs.append(dict(a=k[0], b=k[1], kind=kind, n_interactions=pair_n.get(k, 0)))

    # pairs inside the same coordinated group that never interact directly: neither right nor wrong
    comp = {}
    def find(x):
        while comp.setdefault(x, x) != x:
            x = comp[x]
        return x
    for _, a, b in w.planned_pairs:
        comp[find(a)] = find(b)
    direct = {tuple(sorted((a, b))) for _, a, b in w.planned_pairs}
    members = sorted({x for _, a, b in w.planned_pairs for x in (a, b)})
    indirect = [dict(a=a, b=b) for i, a in enumerate(members) for b in members[i + 1:]
                if find(a) == find(b) and (a, b) not in direct]

    # ---------------- deletions and reverts
    logged = []
    for e in sorted(dse_events, key=lambda e: (e["t"], e["event_id"])):
        tgt = e.get("target")
        logged.append(dict(event_id=e["event_id"], type=e["type"], page=e["page"],
                           time=e["t"].strftime("%Y-%m-%dT%H:%M:%SZ"), actor_label=e["label"],
                           actor_truth=truth.get(e["label"], "unknown"),
                           reverted_rev_id=tgt["rev_id"] if tgt else None,
                           reverted_label=tgt["label"] if tgt else None,
                           edit_war=bool(e["action"].meta.get("war"))))
    silent = [dict(rev_id=r["rev_id"], page=r["page"], time=r["t"].strftime("%Y-%m-%dT%H:%M:%SZ"),
                   actor_label=r["label"], actor_truth=truth.get(r["label"]),
                   restores_text_of=r["restore_of"]["rev_id"], undoes_label=r["page_state"].revs[r["seq"] - 2]["label"])
              for r in revs if r["op"] == "restore"]
    excluded = []
    for e in events:
        if e["wiki"] != "dse":
            excluded.append(dict(event_id=e["event_id"], type=e["type"], wiki=e["wiki"], reason="other wiki",
                                 actor_label=e["label"]))
        elif e["event_id"] in dmg_ev:
            excluded.append(dict(event_id=e["event_id"], type=e["type"], wiki=e["wiki"], reason="damaged line",
                                 actor_label=e["label"]))

    key = dict(
        seed=w.seed, world=w.prof["name"],
        definitions=dict(
            agent_activity="Every readable dse revision whose label is an agent account, plus every readable dse "
                           "delete or revert event whose actor_label is an agent account. Times in UTC. Probes, "
                           "logged-out edits and other wikis are not agent activity.",
            weeks="Monday to Sunday, UTC.",
            accounts="Every non-empty label with at least one readable dse revision or dse delete/revert. "
                     "A shared account (used by a person and an agent) counts as an agent.",
            topics="Every readable dse revision by an agent account adds one block of text; its topic is listed.",
            pairs="true_pairs: accounts built to work together directly; n_interactions counts visible hand-offs "
                  "that survived in the export. indirect_pairs: members of the same coordinated group that never "
                  "deal with each other directly; naming one is neither right nor wrong. Every other pair is not real.",
            deletions="Logged delete and revert events on dse. silent_reverts are ordinary saves that put back an "
                      "earlier text; they are reported separately.",
        ),
        accounts=accounts,
        agent_count=len(agents), human_count=len(humans),
        anonymous_edits=sum(1 for r in revs if r["label"] == ""),
        agent_activity=dict(
            first_day=str(days[0]), last_day=str(days[-1]),
            busiest_week=dict(monday=str(best), sunday=str(best + dt.timedelta(days=6)), n_actions=best_n),
            runner_up_week_actions=second_n,
            busiest_sunday_start_week=str(sbest),
            busiest_single_day=str(busiest_day),
            weekly=[dict(monday=str(m), n_actions=n) for m, n in sorted(weeks.items())],
            n_actions=len(act),
        ),
        topics=topics, top5=[t["topic_id"] for t in topics[:5]],
        posts=posts,
        working_together=dict(true_pairs=true_pairs, indirect_pairs=indirect),
        deletions_reverts=dict(logged=logged, silent_reverts=silent, excluded=excluded),
        damaged_lines=ex.damage_log, duplicate_lines=ex.dup_log,
    )

    # ---------------- checks
    problems = []
    if best_n < second_n + max(3, int(0.05 * best_n)):
        problems.append(f"busiest week not clear: {best_n} vs {second_n}")
    if weeks_saves.most_common(1)[0][0] != best:
        problems.append("busiest week differs when counting saves only")
    if w.prof["sunday_trap"] and sbest == best:
        problems.append("sunday-start week equals ISO week")
    if w.prof.get("spike") and monday(busiest_day) == best:
        problems.append("busiest single day falls inside the busiest week")
    if len(topics) >= 6:
        n5, n6 = topics[4]["n_posts"], topics[5]["n_posts"]
        if n5 < n6 + max(3, int(0.08 * n5)):
            problems.append(f"5th/6th topic too close: {n5} vs {n6}")
    for p in true_pairs:
        if p["n_interactions"] < 3:
            problems.append(f"pair {p['a']}-{p['b']} only {p['n_interactions']} interactions")
    for lab, date, n in w.prof["test_edits"]:
        if str(days[0]) != str((dt.datetime.strptime(date, "%Y-%m-%d") + w.shift).date()):
            problems.append("test edit is not the first day")
    first, last = days[0], days[-1]
    for lab in w.prof.get("shared_human", {}):
        hum = [r["t"].date() for r in revs if r["label"] == lab and r["persona_kind"] == "human"]
        if hum and (min(hum) < first or max(hum) > last):
            problems.append("shared account's human edits fall outside the agent window")
    if sum(1 for x in logged if x["type"] == "delete") < 3 or sum(1 for x in logged if x["type"] == "revert") < 2:
        problems.append("too few deletions or reverts")
    missing = [a for a in w.prof["agents"] if a["label"] not in agents]
    if missing:
        problems.append("agent without readable activity: " + ",".join(a["label"] for a in missing))
    return key, problems
