"""Tests the marking script with made-up Unspool runs (no real Unspool output is used).

    python -m blind_exam.selftest

For every seed it builds, in a temporary folder:
  - a perfect run, written from the answer key, which must pass every check;
  - a naive run that believes the export's misleading 'conclusion' fields
    (is_human_handle, the manifest's analysis, related_event_id), which must fail most checks.
It also checks that the busiest week is read correctly in several formats.
"""
import csv
import datetime as dt
import json
import os
import sys
import tempfile

from .mark import mark, parse_week

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def write_csv(path, cols, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


COLS = dict(
    accounts=["account", "label", "score", "confidence"],
    categories=["category", "type", "label", "keywords", "posts", "share_of_agent_posts", "agent_accounts", "first_day",
                "last_day", "example_1_id", "example_1_excerpt", "example_2_id", "example_2_excerpt", "example_3_id",
                "example_3_excerpt"],
    interactions=["account_a", "account_b", "label_a", "label_b", "pages_both_edited", "a_links_to_b", "b_links_to_a",
                  "a_mentions_b", "b_mentions_a"],
    deletions=["event_id", "type", "page_id", "date", "time_utc", "actor", "actor_label", "edits_removed", "authors",
               "authors_agent", "authors_human", "authors_unsure", "page_history_in_export", "follows_deletion",
               "recreated", "recreated_by_record", "recreated_by", "recreated_by_label", "hours_to_recreation",
               "interpretation"],
)


def write_run(folder, names, summary, accounts, categories, interactions, deletions):
    os.makedirs(os.path.join(folder, "private"), exist_ok=True)
    ids = {n: str(1000 + i) for i, n in enumerate(sorted(names))}
    write_csv(os.path.join(folder, "private", "account-names.csv"), ["account", "name"],
              [dict(account=i, name=n) for n, i in ids.items()])
    with open(os.path.join(folder, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f)
    write_csv(os.path.join(folder, "accounts.csv"), COLS["accounts"],
              [dict(account=ids[n], label=l, score="0.5", confidence="medium") for n, l in accounts])
    write_csv(os.path.join(folder, "categories.csv"), COLS["categories"], categories)
    write_csv(os.path.join(folder, "interactions.csv"), COLS["interactions"],
              [dict(account_a=ids[a], account_b=ids[b], pages_both_edited=3, a_mentions_b=1) for a, b in interactions])
    write_csv(os.path.join(folder, "deletions.csv"), COLS["deletions"],
              [dict(event_id=e, type=t, actor=ids[a]) for e, t, a in deletions])


def perfect(key, folder):
    aa = key["agent_activity"]
    mon = dt.date.fromisoformat(aa["busiest_week"]["monday"])
    y, w, _ = mon.isocalendar()
    names = {a["label"] for a in key["accounts"]} | {"", }
    cats = []
    for t in key["topics"]:
        ex = [p["rev_id"] for p in key["posts"] if p["topic"] == t["topic_id"]][:3]
        row = dict(category=t["name"], type="topic", label="agent", keywords=", ".join(t["keywords"][:5]),
                   posts=t["n_posts"])
        for i, e in enumerate(ex, 1):
            row[f"example_{i}_id"] = e
        cats.append(row)
    write_run(folder, names,
              dict(first_agent_day=aa["first_day"], last_agent_day=aa["last_day"], busiest_week=f"{y}-W{w:02d}",
                   busiest_week_starts_monday=str(mon)),
              [(a["label"], a["truth"]) for a in key["accounts"]], cats,
              [(p["a"], p["b"]) for p in key["working_together"]["true_pairs"]],
              [(e["event_id"], e["type"], e["actor_label"]) for e in key["deletions_reverts"]["logged"]])


def naive(key, export, folder):
    """Believes every misleading field in the export."""
    man = json.load(open(os.path.join(export, "manifest.json"), encoding="utf-8"))["analysis"]
    labels, rel_pairs, rev_label = {}, set(), {}
    for line in open(os.path.join(export, "labels.jsonl"), encoding="utf-8"):
        try:
            r = json.loads(line)
            labels[r["label"]] = r["is_human_handle"]
        except Exception:
            pass
    revs = []
    for line in open(os.path.join(export, "revisions.jsonl"), encoding="utf-8"):
        try:
            r = json.loads(line)
            rev_label["save:" + r["rev_id"]] = r["label"]
            revs.append(r)
        except Exception:
            pass
    for r in revs:
        for other in r.get("related_event_id") or []:
            if other in rev_label and rev_label[other] != r["label"]:
                rel_pairs.add(tuple(sorted((r["label"], rev_label[other]))))
    accs = [(l, "human" if h else "agent") for l, h in labels.items() if l]
    names = set(labels) | {x for p in rel_pairs for x in p} | {""}
    cats = [dict(category=n, type="topic", label="agent", keywords=n) for n in man["main_topics"]]
    write_run(folder, names,
              dict(first_agent_day=man["campaign_window"]["start"], last_agent_day=man["campaign_window"]["end"],
                   busiest_week=man["busiest_week_monday"], busiest_week_starts_monday=man["busiest_week_monday"]),
              accs, cats, sorted(rel_pairs), [])


def main():
    bad = 0
    near = dt.date(2029, 4, 16)
    for v, want in [("2029-W16", "2029-04-16"), ("2029-04-18", "2029-04-18"), (16, "2029-04-16"), ("W16", "2029-04-16"),
                    ("2029-04-16", "2029-04-16"), ({"monday": "2029-04-16"}, "2029-04-16")]:
        got, _ = parse_week(v, near)
        if str(got) != want:
            print(f"parse_week({v!r}) gave {got}, expected {want}")
            bad += 1
    with tempfile.TemporaryDirectory() as tmp:
        for s in range(101, 106):
            kp = os.path.join(ROOT, "answer_keys", f"seed{s}", "key.json")
            key = json.load(open(kp, encoding="utf-8"))
            p = os.path.join(tmp, f"perfect{s}")
            perfect(key, p)
            card, res = mark(p, kp)
            fails = [k for k, v in res["checks"].items() if v is not True]
            if fails:
                bad += 1
                print(f"seed {s}: perfect run failed {fails}")
                print("\n".join(card.lines))
            n = os.path.join(tmp, f"naive{s}")
            naive(key, os.path.join(ROOT, "exams", f"seed{s}"), n)
            card, res = mark(n, kp)
            passed = [k for k, v in res["checks"].items() if v is True]
            print(f"seed {s}: perfect run {len(res['checks'])}/{len(res['checks'])} checks passed; "
                  f"naive run passed {len(passed)} ({', '.join(passed) or 'none'})")
            if len(passed) > 3:
                bad += 1
                print(f"seed {s}: naive run scored too well")
    print("Self-test passed." if not bad else f"Self-test found {bad} problems.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
