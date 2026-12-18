"""Make one practice dataset and its sealed answer key.

    python -m blind_exam --seed 101 --out exams/seed101
    python -m blind_exam --all            # seeds 101 to 105 into exams/ and answer_keys/

The export goes to --out. The answer key goes to a separate folder (default
answer_keys/seed<N>), never inside the export folder.
"""
import argparse
import json
import os
import sys

from .export import Exporter, dumps
from .key import build_key
from .replay import replay
from .sim import World

GENERATOR_VERSION = "1.0"
MAX_ATTEMPTS = 60


def make(seed):
    last = None
    for attempt in range(MAX_ATTEMPTS):
        w = World(seed, attempt).run()
        rep = replay(w)
        ex = Exporter(w, rep)
        ex.build()
        files = ex.serialise(w.prof["damage"])
        key, problems = build_key(w, rep, ex)
        if not problems:
            key["attempt"] = attempt
            key["generator_version"] = GENERATOR_VERSION
            gen_at = (w.export_end + __import__("datetime").timedelta(days=9)).strftime("%Y-%m-%dT00:00:00Z")
            files["manifest.json"] = ex.manifest(files, gen_at)
            return files, key, w
        last = problems
        if os.environ.get("BLIND_EXAM_DEBUG"):
            print(f"  seed {seed} attempt {attempt}: {problems}", file=sys.stderr)
    raise SystemExit(f"seed {seed}: no clean world after {MAX_ATTEMPTS} attempts; last problems: {last}")


def write(seed, out, key_out):
    files, key, w = make(seed)
    os.makedirs(out, exist_ok=True)
    os.makedirs(key_out, exist_ok=True)
    if os.path.abspath(key_out).startswith(os.path.abspath(out) + os.sep):
        raise SystemExit("the answer key folder must not be inside the export folder")
    for name, content in files.items():
        path = os.path.join(out, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            if name == "manifest.json":
                f.write(json.dumps(content, ensure_ascii=False, indent=1) + "\n")
            else:
                f.write("\n".join(content) + "\n")
    with open(os.path.join(key_out, "key.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(key, ensure_ascii=False, indent=1) + "\n")
    s = key["agent_activity"]
    print(f"seed {seed}: {len(files['revisions.jsonl'])} revision lines, {len(files['events.jsonl'])} event lines, "
          f"{len(files['pages.jsonl'])} pages, {len(files['labels.jsonl'])} labels -> {out}  (key -> {key_out})")


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m blind_exam", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seed", type=int)
    p.add_argument("--out")
    p.add_argument("--key-out")
    p.add_argument("--all", action="store_true", help="make seeds 101 to 105")
    a = p.parse_args(argv)
    if a.all:
        for s in range(101, 106):
            write(s, os.path.join("exams", f"seed{s}"), os.path.join("answer_keys", f"seed{s}"))
        return
    if a.seed is None or not a.out:
        p.error("give --seed and --out, or --all")
    write(a.seed, a.out, a.key_out or os.path.join("answer_keys", f"seed{a.seed}"))


if __name__ == "__main__":
    main()
