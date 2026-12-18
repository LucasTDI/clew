"""Checks that the generator still makes exactly the same files for seeds 101 to 105.

    python -m blind_exam.verify

It rebuilds every dataset and answer key in a temporary folder and compares each file's
fingerprint (SHA-256) with CHECKSUMS.sha256. It also runs the format check on each export.
"""
import hashlib
import os
import sys
import tempfile

from . import formatcheck
from .__main__ import write


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    want = {}
    with open(os.path.join(root, "CHECKSUMS.sha256"), encoding="utf-8") as f:
        for line in f:
            digest, name = line.split(None, 1)
            want[name.strip()] = digest
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for s in range(101, 106):
            write(s, os.path.join(tmp, "exams", f"seed{s}"), os.path.join(tmp, "answer_keys", f"seed{s}"))
            errs, _, _ = formatcheck.check(os.path.join(tmp, "exams", f"seed{s}"))
            if errs:
                print(f"seed {s}: {len(errs)} format errors")
                bad += 1
        for name, digest in sorted(want.items()):
            got = sha(os.path.join(tmp, name))
            if got != digest:
                print("DIFFERENT:", name)
                bad += 1
    print("All files identical and in the right format." if not bad else f"{bad} problems found.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
