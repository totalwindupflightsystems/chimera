# Provenance receipt — tick chimera-v2-dogfood-2026-12-08-03-03-36 (fire 10, run 44)

Records-only provenance close. Zero new product rows. Graded against the committed tree.

## Lineage

Tenth delivery of this lane tonight: run36 MCP walk (2026-12-07-22-57-39), run37 CLI walk
(2026-12-08-00-22-22 — verdict PROMISING-BUT-ROUGH, rows DF-CHIMERA-V2-138..143), provenance
closes 00-50-02 / 01-13-45 / 01-30-31 / 01-44-27, run41 install-PROVEN close (02-03-30,
QA-CHIMERA-V2-53 filed), run42 (02-43-54) and run43 (02-54-32) covered-install closes. Prior
fires completed fresh product arms and left no open arm clause; this fire continues the
lineage as a provenance check per the dogfood fresh-surface rule.

## Product delta (product-delta.txt)

- HEAD 6bf80c8; `git rev-list --left-right --count HEAD...origin/main` = 0 / 0 after fetch.
- Product-path diff (`-- src/ scripts/ tests/ pyproject.toml Dockerfile Dockerfile.cas Makefile`)
  EMPTY for 9a679a5..HEAD (run37 graded tree), ad919a58..HEAD (run41 battery tested_sha), and
  f708e92..HEAD (live deploy commit). Product source byte-identical; verified pins hold by tree identity.
- Working-tree dirt (concurrent-writer, untouched by this lane, grades against committed tree):
  modified pyproject.toml, uv.lock, tests/test_dev_extra_deps.py, reports/model_sync_weekly.md,
  .gitreins/tasks.yaml; untracked .coding-hermes/waves/chimera-v2-foreman-2026-12-07-22-48-50.json,
  .gitreins/rescued-*, .gitreins/review-state.json(.lock), .gitreins/verdicts/, .vfs/.dirty, roster/.

## Live deploy (health-parity.txt)

GET :8765/health -> {"status":"alive","uptime_models":45,"commit":"f708e92","version":"0.4.0"}.
f708e92 IS an ancestor of HEAD (merge-base --is-ancestor rc=0) with EMPTY material product
diff = CODE-CURRENT by the material-path rule, no reload owed. DF-CHIMERA-V2-134's
stale-deploy premise remains satisfied; row left pending untouched, this receipt is the evidence.

## Lineage recheck (lineage-recheck.txt)

From the committed board blob at origin/main (never the working copy): DF-CHIMERA-V2-134,
136-143, SKIPPED-INSTALL-CHIMERA-V2-22, QA-CHIMERA-V2-53, CHIMERA-V2-REVIEW-011/-012 all
pending with worktree/branch null, UNCLAIMED (DF-CHIMERA-V2-135 complete on wt/DF-CHIMERA-V2-135).
All 10 cited pointer paths resolve at origin/main (`git cat-file -e`), 0 dead. AC-pin decay:
product-path diffs EMPTY, so every code anchor holds BY TREE IDENTITY.

## Dispatch census (re-fire-census.txt)

14 lane tick rows in the API window; exactly 1 row for this label (spawned 2026-12-07T22:03:36-05:00,
status running — this session) = delivery count 1. Cadence note for the scheduler owner,
updated: 10 deliveries tonight (22:57:39, 00:22:22, 00:50:02, 01:13:45, 01:30:31, 01:44:27,
02:03:30, 02:43:54, 02:54:32, 03:03:36) against configured cooldown_s 259200 (3 days);
scheduler-plane fact, not diagnosed from inside the lane. Tool disclosure: re-fire-census.py
lives in the skill's scripts dir, not ~/.hermes/scripts/; census re-derived from the ticks API directly.

## Install leg

COVERED, no battery run and no skip row: run41's REAL battery on agent bf09491e @ bunker-mvp
tested ad919a58a62d703839b4c15e05aba00707b75927 and the material product diff ad919a58..HEAD
is EMPTY, so this tick's install requirement is carried byte-identically by that row's evidence
(committed copy .coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-02-03-30/battery-tally.txt,
ledger sha256 65e3771e...). Per the dogfood coverage rule a covered leg earns neither a battery
nor a SKIPPED row. Not a silent pass: this paragraph is the coverage citation. Cell classes
unchanged: chaos-corruption FAIL owned by pending QA-CHIMERA-V2-53; chaos-disconnect UNVERIFIED;
chaos-shutdown + docker-deploy SKIPPED (controller-is-live-host safety gate); ui-probe N/A.

## Perf (perf-rederive.txt)

Re-derived from the COMMITTED run-37 bundle (git show origin/main:...), not inherited from prose:
warm total_duration_ms 147631 (/usr/bin/time wall 2:28.94 = 148.94 s), total_cost USD 0.012823,
dispatch 3851 ms (deepseek/deepseek-v4-flash) + worker_1 77478 ms + aggregator 66298 ms
(both hermes/glm-5.3-flash); worker_1 tokens_input 45699 — DF-CHIMERA-V2-140's token-weight
figure confirmed from the blob. Cold total 6772 ms, dispatch 5674 ms = +1.8 s vs warm dispatch.
No PERF row: every felt latency is provider inference on heavyweight prompts, not product code;
product overhead ~1.3 s (run-37 attribution), run-34 stub floor bounds overhead <=0.55 s; tree
unchanged since measurement.

## Records

DuckBrain key /dogfood/chimera-v2/2026-12-08-03-03-36 (ID 2dc0120a-dee4-48c6-ac6e-23dbfbd89fc7,
namespace chimera-v2, domain event, partition event/2026-12/current.jsonl readback verified on
disk: key fragment x1 + record id x1; written via the duckbrain CLI — STALE BUILD 4624 s older
than src disclosed by the CLI's own banner; no duckbrain MCP tool is attached to this
api_server session). Evidence: this directory (provenance-receipt.md, re-fire-census.txt,
product-delta.txt, health-parity.txt, lineage-recheck.txt, perf-rederive.txt).

## Unverified clauses

MCP and CLI product surfaces not re-walked (byte-stable tree, prior arms stand as filed);
install leg carried by coverage, not re-run; a live provider-dependent deliberation not
re-exercised (would spend tokens on an identical tree); chaos-disconnect remains UNVERIFIED
from run41's battery (owner row pending).
