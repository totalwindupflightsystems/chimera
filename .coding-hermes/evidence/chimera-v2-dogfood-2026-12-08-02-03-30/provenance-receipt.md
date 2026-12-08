# Provenance receipt — dogfood tick chimera-v2-dogfood-2026-12-08-02-03-30

Lane: chimera-v2-dogfood | target: /home/kara/chimera-v2 | model/provider: gpt-6-luna/opencode-go-2 (lane config; session model unchanged by the lane)

## Delivery census (this fire)
- Manual grep `grep -h -a -o "chimera-v2-dogfood-2026-12-08-*" agent.log*`: 7 distinct tick labels, each exactly once; this fire's label appears only in its own 21:03:31,609 turn_context.
- re-fire-census.py (named flags) over agent.log family: inbound unique timestamps = 0; turn_context = 1 (2026-12-07 21:03:31,609, agent.log); delivery count = 1. Tracker arm: DF-CHIMERA-V2-138..143 all pending, 1 task_created event each.
- Seventh delivery of the lane tonight (run36 22:57:39 MCP walk; run37 00:22:22 CLI walk; 00-50-02, 01-13-45, 01-30-31, 01-44-27 provenance closes). Cadence vs cooldown_s=259200 disclosed to the scheduler owner (7 in ~185 min).

## Product-provenance arms
- `git diff --stat 9a679a5..HEAD -- src/ scripts/ tests/ pyproject.toml Dockerfile Makefile` = EMPTY → product source byte-identical to run 37's graded tree; its verified pins hold by tree identity.
- HEAD at measurement: ad919a5 (after ff from 2b3a861: 2 records-only commits — QA-lane evidence dir chimera-v2-qa-2026-12-07-23-48-42).
- `git merge-base --is-ancestor f708e92 HEAD` exit 0; live deploy `GET :8765/health` → alive, commit f708e92, version 0.4.0 → CODE-CURRENT by the material-path rule, no reload owed.

## Board lineage re-derivation (committed blob, jq by .id)
- Pending + unclaimed (worktree/branch null): DF-CHIMERA-V2-134, 136, 137, 138, 139, 140, 141, 142, 143; SKIPPED-INSTALL-CHIMERA-V2-22; CHIMERA-V2-REVIEW-011 (sibling review row). DF-CHIMERA-V2-135 complete on wt/DF-CHIMERA-V2-135.
- AC-pin decay: code-path diff empty → every code anchor holds BY TREE IDENTITY.
- Evidence pointers cited by those rows resolve at HEAD (git cat-file -e OK): run35 cli-cold.out; run37 bundle cold.json / server_curls.txt / warm_live.json; docs/dogfood/2026-12-08-integration.md. 0 dead.

## Install leg — PROVEN (first since the blocker appeared)
- Fires 3-6 were refused pre-execution by the gateway lifecycle guard ("scan budget was exhausted (remote reads at depth 1)" — durable blocker of record, byte-identical 4x).
- THIS fire: one `bunker-qa.sh launch /home/kara/chimera-v2` → TARGET-BINDING repo-identity=chimera (source=origin-remote), verdict=bound (note: target=<unset> in the dogfood invocation shape — QA-CHIMERA-V2-52's refusal stands for the QA lane's CODING_HERMES_QA_TARGET=chimera-v2 shape) → battery dispatch agent bf09491e @ bunker-mvp, ttl 4h, tested_sha ad919a58a62d703839b4c15e05aba00707b75927.
- Completion proven remotely (qa-run.finished marker); phase B collect: 29 rows, EVIDENCE-SHA256 65e3771efe9dfe7e443d7f5739257e78a381a37f0426c481e85709e619826983, dir /home/kara/.hermes/qa/evidence/chimera/qa-20261208T022848Z (COLLECT-ADOPT reason=recent tick-death-orphan). Agent bf09491e gone from bunker-mvp post-collect (re-list: only unrelated ci-e2e-01).
- Tally (see battery-tally.txt): OK launch, target-binding, tmpdir-preflight, toolchain-bootstrap x10, fresh-install (chimera-deliberation-0.4.0 editable + full deps), lint, tests 2436/2436, docker_build, compose_config, ci-pass, upgrade; chaos-resource PASS; chaos-errorpath INFO; chaos-corruption FAIL; chaos-disconnect UNVERIFIED (suite itself offline: 2437 passed, 67 skipped); chaos-shutdown + docker-deploy SKIPPED (controller-is-live-host safety gate); ui-probe N/A; collect OK; evidence-outside-repo WARN (salvage obligation — bundle committed here).
- Harness observations: bunker-qa.sh line 2160 printed `with:: command not found` twice (heredoc mis-parse; battery unaffected). Host census (bunker-census.txt, IPs redacted): 18 registered / 6 declared, 8 ONLINE; exit 2 = known hermes-fleet-01 malformed cert_pin (62-hex), named; bunker-mvp ONLINE, private /tmp, 3/50 agents.
- Skip-row disposition: the install cell class owner SKIPPED-INSTALL-CHIMERA-V2-22's premise is now RESOLVED by fresh proof; no skip audit needed this fire — the fresh receipt replaces it. No sibling skip row minted.

## New finding filed
- QA-CHIMERA-V2-53 (P3) — chaos-corruption FAIL attribution: the cell damages disposable copies of .coding-hermes/board/events.jsonl (admitted as a state candidate because the repo's own tests/test_board_jsonl_integrity.py references it) and grades the "next start" of the project's start-command — the product server, which never opens that file. The repo's actual contract is a pytest tripwire (check_lines: trailing-newline + single-JSON-object invariant) enforced at test time on the TRACKED tree; damaged copies never touch it, so the tests cell (2436/2436) was correctly green. Silent-success FAIL = harness-vs-state-owner attribution mismatch, not a product regression. Fix direction: ship the harness's opt-in .qa/chaos-probes/corruption.sh (documented at bunker-qa.sh:5228) that self-grades the check_lines contract, or bind the cell to the tooling that opens the surface. Row appended to the working tasks.jsonl (id free per minter + jq pre-check).

## Shared-checkout disclosure (ownership gate applied)
- A sibling harvester's interactive rebase (stack d92b7b6 = SCHED-GAP-17041 harvest of tick chimera-v2-releng-2026-12-08-01-51-04, 7b7f90c = docs(audit) DOC-35/36 tick chimera-v2-docs-2026-12-08-02-01-52; onto 747666b) STOPPED mid-rebase on events.jsonl (UU, 3 conflict markers; both sides carry an event id 3161 with different payloads). Worktree census found no live git-rebase/harvester process, but 14 live api_server session leases were renewing and a docs-lane DOC row landed on the working board DURING this fire → ownership of the rebase unresolved by the ownership rule (process census alone does not clear a live lease). Action: rebase state preserved untouched; no reset/stash/abort; dogfood closeout writes (log append, event, commit) held pending tree clearance. My row and the conflict state are snapshotted in scratch; my row survives as unstaged dirt even through a sibling rebase --continue (it appended on top of the staged index).
- boardctl create failed to append QA-CHIMERA-V2-53's task_created event (events.jsonl line 1398+ not valid JSON: '<' conflict markers); the row itself appended. Event to be appended with the closeout commit.

## Perf (Step 2b)
No new product perf leg: product byte-stable; prior numbers reused by tree identity (re-derived by fires 5+6 from the committed bundle): warm 148.94 s wall = dispatch 3851 ms + worker_1 77478 ms + aggregator 66298 ms (overhead ~1.3 s); cold dispatch 5674 ms (+1.8 s); run-34 stub floor bounds product overhead <=0.55 s; USD 0.0128/route. Battery timings (tests 166.6 s; ci-pass ~6 min in-container) are harness legs, not user-felt product cost. No PERF row — nothing a user would feel changed.

## Records
- DuckBrain: /dogfood/chimera-v2/2026-12-08-02-03-30 (ID d6a2fb4e-6efd-424a-a5af-040575417dee, namespace chimera-v2, domain event), partition event/2026-12/current.jsonl readback verified (key fragment x1, record id x1). Transport: duckbrain CLI (STALE BUILD banner 4624s disclosed); no duckbrain MCP tool is attached to this api_server session, transport stamp differs from run 38's hermes-mcp-http — consistent with fires 5-6.
- Dogfood log entry: pending (blocked by the shared-checkout conflict; to be appended with the closeout commit on a cleared tree).
