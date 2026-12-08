# Chimera-v2 dogfood provenance re-derivation — tick 2026-12-08-02-43-54 (run 42)

Measured tip: HEAD ae65522bbd1a36b5537d4650d7593269435245ae == origin/main (rev-list --left-right --count HEAD...origin/main = 0 0).
Working tree carries non-dogfood concurrent-writer dirt (pyproject.toml, uv.lock, tests/test_dev_extra_deps.py, reports/model_sync_weekly.md, .gitreins/tasks.yaml, waves/residue, roster/ untracked) — grades below are against the COMMITTED tree.

## Dispatch census
re-fire-census.py named flags (--repo /home/kara/chimera-v2 --tick chimera-v2-dogfood-2026-12-08-02-43-54):
delivery count (larger family) = 1 — inbound 0, turn_context 1. Manual grep cross-check: 1 turn_context hit in agent.log family. Fire ordinal 1; no duplicate stand-down.
Scheduler tick rows (GET /api/v1/ticks, window 1000): this tick status=running spawned_at 2026-12-07T21:43:54-05:00 completed_at="". Prior 11 dogfood ticks completed (8 committed, 3 dry_run recovery_available).
Cadence note for the scheduler owner: 12th delivery of this lane tonight against configured cooldown_s 259200 (3 days); previous label 02-03-30 completed at 21:43:32, this one spawned 21:43:54. Scheduler-plane fact, not diagnosed from inside the lane.

## Family census (no park)
GET /api/v1/projects?limit=1000 → limit clamped 500, total 743; page 2 (offset 500) covers the rest, 500+243=743 rows seen. 8 chimera lanes ALL enabled with empty disabled_at/disabled_by: chimera-v2-{docs,dogfood,foreman,ops,perf,pm,qa,readme}. Governing foreman lane enabled (admission_mode=tasks, cooldown 3600).

## Product delta (all material paths: src/ scripts/ tests/ pyproject.toml Dockerfile Makefile Dockerfile.cas)
git diff --stat 9a679a5..HEAD → EMPTY. git diff --stat 11b3951..HEAD → EMPTY. git diff --stat ad919a58..HEAD → EMPTY.
Product source byte-identical to the tree run 37 CLI walk graded (9a679a5) and to run 41's battery tested_sha (ad919a5).

## Install leg — COVERED, no battery run
Run 41 (tick 02-03-30) battery on agent bf09491e @ bunker-mvp tested_sha ad919a58a62d703839b4c15e05aba00707b75927; material diff ad919a5..HEAD is EMPTY → product surface byte-identical since the battery, so this tick's install requirement is carried by that row's evidence (ledger sha256 65e3771efe9dfe7e443d7f5739257e78a381a37f0426c481e85709e619826983 at /home/kara/.hermes/qa/evidence/chimera/qa-20261208T022848Z, committed copy .coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-02-03-30/battery-tally.txt). Per skill coverage rule: a covered leg earns neither a battery nor a SKIPPED row. Cell tally unchanged from run 41: toolchain-bootstrap OK x11; launch/target-binding/fresh-install/lint/tests 2436-2436/docker_build/compose_config/ci-pass/upgrade OK; chaos-resource PASS; chaos-errorpath INFO; chaos-disconnect UNVERIFIED (cut marker missing); chaos-shutdown + docker-deploy SKIPPED (controller-is-live-host safety gate); ui-probe N/A; chaos-corruption FAIL owned by QA-CHIMERA-V2-53 (pending).
No class check minted a new row: corruption is owned by QA-CHIMERA-V2-53; disconnect/shutdown/deploy remain disclosed-unverified cells of a completed battery (unchanged disposition from run 41).

## Live deploy leg (fresh this fire)
GET :8765/health → {"status":"alive","uptime_models":45,"commit":"f708e92","version":"0.4.0"}.
git merge-base --is-ancestor f708e92 HEAD → exit 0; material product diff 9a679a5..HEAD EMPTY → CODE-CURRENT by material-path rule, no reload owed. DF-CHIMERA-V2-134's stale-deploy premise is satisfied again; row left pending untouched, this receipt is the evidence.

## Lineage rows re-derived from the COMMITTED board blob (git show HEAD:, never working copy)
Board: 515 rows / 461 complete / 52 pending / 2 blocked; dup task ids: none. events.jsonl (committed tip): 1403 events; pre-existing duplicate event ids 3053 and null (untouched this fire; not minted by this lane).
All lineage rows pending + worktree null + branch null + unclaimed: DF-CHIMERA-V2-134, 136, 137, 138, 139, 140, 141, 142, 143, SKIPPED-INSTALL-CHIMERA-V2-22, QA-CHIMERA-V2-53, CHIMERA-V2-REVIEW-011. DF-CHIMERA-V2-135 complete on wt/DF-CHIMERA-V2-135. (New sibling-lane pending rows since run 41: DOC-35, DOC-36, CHIMERA-V2-REVIEW-012 — their lanes' work, not this lane's.)
AC-pin decay: every code anchor (src/chimera/config.py, tests/test_docs_index.py, tests/test_health_identity.py, tests/test_board_jsonl_integrity.py, docs/CONFIG.md, docs/README.md, scripts/check_docs_index.sh) holds by tree identity — code diff 9a679a5..HEAD EMPTY.

## Evidence pointer resolution (16 cites across lineage rows, git cat-file -e HEAD:<path>)
All 16 RESOLVE at HEAD; 0 dead. (run34-results.txt, usage-section.md, cli-cold.out, cold.json, warm_live.json, server_curls.txt, battery-tally.txt, 4 test/doc sources, 2 docs/dogfood integration files.)

## Perf — reused by tree identity, numbers RE-DERIVED from the committed bundle
warm_live.json (committed at .coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-00-22-22/):
trace.total_duration_ms = 147631; trace.total_cost = 0.012823 USD; trace.dispatch.latency_ms = 3851; stages latencies 77478 + 66298 (worker_1 + aggregator, hermes/glm-5.3-flash per trace fields); prior /usr/bin/time wall 2:28.94 = 148.94 s matches.
cold.json: dispatch 5674 ms = +1.8 s vs warm 3851 ms; cold wall owned by the openrouter key-limit 403 (answer_error: "Key limit exceeded (total limit) ... $50.19 of $50.00 used") = DF-CHIMERA-V2-138's dead-provider failure path; not comparable to the warm wall.
Product overhead ~1.3 s (run 37 attribution); run-34 stub floor bounds overhead <=0.55 s. NO PERF row: the only user-felt waits are provider inference on heavyweight prompts, not product code; product code unchanged since those measurements by tree identity.

## Verdict
Carried: PROMISING-BUT-ROUGH — value real (team-of-models deliberation works on both MCP and CLI surfaces), usability the blocker (provider/key configuration friction, DF-CHIMERA-V2-138 class), install proven green on a fresh machine (run 41). This fire: records-only provenance close, zero new product rows, tree records-only since run 41's tip.
Unverified clauses: MCP/CLI product surfaces not re-walked (byte-stable tree, prior arms stand as filed); install leg carried by coverage, not re-run; provider-dependent live answer not re-exercised (would spend tokens on identical tree; run 37/41 numbers still bound it).
