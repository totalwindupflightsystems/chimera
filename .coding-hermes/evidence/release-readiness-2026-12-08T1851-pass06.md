# chimera-v2 release readiness — pass-06 evidence artifact

Measured by tick `chimera-v2-releng-2026-12-08-18-51-00` (pass-01 of this tick; pass-06 of the
lane family), UTC window 2026-12-08T18:51Z–19:10Z, lane coding-hermes-releng. Verify-only:
no product code changed, no tag, no Release object. One remote ref was fast-forwarded
(mirror parity, §"Mutations performed") — disclosed there.

## Lineage (fire ordinal)

Board-carrier passes of the family: pass-01 (tick 12-07-23-56-00), pass-02 (tick 02-42-49),
pass-03 (tick 03-35-24), pass-04 (tick 07-30-26, artifact `…T0730-pass04.md`), pass-05 (tick
09-39-31, artifact `…T0939-pass05.md` plus `…T0939-correction.md`). Ledger-key-only fires
after pass-05 that landed NO carrier and touched no row: 10-19-26, 10-32-46, 16-51-33. Those
three are why the artifact series stops at pass-05 while ledger keys exist past it; this fire
mints `/releng/ticks/chimera-v2/chimera-v2-releng-2026-12-08-18-51-00/pass-01` (ns
`chimera-v2`, family grammar).

A prior firing of THIS tick id would leave a key or a carrier naming `2026-12-08-18-51`:
`git log` over the last 12 commits and the `/releng` key sweep both show none → this is
pass-01 of the tick, not a re-fire.

## Identity resolution

- Product root `/home/kara/chimera-v2` (real Git root). The brief's stand-in workdir is
  board-only by design — same resolution as passes 04/05, no identity-correction row owed.
- Remotes: `origin` = gitlab.readydedis.com:totalwindup/chimera (private primary);
  `github` = totalwindupflightsystems/chimera (public mirror, the ONLY CI surface — no
  `.gitlab-ci.yml` in tree).
- Both remotes fetched fresh at 18:52Z before every measurement.
- Checkout process census: `ls -l /proc/*/cwd` matched only PID 443609 (the live
  `chimera serve` daemon started from `.venv`, read-only consumer) and this session's own
  shell; four transient PIDs disappeared between census and attribution and had no readable
  cmdline — own helpers, not contention. No index.lock. No build/test/judge was launched
  this fire, so no competing load was created.

## Tip classification (before any census)

- Certified candidate (pass-04): `72511bcc27c3b5381701986af77d62a9596b1179`.
- Tips this fire: origin/main = `b5d7ac807bca4500768434192719515b2cb748e7`,
  github/main = `15609143ea197bad845807dbec69278fcaf6a1dc` (pre-sync),
  local service main = `e0069e9ab429d0be399a9b923d25470902c5b2fa`.
- Local main is now **0 ahead / 4 behind** origin — the pass-05 "service checkout diverges
  1|3" condition is GONE. The harvest commit that made pass-05 refuse the mirror sync is
  already contained in origin/main.
- Product-path diff `72511bc..origin/main` over src/ scripts/ tests/ pyproject.toml uv.lock
  CHANGELOG.md → **0 paths** (exclusions: `.coding-hermes`, `releng`, `reports`, `docs`,
  `skills`, each verified against the real paths the eight intervening carriers touched —
  board rows, board evidence, `docs/dogfood/*`, `docs/README.md`).
- Product-path diff `github/main..origin/main` (pre-sync) → **0 paths**: the 23-commit mirror
  lag was bookkeeping-only, so the mirror tip's CI describes a product-identical tree.
- Verdict: **BOOKKEEPING-ONLY advance**. No fresh semver census is owed; the pass-01 census
  (`conventional-commit-census.py` over v0.3.0..2299b2e: feat=1, fix=11, breaking=0,
  buckets sum 88 = non-merge 88) carries BOUND-VIA-ANCESTOR to both tips. Structural
  breaking-marker review unchanged: zero breaking commits → **minor bump v0.4.0 stands**.

## Gate table

| # | Gate | Status this fire | Evidence |
|---|------|------------------|----------|
| 1 | Owner cut authorization | **ABSENT** (unchanged) | No owner ruling on a named candidate SHA in this tick. AC (1) of RELEASE-READINESS-2026-12-07 is unmet. |
| 2 | Remote convergence | **MET at 18:55Z — restored by this fire** | Mirror fast-forwarded `1560914..b5d7ac8` (regular push, no force, no tag ref touched). After it: `ls-remote` origin refs/heads/main and github refs/heads/main both `b5d7ac807bca…`; `git rev-parse origin/main` agrees. Pre-publish secret scan: gitleaks over the exact 23-commit range `github/main..origin/main` — 23 commits / 867.55 KB / **no leaks found**. |
| 3 | Exact-SHA CI on the authority tip | **PRESENT AND RED** (was ABSENT before the sync) | Push-event run **48136056846** on head `b5d7ac807bca…` completed **failure**: lint `147724727285` F, test 3.11 `147724727235` F, test 3.12 `147724727206` F, test 3.13 `147724727000` F; packaging-smoke / integration / publish / release-verify **skipped** (skipped by the red, not by design). Both failing arms are caused by **bookkeeping paths only** — see the two attribution blocks below. Zero product paths are implicated, and the same product tree is green in run 48011860912 on the certified candidate. |
| 4 | Tag preflight (never force-move) | **PASS** | `ls-remote --tags` on both remotes: `refs/tags/v0.4.0` absent on both; `v0.3.0` peels to `57e298c1d96dc7f90d06f9e31d3c34ec5bdbd9b5` on both. No force-move risk; the cut will tag one tree on both remotes. |
| 5 | Version prep / notes | **PARTIAL** | At origin tip: `pyproject.toml` version = `0.4.0`; `CHANGELOG.md` has `## [0.4.0] — 2026-11-30` with a `### Known issues` section (9 bullets). `docs/releases/` holds only `v0.3.0-notes.md` → **no v0.4.0 notes artifact**. The Known-issues list was last written 11-30 and predates DF-CHIMERA-V2-140…163 (20+ open dogfood findings filed in December). AC (5) is literally satisfied by the CHANGELOG section but the notes material is stale — filed as RELEASE-NOTES-2026-12-08. |
| 6 | Installability | **PROVEN (carried)** | pass-02 dogfood run-41: fresh install 0.4.0, 2436/2436 tests, docker build, upgrade OK. Product tree unchanged since (diff proof above), so the measurement still binds. Rebuildable tooling present: `Dockerfile`, `docker-compose.yml`, `pyproject.toml` + `uv.lock`; no Makefile release target and no goreleaser (Python package, tag-and-release flow). |
| 7 | Deployed-binary staleness | **CODE-CURRENT** (fresh receipt) | Live `GET /v1/health` on 127.0.0.1:8765 at 18:57Z (PID 443609): `details.commit` = `f708e92`, `version` = `0.4.0`; status `degraded` is provider posture only (deepseek quota 402 Insufficient Balance, cliproxy missing credentials, hermes slow, openai/xai discovered-not-configured). Product-path diff `f708e92..b5d7ac8` → **0 paths** → the running build is equivalent to the authority tip. |

### Attribution — lint arm (run 48136056846, job 147724727285, step "Run ruff")

13 errors, every one of them inside board evidence captured by the docs lane, zero in src/:

- `.coding-hermes/board/evidence/docs-2026-12-08-tick-16-52-55/rate-limit-probe.py` — 5
  (E401, I001, F401, E501 x2)
- `.coding-hermes/board/evidence/docs-2026-12-08-tick-17-37-01/keyless-probe.py` — 8
  (E402 x2, E501 x6)

Root cause read from the tree, not inferred: `pyproject.toml` `[tool.ruff]` carries
`extend-exclude = [".coding-hermes/evidence"]`, which covers the frozen dogfood/QA evidence
tree but **not** `.coding-hermes/board/evidence/`. Committing a `.py` probe into board
evidence therefore lints it and reds the gate. `include` is `["*.py","*.pyi"]` and the CI step
is a repo-wide lint, so no narrower scope saves it. Remedy is a one-line `extend-exclude`
addition (product path, pyproject.toml) — filed as RELEASE-FINDING-2026-12-08-001.

### Attribution — test arm (jobs 147724727235/…206/…000, identical failure on 3.11/3.12/3.13)

Two failures, both from `tests/test_docs_index.py`:

- `test_tracked_docs_file_is_reachable[docs/dogfood/2026-12-08-112446-integration.md]`
- `test_no_dogfood_log_is_stranded_at_head`

Cause: a dogfood run log was committed without an index entry in `docs/README.md`. **Already
owned** by open row `DOC-2-R2` ("recurrence: tracked dogfood log 2026-12-08-112446 is
unindexed and fails the docs invariant") — no duplicate row filed; an audit event was
appended to DOC-2-R2 recording that this invariant is now the exact-tip-CI blocker for the
v0.4.0 cut.

### Context: the two CI readings this fire can be confused with

- Run **48011860912** on `72511bc` (pass-04, push) — success; product legs green; integration
  job failed 35/19 on provider quota (INT-CI-022, non-blocking by workflow design). This is
  the reason the *product* is not the red actor in 48136056846.
- Run **48122873598** on `1560914` (scheduled, 17:49:27Z) — success, but the integration leg
  was **skipped** (scheduled runs skip provider-backed work), so it does not substitute for a
  push-run on the authority tip.

## Open blockers, in the driver's own gate order

1. **Exact-tip CI red** (gate 3) — two bookkeeping-caused arms: ruff scope over
   `.coding-hermes/board/evidence` (RELEASE-FINDING-2026-12-08-001) and the stranded dogfood
   log index entry (DOC-2-R2). Both are one-line fixes in lanes that already own the files;
   neither needs an owner decision. Until they land, no exact-tip push run can be green and
   the tag cannot be cut under the standing rule.
2. **Release notes material** (gate 5) — `docs/releases/v0.4.0-notes.md` absent; CHANGELOG
   Known-issues stale vs DF-140…163 (RELEASE-NOTES-2026-12-08).
3. **Owner authorization** (gate 1) — v0.4.0 (minor, breaking=0) on candidate
   `72511bcc27c3b5381701986af77d62a9596b1179`, still awaiting an explicit owner go on a named
   SHA, as with v0.3.0.

Open P1 rows on the board at this fire: 7 (RELEASE-READINESS-2026-12-07, RELEASE-PARITY-2026-12-07,
DF-CHIMERA-V2-138, -139, -151, -152, DOC-68). Open P0: none.

## Decision

**NO CUT.** Mechanical gate 2 is now MET (parity restored and verified) and gate 3 has moved
from ABSENT to PRESENT-BUT-RED with both arms attributed to bookkeeping paths — the product
tree is unchanged and remains CI-green at the certified candidate. Gate 4 passes; gates 5 and
1 are unmet. A cut is therefore blocked by two lane-fixable bookkeeping reds plus owner
authorization, in that order.

## Mutations performed this fire (in order)

1. Mirror fast-forward: refs/heads/main on the github remote moved `1560914..b5d7ac8` (regular
   fast-forward push over SSH, SHA source, no force, no tag touched), after a gitleaks scan of
   the exact range came back clean. The repository's own `scripts/push_remotes.py` pushes
   `refs/heads/<branch>` and verifies parity; its refspec source here would be the shared
   checkout's `main` at `e0069e9` (4 behind the authority tip), so exercising the tool would
   have required moving a shared checkout HEAD in a verify-only pass. Its two operations — the
   fast-forward to each remote and the `ls-remote` parity read — were run directly against the
   authority SHA instead, and parity was proven by reading both remotes back.
2. This evidence artifact committed and pushed from a detached write worktree at
   `b5d7ac807bca…` (artifact carrier).
3. Board carrier: audit events on RELEASE-READINESS-2026-12-07 (pass-06 re-anchor),
   RELEASE-PARITY-2026-12-07 (convergence re-measured → met; CI red attributed), DOC-2-R2
   (doc invariant now gates the cut); new rows RELEASE-FINDING-2026-12-08-001 (P1, ruff scope)
   and RELEASE-NOTES-2026-12-08 (P2, notes material).
4. Ledger key minted after both carriers are pushed, then delivery.

No product file, tag, Release object, or deployment was touched. The shared checkout's
sibling residue (fastapi floor bump in pyproject.toml / uv.lock / tests/test_dev_extra_deps.py)
was left exactly as found.
