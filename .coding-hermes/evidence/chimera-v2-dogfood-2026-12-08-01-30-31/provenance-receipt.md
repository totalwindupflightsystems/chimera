# Provenance receipt — chimera-v2-dogfood-2026-12-08-01-30-31

Fifth delivery of this lane tonight: run36 tick 2026-12-07-22-57-39 (MCP walk),
run37 tick 2026-12-08-00-22-22 (CLI walk, PROMISING-BUT-ROUGH, rows
DF-CHIMERA-V2-138..143), the 00-50-02 provenance close (ccd3a27) and the
01-13-45 provenance close (988212b, delta-corrected in da14023). Dispatch
census for this tick (re-fire-census.py, named flags): inbound 0, turn_context 1,
delivery count 1 — this fire continues the same lane lineage one tick later,
records-only.

## Product delta

`git diff --stat 988212b..da14023` (run-38 landing -> the tip this fire
measured): 1 file, the dogfood-log ch:trace correction (records only).
Product-path diff (src/ scripts/ tests/ pyproject.toml Dockerfile* Makefile)
between those tips is EMPTY. At measurement HEAD da14023 == origin/main
(0 0). Mid-run movement: sibling harvester commit 3d59d69 then landed and was
pushed, carrying exactly events.jsonl +1 line — THIS fire's skip audit event
3158, byte-for-byte — nothing else (records-only). Re-verified at the new tip:
988212b..3d59d69 product-path diff EMPTY, f708e92 still an ancestor of 3d59d69.
3d59d69 is the named carrier of this fire's board event.

Live-deploy parity, measured fresh this fire (health-parity.txt):
`GET :8765/health` at 2026-12-08T01:36:12Z -> status alive, commit f708e92,
version 0.4.0. f708e92 IS an ancestor of HEAD da14023 and the material diff
f708e92..HEAD over product paths is empty (37 files changed, all records).
The deployed product a user actually reaches is the product run 37 graded by
identity = CODE-CURRENT by the material-path rule. No reload owed.

## Working-tree note

The checkout carries pre-existing NON-dogfood dirt (pyproject.toml, uv.lock,
tests/test_dev_extra_deps.py, reports/model_sync_weekly.md, .gitreins/tasks.yaml
modified; untracked .coding-hermes/waves/chimera-v2-foreman-2026-12-07-22-48-50.json,
.gitreins/rescued-*, .gitreins/verdicts/, roster/). A concurrent foreman wave is
the likely writer; this lane touched none of it and grades the committed tree
(HEAD == origin/main).

## Row re-derivation (from the committed board blob, not the working copy)

DF-CHIMERA-V2-134, 136, 137 (carried), 138/139 (P1) and 140/141/142/143 (P2),
plus owner row SKIPPED-INSTALL-CHIMERA-V2-22: all pending, worktree/branch null,
unclaimed. DF-CHIMERA-V2-135 is complete (worktree wt/DF-CHIMERA-V2-135).
Evidence pointers resolve at origin/main (pointer-check.txt: 9 checked, 9 OK,
0 dead). Because the product is byte-identical to the tree run 37 graded, its
verified pins hold by identity — no re-probe owed, no new row minted.

Carried-now note for the owning foreman: DF-CHIMERA-V2-134 (stale-deploy row) —
this fire measured the live instance on f708e92 with an EMPTY product-path diff
to HEAD, i.e. its stale-deploy premise is currently satisfied again; row left
untouched (pending), this receipt is the evidence. DF-CHIMERA-V2-98 (same
class) is complete at HEAD.

## Install leg

SKIPPED-install-bunker, fifth consecutive fire, refusing a fifth byte-identical
attempt: the lifecycle guard refusal "scan budget was exhausted (remote reads at
depth 1)" (verbatim quote committed at
docs/dogfood/2026-12-07-232913-mcp-consumer.md) is the durable blocker of record
on runs 36/37/00-50-02/01-13-45 — not retried per the dogfood doctrine.
Host reachability is proven fresh in bunker-census.txt: 18 servers registered /
6 declared, 8 ONLINE / 10 OFFLINE, one malformed record named (hermes-fleet-01:
cert_pin 62 hex vs 64 required; aggregate exit 0, usable rows for all other
hosts). The cell class stays owned by SKIPPED-INSTALL-CHIMERA-V2-22 (pending,
unclaimed); skip audit event 3158 appended to that row citing this census + the
carried refusal. No sibling skip row minted.

## Perf

No PERF row, deliberately. Reused as prior work (product byte-identical, so the
numbers hold by identity), with primary evidence re-derived from the committed
bundle: warm_live.json trace = dispatch 3851 ms + worker_1 77478 ms +
aggregator 66298 ms; warm_live.stderr.log /usr/bin/time wall 2:28.94
(= 148.94 s); product overhead ~1.3 s; run-34 stub floor bounds overhead
<=0.55 s. Records correction on the carried cold figure: cold.json dispatch
5674 ms vs warm 3851 ms re-derives +1.8 s — the prior entries' "+2.5 s cold
discovery" does not re-derive from the committed files; the cold arm's wall
7.97 s is dominated by the dead-provider failure path (DF-CHIMERA-V2-138) and
is not comparable to the warm wall. Every felt latency is provider inference on
heavyweight prompts, not product code; profile targets would profile a sleep.

## Dispatch cadence observation

Scheduler rows for chimera-v2-dogfood show three fires in ~40 min tonight
(00-50-02, 01-13-45, 01-30-31) against cooldown_s 259200. Each prior fire
completed cleanly (outcome=committed). Disclosed as a scheduler-plane fact for
the fleet owner; the lane cannot diagnose its own dispatch engine. Prior
receipts stacked on an unchanged tree add nothing — the re-fire cadence is the
fact a human can act on.

## Receipts this fire

- bunker-census.txt — fresh `bunker status --all`, private addresses redacted
  (18/6 registered/declared, 8 ONLINE / 10 OFFLINE, hermes-fleet-01 malformed)
- health-parity.txt — live /health + ancestor + empty material product diff
- pointer-check.txt — 9 evidence pointers resolve at origin/main, row states
- re-fire-census.txt — delivery count 1 + scheduler tick rows for the last 3 fires
- record: DuckBrain key /dogfood/chimera-v2/2026-12-08-01-30-31 (namespace
  chimera-v2, ID 87da9bfd-cac1-425c-a4e1-f6aad0e16246, partition readback verified)
- log: .coding-hermes/dogfood-log.md append (guarded helper)
- board: skip audit event 3158 on SKIPPED-INSTALL-CHIMERA-V2-22 (no new rows;
  landed+pushed via sibling harvester commit 3d59d69)
