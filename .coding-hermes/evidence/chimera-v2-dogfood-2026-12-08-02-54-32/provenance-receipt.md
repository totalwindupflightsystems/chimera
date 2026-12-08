# Provenance receipt — chimera-v2 dogfood run 43

Tick: chimera-v2-dogfood-2026-12-08-02-54-32 (spawned 2026-12-07T21:54:32-05:00 = 02:54:32Z)
Measured: 2026-12-08T02:57-02:59Z. Lane: /home/kara/.hermes/stand-in/dogfood/chimera-v2 (stand-in; canonical repo /home/kara/chimera-v2 graded).

## Disposition

Records-only provenance close (ninth delivery of the lane tonight; run36 MCP walk, run37 CLI walk, runs 38-40/42 provenance closes, run41 install-proven close). Product arm surfaces not re-walked: tree byte-stable to run 37's graded tree, prior arms stand as filed.

## Product delta (product-delta.txt)

- HEAD == origin/main = 398df19a89c9dc39d8e3885c439ebc4e20ff4ea0, left-right 0/0 (after fetch).
- git diff --stat 9a679a5..HEAD -- src/ scripts/ tests/ pyproject.toml Dockerfile Dockerfile.cas Makefile: EMPTY.
- git diff --stat ad919a58..HEAD (run 41 battery tested_sha): EMPTY. Verified pins hold by tree identity.
- Only commit since run 42's tip aee4db5: 398df19 (docs(dogfood) run-42 ch:trace correction — records-only).
- Working-tree concurrent-writer dirt (pyproject.toml, uv.lock, tests/test_dev_extra_deps.py, reports/model_sync_weekly.md, .gitreins/tasks.yaml, waves/residue) untouched by this lane; grades are against the committed tree.

## Live deploy (health-parity.txt)

GET :8765/health at 2026-12-08T02:57:23Z -> {"status":"alive","uptime_models":45,"commit":"f708e92","version":"0.4.0"}; full sha f708e921182e54e712a9b6f9720488e33e3dc74f, merge-base --is-ancestor rc=0 -> CODE-CURRENT by the material-path rule, no reload owed. DF-CHIMERA-V2-134's stale-deploy premise satisfied again; row left pending untouched.

## Lineage rows (lineage-recheck.txt, committed blob at origin/main)

DF-CHIMERA-V2-134, 136-143, SKIPPED-INSTALL-CHIMERA-V2-22, QA-CHIMERA-V2-53, CHIMERA-V2-REVIEW-011, CHIMERA-V2-REVIEW-012: all pending, worktree/branch null, unclaimed. DF-CHIMERA-V2-135 complete on its wt branch. Evidence pointers: all real path cites resolve at origin/main (git cat-file -e). NOTE: this fire's first scripted pass printed 7 "DEAD" lines that were extraction artifacts (the path regex captured trailing prose because its character class includes spaces); direct cat-file on each flagged path proves 0 dead pointers (e.g. battery-tally.txt resolves; ls-tree shows the full 5-file run-41 bundle). AC-pin decay check: code-path diff empty -> every code anchor holds by tree identity. Board census (working copy, byte-identical to committed): 515 rows, 461 complete / 52 pending / 2 blocked, zero duplicate task ids; events.jsonl legacy duplicate event ids 3053/null pre-existing, not minted here.

## Install leg — COVERED, no battery run, no skip row

Run 41's real battery (agent bf09491e @ bunker-mvp, tested_sha ad919a58..., 2436/2436 tests, lint OK, fresh-install OK, docker_build OK, upgrade OK) covers this tick byte-identically: the material product diff ad919a58..HEAD is EMPTY. Per the dogfood coverage rule a covered leg earns neither a battery nor a SKIPPED row. Cell classes unchanged from run 41: chaos-corruption FAIL owned by pending QA-CHIMERA-V2-53; chaos-disconnect UNVERIFIED; chaos-shutdown + docker-deploy SKIPPED (controller-is-live-host safety gate); ui-probe N/A. Not a silent pass — the coverage is this receipt's whole Install section, cited explicitly.

## Perf (perf-rederive.txt; perf-rederive.txt + cold adjudication inline)

Reused as prior work by tree identity, re-derived by this fire's own queries from the committed run-37 bundle:
- warm_live.json: total_duration_ms 147631, total_cost USD 0.012823, dispatch 3851 ms (deepseek/deepseek-v4-flash) + worker 77478 ms + aggregator 66298 ms (hermes/glm-5.3-flash).
- cold.json: total_duration_ms 6772; dispatch 5674 ms at deepseek ending 'invalid_dag: dispatch produced no stages'; worker_1 + aggregator stages on openrouter/qwen/qwen3.7-max 403 key-limit (763 ms + 111 ms); answer field = failure placeholder text; answer_error = openrouter 403 ($50.19 of $50.00).
- COLD-WALL ATTRIBUTION REFINEMENT (records correction, no row): carried entries attributed the cold wall to DF-CHIMERA-V2-138's dead-provider failure path; the dominant component (dispatch 5.67 s invalid_dag) is DF-CHIMERA-V2-139's mechanism, and the aggregator fallback also shows deepseek skipped 402 out-of-quota (DF-CHIMERA-V2-138 names both providers). Both pending rows own the components; no new row minted.
- Product overhead ~1.3 s (run 37 attribution); run-34 stub floor bounds overhead <= 0.55 s. NO PERF row: every felt latency is provider inference on heavyweight prompts, not product code, and the product has not changed since those numbers were measured.

## Scheduler-plane facts (family-census.txt)

All 11 chimera-v2 family lanes enabled=1, no disabled_at/disabled_by (governing foreman admission_mode=tasks). This fire is the ninth dogfood delivery tonight (22:57:39, 00:22:22, 00:50:02, 01:13-45, 01:30:31, 01:44:27, 02:03:30, 02:43:54, 02:54:32) against configured cooldown_s 259200 (3 days); the previous label 02-43-54 completed 22 s before this one spawned. Scheduler-plane fact, disclosed, not diagnosed from inside the lane.

## Records

- DuckBrain: /dogfood/chimera-v2/2026-12-08-02-54-32 (namespace chimera-v2) — id and readback recorded in the dogfood log entry.
- Evidence: this directory (health-parity.txt, product-delta.txt, family-census.txt, lineage-recheck.txt, re-fire-census.txt, perf-rederive.txt, provenance-receipt.md).

## Unverified clauses this fire

- MCP and CLI product surfaces not re-walked (byte-stable tree, prior arms stand as filed).
- Install leg carried by coverage, not re-run.
- No live provider-dependent deliberation re-exercised (would spend tokens on an identical tree).
- chaos-disconnect remains UNVERIFIED from run 41's battery (disclosed cell, owner row pending).
