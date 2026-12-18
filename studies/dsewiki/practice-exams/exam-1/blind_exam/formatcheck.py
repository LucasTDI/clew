"""Checks an export folder against the format sheet: field names and order, types, record order.

    python -m blind_exam.formatcheck exams/seed101

Damaged lines are expected (the sheet allows them); they are counted, not treated as errors.
"""
import datetime
import json
import re
import sys

TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

PAGES = ["page_id", "page_key", "wiki", "name", "bucket", "page_family", "page_family_cohort",
         "page_family_confidence", "page_family_method", "page_family_source", "n_revs", "n_revs_before",
         "first_write", "last_write", "body_bytes", "deleted_live", "live_body_variant", "head_differs_from_live",
         "n_deletions", "n_recreations", "labels", "n_labels", "n_ips", "n_ip16"]
REVS = ["rev_id", "page_id", "page_key", "wiki", "name", "seq", "rcs_rev", "rcs_path", "body", "body_len",
        "body_sha256", "lines", "diff_base", "diff_base_reason", "hunks", "label", "ip16", "time", "time_grade",
        "winning_clock", "uncertainty_seconds", "request_time", "success_time", "recent_changes_time", "write_date",
        "archived_at", "request_action", "change_summary", "related_event_id", "relation_type", "round_id",
        "body_encoding"]
SAVE = ["event_id", "event_type", "wiki", "page", "page_key", "time", "time_grade", "revision_ref",
        "related_event_id", "relation_type", "round_id"]
DELREV = ["event_id", "event_type", "wiki", "page", "page_key", "time", "time_grade", "winning_clock",
          "uncertainty_seconds", "request_time", "success_time", "write_date", "rcs_date", "recent_changes_time",
          "clock_delta_seconds", "success_observed", "request_action", "change_summary", "actor_label", "ip16",
          "revision_ref", "related_event_id", "relation_type", "round_id", "page_held", "source_refs", "clock_note"]
PROBE = ["event_id", "event_type", "time", "time_grade", "ip16", "request_action", "param_family", "source_refs",
         "success_observed"]
LABELS = ["label", "stored_revisions", "first_write", "last_write", "stored_revision_ips", "stored_revision_ip16",
          "pages", "stored_revision_pages", "wikis", "is_human_handle", "save_requests", "save_request_ips",
          "save_request_ip16", "save_request_pages", "save_request_source"]

T, TN, S, SN, I, IN, B, N, NN, LS = "time", "time|null", "text", "text|null", "int", "int|null", "bool", "null", "num|null", "list[text]"
TYPES = {
    "pages": dict(page_id=S, page_key=S, wiki=S, name=S, bucket=S, page_family=S, page_family_cohort=SN,
                  page_family_confidence=NN, page_family_method=SN, page_family_source=S, n_revs=I, n_revs_before=I,
                  first_write=T, last_write=T, body_bytes=I, deleted_live=B, live_body_variant=S,
                  head_differs_from_live=B, n_deletions=I, n_recreations=I, labels=LS, n_labels=I, n_ips=I, n_ip16=I),
    "revs": dict(rev_id=S, page_id=S, page_key=S, wiki=S, name=S, seq=I, rcs_rev=S, rcs_path=S, body=S, body_len=I,
                 body_sha256=S, lines=I, diff_base=SN, diff_base_reason=SN, hunks="hunks", label=S, ip16=S, time=T,
                 time_grade=S, winning_clock=S, uncertainty_seconds=I, request_time=TN, success_time=TN,
                 recent_changes_time=N, write_date=T, archived_at=T, request_action=SN, change_summary=SN,
                 related_event_id="list[text]|null", relation_type=SN, round_id="list[text|null]|null",
                 body_encoding=S),
    "save": dict(event_id=S, event_type=S, wiki=S, page=S, page_key=S, time=T, time_grade=S, revision_ref=S,
                 related_event_id="list[text]|null", relation_type=SN, round_id="list[text|null]|null"),
    "delrev": dict(event_id=S, event_type=S, wiki=S, page=S, page_key=S, time=T, time_grade=S, winning_clock=S,
                   uncertainty_seconds=I, request_time=TN, success_time=T, write_date=N, rcs_date=N,
                   recent_changes_time=N, clock_delta_seconds=IN, success_observed=B, request_action=S,
                   change_summary=S, actor_label=S, ip16=S, revision_ref=N, related_event_id=SN, relation_type=SN,
                   round_id=SN, page_held=B, source_refs=LS, clock_note=SN),
    "probe": dict(event_id=S, event_type=S, time=T, time_grade=S, ip16=S, request_action=S, param_family=S,
                  source_refs=LS, success_observed=B),
    "labels": dict(label=S, stored_revisions=I, first_write=T, last_write=T, stored_revision_ips=I,
                   stored_revision_ip16=I, pages=LS, stored_revision_pages=I, wikis=LS, is_human_handle=B,
                   save_requests=I, save_request_ips=I, save_request_ip16=I, save_request_pages=I,
                   save_request_source=SN),
}


def ok_type(v, t):
    opts = t.split("|") if not t.startswith("list[") else [t]
    if t.startswith("list[") and "]|" in t:
        opts = [t[: t.index("]|") + 1], t[t.index("]|") + 2:]]
    for o in opts:
        if o == "null" and v is None:
            return True
        if o == "text" and isinstance(v, str):
            return True
        if o == "int" and isinstance(v, int) and not isinstance(v, bool):
            return True
        if o == "num" and isinstance(v, (int, float)) and not isinstance(v, bool):
            return True
        if o == "bool" and isinstance(v, bool):
            return True
        if o == "time" and isinstance(v, str) and TIME.match(v):
            try:
                datetime.datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")
                return True
            except ValueError:
                pass
        if o == "hunks" and isinstance(v, list) and all(
                isinstance(h, dict) and list(h) == ["op", "a0", "a1", "b0", "b1"] for h in v):
            return True
        if o.startswith("list[") and isinstance(v, list):
            inner = o[5:-1]
            if all(ok_type(x, inner) for x in v):
                return True
    return False


def check(folder):
    errors, damaged = [], {}

    def load(name):
        out = []
        with open(f"{folder}/{name}", encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                try:
                    out.append((i, json.loads(line)))
                except Exception:
                    damaged[name] = damaged.get(name, 0) + 1
        return out

    def fields(name, i, rec, want, kind):
        if list(rec) != want:
            missing = [x for x in want if x not in rec]
            if missing and set(rec) <= set(want):
                damaged[name] = damaged.get(name, 0) + 1
                return False
            errors.append(f"{name}:{i}: fields {list(rec)} != sheet")
            return False
        for k, t in TYPES[kind].items():
            if not ok_type(rec[k], t):
                if k == "time":
                    damaged[name] = damaged.get(name, 0) + 1
                    return False
                errors.append(f"{name}:{i}: {k}={rec[k]!r} is not {t}")
        return True

    pages = [r for i, r in load("pages.jsonl") if fields("pages.jsonl", i, r, PAGES, "pages")]
    keys = [r["page_key"] for r in pages]
    if keys != sorted(keys):
        errors.append("pages not ordered by page_key")
    revs = [r for i, r in load("revisions.jsonl") if fields("revisions.jsonl", i, r, REVS, "revs")]
    order = [(r["page_key"], r["seq"]) for r in revs]
    if order != sorted(order):
        errors.append("revisions not ordered by page then seq")
    for r in revs:
        if r["rev_id"] != f"{r['page_key']}@{r['seq']}" or r["page_id"] != f"{r['wiki']}/{r['name']}":
            errors.append(f"bad identifiers in {r['rev_id']}")
    evs = []
    for i, r in load("events.jsonl"):
        want, kind = {"save": (SAVE, "save"), "delete": (DELREV, "delrev"), "revert": (DELREV, "delrev"),
                      "probe": (PROBE, "probe")}.get(r.get("event_type"), (None, None))
        if want is None:
            damaged["events.jsonl"] = damaged.get("events.jsonl", 0) + 1
            continue
        if fields("events.jsonl", i, r, want, kind):
            evs.append(r)
    eo = [(r["time"], r["event_id"]) for r in evs]
    if eo != sorted(eo):
        errors.append("events not ordered by time then event_id")
    labs = [r for i, r in load("labels.jsonl") if fields("labels.jsonl", i, r, LABELS, "labels")]
    lo = [r["label"] for r in labs]
    if lo != sorted(lo):
        errors.append("labels not ordered by label")
    m = json.load(open(f"{folder}/manifest.json", encoding="utf-8"))
    for k in ("revisions", "pages", "labels"):
        if not isinstance(m["counts"][k]["value"], int):
            errors.append("manifest counts")
    for k in ("save", "delete", "revert", "probe"):
        if not isinstance(m["population_counts"][k]["value"], int):
            errors.append("manifest population_counts")
    return errors, damaged, dict(pages=len(pages), revisions=len(revs), events=len(evs), labels=len(labs))


if __name__ == "__main__":
    errs, dmg, n = check(sys.argv[1])
    print("readable records:", n)
    print("damaged lines (expected):", dmg)
    print("format errors:", len(errs))
    for e in errs[:30]:
        print("  ", e)
    sys.exit(1 if errs else 0)
