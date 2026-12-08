# Release readiness pass-07 — tick chimera-v2-releng-2026-12-08-21-09-13

Measured by tick chimera-v2-releng-2026-12-08-21-09-13 at 2026-12-08T21:09Z–21:40Z on host kara-fleet (api_server surface, verify-only lane). Authority remote: origin (gitlab.readydedis.com:totalwindup/chimera); mirror: github (github.com:totalwindupflightsystems/chimera). Forge owner/repository for all hosted queries: totalwindupflightsystems/chimera (GitHub Actions ci.yml is the only CI; origin hosts no CI).

## Decision

NO CUT (v0.4.0 minor candidate stands; owner cut authorization absent — standing gate; two bookkeeping exact-tip CI arms red; acceptance evidence and curated notes for 0.4.0 absent). No tag created, no release published, no product write, shared-checkout HEAD untouched.

## Lineage (fires of this lane today)

Rolling series continues from pass-06 (tick chimera-v2-releng-2026-12-08-18-51-00, artifact release-readiness-2026-12-08T1851-pass06.md @ 9b44fdd, ledger key /releng/ticks/chimera-v2/chimera-v2-releng-2026-12-08-18-51-00/pass-01, attrs pass=pass-06-family). This fire = pass-07 of the rolling family; per-tick ledger key minted as pass-01 under this tick id, matching sibling grammar. Prior passes today: pass-02 (02-42-49), 03-35-24, pass-04 (07-30-26), pass-05 (09-17-21/09-39-31 fires), pass-06 (16-51-33 + 18-51-00). Long family /project/chimera-v2/releng/chimera-v2-releng-2026-11-27-15-59-30 carries pass-01..09 (max 09); this fire does not mint there.

## Candidate and product identity

- Product candidate (unchanged since pass-04): 72511bcc27c3b5381701986af77d62a9596b1179 — last product-bearing commit. Packaged-path delta (src, pyproject.toml, uv.lock, README.md, chimera.yaml.example, chimera.yaml.docker) measured EMPTY from 72511bc to mirror tip c7db782c58aa112162e375a0f2a51f4337fc660b and to authority tip 0fa68af2645374ca47cf0fd3f461c2725bf795de.
- Authority tip 0fa68af is 6 bookkeeping commits ahead of mirror (rev-list github/main...origin/main = 0 6; subjects: d658259, 87a2fe3, 6a8f8d0, 894f335, 8a1326f, 0fa68af — all board/docs/ops; the c7db782..0fa68af diff touches only .coding-hermes/board + .coding-hermes/evidence). Parity gate RELEASE-PARITY-2026-12-07 re-opened by docs/ops pushes after pass-06 restored it at c7db782; this pass's carriers re-close it.
- Version surfaces at origin/main: pyproject.toml line 7 `version = "0.4.0"`; src/chimera/__init__.py line 60 `_FALLBACK_VERSION = "0.4.0"`; CHANGELOG `[0.4.0] — 2026-11-30` section present (promoted by version-prep a0a6fdd, which addresses RELEASE-READINESS-2026-11-27). The tree is ALREADY-STAMPED for v0.4.0.

## Census (carried, endpoint named)

Range: remote v0.3.0 peel 57e298c1d96dc7f90d06f9e31d3c34ec5bdbd9b5 .. candidate 72511bc (product tree identical at both later tips; census bound to its original endpoint). Conventional-commit census (skill helper): 197 non-merge commits — feat=1, fix=11, chore=64, docs=50, other_conventional=68 (board=30, dogfood=29, ops=6, qa=3), non_conventional=3, breaking_subjects=0, breaking_footers=0; sum_check=197 OK; bump_rule=minor. v0.4.0 minor is structurally correct; no breaking marker anywhere in the range.

## CI truth (per-SHA)

- Product green of record: run 48011860912 @ 72511bc — lint, test 3.11/3.12/3.13, packaging-smoke success (pass-04 measurement; carried, product tree unchanged).
- Exact-tip CI at candidate tips: RED on two bookkeeping arms, three consecutive red runs today, folded into the same arm pair (byte-similar failure shape):
  - lint ("Run ruff"): 13 errors (3 fixable) over .coding-hermes/board/evidence/docs-2026-12-08-tick-17-37-01/keyless-probe.py (e.g. E501 line 58, 134 > 110). Owner row RELEASE-FINDING-2026-12-08-001 (P1).
  - test (3.11/3.12/3.13) ("Run unit tests"): 2 failed / 2449 passed / 4 skipped — tests/test_docs_index.py::test_tracked_docs_file_is_reachable[docs/dogfood/2026-12-08-112446-integration.md] and ::test_no_dogfood_log_is_stranded_at_head. Stranded tracked dogfood log docs/dogfood/2026-12-08-112446-integration.md referenced nowhere in README/docs index. Owner row DOC-2-R2.
  - Runs: 48136056846 @ b5d7ac8 (18:55Z), 48138798654 @ 0200ee3 (19:09Z), 48140246709 @ c7db782 (19:17Z — red of record this pass; failing steps verified from job logs 147739583493 (lint) and 147739583123 (test 3.11); empty-log fallback via jobs endpoint used after --log-failed returned empty). Downstream jobs (packaging-smoke, publish, integration, release-verify) skipped by needs-gating on every red run.
- Integration quota arm: known non-blocking classification INT-CI-022 (deepseek Insufficient Balance; every failure quota-class; shape byte-identical across runs). Recorded provider state matches live /v1/health (deepseek quota block).
- Carrier CI for this pass's pushes: registered after push; if not terminal at record time, INTERIM/PENDING with run id named in the delivery — a bookkeeping carrier re-runs the same two red arms by construction (this artifact is .md under .coding-hermes/evidence; no new .py probes, no new docs/ files).

## GitReins

refs/gitreins/history readable (ref sha 14ea477cc1ece5095ed0acebadd7dfc357539d72). NO verdict binds the candidate: grep of candidate sha c7db782c58aa112162e375a0f2a51f4337fc660b over the ref = 0 hits (exit 1). Newest verdicts in the store: 2026-11-30 runs b805b576 @ a0df2c91f7dfb790e4b5d6f7d5800cfd446c6dac and bf216d59/f7fa6ecf @ 1887ffc1c7333a23742cd75e003129c3a09880d6 — materially older, pre-version-prep trees. GitReins leg: ABSENT at candidate (nearest bindings named above; not credited).

## Dogfood

- Newest committed battery: tick chimera-v2-dogfood-2026-12-08-11-24-46 (.coding-hermes/evidence/…/summary.md @ origin/main) — MCP stdio conformance + real-use walk on chimera 0.4.0, tested surface editable install at local HEAD 812ce58f, frozen battery tree 67120b9. Relationship to candidate: rev-list left-right 1|27, packaged-path delta EMPTY → BOUND-VIA-TREE-EQUIVALENCE (not ancestry; the battery-side exclusive commit 67120b9 itself is chore(board) harvest bookkeeping). Cells: MCP protocol battery green (initialize/tools/ping/stdout purity; upstream mcp 1.28.1 quirks disclosed, not filed); new product findings DF-CHIMERA-V2-162 (single-frame replies up to 155,282 bytes crash raw-stdio JSON-RPC consumers) and DF-CHIMERA-V2-163 (stale models.dev cache adds ~1.2s synchronous re-fetch before initialize).
- Install leg: sibling QA battery qa-20261208T110648Z @ bunker-mvp, same tree 67120b9 (manifest digest verified by that tick): 20 OK cells (fresh-install, tests 2446/2446, ci-pass, docker_build, compose_config, upgrade), 5 UNVERIFIED chaos cells (stage_accounting partial), 1 SKIPPED (docker-deploy safety gate), 1 N/A (ui-probe). Teardown verified.
- Local-only uncommitted dogfood evidence in the shared checkout (docs/dogfood/2026-12-08-202238-integration.md, 2026-12-08-205105-partial-receipt.md, both untracked) is NOT credited — uncommitted at record time.

## Deployment staleness

Live probe 2026-12-08T21:22Z: 127.0.0.1:8765/v1/health answers; pid 443609 (cwd = repo root); details.commit=f708e92, version=0.4.0. Shipped-path delta f708e92..candidate EMPTY (pass-04 measurement carried; product tree unchanged since) → CODE-CURRENT: the deployed daemon serves the candidate's packaged surface. status=degraded is external provider state (deepseek quota Insufficient Balance, cliproxy missing-credentials, hermes slow) — the standing Known-issues class, not a code defect.

## Dependencies and posture

- No new dependency movement on any remote since 72511bc (zero product commits). uv.lock at candidate matches version-prep a0a6fdd. In-flight sibling deps change (pyproject.toml, uv.lock, tests/test_dev_extra_deps.py modified) sits UNCOMMITTED in the shared checkout — disclosed, excluded from every candidate claim.
- Channels: GitHub Releases latest v0.3.0 (2026-11-21, "reliability release"); PyPI latest 0.3.0 (0.1.0…0.3.0; 0.2.2 never published). Tag v0.2.0 exists on the GitHub mirror only, not on origin — pre-existing posture note. DOC-74 (stale PyPI baseline) remains open in docs.
- Tag preflight: v0.4.0 absent on both remotes (ls-remote tags: max v0.3.0 on both; peeled 57e298c). No force-move risk.

## Repository release tooling (used, not bypassed)

ci.yml tag pipeline (on: push tags v*): publish job runs scripts/release_acceptance_check.py BEFORE the PyPI upload (a release cannot be tagged while its acceptance evidence is absent), then release-verify installs chimera-deliberation[full]==<exact tag version> from PyPI and runs quickstart_battery.py, release_content_check.py, config init, a live GATE-OK deliberation, and both MCP probes. scripts/release_expected_version.py refuses any tag whose version ≠ pyproject at the tagged commit. CUT MECHANICS for the next authorized pass: single publication via the tag push itself (the workflow publishes); no manual Release-object creation beside it.

## Blockers, in mechanical gate order

1. Exact-tip CI red on two bookkeeping arms — lint arm owned by RELEASE-FINDING-2026-12-08-001 (ruff over .coding-hermes/board/evidence probes; remedy in that row), test arm owned by DOC-2-R2 (index the stranded docs/dogfood/2026-12-08-112446-integration.md). Escalation-grade tally: 3 consecutive red runs (48136056846, 48138798654, 48140246709) on the same arm pair across bookkeeping carriers today; named in both owner rows via this pass's event.
2. Mirror parity re-broken (origin ahead 6 bookkeeping commits over github) — owner row RELEASE-PARITY-2026-12-07; this pass's carriers re-close it mechanically.
3. Acceptance evidence for 0.4.0 absent — no .coding-hermes/evidence/**/artifact-acceptance-0.4.0.md exists at origin/main; the publish job's acceptance check would REFUSE a v0.4.0 tag (repository gate, RELEASE-FINDING-2026-11-21-006 lineage). The evidence must grade the EXACT tag target (graded-sha line).
4. Curated notes material absent/stale — docs/releases contains only v0.3.0-notes.md; CHANGELOG Known issues (7 entries) predates DF-140..164 and DOC-68. Owner row RELEASE-NOTES-2026-12-08 (P2). The eventual notes MUST carry a top `## Known issues` section sourced from open rows: open P1s DF-CHIMERA-V2-138, DF-CHIMERA-V2-139, DF-CHIMERA-V2-151, DF-CHIMERA-V2-152, DOC-68; plus December P2/P3 findings incl. DF-CHIMERA-V2-162/163 (new this pass's dogfood).
5. Owner cut authorization ABSENT — standing gate 1 of the cut-contract row RELEASE-READINESS-2026-12-07 (explicit owner statement naming version + baseline SHA). This is an AUTHORIZATION-class blocker, independent of readiness: every mechanical gate above must be green before it is the only remaining ask.

Decision recorded: NO CUT. Unblock path: close (1) via the two owner rows, push the parity-restoring carriers, build artifact-acceptance-0.4.0.md graded at the intended tag target + refresh notes material, re-run to green exact-tip CI, then obtain the owner statement — the tag push itself then publishes (PyPI + Release via the workflow's own steps; post-cut verification per the release-verify jobs).

## Preflight census

/proc/*/cwd sweep for chimera-v2: pid 443609 (chimera serve daemon, expected owner of the checkout) plus two transient census helpers that vanished between listing and attribution. The newest foreman wave manifest under the shared checkout's .coding-hermes/waves/ is UNTRACKED sibling-local state (not in any remote tree), so it is described here rather than cited by path. No competing build, test, judge, or guard observed at measurement time. Shared checkout dirty state (dogfood-log.md, an evidence-file deletion, in-flight deps trio, untracked roster/ and .gitreins verdict dirs) belongs to sibling lanes — untouched by this pass.

## Mutations this fire, in order

1. This artifact carrier: commit + push to origin AND github (parity restored at the carrier).
2. Board carrier: rolling row RELEASE-READINESS-2026-12-07 note append (pass-07 entry) + title re-anchor; audit event on RELEASE-FINDING-2026-12-08-001 naming red of record 48140246709 and the 3-run tally; commit + push.
3. Ledger key /releng/ticks/chimera-v2/chimera-v2-releng-2026-12-08-21-09-13/pass-01 (namespace chimera-v2), attributes mirroring the sibling grammar.
4. Delivery to the lane thread telegram:-1003310984808:118900.

Nothing else: no tag, no release object, no product paths, no shared-checkout writes, no worker dispatch (WAVE_BUDGET 2 unused — every finding already has an owner row).
