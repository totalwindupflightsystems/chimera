# Provenance receipt — tick chimera-v2-dogfood-2026-12-08-01-44-27

Sixth delivery of the chimera-v2-dogfood lane tonight. Disposition: records-only
provenance close (no new product rows, no product code touched). Every carried
claim below was re-derived at this fire's own tip, not inherited.

## Dispatch census (this fire)

re-fire-census.py --repo /home/kara/chimera-v2 --tick chimera-v2-dogfood-2026-12-08-01-44-27:
inbound 0, turn_context 1, delivery count = 1. Manual grep agrees (1 match for the
tick id across agent.log; gateway.log 0). Fresh fire — no duplicate stand-down.
Raw output: re-fire-census.txt (this directory).

Cadence note for the scheduler owner (scheduler-plane fact, not diagnosed from
inside the lane): this lane has now fired 6x in ~167 min tonight (22-57-39,
00-22-22, 00-50-02, 01-13-45, 01-30-31, 01-44-27) against a configured
cooldown_s of 259200 (3 days). Fire 5 disclosed the 3-in-40-min shape; the
pattern continued. Also mid-run this fire: sibling row CHIMERA-V2-REVIEW-011
(review tick 2026-12-08-01-24-12) was appended to tasks.jsonl at 01:54:13Z by
its own lane; left unstaged and unclaimed by this fire.

## Product delta

- HEAD == origin/main at measurement: `git rev-list --left-right --count
  HEAD...origin/main` = 0 / 0 (after fetch).
- Run 37's graded tree 9a679a5 -> HEAD: `git diff --stat 9a679a5..HEAD --
  src/ scripts/ tests/ pyproject.toml Dockerfile Makefile` = EMPTY. Product
  source byte-stable since run 37; commits between are records-only.
- Working tree carries non-dogfood concurrent-writer dirt (pyproject.toml,
  uv.lock, tests/test_dev_extra_deps.py, reports/model_sync_weekly.md,
  .gitreins/tasks.yaml, waves json, .gitreins residue, roster/) — untouched by
  this lane; grades are against the committed tree.

## Live deploy parity (fresh this fire, 2026-12-08T01:50:56Z)

GET http://127.0.0.1:8765/health -> {"status":"alive","uptime_models":45,
"commit":"f708e92","version":"0.4.0"}.
- `git merge-base --is-ancestor f708e92 HEAD` exit 0.
- Material product diff f708e92..HEAD (src/ scripts/ tests/ pyproject.toml
  Dockerfile Makefile) = EMPTY.
=> CODE-CURRENT by the material-path rule; no reload owed.

## Lineage rows re-derived from the committed board blob at origin/main

jq over `git show origin/main:.coding-hermes/board/tasks.jsonl` (not the
working copy): DF-CHIMERA-V2-134, 136, 137, 138, 139, 140, 141, 142, 143 and
SKIPPED-INSTALL-CHIMERA-V2-22 — ALL status=pending, worktree=null, branch=null
(unclaimed). DF-135 complete on its wt branch (not re-derived this fire).

AC-pin decay: product diff 9a679a5..HEAD on code paths is EMPTY, so every
code anchor in those rows' acceptance criteria (src/chimera/config.py,
tests/test_docs_index.py, tests/test_health_identity.py, health/ready
unhealthy_providers contract) holds BY TREE IDENTITY — the strongest form of
pin decay check available without re-running.

Evidence pointers cited by those rows, resolved at origin/main via
`git cat-file -e` (all exit 0, 0 dead):
- .coding-hermes/evidence/chimera-v2-dogfood-2026-11-23-14-28-25/run35/cli-cold.out
- .coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-00-22-22/cold.json
- .coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-00-22-22/server_curls.txt
- .coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-00-22-22/warm_live.json

## Perf reused as prior work, numbers RE-DERIVED from the committed bundle

(never inherited from prose; product byte-stable so the pins hold by identity)
- warm_live.json trace: dispatch 3851 ms (deepseek/deepseek-v4-flash) +
  worker_1 77478 ms + aggregator 66298 ms (both hermes/glm-5.3-flash);
  total_duration_ms 147631; total_cost USD 0.012823.
- warm_live.stderr.log /usr/bin/time: Elapsed 2:28.94 = 148.94 s wall.
  Product overhead ~1.3 s; run-34 stub floor bounds overhead <=0.55 s.
- cold.json: dispatch 5674 ms, stages 763 + 111 ms, total_duration_ms 6772,
  answer_error = openrouter key-limit 403 (spend 50.19 of 50.00), degraded=true
  — the cold arm's wall is the DF-CHIMERA-V2-138 dead-provider failure path,
  not comparable to the warm wall; dispatch delta re-derives +1.8 s
  (5674-3851), confirming fire 5's correction of the carried "+2.5 s".
- No PERF row: every felt latency is provider inference on heavyweight
  prompts, not product code; the token-weight question is owned by
  DF-CHIMERA-V2-140.

## Install leg — SKIPPED for the sixth consecutive fire, blocker stands

NOT re-attempted: the durable blocker of record is the byte-identical
bunker-qa.sh launch lifecycle-guard refusal ("scan budget was exhausted
(remote reads at depth 1)", verbatim quote committed at
docs/dogfood/2026-12-07-232913-mcp-consumer.md) on runs 36/37 and fires
00-50-02/01-13-45/01-30-31; per the dogfood doctrine a byte-identical refusal
is not retried. Host reachability proven FRESH this fire: bunker status --all
= 18 registered / 6 declared, 8 ONLINE / 10 OFFLINE, one malformed record
named (hermes-fleet-01 cert_pin 62 hex vs 64 required; command aggregate exit
0 with usable rows for all other hosts). bunker-mvp, bunker-las-02,
bunker-las-03 all ONLINE — the host is not the cause. Census committed at
bunker-census.txt (this directory, private IPs redacted at capture).
Skip audit event 3160 appended to SKIPPED-INSTALL-CHIMERA-V2-22 (pending,
unclaimed owner) citing this census + the carried refusal; no sibling skip
row minted.

## Records

DuckBrain run key (see log entry for the record id, written before this
receipt's log append): /dogfood/chimera-v2/2026-12-08-01-44-27, namespace
chimera-v2. Evidence: this directory (provenance-receipt.md, bunker-census.txt,
re-fire-census.txt).
