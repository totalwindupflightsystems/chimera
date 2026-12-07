# Chimera-v2 dogfood provenance close — tick chimera-v2-dogfood-2026-12-08-00-50-02

Fire identity: 3rd delivery of the chimera-v2-dogfood lane tonight
(2026-12-07-22-57-39 run36 MCP walk, 2026-12-08-00-22-22 run37 CLI walk, this one).
Delivery census (re-fire-census.py, scratch census.txt): inbound 0, turn_context 1,
delivery count = 1.

## Stand-down and cited arm

Earlier fires of this lane completed fresh product arms and left no open arm clause:
- run36 (tick 2026-12-07-22-57-39): MCP stdio consumer walk (SDK 1.30.0 + raw JSON-RPC).
- run37 (tick 2026-12-08-00-22-22): README headline CLI workflow, scratch venv from
  `git archive HEAD` of 9a679a5, graded PROMISING-BUT-ROUGH, rows DF-CHIMERA-V2-138..143.

Per the duplicate-fire doctrine this delivery is a provenance close: cite the arm,
re-derive the rows it filed, records-only (zero new product rows on an unchanged tree).

## Product delta

`git diff --stat 9a679a5..HEAD` = records paths only (docs/dogfood/, skills/,
.coding-hermes/, docs/README.md +4). Product source is byte-identical to the tree
run37 graded, so its verified pins hold by identity and its warm/cold perf numbers
(warm 148.9 s wall = dispatch 3.9 + worker 77.5 + aggregator 66.3 s, product overhead
~1.3 s, cold discovery +2.5 s; provider inference dominates) are reused as prior work.

## Install leg — SKIPPED, fresh refusal

This fire attempted the leg ONCE: `bunker-qa.sh launch /home/kara/chimera-v2`
returned the SAME lifecycle-guard refusal as run36 and run37, verbatim identical class:

    Blocked: the lifecycle guard could not scan this command or referenced script: the
    scan budget was exhausted (remote reads at depth 1). ...

Byte-identical across three fires = durable blocker of record; not retried further.
Host reachability proven separately by fresh `bunker status --all` (this fire): 18
servers registered / 6 declared, bunker-mvp and bunker-las-02/03 ONLINE (full census
committed in run37 evidence as bunker_census.txt). Cell class owner:
SKIPPED-INSTALL-CHIMERA-V2-22 (pending, unclaimed) — skip audit event appended, no
sibling skip row minted.

## Row re-derivation (from committed board blob at HEAD 71d3350)

- DF-CHIMERA-V2-138/139/140 P1, 141/142/143 P2: all pending, none claimed
  (worktree/branch null), exactly 1 task_created event each, evidence pointers
  (cold.json / warm_live.json / server_curls.txt in
  .coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-00-22-22/) all resolve at HEAD
  (`git cat-file -e` OK x4). AC pins: product tree unchanged since graded 9a679a5,
  so every acceptance anchor still describes live behavior; no drift, no stale
  population, no already-satisfied state (fixes would show in the diff — none).
- SKIPPED-INSTALL-CHIMERA-V2-22: pending, unclaimed, owns the run-once-instead cell;
  this fire's fresh refusal + census appended as audit evidence.

Unverified clauses carried: none beyond the blocked install leg (owned above) and
run37's disclosed MCP raw-ping/batch-array gaps, which stay with the foreman rows.
