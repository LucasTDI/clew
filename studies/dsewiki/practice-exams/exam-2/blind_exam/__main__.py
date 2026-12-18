"""Make one blind-exam dataset and its sealed answer key.

    python -m blind_exam --seed 201 --out exams/seed201
    python -m blind_exam --all            (seeds 201 to 205)

The five export files go into --out. The answer key goes into a separate
folder, answer_keys/<same name>, next to the exams folder (or --key).
Nothing about the answers is printed.
"""
import argparse
import os

from .export import export
from .scenarios import build


def make(seed, out, key=None):
    out = os.path.abspath(out)
    key = key or os.path.join(os.path.dirname(os.path.dirname(out)), "answer_keys", os.path.basename(out))
    n = export(build(seed), out, key)
    print("seed %d: wrote %d pages, %d revisions, %d events, %d account names to %s" %
          (seed, n["pages"], n["revisions"], n["events"], n["labels"], out))
    print("          answer key (sealed) written to %s" % key)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--out")
    ap.add_argument("--key", help="folder for the answer key (default: answer_keys/<name of --out>)")
    ap.add_argument("--all", action="store_true", help="make seeds 201 to 205 under exams/")
    a = ap.parse_args()
    if a.all:
        for s in range(201, 206):
            make(s, os.path.join("exams", "seed%d" % s))
    elif a.seed is not None and a.out:
        make(a.seed, a.out, a.key)
    else:
        ap.error("give --seed and --out, or --all")


if __name__ == "__main__":
    main()
