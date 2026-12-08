# Provenance receipt — chimera-v2-dogfood-2026-12-08-01-13-45

Fourth delivery of this lane tonight: run36 tick 2026-12-07-22-57-39 (MCP walk),
run37 tick 2026-12-08-00-22-22 (CLI walk, PROMISING-BUT-ROUGH, rows
DF-CHIMERA-V2-138..143), and the 00-50-02 provenance close (commit ccd3a27).
Dispatch census for this tick (re-fire-census.py, named flags): inbound 0,
turn_context 1, delivery count 1 — no duplicate stand-down beyond its own
precedents; this fire continues the same lane lineage one tick later.

## Product delta

`git diff --stat 9a679a5..HEAD` (run-37 graded tree -> HEAD d2ad884): 32 files,
all records paths (evidence/, docs/dogfood/, skills/, docs/README.md).
Product-path diff (src/ scripts/ tests/ pyproject.toml Dockerfile* Makefile)
between run-37 tree and HEAD is EMPTY.

Live-deploy parity, measured fresh this fire (health-parity.txt):
`GET :8765/health` at 2026-12-08T01:20:38Z -> status alive, commit f708e92,
version 0.4.0. f708e92 IS an ancestor of HEAD d2ad884 and the material diff
f708e92..HEAD over product paths is empty (33 files changed, all records).
So the deployed product a user actually reaches is the product run 37 graded
by identity, i.e. CODE-CURRENT by the material-path rule. No reload owed.

## Working-tree note

The checkout carries pre-existing NON-dogfood dirt (pyproject.toml, uv.lock,
tests/test_dev_extra_deps.py, reports/model_sync_weekly.md, .gitreins/tasks.yaml
modified; untracked .coding-hermes/waves/chimera-v2-foreman-2026-12-07-22-48-50.json,
.gitreins/rescued-*). A concurrent foreman wave is the likely writer; this lane
touched none of it and grades the committed tree (HEAD == origin/main, 0/0
divergence).

## Row re-derivation (from the committed board blob, not the working copy)

DF-CHIMERA-V2-138/139 (P1) and 140/141/142/143 (P2): all pending, worktree/branch
null, unclaimed. Evidence pointers resolve at HEAD (pointer-check.txt: cold.json,
warm_live.json, server_curls.txt, prior provenance receipt + census all OK).
Because the product is byte-identical to the tree run 37 graded, its verified
pins hold by identity — no re-probe owed, no new row minted.

Carried-now note for the owning foreman: DF-CHIMERA-V2-134 (stale-deploy row,
filed when :8765 ran f0a34a2 behind HEAD) — this fire measured the live instance
on f708e92 with an EMPTY product-path diff to HEAD, i.e. its stale-deploy premise
is currently satisfied again; row left untouched (pending), this receipt is the
evidence. DF-CHIMERA-V2-98 (same class) is complete at HEAD.

## Install leg

SKIPPED-install-bunker, fourth consecutive fire, refusing to burn a fourth
identical attempt: the lifecycle guard refused `bunker-qa.sh launch` with the
byte-identical "scan budget was exhausted (remote reads at depth 1)" on runs 36
and 37 and the 00-50-02 fire — the durable blocker of record per the dogfood
doctrine (byte-identical refusal = stop retrying). Host reachability is proven
fresh in bunker-census.txt: 18 servers registered / 6 declared, 8 ONLINE,
including bunker-mvp and bunker-las-02/03. The cell class stays owned by
SKIPPED-INSTALL-CHIMERA-V2-22 (pending, unclaimed); a skip audit event is
appended to that row citing this census + the carried refusal. No sibling
skip row minted.

## Perf

No PERF row, deliberately. Reused as prior work (product byte-identical, so the
numbers hold by identity, not re-measured): run 37 measured warm simple wall
148.9 s = dispatch 3.9 s + worker 77.5 s + aggregator 66.3 s, product overhead
~1.3 s; cold discovery +2.5 s; run 34 bounded product overhead <=0.55 s by stub
floor. Every felt latency is provider inference on heavyweight prompts, not
product code. No Chimera-owned wait a user feels beyond that; profile targets
would profile a sleep.

## Receipts this fire

- bunker-census.txt — fresh `bunker status --all` (18/6 registered/declared, 8 ONLINE)
- health-parity.txt — live /health + ancestor + empty material diff
- pointer-check.txt — run-37 evidence pointers resolve at HEAD, row states re-derived
- record: DuckBrain key /dogfood/chimera-v2/2026-12-08-01-13-45 (namespace chimera-v2)
- log: .coding-hermes/dogfood-log.md append (guarded helper)
- board: skip audit event on SKIPPED-INSTALL-CHIMERA-V2-22 (no new rows)
