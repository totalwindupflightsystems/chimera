# Release readiness — 2026-12-08 (pass-02, tick chimera-v2-releng-2026-12-08-02-42-49)

Candidate: **v0.4.0 (minor)** at authority tip `ae65522bbd1a36b5537d4650d7593269435245ae`.
Decision: **NO CUT — READY, awaiting owner cut authorization.** Measured 2026-12-08T02:44–02:55Z.

Lineage: pass-01 filed the rolling row at tick chimera-v2-releng-2026-12-07-23-56-00
(artifact `release-readiness-2026-12-07.md` @ 8f151d9); the 01-51-04 fire re-anchored at
ad919a5 and restored parity (events 3161/3162); this pass re-verifies at ae65522.
Prior artifact's blocker claims are superseded by the measurements below, not rewritten there.

## Identity
- Product root `/home/kara/chimera-v2` (git toplevel; main == origin/main == ae65522 at pass start).
- Remotes: `origin` = gitlab.readydedis.com:totalwindup/chimera (canonical, no CI);
  `github` = github.com:totalwindupflightsystems/chimera (public mirror, GitHub Actions = only CI surface).
- Board symlink resolves through the product checkout; stand-in workdir is board-only by design.
- No sibling instance of this tick id in history (grep 02-42-49: 0 hits). Preflight census: the
  cwd PIDs in the checkout are the live service itself; no competing guard/judge/test owns the tree
  (the gitreins `task complete README-23` process belongs to coding-hermes-scheduler — ambient load).

## Evidence table (all bound to ae65522 unless noted)

| Surface | Result | Receipt |
|---|---|---|
| Product-path delta vs certified surface | EMPTY — bookkeeping only | `git diff --name-only 747666b..ae65522` = 9 paths, all `.coding-hermes/` evidence/board/dogfood records |
| Semver census (carried) | feat=1, fix=11, breaking=0 → **v0.4.0 minor** | conventional-commit-census.py over v0.3.0..2299b2e, carried by tree identity (pass-01, event 3162) |
| Version hygiene | CONSISTENT 0.4.0 | pyproject.toml:7 `version = "0.4.0"`; `src/chimera/__init__.py:60` `_FALLBACK_VERSION = "0.4.0"`; CHANGELOG `## [0.4.0] — 2026-11-30` |
| Exact-SHA CI (mirror tip 747666b) | **SUCCESS** — product-identical tree | run 47968188524, completed 02:07:06Z; `git diff --name-only github/main..ae65522` = 9 `.coding-hermes` paths only |
| Exact-SHA CI (candidate ae65522) | **SUCCESS** | run 47973982197 completed 03:00:16Z on ae65522 (created 02:49:56Z by this pass's mirror sync; re-polled to completion) |
| Remote parity | **RESTORED + MAINTAINED** | ad919a5 merge (event 3161); residual one-sided lag (4 bookkeeping commits) synced this pass at 02:49:59Z via `scripts/push_remotes.py`: `OK: 2/2 remotes pushed and in parity with ae65522` |
| Tag preflight (AC 4) | CLEAN | no `v0.4.*` tag on either remote (`ls-remote`); latest published release **v0.3.0** (2026-11-21, annotated, peels 57e298c on BOTH remotes — no divergence) |
| Deployed binary :8765 | **CODE-CURRENT** — no reload owed | `/health` → alive, commit f708e92, version 0.4.0; `git diff --name-only f708e92..ae65522 -- src/ scripts/ tests/ pyproject.toml Dockerfile` = EMPTY (6 doc-only paths) |
| Installability gate (was WITHHELD) | **PROVEN** | dogfood run-41 (tick 02-03-30) bunker battery @ ad919a5 (product-identical): fresh-install chimera-deliberation-0.4.0 editable + full deps OK, lint OK, **tests 2436/2436**, docker_build OK, compose_config OK, ci-pass OK, upgrade OK. Non-green cells attributed: chaos-corruption FAIL = harness-vs-state-owner mismatch (QA-CHIMERA-V2-53, P3, not product); chaos-disconnect UNVERIFIED (suite offline); chaos-shutdown + docker-deploy SKIPPED (controller-is-live-host safety gate) |
| GitReins verdict (carried) | passed=true, pass_class=degraded | judge dir f7fa6ecf binds 1887ffc; product delta to candidate = uv.lock only (patch-tier lock bump b6e242b) — per pass-01, unchanged by tree identity |
| Release tooling | REPO-OWNED (use theirs) | `scripts/release_acceptance_check.py` (graded-SHA == tag-peel certifier), `scripts/release_content_check.py` (PyPI battery), `scripts/push_remotes.py` (dual-remote push w/ SSH fallback), `.github/workflows/ci.yml`, `docs/releases/v0.3.0-notes.md`; no Makefile/goreleaser — cut path is the 11-21 precedent: tag + GitHub Release + PyPI + acceptance check at tag |
| Open P0 | none | board census |
| Open P1 | **2 NEW since pass-01** | DF-CHIMERA-V2-138 (auto formation re-attempts budget-exhausted providers), DF-CHIMERA-V2-139 (dispatch stage not overridable via --stage-models; dead dispatcher collapses formation) — fresh Known-issues material for the cut notes |
| Open P2–P5 | carried | incl. DF-122/123 (health-endpoint mismatch + ops-doc gap), QA-53 (P3) |

## Hold reasons (pass-01 → this pass)
1. Owner cut authorization NOT present — **STANDS.** No RELEASE-CUT row for v0.4.0 (only 2026-09-28, 2026-11-21 exist); standing gates RELEASE-READINESS-2026-11-27 AC1/AC4 unsatisfied by any owner directive.
2. Three-way remote divergence — **RESOLVED** (ad919a5 merge + this pass's lag sync; AC-2 gate probe green: `rev-parse github/main origin/main` print the same SHA).
3. Exact-SHA CI absent on authority tip — **RESOLVED**: mirror carries the tip; run 47973982197 on ae65522 (green; product CI on 747666b was already green product-identical). Note: origin has no `.gitlab-ci.yml` — GitHub Actions on the mirror is the only CI surface, by design.
4. Installability unverified — **RESOLVED** by dogfood run-41 (above); SKIPPED-INSTALL-CHIMERA-V2-22 premise resolved, fresh receipt replaces it.

## Tree state disclosure (shared checkout)
Sibling in-flight work preserved untouched: tracked edits `pyproject.toml`/`uv.lock`/`tests/test_dev_extra_deps.py`
(fastapi >=0.162.0 → >=0.165.0 dep bump), `reports/model_sync_weekly.md`, `.gitreins/tasks.yaml`; untracked
`.coding-hermes/waves/*.json`, `.gitreins/rescued-*/review-state/verdicts`, `.vfs/.dirty`, `roster/`.
The candidate is the COMMITTED tree; the dirty files are a sibling dependency lane's work-in-progress.
Unmerged side branch `ops/df125-deploy-floor` (a117c92, DF-CHIMERA-V2-125 fix) lives in
`/home/kara/chimera-v2-wt-df125-deploy-floor` — not in the candidate range; the DF-125 row owns it.

## Unblock path
Owner authorizes the v0.4.0 cut → (all mechanical preconditions already green): tag preflight
(`ls-remote v0.4.0` = 0/0 ✓), annotated tag at the converged tip, GitHub Release from CHANGELOG
[0.4.0] (Known issues section must absorb DF-138/139 + QA-53 + DF-122/123), PyPI 0.4.0 upload,
`release_acceptance_check.py` proving graded-SHA == tag peel, `release_content_check.py`, post-cut
deploy parity re-measure. Per the readiness contract this lane does NOT tag on its own authority.

## Board receipt (this pass)
- RELEASE-READINESS-2026-12-07: title refreshed (divergence blocker stale); audit event = this pass's re-anchor.
- RELEASE-PARITY-2026-12-07: resolution evidence appended; row parked blocked RESOLVED — `--status complete`
  is refused without a GitReins run id (TR-251) and no judge run exists for parity work; **DO NOT RE-DISPATCH**.
- Carrier: board + this artifact only, committed from a detached worktree at ae65522, pushed to both remotes.
- CI on this carrier: recorded at delivery time in the tick report (bookkeeping-only diff).
