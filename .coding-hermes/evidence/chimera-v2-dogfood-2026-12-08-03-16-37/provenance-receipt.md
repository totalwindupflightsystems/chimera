# Provenance receipt — tick chimera-v2-dogfood-2026-12-08-03-16-37

Fire: run 45 (eleventh delivery of this lane tonight). Delivery census: GET /api/v1/ticks
carries 15 rows for project chimera-v2-dogfood in the fetched window, exactly 1 for this
tick label (re-fire-census.txt); agent.log turn_context count for the label = 1.
Prior completed arms of this lane tonight (all sibling ticks, disclosed not inherited):
run 36 (tick 2026-12-07-22-57-39) MCP walk; run 37 (tick 2026-12-08-00-22-22) CLI walk;
run 41 (tick 2026-12-08-02-03-30) real ephemeral-bunker install battery.
Prior fires completed fresh product arms and left no open arm clause, and the product
source below is byte-identical to every tree they graded — so this fire continues the
lineage as a records-only provenance close: zero new product rows.

## Product delta (my own diffs, this fire)

- `git rev-list --left-right --count HEAD...origin/main` = 0 / 0 at HEAD 64c2b8fcd36e75b845adab3d2d638a4c97e4d625 (after fetch).
- `git diff --stat 9a679a5..HEAD -- src/ scripts/ tests/ pyproject.toml Dockerfile Dockerfile.cas Makefile` → EMPTY (run 37's graded tree).
- `git diff --stat ad919a58..HEAD -- <same paths>` → EMPTY (run 41's battery tested_sha ad919a58a62d...) → install coverage holds by tree identity.
- Verified pins hold by tree identity; AC-pin decay check: product-path diff EMPTY, every code anchor holds.
- Working tree carries non-dogfood concurrent-writer dirt (pyproject.toml, uv.lock, tests/test_dev_extra_deps.py, reports/model_sync_weekly.md, .gitreins/tasks.yaml modified; untracked waves json, .gitreins residue, roster/) — untouched by this lane; grades are against the committed tree.

## Live deploy

`GET http://127.0.0.1:8765/health` → {"status":"alive","uptime_models":45,"commit":"f708e92","version":"0.4.0"};
`git merge-base --is-ancestor f708e921182e54e712a9b6f9720488e33e3dc74f HEAD` rc=0,
material product diff f708e92..HEAD EMPTY → CODE-CURRENT by the material-path rule, no reload owed.
DF-CHIMERA-V2-134 stale-deploy premise satisfied again; row left pending untouched.

## Lineage rows (re-derived from the committed board blob at origin/main, never the working copy)

Board census: 516 rows, 461 complete / 52 pending / 3 blocked, zero duplicate task ids.
Legacy duplicate event id 3053 (x2) pre-existing, never minted by this lane.
Row movement since run 44's census (515): DOC-37 (docs lane) landed as a committed blob
between the two reads — sibling bookkeeping, not claimed here.
Pending, worktree/branch null, unclaimed: DF-CHIMERA-V2-134, DF-CHIMERA-V2-136..143,
SKIPPED-INSTALL-CHIMERA-V2-22, QA-CHIMERA-V2-53, CHIMERA-V2-REVIEW-011, CHIMERA-V2-REVIEW-012.
DF-CHIMERA-V2-135 complete on its wt branch. Evidence pointer spot-check: 4/4 cited paths
resolve at the tip (`git cat-file -e`), 0 dead.

## Install leg — COVERED, no battery run, no skip row

Run 41's REAL battery on agent bf09491e @ bunker-mvp tested ad919a58a62d703839b4c15e05aba00707b75927
and my own `git diff --stat ad919a58..HEAD` over the material paths is EMPTY, so this tick's
install requirement is carried byte-identically by that row's evidence (committed copy
.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-02-03-30/battery-tally.txt, ledger sha256 65e3771e...).
Per the dogfood coverage rule a covered leg earns neither a battery nor a SKIPPED row. Not a
silent pass: the coverage is this section plus lineage-recheck.txt. Cell classes unchanged from
run 41: chaos-corruption FAIL owned by pending QA-CHIMERA-V2-53; chaos-disconnect UNVERIFIED;
chaos-shutdown + docker-deploy SKIPPED (controller-is-live-host safety gate); ui-probe N/A.

## Perf — re-derived from the committed run-37 bundle by this fire's own queries (perf-rederive.txt)

warm_live.json: trace.total_duration_ms 147631 (matches run 37's /usr/bin/time wall 2:28.94),
total_cost USD 0.012823, dispatch 3851 ms, worker_0 77478 ms (hermes/glm-5.3-flash, tokens_in 45699),
aggregator 66298 ms (hermes/glm-5.3-flash).
cold.json: total_duration_ms 6772, dispatch 5674 ms ending `invalid_dag: dispatch produced no stages`,
plus openrouter/qwen/qwen3.7-max key-limit 403 ($50.19 of $50.00 used, does not reset) and
answer degraded=true — DF-CHIMERA-V2-138 (dead provider / key limit) and DF-CHIMERA-V2-139
(dispatch produced no stages) mechanisms confirmed directly from the committed evidence.
Quiet verdict, scoped to the measured workloads: every user-felt latency is provider inference
on heavyweight prompts, not product code; product overhead ~1.3 s (run 37 attribution), stub
floor ≤0.55 s (run 34). Product unchanged since those numbers were measured → no PERF row and
no re-measurement; re-measuring would spend provider tokens on a byte-identical tree whose
cold arm currently lands on the quota failure path, which times the failure, not the product.

## Cadence note for the scheduler owner (scheduler-plane fact, not a product row)

11 deliveries of this lane tonight (22:57:39, 00:22:22, 00:50:02, 01:13:45, 01:30:31,
01:44:27, 02:03:30, 02:43:54, 02:54:32, 03:03:36, 03:16:37) against configured
cooldown_s 259200 (3 days); the previous label 03-03-36 completed 13 min before this one
spawned. Not diagnosed from inside the lane; disclosed every fire since run 36.

## Unverified clauses this fire

- MCP and CLI product surfaces not re-walked (byte-stable tree; run 36/37 arms stand as filed).
- Install leg carried by coverage, not re-run.
- Live provider-dependent deliberation not re-exercised (spends tokens on an identical tree;
  providers currently in the quota-failure state DF-138/139 own).
- chaos-disconnect remains UNVERIFIED from run 41's battery (owner row pending).

Records: DuckBrain key /dogfood/chimera-v2/2026-12-08-03-16-37, namespace chimera-v2
(readback verified on the partition file). Evidence: this directory.
