# Addendum to pass-06 — closing-tip parity and the red of record

Dated correction, tick `chimera-v2-releng-2026-12-08-18-51-00`, written 2026-12-08T19:20Z.
Read with `release-readiness-2026-12-08T1851-pass06.md`; nothing in that artifact is retracted.

## What moved after the main artifact was written

The artifact measured at the authority tip `b5d7ac807bca4500768434192719515b2cb748e7`. Its own
carriers then advanced the tip twice:

- `9b44fdd` — this pass's evidence artifact (docs/evidence only).
- `0200ee3` — this pass's board carrier (two new rows, two row notes, three audit events).

Both remotes were re-synced and read back after the board carrier landed: `ls-remote` on
`origin` and on `github` both return `0200ee3b0ea21b2fb5548dae90671c65ef8281d0`. Parity at the
closing tip is therefore MET, not merely at the measured tip. gitleaks over the carrier range
`b5d7ac8..0200ee3` (2 commits) reported no leaks before the mirror push.

## Red of record for the closing tip

Push-event run **48138798654** on `0200ee3b0ea21b2fb5548dae90671c65ef8281d0` completed
failure with the SAME two arms as run 48136056846 on `b5d7ac8`:

- lint job `147734440717` — `Found 13 errors`, the identical set at the identical locations
  (`.coding-hermes/board/evidence/docs-2026-12-08-tick-16-52-55/rate-limit-probe.py`,
  `.coding-hermes/board/evidence/docs-2026-12-08-tick-17-37-01/keyless-probe.py`).
- test 3.11 / 3.12 / 3.13 — failure, same `tests/test_docs_index.py` invariant on the same
  stranded run log.
- packaging-smoke / integration / publish / release-verify — skipped by the red.

Two tips differing only by bookkeeping paths producing a byte-identical lint signature is the
definition of one known red, not a new finding: the red of record for the closing tip is
48138798654, and its owning rows are unchanged (RELEASE-FINDING-2026-12-08-001 for the ruff
scope, DOC-2-R2 for the run-log index entry).

## Standing statement about trailing carriers

This addendum is itself a docs carrier and lands one bookkeeping commit ahead of the mirror
until the next sync; the delivery message carries the final `ls-remote` receipt for both
remotes. No product path, tag, or Release object was touched by this pass.

## Decision unchanged

**NO CUT.** Gate order at close: (1) the two bookkeeping CI reds above, (2) v0.4.0 notes
material, (3) owner authorization on candidate `72511bcc27c3b5381701986af77d62a9596b1179`.
