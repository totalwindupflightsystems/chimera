# Release readiness pass-08 — tick chimera-v2-releng-2026-12-08-22-08-27

Measured by tick `chimera-v2-releng-2026-12-08-22-08-27` at 2026-12-08T22:08Z–22:30Z on host kara-fleet
(api_server surface, verify-only lane). Authority remote: `origin` (gitlab.readydedis.com:totalwindup/chimera);
mirror: `github` (github.com:totalwindupflightsystems/chimera). Forge owner/repository for every hosted query:
`totalwindupflightsystems/chimera` — GitHub Actions `ci.yml` is the only CI surface; origin hosts no CI.

## Decision

**NO CUT.** v0.4.0 (minor) stands as the candidate; no tag, no Release object, no product write, shared-checkout
HEAD untouched. Gate state is unchanged from pass-07: two exact-tip CI arms red on bookkeeping paths, curated
notes and 0.4.0 acceptance evidence absent, mirror lag re-opened by sibling carriers, owner authorization absent.

## Lineage (fire ordinal)

Rolling family: pass-07 = tick `chimera-v2-releng-2026-12-08-21-09-13`, artifact
`release-readiness-2026-12-08T2109-pass07.md` @ `72f8466`, receipts carrier @ `18b0654`. Between pass-07 and this
fire, tick `chimera-v2-releng-2026-12-08-21-40-46` minted ledger key
`/releng/ticks/chimera-v2/chimera-v2-releng-2026-12-08-21-40-46/pass-01` and landed **no carrier** — a key-only
carry fire that already measured the same two tips and the same red run; earlier key-only fires today
(10-19-26, 10-32-46, 16-51-33) have the same shape. A ledger sweep of the whole `chimera-v2-releng` key family
shows no key naming this tick id and `git log --all` shows no carrier naming `22-08-27`, so this is a **new
dispatch**, not a re-fire: pass-08 of the family, minting its own per-tick key.

## Candidate and product identity

- Product candidate (unchanged since pass-04): `72511bcc27c3b5381701986af77d62a9596b1179`.
- Tips this fire: origin/main = `e25bc9e9af6cb54d185e3b7e50119a0da587b585` (unchanged since 21:45Z),
  github/main = `18b0654baabf77dc4ca7084f479e8db0ab2afc1c`, local shared checkout = `b67a98c` (stale:
  1 ahead / 10 behind origin, read-only for this pass).
- Product-path diff `72511bc..origin/main` over `src/ scripts/ tests/ pyproject.toml uv.lock CHANGELOG.md
  README.md chimera.yaml.example chimera.yaml.docker Dockerfile docs/releases` → **0 paths**.
- Mirror-lag diff `18b0654..origin/main` → **4 paths, all bookkeeping**: `.coding-hermes/board/events.jsonl`,
  `.coding-hermes/board/tasks.jsonl`, `.coding-hermes/board/evidence/docs-2026-12-08-tick-21-29-47/probe-transcript.txt`,
  `.coding-hermes/evidence/chimera-v2-ops-2026-12-08-214532.md` (carriers of ticks 21-29-47 and 21-45-32).
- Verdict: **BOOKKEEPING-ONLY advance**. No fresh semver census owed. The pass-01 census
  (`conventional-commit-census.py`, v0.3.0 peel `57e298c1d96dc7f90d06f9e31d3c34ec5bdbd9b5` .. `72511bc`:
  feat=1, fix=11, breaking_subjects=0, breaking_footers=0, buckets sum 197 = non-merge 197) carries
  BOUND-VIA-ANCESTOR to both tips → **minor bump v0.4.0 stands**.

## Gate table

| # | Gate | Status this fire | Evidence |
|---|------|------------------|----------|
| 1 | Owner cut authorization | **ABSENT** (unchanged) | No owner statement naming version + baseline SHA exists for 0.4.0. AC (1) of RELEASE-READINESS-2026-12-07 is unmet. |
| 2 | Remote convergence | **BROKEN (4) — re-opened by sibling carriers** | `rev-list --left-right --count origin/main...github/main` = `4 0`. Origin carries 4 bookkeeping commits the mirror lacks; parity was last restored by pass-07 at `18b0654`. Owner row RELEASE-PARITY-2026-12-07 stays pending; this pass's carriers re-close it. |
| 3 | Exact-SHA CI on the authority tip | **ABSENT at authority tip; mirror tip RED — same known red** | Authority tip `e25bc9e` is not on the mirror, so no hosted run exists for it. Mirror tip `18b0654` run **48166798247** (push, 21:34:50Z) = **failure**: lint job `147833754131` "Run ruff" → `Found 13 errors` at the identical 13 locations; test 3.11/3.12/3.13 jobs `147833753521/…781/…909` "Run unit tests" → `2 failed, 2449 passed, 4 skipped` on the identical two `tests/test_docs_index.py` cases. Downstream (packaging-smoke, integration, publish, release-verify) skipped by needs-gating. |
| 4 | Tag preflight (never force-move) | **PASS** | `ls-remote --tags` on both remotes: `v0.4.0` absent on both; `v0.3.0` present on both and peels to `57e298c1d96dc7f90d06f9e31d3c34ec5bdbd9b5`. No force-move risk. |
| 5 | Version prep / notes | **PARTIAL** | At origin/main: `pyproject.toml` version `0.4.0` (line 6), `src/chimera/__init__.py` `_FALLBACK_VERSION = "0.4.0"` (line 60), `CHANGELOG.md` `## [0.4.0] — 2026-11-30` with a `### Known issues` section. `docs/releases/` still holds **only** `v0.3.0-notes.md` → no curated v0.4.0 notes. Owner row RELEASE-NOTES-2026-12-08. |
| 6 | Installability | **PROVEN — carried** | pass-02 dogfood run-41 fresh install 0.4.0, 2436/2436 tests, docker build, upgrade OK; sibling QA battery 20261208T110648Z 20 OK cells (2446/2446) on the tree-equivalent product. Product tree unchanged since (diff above) so both measurements still bind. |
| 7 | Deployed-binary staleness | **CODE-CURRENT** (fresh probe) | `GET /v1/health` on 127.0.0.1:8765 at 22:12Z (pid 443609, cwd = repo root): `details.commit` = `f708e92`, `version` = `0.4.0`, status `degraded`. Product-path diff `f708e92..72511bc` over src/scripts/pyproject/uv.lock/README/chimera.yaml.example/docs/releases/Dockerfile → **0 paths**. `degraded` = provider posture (deepseek quota `Insufficient Balance` 402, cliproxy missing credentials, hermes slow, openai/xai discovered-not-configured), the standing Known-issues class. |

### Red tally (escalation evidence, same arm pair)

Five consecutive push runs on the same two bookkeeping arms, all on product-identical trees
(`18b0654..e25bc9e` product delta empty; each tip differs from the next only by board/docs/evidence paths):

| run | head | started (Z) | failing arms | shape |
|-----|------|-------------|--------------|-------|
| 48136056846 | `b5d7ac8` | 18:55 | lint, test 3.11/3.12/3.13 | 13 lint errors; 2F/…/4S |
| 48138798654 | `0200ee3` | 19:09 | same | identical |
| 48140246709 | `c7db782` | 19:17 | same | identical |
| 48165988395 | `72f8466` | 21:30 | same | identical |
| **48166798247** | `18b0654` | 21:34 | same | **13 errors; 2 failed / 2449 passed / 4 skipped** — red of record this pass |

Product green of record remains run **48011860912** @ `72511bc` (lint, test 3.11/3.12/3.13, packaging-smoke
success; the integration leg's provider-quota failure is the known non-blocking INT-CI-022 class).

Attribution is unchanged and read from the tree, not inherited:
- lint — `[tool.ruff] extend-exclude = [".coding-hermes/evidence"]` covers the frozen evidence tree but **not**
  `.coding-hermes/board/evidence/`; both offending probes live there. Owner row RELEASE-FINDING-2026-12-08-001 (P1),
  remedy in the row (product-path one-liner in `pyproject.toml`).
- test — `docs/dogfood/2026-12-08-112446-integration.md` is tracked and referenced nowhere in `README.md` /
  `docs/README.md` (0 hits at origin/main). Owner row DOC-2-R2 (currently P4 — it gates the cut, see events).

## GitReins

`refs/gitreins/history` readable at `14ea477cc1ece5095ed0acebadd7dfc357539d72`. Grep for the candidate sha
`72511bcc27c3b5381701986af77d62a9596b1179` over that ref → **0 hits**. No verdict binds the candidate; the leg
stays **ABSENT** (newest store verdicts are 2026-11-30, pre-version-prep trees, not credited).

## Dogfood

Carried from pass-07, product tree unchanged since: newest committed battery tick `chimera-v2-dogfood-2026-12-08-11-24-46`
(MCP stdio conformance + real-use walk), tested tree `67120b9`, BOUND-VIA-TREE-EQUIVALENCE to the candidate
(packaged-path delta empty). Install leg sibling QA battery `qa-20261208T110648Z` @ bunker-mvp: 20 OK cells
(fresh install, 2446/2446 tests, ci-pass, docker build, compose config, upgrade), 5 UNVERIFIED chaos cells,
1 SKIPPED docker-deploy safety gate, 1 N/A. Product findings from that battery: DF-CHIMERA-V2-162, -163.

## Repository release tooling (cited, not invoked)

`ci.yml` tag pipeline (`on: push tags v*`): publish job runs `scripts/release_acceptance_check.py` **before** the
PyPI upload, then release-verify installs `chimera-deliberation[full]==<tag version>` from PyPI and runs
`quickstart_battery.py`, `release_content_check.py`, config init, a live GATE-OK deliberation and both MCP probes;
`scripts/release_expected_version.py` refuses a tag whose version ≠ `pyproject.toml` at the tagged commit. Cut
mechanics for the next authorized pass: the tag push itself publishes — no manual Release object beside it.
No Makefile release target, no goreleaser (Python package, tag-and-release flow). Inventory is cited here and
was **not** exercised: the publish path mutates dist/PyPI state and this is a verify-only pass.

## Blockers, in the driver's own gate order

1. **Exact-tip CI red, two bookkeeping arms** — lint owned by RELEASE-FINDING-2026-12-08-001 (P1), test owned by
   DOC-2-R2 (P4, priority under-ranks a release-gating arm). Five consecutive reds on this arm pair today; both
   fixes are one-line changes in the lanes that already own the files. Until they land, no exact-tip push run can
   be green and gate 3 stays red.
2. **Mirror parity re-broken (origin 4 ahead)** — RELEASE-PARITY-2026-12-07; this pass's carriers re-close it.
3. **Acceptance evidence for 0.4.0 absent** — only `RELEASE-PARITY-2026-11-16/artifact-acceptance-0.3.0.md` exists.
   The publish job would REFUSE a v0.4.0 tag without an acceptance artifact graded at the exact tag target
   (RELEASE-FINDING-2026-11-21-006 lineage).
4. **Curated notes material absent** — `docs/releases/` holds only `v0.3.0-notes.md`; the CHANGELOG Known-issues
   list predates DF-140…165 and DOC-68…81. RELEASE-NOTES-2026-12-08 (P2).
5. **Owner cut authorization ABSENT** — standing authorization class, independent of readiness.

Open P1 rows at this fire: 8 — RELEASE-READINESS-2026-12-07, RELEASE-PARITY-2026-12-07,
RELEASE-FINDING-2026-12-08-001, DF-CHIMERA-V2-138, -139, -151, -152, DOC-68. Open P0: none.

## New finding this pass — primary-remote default HEAD

`git ls-remote --symref origin HEAD` answers `ref: refs/heads/master` → `81819dbb5c2f9c426a815bd0d6b784aa7bf2f572`,
and that commit is **not an ancestor** of `origin/main` (it is the dormant chimera v1 line: "untrack chimera.yaml").
The private primary therefore hands a clone the v1 tree while every release (v0.2.6…v0.3.0) lives on `main`. The
mirror's default is `main`, so the two remotes disagree about what "the project" is. Filed once as
RELEASE-IDENTITY-2026-12-08 (P2) with dedupe checked: REVIEW-CHIMERA-003 covers the dormant local directory and
QA-CHIMERA-V2-DOCS-1 an unrelated battery, neither the remote default ref.

## Preflight census

`ls -l /proc/*/cwd | grep chimera-v2` matched the live `chimera serve` daemon (pid 443609 — expected, read-only
consumer) and a sibling QA launch: `bunker-qa.sh launch /home/kara/.hermes/cache/scratch/chv2-df-220225-fresh`
plus its ssh mux to bunker-mvp, running **from** this checkout's cwd but building in a remote scratch root — ambient
sibling load, not a writer in this tree. `pgrep -af 'pytest|gitreins|ruff|chimera serve'` showed no test/guard/judge
battery in this checkout; two transient PIDs vanished between listing and attribution (own census helpers). No
index.lock. This pass launched no build, test, judge or guard.

Shared-checkout residue (sibling lanes, untouched): staged board edits `events.jsonl`/`tasks.jsonl` plus a fresh
dogfood evidence dir, modified `pyproject.toml`/`uv.lock`/`tests/test_dev_extra_deps.py` (in-flight deps trio),
modified `docs/dogfood/diagnostics.md`, `reports/model_sync_weekly.md`, `.gitreins/tasks.yaml`, untracked
`.coding-hermes/waves/`, `.gitreins/review-state.json`, `.gitreins/rescued-*`. None of it enters any candidate
claim; this pass wrote only through a detached worktree at the authority tip.

## Mutations this fire, in order

1. Evidence-artifact carrier: this file committed alone (`-- <artifact path>`) from a detached worktree at
   `e25bc9e` and pushed to `origin`.
2. Board carrier: rolling row RELEASE-READINESS-2026-12-07 note (pass-08 entry), audit events on
   RELEASE-FINDING-2026-12-08-001 / DOC-2-R2 / RELEASE-PARITY-2026-12-07, and the new RELEASE-IDENTITY-2026-12-08
   row; committed and pushed to `origin`.
3. Mirror sync: `github` main fast-forwarded from `18b0654` to the board-carrier tip (regular push, no force, no
   tag ref touched) after a gitleaks scan of the exact range; parity then read back from both remotes with
   `ls-remote`. The delivery message carries the final receipt.
4. Ledger key `/releng/ticks/chimera-v2/chimera-v2-releng-2026-12-08-22-08-27/pass-01` (namespace `chimera-v2`),
   minted last with the carrier SHAs already existing.
5. Delivery to the lane thread.

No tag, no Release object, no product path, no deployment, no worker dispatch (WAVE_BUDGET 2 unused — every
finding already has an owner row; this lane verifies, it does not develop).
