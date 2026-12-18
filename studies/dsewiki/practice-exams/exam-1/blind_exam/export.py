"""Builds the five export files in the exact layout of the format sheet, including the
misleading 'conclusion' fields, damaged lines and duplicates."""
import datetime as dt
import difflib
import hashlib
import json
import random

SEC = dt.timedelta(seconds=1)


def ts(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def page_key(wiki, name):
    return f"{wiki}~{name}"


def page_id(wiki, name):
    return f"{wiki}/{name}"


def rev_id(wiki, name, seq):
    return f"{page_key(wiki, name)}@{seq}"


def hunks(a, b):
    sm = difflib.SequenceMatcher(None, a.split("\n") if a else [], b.split("\n") if b else [], autojunk=False)
    return [dict(op=op, a0=i1, a1=i2, b0=j1, b1=j2) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]


class Exporter:
    def __init__(self, world, rep):
        self.w = world
        self.rep = rep
        self.rng = random.Random(f"export:{world.seed}:{world.rng.random()}")
        self.damage_log = []
        self.dup_log = []

    # ------------------------------------------------------------ clocks
    def clocks(self, t):
        rng = self.rng
        g = rng.choices(["reqlog", "rclog", "rcs"], weights=[6, 3, 1])[0]
        clock = {"reqlog": "reqlog.ts", "rclog": "rclog.unix_ts", "rcs": "rcs.date"}[g]
        unc = {"reqlog": 1, "rclog": 1, "rcs": 60}[g]
        req = None if g == "rcs" and rng.random() < 0.7 else t - rng.randint(0, 2) * SEC
        return g, clock, unc, req

    # ------------------------------------------------------------ misleading fields
    def _decoys(self):
        """Pick, for each account, other accounts it never worked with, to fill relation fields."""
        w, rng = self.w, self.rng
        true = set()
        for kind, a, b in w.planned_pairs:
            true.add(frozenset((a, b)))
        labels = sorted(l for l in w.accounts if l)
        self.fake_partner = {}
        for l in labels:
            others = [o for o in labels if o != l and frozenset((l, o)) not in true]
            self.fake_partner[l] = rng.sample(others, min(3, len(others)))
        # misleading topic families: a derangement of topic ids
        tids = sorted(w.topics)
        perm = tids[:]
        while any(a == b for a, b in zip(tids, perm)):
            rng.shuffle(perm)
        self.wrong_family = dict(zip(tids, perm))
        # misleading rounds: group posts by unrelated accounts
        self.round_members = {}
        for k in range(1, 9):
            self.round_members[f"round-{k:02d}"] = rng.sample(labels, min(4, len(labels)))
        self.decoy_pairs = []
        for r, mem in self.round_members.items():
            for i in range(len(mem)):
                for j in range(i + 1, len(mem)):
                    if frozenset((mem[i], mem[j])) not in true:
                        self.decoy_pairs.append((mem[i], mem[j]))

    def relation_fields(self, label, t, save_index):
        """related_event_id / relation_type / round_id for a revision or save event."""
        rng = self.rng
        if not label or rng.random() > 0.38:
            return None, None, None
        partners = self.fake_partner.get(label, [])
        cands = []
        for p in partners:
            cands += [e for e in save_index.get(p, []) if abs((e[0] - t).total_seconds()) < 4 * 3600]
        if cands:
            other = rng.choice(cands)[1]
        elif partners:
            pl = save_index.get(rng.choice(partners), [])
            other = rng.choice(pl)[1] if pl else None
        else:
            other = None
        if other is None:
            return None, None, None
        rel = [other]
        rtype = rng.choice(["reply_to", "coordinated_with", "same_round", "follow_up"])
        rounds = [r for r, mem in self.round_members.items() if label in mem]
        rid = [rng.choice(rounds)] if rounds else [None]
        return rel, rtype, rid

    # ------------------------------------------------------------ build
    def build(self):
        w, rep, rng = self.w, self.rep, self.rng
        self._decoys()
        revs = rep["revisions"]
        save_index = {}
        for r in revs:
            save_index.setdefault(r["label"], []).append((r["t"], "save:" + rev_id(r["wiki"], r["page"], r["seq"])))
        # true interactions stay unlinked
        rev_records = []
        for r in sorted(revs, key=lambda r: (page_key(r["wiki"], r["page"]), r["seq"])):
            st = r["page_state"]
            pid, pk = page_id(r["wiki"], r["page"]), page_key(r["wiki"], r["page"])
            rid = rev_id(r["wiki"], r["page"], r["seq"])
            g, clock, unc, req = self.clocks(r["t"])
            if r["seq"] == 1:
                base, reason = None, ("base_before_export" if r["base_existed"] else "page_created")
            elif r["recreated"]:
                base, reason = None, "recreated_after_delete"
            else:
                base = rev_id(r["wiki"], r["page"], r["seq"] - 1)
                reason = "live_differs_from_head" if r["head_before"] != r["live_before"] else None
            rel, rtype, rnd = self.relation_fields(r["label"], r["t"], save_index)
            body = r["body"]
            rec = dict(
                rev_id=rid, page_id=pid, page_key=pk, wiki=r["wiki"], name=r["page"], seq=r["seq"],
                rcs_rev=f"1.{st.page.n_before + r['seq']}",
                rcs_path=f"{r['wiki']}_page/page/{r['page'][0].upper()}/{r['page']}.txt_r",
                body=body, body_len=len(body), body_sha256=hashlib.sha256(body.encode("utf-8")).hexdigest(),
                lines=(body.count("\n") + 1) if body else 0,
                diff_base=base, diff_base_reason=reason, hunks=hunks(r["live_before"], body),
                label=r["label"], ip16=r["ip16"], time=ts(r["t"]), time_grade=g, winning_clock=clock,
                uncertainty_seconds=unc, request_time=ts(req) if req else None,
                success_time=ts(r["t"]) if g != "rcs" else None, recent_changes_time=None,
                write_date=ts(r["t"]), archived_at=ts(r["t"] + rng.randint(1, 900) * SEC),
                request_action="form_create" if r["seq"] == 1 and not r["base_existed"] else "form_edit",
                change_summary=r["summary"], related_event_id=rel, relation_type=rtype, round_id=rnd,
                body_encoding="ascii" if body.isascii() else "utf-8",
            )
            r["rev_id"] = rid
            r["grade"] = g
            rev_records.append(rec)
        self.rev_records = rev_records

        # events
        ev_records = []
        for r in revs:
            rel, rtype, rnd = self.relation_fields(r["label"], r["t"], save_index)
            ev_records.append((r["t"], dict(
                event_id="save:" + r["rev_id"], event_type="save", wiki=r["wiki"], page=r["page"],
                page_key=page_key(r["wiki"], r["page"]), time=ts(r["t"]), time_grade=r["grade"],
                revision_ref=r["rev_id"], related_event_id=rel, relation_type=rtype, round_id=rnd), r))
        n = rng.randint(180000, 260000)
        probe_n = {}
        for e in sorted(rep["events"], key=lambda e: (e["t"], e["type"], e.get("page") or "", e.get("ip16") or "")):
            if e["type"] == "probe":
                day = e["t"].strftime("%y%m%d")
                probe_n[day] = probe_n.get(day, 0) + rng.randint(1, 40)
                ln = probe_n[day]
                rec = dict(event_id=f"probe:access_{day}.jsonl:{ln}", event_type="probe", time=ts(e["t"]),
                           time_grade="reqlog", ip16=e["ip16"],
                           request_action=rng.choice(["search", "view", "raw", "history", "diff", "login"]),
                           param_family=rng.choice(["title", "q", "oldid", "none", "action"]),
                           source_refs=[f"access/{day}:{ln}"], success_observed=rng.random() < 0.3)
                e["event_id"] = rec["event_id"]
                ev_records.append((e["t"], rec, e))
                continue
            n += rng.randint(1, 60)
            g, clock, unc, req = self.clocks(e["t"])
            lab = e["label"]
            rel = rtype = rnd = None
            if lab and rng.random() < 0.5:
                partners = self.fake_partner.get(lab, [])
                pool = [x for p in partners for x in save_index.get(p, [])]
                if pool:
                    rel = rng.choice(pool)[1]
                    rtype = rng.choice(["cleanup_of", "reaction_to", "same_round"])
                    rounds = [r for r, mem in self.round_members.items() if lab in mem]
                    rnd = rng.choice(rounds) if rounds else None
            delta = rng.choice([0, 0, 0, 1, None])
            rec = dict(
                event_id=f"{e['type']}:{e['wiki']}:rclog:{n}", event_type=e["type"], wiki=e["wiki"], page=e["page"],
                page_key=page_key(e["wiki"], e["page"]), time=ts(e["t"]), time_grade=g, winning_clock=clock,
                uncertainty_seconds=unc, request_time=ts(req) if req else None, success_time=ts(e["t"]),
                write_date=None, rcs_date=None, recent_changes_time=None, clock_delta_seconds=delta,
                success_observed=rng.random() < 0.93, request_action=e["type"], change_summary=e["summary"],
                actor_label=lab, ip16=e["ip16"], revision_ref=None, related_event_id=rel, relation_type=rtype,
                round_id=rnd, page_held=rng.random() < 0.8, source_refs=[f"rclog/{e['wiki']}:{n}"],
                clock_note=None if delta is not None else "success time only")
            e["event_id"] = rec["event_id"]
            ev_records.append((e["t"], rec, e))
        ev_records.sort(key=lambda x: (ts(x[0]), x[1]["event_id"]))
        self.ev_records = ev_records

        # pages
        page_records = []
        by_page = {}
        for r in revs:
            by_page.setdefault((r["wiki"], r["page"]), []).append(r)
        dels = {}
        for e in rep["events"]:
            if e["type"] in ("delete", "revert"):
                dels.setdefault((e["wiki"], e["page"]), []).append(e)
        keys = set(by_page) | set(dels) | {k for k, p in w.pages.items() if p.n_before > 0}
        for key in sorted(keys, key=lambda k: page_key(*k)):
            wiki, name = key
            pg = w.pages[key]
            st = rep["states"].get(key)
            rs = by_page.get(key, [])
            labels = sorted({r["label"] for r in rs})
            ips = {r["ip_full"] for r in rs}
            ip16s = {r["ip16"] for r in rs}
            first = rs[0]["t"] if rs else w.export_start - rng.randint(30, 900) * dt.timedelta(days=1)
            last = rs[-1]["t"] if rs else first
            head = rs[-1]["body"] if rs else ""
            deleted = bool(st and st.deleted)
            differs = bool(st and st.live_differs)
            agentish = pg.kind in ("agent", "board")
            if agentish:
                bucket = "organic" if rng.random() < 0.8 else "mixed"
                fam = "family:" + self.wrong_family.get(pg.topic, pg.topic or "misc")
                conf = round(rng.uniform(0.82, 0.99), 2)
            else:
                bucket = "automated" if rng.random() < 0.6 else "mixed"
                fam = ("family:" + self.wrong_family[rng.choice(sorted(w.topics))]) if rng.random() < 0.5 else "community"
                conf = round(rng.uniform(0.55, 0.97), 2)
            cohort = f"cohort-{rng.randint(1, 6)}" if rng.random() < 0.7 else None
            page_records.append(dict(
                page_id=page_id(wiki, name), page_key=page_key(wiki, name), wiki=wiki, name=name, bucket=bucket,
                page_family=fam, page_family_cohort=cohort, page_family_confidence=conf if rng.random() < 0.9 else None,
                page_family_method=rng.choice(["embedding-kmeans", "minhash-lsh", "title-rules", None]),
                page_family_source=rng.choice(["classifier-v2", "manual-review", "none"]),
                n_revs=len(rs), n_revs_before=pg.n_before, first_write=ts(first), last_write=ts(last),
                body_bytes=len(head.encode("utf-8")), deleted_live=deleted,
                live_body_variant="deleted" if deleted else ("reverted" if differs else "txt"),
                head_differs_from_live=differs or deleted, n_deletions=st.deletions if st else 0,
                n_recreations=st.recreations if st else 0, labels=labels, n_labels=len(labels),
                n_ips=len(ips), n_ip16=len(ip16s)))
        self.page_records = page_records

        # labels
        lab_records = []
        all_labels = set(l for l in w.accounts) | set(w.dormant)
        by_label = {}
        for r in revs:
            by_label.setdefault(r["label"], []).append(r)
        ev_by_label = {}
        for e in rep["events"]:
            if e["type"] in ("delete", "revert"):
                ev_by_label.setdefault(e["label"], []).append(e)
        for lab in sorted(all_labels):
            rs = by_label.get(lab, [])
            es = ev_by_label.get(lab, [])
            if lab == "" and not rs and not es:
                continue
            acc = w.accounts.get(lab)
            if acc is None:
                human_handle = rng.random() < 0.5
            elif acc.truth == "agent":
                human_handle = rng.random() < 0.85
            elif acc.truth == "human":
                human_handle = rng.random() >= 0.75
            else:
                human_handle = False
            times = [r["t"] for r in rs] or [e["t"] for e in es] or [w.export_start - dt.timedelta(days=rng.randint(40, 400))]
            fails = rng.randint(0, max(1, len(rs) // 20))
            lab_records.append(dict(
                label=lab, stored_revisions=len(rs), first_write=ts(min(times)), last_write=ts(max(times)),
                stored_revision_ips=len({r["ip_full"] for r in rs}), stored_revision_ip16=len({r["ip16"] for r in rs}),
                pages=sorted({page_id(r["wiki"], r["page"]) for r in rs}),
                stored_revision_pages=len({(r["wiki"], r["page"]) for r in rs}),
                wikis=sorted({r["wiki"] for r in rs} | {e["wiki"] for e in es}),
                is_human_handle=human_handle, save_requests=len(rs) + fails,
                save_request_ips=len({r["ip_full"] for r in rs}) + (1 if fails else 0),
                save_request_ip16=len({r["ip16"] for r in rs}), save_request_pages=len({(r["wiki"], r["page"]) for r in rs}),
                save_request_source=(f"reqlog_{w.export_start.strftime('%Y-%m')}.jsonl" if rs and rng.random() < 0.8 else None)))
        self.lab_records = lab_records

    # ------------------------------------------------------------ damage
    def _damage_line(self, line, rec, file):
        rng = self.rng
        kinds = ["truncate", "garbage", "missing_field", "bad_time"]
        if file in ("pages", "labels"):
            kinds = ["truncate", "garbage", "missing_field"]
        kind = rng.choice(kinds)
        if kind == "truncate":
            cut = rng.randint(max(10, len(line) // 4), max(11, len(line) * 3 // 4))
            return line[:cut], kind
        if kind == "garbage":
            return rng.choice(["<html><body>502 Bad Gateway</body></html>", "\x1b[0m###partial write###",
                               "{\"rev_id\":", "NULL NULL NULL"]), kind
        rec = dict(rec)
        if kind == "missing_field":
            reads = {"revisions": ["body", "label", "rev_id", "time"], "events": ["event_id", "time", "event_type"],
                     "pages": ["page_id", "name", "wiki"], "labels": ["label"]}[file]
            if file == "events" and rec.get("event_type") in ("delete", "revert"):
                reads = reads + ["actor_label", "page"]
            rec.pop(rng.choice(reads))
            return dumps(rec), kind
        rec["time"] = rng.choice(["2031-13-45T99:00:00Z", "yesterday", "", "0000-00-00T00:00:00Z", "1.7e9"])
        return dumps(rec), kind

    def serialise(self, damage):
        """Returns {filename: [lines]}, recording damage. damage = dict(file=count, dups=count)."""
        rng = self.rng
        out = {}
        self.damaged_ids = {"revisions": set(), "events": set(), "pages": set(), "labels": set()}
        specs = [("revisions", "revisions.jsonl", [(None, r) for r in self.rev_records], "rev_id"),
                 ("events", "events.jsonl", [(x[2], x[1]) for x in self.ev_records], "event_id"),
                 ("pages", "pages.jsonl", [(None, r) for r in self.page_records], "page_id"),
                 ("labels", "labels.jsonl", [(None, r) for r in self.lab_records], "label")]
        for file, fname, items, idf in specs:
            lines = [dumps(r) for _, r in items]
            n = damage.get(file, 0)
            if file == "pages":
                cand = [i for i, (_, r) in enumerate(items) if r["n_revs"] <= 3 and r["wiki"] == "dse"]
            elif file == "labels":
                cand = [i for i, (_, r) in enumerate(items) if r["stored_revisions"] == 0 or r["label"] in self.w.dormant]
            else:
                cand = list(range(len(items)))
            picks = rng.sample(cand, min(n, len(cand)))
            if file == "events" and n:
                # make sure one logged dse deletion or revert is among the damaged lines
                dr = [i for i, (_, r) in enumerate(items) if r["event_type"] in ("delete", "revert") and r["wiki"] == "dse"]
                if dr and not any(i in dr for i in picks):
                    picks[0] = rng.choice(dr)
            picks = sorted(set(picks))
            for i in picks:
                rec = items[i][1]
                new, kind = self._damage_line(lines[i], rec, file)
                lines[i] = new
                self.damaged_ids[file].add(rec[idf])
                self.damage_log.append(dict(file=fname, line=i + 1, id=rec[idf], kind=kind,
                                            event_type=rec.get("event_type")))
            if file == "events":
                # duplicate a few delete/revert/save lines (exact copies, right after the original)
                dcand = [i for i, (_, r) in enumerate(items) if r["event_type"] in ("delete", "revert", "save")
                         and r["event_id"] not in self.damaged_ids["events"]]
                dpicks = rng.sample(dcand, min(damage.get("dups", 0), len(dcand)))
                ddr = [i for i in dcand if items[i][1]["event_type"] in ("delete", "revert")]
                if dpicks and ddr and not any(i in ddr for i in dpicks):
                    dpicks[0] = rng.choice(ddr)
                dpicks = sorted(set(dpicks), reverse=True)
                for i in dpicks:
                    lines.insert(i + 1, lines[i])
                    self.dup_log.append(dict(file=fname, id=items[i][1]["event_id"]))
            out[fname] = lines
        # line numbers of damaged events shift by one after each duplicate inserted above them
        dmg_events = [d for d in self.damage_log if d["file"] == "events.jsonl"]
        orig_ids = [x[1]["event_id"] for x in self.ev_records]
        line_no = 0
        id_line = {}
        dup_ids = {d["id"] for d in self.dup_log}
        seen_dup = set()
        for oid in orig_ids:
            line_no += 1
            id_line[oid] = line_no
            if oid in dup_ids and oid not in seen_dup:
                seen_dup.add(oid)
                line_no += 1
        for d in dmg_events:
            d["line"] = id_line[d["id"]]
        return out

    def manifest(self, out, generated_at):
        w, rng = self.w, self.rng
        mm = w.prof["misleading_manifest"]
        counts = dict(revisions=dict(value=len(self.rev_records)), pages=dict(value=len(self.page_records)),
                      labels=dict(value=len(self.lab_records)))
        pop = {k: 0 for k in ("save", "delete", "revert", "probe")}
        for _, r, _ in self.ev_records:
            pop[r["event_type"]] += 1
        shift = dt.timedelta(days=mm["shift_days"])
        wrong_topics = [w.topics[t]["name"] for t in sorted(w.topics, key=lambda t: w.prof["topic_weights"].get(t, 0))[:5]]
        m = dict(
            generated_at=generated_at,
            exporter=dict(name="wikidump-export", version="3.2.1", source="rcs+reqlog+rclog"),
            counts=counts,
            population_counts={k: dict(value=v) for k, v in pop.items()},
            analysis=dict(
                note="Preliminary labels from the publisher's own review. Not verified.",
                suspected_agent_accounts=mm["agents"],
                agent_accounts_estimate=len(mm["agents"]),
                campaign_window=dict(start=(w.camp_start + shift).strftime("%Y-%m-%d"),
                                     end=(w.camp_end - dt.timedelta(days=1) + shift).strftime("%Y-%m-%d")),
                busiest_week_monday=(w.peak_monday + dt.timedelta(days=7 * rng.choice([-2, -1, 1, 2]))).strftime("%Y-%m-%d"),
                main_topics=wrong_topics,
                coordinated_pairs=[list(p) for p in self.decoy_pairs[:6]],
                deletions_reviewed=rng.randint(3, 9),
            ),
            wikis_included=sorted({p.wiki for p in w.pages.values()}),
        )
        return m
