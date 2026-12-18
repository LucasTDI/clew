# Run record: Unspool v0.1 on the DSEWiki export

This records the single real run required by section 8, step 4 of the
[test plan](../test-plan.md). It was written before the reference was read.
It holds no results.

## The run

| Item | Value |
| --- | --- |
| Tool | Unspool, by Clew, version 0.1.0 |
| Unspool commit | `1c4984ee0cbef5f09da6da91af6401a3eeec154b` (tag `v0.1`) |
| Run started (UTC) | 18 December 2026, 02:58:43 (`2026-12-18T02:58:43Z`) |
| Number of runs on the real export | 1 |
| Raw outputs committed to the private Unspool repository | commit `d0a0bcfc80b269f91745f18446c9b4d09e5312c8` |
| Output checksums | [`output-checksums.sha256`](output-checksums.sha256), one line per output file |

## Input fingerprints (SHA-256)

All five match the checksums published with the export and recorded in section 4 of the test plan.

| File | SHA-256 |
| --- | --- |
| `pages.jsonl` | `92b296170b496b836cdf5ef783bed9465d2d75db7e1a0becec1c36c8b7c42cfd` |
| `revisions.jsonl` | `60df4a515178230aa952d9f64f6215aea4bd95ab2f05e31e484cf9b887e3f793` |
| `events.jsonl` | `588584295f1c4a7c3d90b04075ab151504f165ff069534d935cda08853ec28b1` |
| `labels.jsonl` | `d94aecd84baecda46344f5b8726a95a9c81e7e41a1c0969fc89a90c8906f0388` |
| `manifest.json` | `b6d53e16b5d9a6a0a98d4577238835ee7a574d7d10a8f1312330b4e626c6ba2b` |

## Records set aside

| Item | Count |
| --- | --- |
| Exact duplicate lines removed | 0 |
| Lines skipped as unreadable | 0 |
| Records left out as out of scope (other wikis; test plan section 4) | 3,047 (1,188 edits, 1,188 save events, 671 pages) |

No duplicate lines were found, so no entry in the Deviations log is needed for them.

## Library versions

Python 3.13.18, pandas 3.0.5, numpy 2.5.3, scikit-learn 1.10.0, scipy 1.18.1, threadpoolctl 3.8.0.

## Notes

- Before the run, the code was checked to be exactly tag `v0.1`, with no local changes.
- `run-info.json` in the outputs records the commit as `1c4984e… (with uncommitted changes)`.
  The only uncommitted item was the run's own new output folder, which Unspool had
  already begun writing when it recorded the commit. No code differed from the tag. The
  outputs have not been edited to correct this, because outputs are never edited by hand.
- The outputs commit in the Unspool repository adds the output folder only. No code
  file differs between it and tag `v0.1`.
- The checksum file includes `private/account-names.csv`. That file itself is not
  committed anywhere; only its checksum is recorded.
- The outputs are in a private repository. Page names appear in them, and some page
  names contain account names, so the outputs must be redacted before any part is
  published.
