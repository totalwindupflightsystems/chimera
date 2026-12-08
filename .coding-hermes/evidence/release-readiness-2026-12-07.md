# Release readiness sweep — chimera-v2 — 2026-12-07

Correction: the census below was rerun on 2299b2e. Run 47949458435 subsequently completed successfully on 37ce931d, not 2299b2e. Open-row counts were taken from the divergent local checkout, not the authority board, and are not an authority-wide census. The prior claim that a release would automatically tag different commits was incorrect. Historical pass-01, dogfood recency, full SHA validation, exact-judge-absence and prior authorization statements were not independently established. Hosted CI check-runs for 2299b2e returned HTTP 422: GitHub does not have the commit. A fresh exact-candidate verdict, dogfood, build and tag CI remain unverified.

Measured by tick chimera-v2-releng-2026-12-07-23-56-00. Correction: the original census was run against local HEAD rather than the stated authority tip; the corrected counts below use 2299b2e. The tick ledger was not read before this report; fire ordinal and a full SHA validation are unverified. CI receipts cite run id + headSha.

## Identity resolution

- Brief workdir `/home/kara/.hermes/stand-in/releng-lane/chimera-v2` is board-only by design;
  its board symlink resolves (readlink -f) to `/home/kara/chimera-v2/.coding-hermes/board` —
  matches the brief this pass; no identity correction owed.
- Product root: `/home/kara/chimera-v2`. Remotes: `origin` =
  gitlab.readydedis.com:totalwindup/chimera.git (canonical release authority), `github` =
  github.com:totalwindupflightsystems/chimera (mirror; runs the CI).
- Fire ordinal: UNVERIFIED. Recent scheduler rows include failed and deferred fires; the full tick ledger and delivery history were not inspected.

## Baseline and candidate

- Last published release: v0.3.0 — annotated tag object 917969f7 peeling to 57e298c1
  (2026-11-21), present on BOTH remotes (ls-remote verified this pass), PyPI serves 0.3.0,
  GitHub Release + wheel parity verified in RELEASE-POSTCUT-2026-11-21.
- Candidate: v0.4.0 (minor). Version surface PREPARED at origin/main 2299b2e:
  pyproject `version = "0.4.0"`, `_FALLBACK_VERSION = "0.4.0"`,
  CHANGELOG `## [0.4.0] — 2026-11-30` (line 7, with a Known issues section naming 7
  measured open findings). No v0.4.0 tag exists on either remote — nothing force-moved.

## Census v0.3.0..origin/main (2299b2e)

- 88 non-merge commits; `conventional-commit-census.py` sum_check 88 = 88 (parser-verified against 2299b2e).
- feat=1, fix=11, chore=24, docs=9; unrecognized conventional types: board=30, ops=6,
  dogfood=2, qa=2; other_conventional=40; non_conventional=3 (SUP-DEPS patch upgrades
  b6e242b, PM acceptance-wording 762b898, pm-lane defer 861853a — classified by touched
  paths, not subject).
- breaking_subjects=0, breaking_footers=0 → bump rule minor. v0.4.0 confirmed; no major
  trigger, so no owner major-confirmation needed for the version number itself.

## CI truth (GitHub Actions is the only CI surface; the repo carries no .gitlab-ci.yml)

| headSha | run id | state | event | started |
|---|---|---|---|---|
| 9694e24 | 47943620994 | completed success | push | 2026-12-07T23:21:52Z |
| f708e92 | 47893966115 | completed success | schedule | 2026-12-07T18:43:20Z |
| 37ce931d | 47949458435 | in_progress | push | 2026-12-07T23:58:43Z |

- Exact-SHA CI on the authority tip 2299b2e: NO run exists on any surface (the github mirror
  does not carry the commit; GitLab runs no CI) → exact-candidate CI UNVERIFIED. Latest
  origin-ancestry green = 9694e24; the delta 9694e24..2299b2e touches board + docs-audit
  evidence paths only (product paths untouched), so this is a one-bookkeeping-commit stale
  arm, not a product red.

## BLOCKER — three-way remote divergence (new this pass)

- origin/main = 2299b2e; github/main = 37ce931d; service-owned local checkout HEAD = 9a679a5.
- 2299b2e (origin-only: docs(audit) DOC-30/31/32) and 37ce931d (github-only: QA preflight
  blocker row) share parent 9694e24 — the authority remote and its mirror each hold a commit
  the other lacks (rev-list left-right 1|1 at fetch time). The local checkout additionally
  holds harvest commits 875c897 + 9a679a5 (readme/dogfood board-row harvests, SCHED-GAP-17041)
  absent from both remotes.
- Consequence: the remotes have different main trees; release candidate and exact-SHA CI must be reconciled before tagging. Divergence does not itself imply that a single explicitly chosen tag would name different trees.
- Remedy: the direct-pushing satellite lanes (docs, qa) and the board harvester converge
  their tips (rebase the local-only harvests onto the moved tip, push, then mirror catches
  up). This lane does not rebase the service-owned checkout. Filed as
  RELEASE-PARITY-2026-12-07.

## Deployed binary staleness

- `:8765/v1/health` live this pass: details.commit=f708e92, version=0.4.0, status=degraded.
  Unhealthy providers: cliproxy (missing credentials), deepseek (Insufficient Balance);
  hermes slow. These are the pre-existing provider-posture classes (INT-PROV-HEALTH-2026-11-25,
  RELEASE-FINDING-2026-11-21-001 lineage), not product regressions.
- Product-path delta f708e92..origin/main is EMPTY (board + docs/evidence only) → the running
  service is effectively CODE-CURRENT against the candidate tree; no reload is owed for the
  release candidate. The service already reports the 0.4.0 version string.

## Judge evidence (gitreins)

- Run dir f7fa6ecf (2026-11-30): passed=true, pass_class=degraded — tier1 DEGRADED PASS
  (skip-class artifact: no staged files for lint at judge time), tier2 graded 5/5 criteria
  with direct evidence, including a fresh-venv full suite re-run 2438 passed / 62 skipped /
  0 failed (per the RELEASE-READINESS-2026-11-27 foreman note). Binds commit 1887ffc.
- Work graded: version-prep a0a6fdd + uv.lock sync a0df2c9 — wheel+sdist 0.4.0 build PASS,
  fresh-venv install + quickstart battery 4/4, ruff clean, pip check clean.
- Binding gap: product-path delta a0df2c9..origin/main = uv.lock ONLY (b6e242b patch-tier
  lock bump: anyio 4.16.0, certifi 2026.11.20, charset-normalizer, pydantic,
  pydantic-settings, typing-inspection; pyproject bounds unmoved). The verdict does NOT
  exact-bind a future cut SHA — any cut re-runs exact-SHA CI at the tag commit anyway
  (ci.yml publish + release-verify run on the tag).

## Dogfood

- 2026-12-07 fires: two completed GATE_WITHHELD, one running at sweep time (spawned
  18:59:38-05). The ephemeral install launch against bunker-mvp was refused by the gateway
  lifecycle guard (script-scan budget exhausted at remote read depth 1) before any agent
  launched — row SKIPPED-INSTALL-CHIMERA-V2-22 pending; installability of the committed tree
  is UNVERIFIED this window. No new SHIPPABLE dogfood coverage since the 11-23 window.

## Open blockers

- 0 open P0/P1 rows. 34 open rows (P2-P5) across DF/QA/INT/REVIEW families — none
  release-blocking by priority. QA-CHIMERA-V2-52 (preflight blocker, P2) was filed tonight
  by the qa lane (37ce931d). Known-issues sourcing for 0.4.0 notes is already in the CHANGELOG.

## Decision: NO CUT — v0.4.0 remains proposed, not tagged

1. The current scheduler instruction authorizes a normal patch/minor release when its gates pass; the older board note's statement that separate owner approval is absent must not override that instruction. Major releases require explicit confirmation.
2. Remote main branches diverge; reconcile the candidate and its exact-SHA CI evidence before the cut.
3. Exact-SHA CI absent on the authority tip 2299b2e (structural: mirror lag + no GitLab CI).
4. Installability leg unverified this window (guard refusal; re-fire owed by the dogfood lane).

## Rows filed this pass

- RELEASE-READINESS-2026-12-07 (this decision, P1)
- RELEASE-PARITY-2026-12-07 (P1 — divergence + the exact-SHA CI gap it causes)

## Wave budget

Unspent (2 of 2): both remaining blockers are an owner decision (cut authorization) and
owning-lane reconciliation (divergence). No attributable red exists that this lane may fix;
dispatching workers would duplicate lane-owned work.

## Prior-artifact debt check

release-readiness-2026-11-27.md reasoning: "existing open rows retained, no duplicate
findings" — re-census this pass found no new release-class product findings beyond the
divergence; the 34 open rows keep their owning lanes. No re-files.
