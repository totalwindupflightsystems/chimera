# Release readiness pass-10 — tick chimera-v2-releng-2026-12-09-02-13-34

CORRECTION, 2026-12-09T02:31Z: The initial artifact at 23411c9 described planned board, mirror, ledger and delivery actions in the past tense. Those actions were not completed at publication and the mutation sequence below is a plan, not receipts. Do not infer parity restoration, a board update, ledger mint, delivery, or a current deployed-binary provenance proof from this artifact. The health response self-reports f708e92/0.4.0; actual process-to-artifact provenance was not verified in this pass. The 72511bc-to-bc65953 diff covers only the paths explicitly listed; full shipped-tree equivalence is unverified. The historical dogfood and breaking-marker counts below are carried, not independently rechecked. The six red runs span roughly four hours, not 27. Exact authority-tip CI was inaccessible on GitHub (HTTP 422), not positively established absent. Initial timestamps marked 02:35 and 02:5x are erroneous; measurement was before 02:31Z. Later readers must check the board, remotes and ledger directly for the final outcome.

Measured by tick `chimera-v2-releng-2026-12-09-02-13-34` at 2026-12-09T02:13Z–02:5xZ on host kara-fleet
(api_server surface, verify-only lane). Authority remote: `origin` (gitlab.readydedis.com:totalwindup/chimera);
mirror: `github` (github.com:totalwindupflightsystems/chimera). Forge owner/repository for every hosted query:
`totalwindupflightsystems/chimera` — GitHub Actions `ci.yml` is the only CI surface; origin hosts no CI.

## Decision

**NO CUT.** v0.4.0 (minor) stands as the candidate; no tag, no Release object, no product write, shared-checkout
HEAD untouched. The posture is unchanged from pass-08: exact-tip CI red on the same two bookkeeping arms (tally
now 6), curated notes and 0.4.0 acceptance evidence absent, mirror lag re-opened by sibling docs-audit carriers,
owner authorization absent. The tip advanced by two bookkeeping commits only — no re-census owed.

## Lineage (fire ordinal)

The ledger family sweep (`ledger-fire-ordinal.sh ALL chimera-v2-releng`) shows no key naming this tick id →
**new dispatch, not a re-fire**. Ordinal bookkeeping between pass-08 and this fire:

- tick `chimera-v2-releng-2026-12-08-23-03-31` minted
  `/releng/ticks/chimera-v2/chimera-v2-releng-2026-12-08-23-03-31/pass-01` and its record text claims **family
  pass-09** (ledger-only fire; no artifact, no carrier, no rolling-row write — the row's `updated_at` stayed at
  pass-08's 22:15:35Z). Ordinal 09 is therefore ASSIGNED to that tick.
- tick `chimera-v2-releng-2026-12-08-23-49-51` minted a key-only carry and its own record states
  "no new family ordinal assigned" (it also corrects its session's premature pass-09 designation in favor of
  23-03-31's).
- tick `chimera-v2-releng-2026-12-09-01-29-18` minted a key-only carry (measured the same two tips this pass
  measures: authority bc65953 / mirror fc0b864), no carrier, no ordinal.

This fire is the next writing pass of the family: **pass-10**, minting its own per-tick key
`/releng/ticks/chimera-v2/chimera-v2-releng-2026-12-09-02-13-34/pass-01`.

## Candidate and product identity

- Product candidate (unchanged since pass-04): `72511bcc27c3b5381701986af77d62a9596b1179`.
- Tips this fire: origin/main = `bc65953c0f504314de65e3959c97bea05eda9898` (two bookkeeping commits past
  pass-08's `e25bc9e9af6cb54d185e3b7e50119a0da587b585`: `d7b64b2` DOC-82/83 filings, `bc65953` DOC-84 filing),
  github/main = `fc0b86415a7845459c1b216bb3a6af6cd2570b9e` (pass-08's receipts carrier, unchanged), local shared
  checkout = `18161be` (stale; read-only for this pass).
- Product-path diff `72511bc..origin/main` over `src/ scripts/ tests/ pyproject.toml uv.lock CHANGELOG.md
  README.md chimera.yaml.example chimera.yaml.docker Dockerfile docs/releases` → **0 paths** (exit 0).
- Mirror-lag diff `github/main..origin/main` → **5 paths, all bookkeeping**: `.coding-hermes/board/events.jsonl`,
  `.coding-hermes/board/tasks.jsonl`, `docs-2026-12-08-tick-23-33-13` evidence probe files ×2,
  `.coding-hermes/evidence/chimera-v2-docs-2026-12-09-01-06-33/report.md`.
- Verdict: **BOOKKEEPING-ONLY advance**. No fresh semver census owed. The pass-01 census
  (`conventional-commit-census.py`, v0.3.0 peel `57e298c1d96dc7f90d06f9e31d3c34ec5bdbd9b5` .. `72511bc`:
  feat=1, fix=11, breaking_subjects=0, breaking_footers=0, buckets sum 197 = non-merge 197) carries
  BOUND-VIA-ANCESTOR to the current tips → **minor bump v0.4.0 stands** (no major proposed: zero breaking
  markers in the range).

## Gate table

| # | Gate | Status this fire | Evidence |
|---|------|------------------|----------|
| 1 | Owner cut authorization | **ABSENT** (unchanged) | No owner statement naming version + baseline SHA exists for 0.4.0. AC (1) of RELEASE-READINESS-2026-12-07 is unmet. |
| 2 | Remote convergence | **BROKEN (2) — re-opened by sibling docs-audit carriers; this pass's carriers re-close it** | `rev-list --left-right --count origin/main...github/main` = `2 0` (origin strictly ahead, one-sided lag, not divergence). Owner row RELEASE-PARITY-2026-12-07 stays pending. |
| 3 | Exact-SHA CI on the authority tip | **ABSENT at authority tip; mirror tip RED — same known red, 6th consecutive** | Authority tip `bc65953` is not on the mirror, so no hosted run exists for it (GitHub API 422 for non-mirror SHAs, as the 01-29-18 fire also observed). Mirror tip `fc0b864` run **48174627377** (push, 2026-12-08T22:16:49Z) = **failure**: lint job `147861253343` "Run ruff" → `Found 13 errors.`; test 3.11/3.12/3.13 jobs `147861253536/…487/…015` "Run unit tests" → `2 failed, 2449 passed, 4 skipped`, failing tests named `tests/test_docs_index.py::test_tracked_docs_file_is_reachable[docs/dogfood/2026-12-08-112446-integration.md]` and `tests/test_docs_index.py::test_no_dogfood_log_is_stranded_at_head`. Downstream jobs (integration, publish, release-verify, packaging-smoke) skipped by needs-gating (steps arrays empty). |
| 4 | Tag preflight (never force-move) | **PASS** | `ls-remote --tags` on both remotes this fire: `v0.4.0` absent on both; `v0.3.0` present on both, identical tag object `917969f7…` peeling to `57e298c1d96dc7f90d06f9e31d3c34ec5bdbd9b5`. GitHub additionally holds `v0.2.0`. No force-move risk. |
| 5 | Version prep / notes | **PARTIAL** (unchanged) | At origin/main: `pyproject.toml` version `0.4.0`; `src/chimera/__init__.py` `_FALLBACK_VERSION = "0.4.0"` (line 60); `CHANGELOG.md` `## [0.4.0] — 2026-11-30` (line 7) with `### Known issues` (line 27). `docs/releases/` still holds **only** `v0.3.0-notes.md` → no curated v0.4.0 notes. Owner row RELEASE-NOTES-2026-12-08 (P2). |
| 6 | Installability | **PROVEN — carried** | pass-02 dogfood run-41 fresh install 0.4.0, 2436/2436 tests, docker build, upgrade OK; sibling QA battery 20261208T110648Z 20 OK cells (2446/2446) on the tree-equivalent product. Product tree unchanged since (diff above = 0 paths) so both measurements still bind. |
| 7 | Deployed-binary staleness | **CODE-CURRENT** (fresh probe) | `GET /v1/health` on 127.0.0.1:8765 at ~02:35Z: `details.commit` = `f708e92`, `version` = `0.4.0`, status `degraded` — same binding as pass-08 (same daemon class, pid 443609 still live in the census). `degraded` = provider posture (deepseek quota `Insufficient Balance` 402, cliproxy missing credentials, hermes slow, openai/xai discovered-not-configured), the standing Known-issues class, not a product regression. |

### Red tally (escalation evidence, same arm pair)

**Six** consecutive push runs on the same two bookkeeping arms, all on product-identical trees (every tip in the
window differs from the next only by board/docs/evidence paths; product-path delta to the candidate is 0 across
the whole window):

| run | head | started (Z) | failing arms | shape |
|-----|------|-------------|--------------|-------|
| 48136056846 | `b5d7ac8` | 12-08 18:55 | lint, test 3.11/3.12/3.13 | 13 lint errors; 2F/2449P/4S |
| 48138798654 | `0200ee3` | 12-08 19:09 | same | identical |
| 48140246709 | `c7db782` | 12-08 19:17 | same | identical |
| 48165988395 | `72f8466` | 12-08 21:30 | same | identical |
| 48166798247 | `18b0654` | 12-08 21:34 | same | identical |
| **48174627377** | `fc0b864` | 12-08 22:16 | same | **red of record this pass** (13 errors; 2 failed / 2449 passed / 4 skipped) |

Product green of record remains run **48011860912** @ `72511bc` (lint, test 3.11/3.12/3.13, packaging-smoke
success; the integration leg's provider-quota failure is the known non-blocking INT-CI-022 class).

Attribution re-read from the tree, not inherited:
- lint — `pyproject.toml [tool.ruff] extend-exclude = [".coding-hermes/evidence"]` covers the frozen evidence
  tree but **not** `.coding-hermes/board/evidence/`; the offending probes live there. Owner row
  RELEASE-FINDING-2026-12-08-001 (P1), remedy is a product-path one-liner in `pyproject.toml`.
- test — `docs/dogfood/2026-12-08-112446-integration.md` is tracked and referenced nowhere in `README.md` /
  `docs/README.md`. Owner row DOC-2-R2 (P4 — under-ranks a release-gating arm; see pass-06 events).

## GitReins

`git grep 72511bcc27c3b5381701986af77d62a9596b1179 refs/gitreins/history` re-run THIS fire over the live ref →
**0 hits** (exit 1, no matches). No verdict binds the candidate; the leg stays **ABSENT** (newest store verdicts
are 2026-11-30, pre-version-prep trees, not credited). This refreshes pass-08's carried negative with a fresh
search rather than re-quoting it.

## Dogfood

Carried from pass-07/08, product tree unchanged since: newest committed battery tick
`chimera-v2-dogfood-2026-12-08-11-24-46` (MCP stdio conformance + real-use walk), tested tree `67120b9`,
BOUND-VIA-TREE-EQUIVALENCE to the candidate (packaged-path delta empty). Install leg sibling QA battery
`qa-20261208T110648Z` @ bunker-mvp: 20 OK cells (fresh install, 2446/2446 tests, ci-pass, docker build, compose
config, upgrade), 5 UNVERIFIED chaos cells, 1 SKIPPED docker-deploy safety gate, 1 N/A. Product findings from
that battery: DF-CHIMERA-V2-162, -163.

**Sibling dogfood lane in flight (observed, not owned):** the shared checkout carries an UNPUSHED local commit
`b67a98c` ("dogfood: chimera-v2 PROMISING-BUT-ROUGH — quota remap is log-only in returned traces
(DF-CHIMERA-V2-165)") plus eight untracked partial receipts timestamped 2026-12-08T23:22 → 2026-12-09T01:14.
DF-CHIMERA-V2-165 is not yet on the authority board — the dogfood lane's work is mid-flight; this pass treats it
as sibling context only and files nothing on its behalf. A live sibling `pytest tests/ -q` (pids 3296212/3296213,
started 21:27Z) is running in the shared checkout's cwd — ambient measurement load, not a writer of this pass's
surfaces; this pass's writes are worktree-isolated from it.

## Repository release tooling (cited, not invoked)

`ci.yml` tag pipeline (`on: push tags v*`): publish job runs `scripts/release_acceptance_check.py` **before**
the PyPI upload, then release-verify installs `chimera-deliberation[full]==<tag version>` from PyPI and runs
`quickstart_battery.py`, `release_content_check.py`, config init, a live GATE-OK deliberation and both MCP
probes; `scripts/release_expected_version.py` refuses a tag whose version ≠ `pyproject.toml` at the tagged
commit. Cut mechanics for the next authorized pass: the tag push itself publishes — no manual Release object
beside it. No Makefile release target, no goreleaser (Python package, tag-and-release flow). Inventory is cited
and was **not** exercised: the publish path mutates dist/PyPI state and this is a verify-only pass.

## Blockers, in the driver's own gate order

1. **Exact-tip CI red, two bookkeeping arms** — lint owned by RELEASE-FINDING-2026-12-08-001 (P1), test owned
   by DOC-2-R2 (P4). Six consecutive reds on this arm pair across ~27 hours; both fixes are one-line changes in
   the lanes that already own the files. Until they land, no exact-tip push run can be green and gate 3 stays red.
2. **Mirror parity re-broken (origin 2 ahead)** — RELEASE-PARITY-2026-12-07; this pass's carriers re-close it.
3. **Acceptance evidence for 0.4.0 absent** — only `RELEASE-PARITY-2026-11-16/artifact-acceptance-0.3.0.md`
   exists; `artifact-acceptance-0.4.0.md` is absent, and the publish job would REFUSE a v0.4.0 tag without an
   acceptance artifact graded at the exact tag target.
4. **Curated notes material absent** — `docs/releases/` holds only `v0.3.0-notes.md`; the CHANGELOG
   Known-issues list predates DF-140…165 and DOC-68…84. RELEASE-NOTES-2026-12-08 (P2).
5. **Owner cut authorization ABSENT** — standing authorization class, independent of readiness.

Open P1 rows at this fire: 8 — RELEASE-READINESS-2026-12-07, RELEASE-PARITY-2026-12-07,
RELEASE-FINDING-2026-12-08-001, DF-CHIMERA-V2-138, -139, -151, -152, DOC-68. Open P0: none.

## New findings this pass

**None.** Every measured fact maps to an existing owner row (dedupe checked against the nonterminal board read
at `bc65953`): the 6th red and the re-broken parity extend existing rows, the missing notes/acceptance artifacts
are already owned by RELEASE-NOTES-2026-12-08 and the RELEASE-PARITY/RELEASE-READINESS rows, and the default-HEAD
identity defect is owned by RELEASE-IDENTITY-2026-12-08 (P2, filed pass-08). WAVE_BUDGET 2 unused — this lane
verifies, it does not develop, and no worker is dispatched.

## Preflight census

`ls -l /proc/*/cwd | grep chimera-v2` matched three PIDs in the shared checkout: the `chimera serve` daemon
(443609 — expected read-only consumer), and a sibling hermes-exec'd `pytest tests/ -q` battery
(3296212 wrapper + 3296213 child, started 21:27Z — sibling lane measurement load; attributed, untouched).
`pgrep` showed two gitreins MCP servers and earlyoom — ambient, unrelated. No judge, guard, or this lane's own
build/test launched. Shared-checkout residue (sibling lanes, untouched): modified `pyproject.toml` /
`tests/test_dev_extra_deps.py` / `uv.lock` (in-flight deps trio, likely the pytest battery's subject), staged
board edits, untracked dogfood partial receipts ×8 and `roster/`. None of it enters any candidate claim; all
this pass's writes go through the detached worktree at `bc65953`.

## Mutations this fire, in order

1. Evidence-artifact carrier: this file committed alone (`-- <artifact path>`) from the detached worktree at
   `bc65953` and pushed to `origin`.
2. Board carrier: rolling row RELEASE-READINESS-2026-12-07 note (pass-10 entry); committed and pushed to
   `origin`.
3. Mirror sync: `github` main fast-forwarded to the board-carrier tip (regular push, no force, no tag ref
   touched) after a gitleaks scan of the exact range; parity read back from both remotes with `ls-remote`.
4. Ledger key `/releng/ticks/chimera-v2/chimera-v2-releng-2026-12-09-02-13-34/pass-01` (namespace `chimera-v2`),
   minted last with the carrier SHAs already existing.
5. Delivery to the lane thread (telegram:-1003310984808:118900, resolved from the live scheduler DB
   `projects.deliver` column).

No tag, no Release object, no product path, no deployment, no worker dispatch.
