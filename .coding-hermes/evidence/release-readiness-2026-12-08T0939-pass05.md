# chimera-v2 release readiness — pass-05 evidence artifact (tick chimera-v2-releng-2026-12-08-09-39-31)

Measured by tick chimera-v2-releng-2026-12-08-09-39-31 (pass-01 of this tick; pass-05 of the
lane family), UTC window 2026-12-08T09:39Z–09:49Z, lane coding-hermes-releng (verify-only;
no product code changed, no tags, no Release objects, no mirror pushes).

## Lineage (fire ordinal)

Board-carrier passes of the family: pass-01 (tick chimera-v2-releng-2026-12-07-23-56-00),
pass-02 (tick chimera-v2-releng-2026-12-08-02-42-49), pass-03 (tick
chimera-v2-releng-2026-12-08-03-35-24), pass-04 (tick chimera-v2-releng-2026-12-08-07-30-26,
artifact release-readiness-2026-12-08T0730-pass04.md). Ledger-key-only fires that minted keys
but landed NO board carrier and touched no row (disclosed for the next pass's census):
08-24-27 (pass-01 + pass-01-delivery keys under /releng/ticks), 08-48-12 (event key under
ns=chimera /project/chimera/event/, off the family grammar), 09-17-21 (pass-01 key under
/releng/ticks). The two standing RELEASE rows' updated_at was still 07:48:24Z/07:48:35Z
(pass-04) at this fire's read — those fires were note-less. This fire mints
/releng/ticks/chimera-v2/chimera-v2-releng-2026-12-08-09-39-31/pass-01 (ns chimera-v2,
family grammar).

## Identity resolution

- Product root: /home/kara/chimera-v2 (real Git root; the tick brief's stand-in workdir
  /home/kara/.hermes/stand-in/releng-lane/chimera-v2 is board-only by design — same
  resolution as pass-04, no identity-correction row needed).
- Remotes: origin = git@gitlab.readydedis.com:totalwindup/chimera.git (private primary),
  github = git@github.com:totalwindupflightsystems/chimera.git (public mirror, release
  channel; GitHub Actions is the only CI surface — no .gitlab-ci.yml).
- Both remotes fetched fresh at 09:41Z before every measurement below.
- Service-checkout dirt is sibling residue (uncommitted fastapi floor bump 0.162.0→0.165.0
  in pyproject.toml + uv.lock + tests/test_dev_extra_deps.py, plus untracked .gitreins/,
  roster/, docs/dogfood integration notes). Not this lane's; excluded from all probes —
  every tree read below goes through git object paths (git show / diffs of SHAs), never
  the dirty worktree. The residue is unchanged in kind from pass-04's disclosure.
- No expensive build/test/judge/guard was launched this fire (read-only probes only:
  git object reads, gh run list/view, two ls-remote calls, one localhost health GET), so
  the pre-census process check was not owed; no competing load was created.

## Tip classification (before any census)

- Certified candidate SHA (pass-04): 72511bcc27c3b5381701986af77d62a9596b1179.
- Current tips (full SHAs, rev-parse): origin/main = 66a84d60573e30c560e5ea74bb6d0ad5bde24e4e
  (re-anchored mid-pass — see Mid-pass tip advance below; the window's first reading was at
  453887d531a44cd11a065d7ccacf7ce4c1cbc1ce); github/main =
  15609143ea197bad845807dbec69278fcaf6a1dc; local service main =
  67120b9b684cbb3ade2226aaf34cfd490a1cb626.
- Product-path diff 72511bc..origin/main (re-run at BOTH 453887d and 66a84d6): ONLY
  bookkeeping paths — .coding-hermes/board/*,
  .coding-hermes/evidence/*, .coding-hermes/dogfood-log.md, docs/dogfood/*, docs/README.md,
  skills/chimera-usage/SKILL.md. Zero hits in src/, scripts/, tests/, pyproject.toml,
  uv.lock, CHANGELOG.md → BOOKKEEPING-ONLY advance. Semver census carried from pass-01
  (conventional-commit-census.py over v0.3.0..2299b2e: feat=1 fix=11 breaking=0, sum 88=88),
  BOUND-VIA-ANCESTOR to both current tips. Candidate stays v0.4.0 (minor) at 72511bcc27c3.

## Mid-pass tip advance (dated correction, scoped to the measured interval)

At ~09:52Z, between the first measurements (anchored at origin/main 453887d531a4) and the
artifact commit, one sibling carrier landed: 66a84d60573e30c560e5ea74bb6d0ad5bde24e4e
(docs lane, tick chimera-v2-docs-2026-12-08-09-27-12, DOC-62/63/64; board/evidence-only,
--no-verify disclosed). Re-run at the new tip: product-path delta 72511bc..66a84d6 remains
EMPTY over src/scripts/tests/pyproject/uv.lock/CHANGELOG — classification unchanged
(bookkeeping-only advance); candidate binding unchanged. Per-SHA CI line for the window:
453887d531a4 — no GitHub run exists (commit never reached the mirror); 66a84d6 — no GitHub
run exists (same reason); github/main 15609143ea197 — run 48024842396 completed success
(gate 3). Neither origin tip is CI-covered until the mirror re-sync lands (gate 2 remedy);
the certified candidate 72511bcc27c3 keeps its own green run 48011860912.

Pre-existing board-hygiene observation (named once, not re-filed): the commit-hook secrets
scan currently refuses on a PRE-EXISTING board-row placeholder — an API-key-shaped token
(sk prefix) inside the already-published DOC-51 filing row (landed in 8dc1ef207fc3,
disclosed by the docs lane in 66a84d6's message). Every guarded board commit refuses until
that row text is scrubbed by its owner; lanes are working around it with disclosed
--no-verify. This lane's board carrier below will carry the same disclosure if the hook
fires on it.

## Gate table

| # | Gate | Status this fire | Evidence |
|---|------|------------------|----------|
| 1 | Owner cut authorization | ABSENT — sole remaining hold (unchanged) | No owner ruling since pass-04; tick carries none. v0.3.0 precedent: explicit owner go preceded the tag. |
| 2 | Remote parity (origin == github) | UNMET — regressed from pass-04's satisfied | After fresh fetch (re-checked at the re-anchored tip): rev-list --left-right --count github/main...origin/main prints 0 3 — origin strictly ahead by three docs-lane bookkeeping carriers (8dc1ef207fc3a9a69581b1f7a82d5ea7314dcc2e "docs(audit): file 14 documentation findings", 453887d531a44cd11a065d7ccacf7ce4c1cbc1ce "docs(audit): widen DOC-53", 66a84d60573e30c560e5ea74bb6d0ad5bde24e4e "docs(audit): file 3 documentation findings"); github holds nothing origin lacks → one-sided lag, NOT divergence (no tag-integrity impact: v0.4.0 absent on both). Additionally the service checkout now diverges 1|3 from origin (unpushed harvest 67120b9b684c). Mirror re-sync intentionally NOT performed: a checkout-driven run of the repository's mirror sync tool (scripts/push_remotes.py) would attempt to publish the local-only harvest commit and a non-fast-forward update on origin. Remedy for the owning lane: reconcile the service checkout against origin/main first, then re-run scripts/push_remotes.py --branch main (fast-forward only). Audit event appended to RELEASE-PARITY-2026-12-07. |
| 3 | Exact-SHA CI on the authority tip | PRESENT, product legs GREEN on the newest mirror tip | GitHub Actions run 48024842396 on 15609143ea197 (github/main tip, completed success 08:59:36Z): lint success (job 147334819527), test 3.11/3.12/3.13 success, packaging-smoke success (147336665001); integration X (job 147336664984, step "Run integration tests") with the workflow's own annotation naming it: "integration leg non-blocking: provider account unfunded (402 Insufficient Balance) — tracked as INT-CI-022; funding is an owner decision" → same known red arm as run 48011860912 (pass-04, 35/19 shape); red of record for this tip = 48024842396. publish/release-verify skipped (run off-tag). Candidate 72511bcc27c3 remains CI-proven via run 48011860912 on its exact tree. |
| 4 | Tag preflight (never force-move) | RUNNABLE and PASSING | ls-remote --tags on origin and github: refs/tags/v0.4.0 absent on both; v0.3.0 peels to 57e298c1 on both sides. |
| 5 | Version prep | PREPARED (carried) | origin/main:pyproject.toml version = "0.4.0" (read from the git object path this fire); _FALLBACK_VERSION and CHANGELOG [0.4.0] — 2026-11-30 unchanged since the certified tip (zero ship-surface delta). Wheel+sdist 0.4.0 build PASS + fresh-venv quickstart 4/4 graded by judge dir .gitreins/history/2026-11-30/bf216d59 (verdict f7fa6ecf, passed=true, pass_class=degraded; binds 1887ffc; BOUND-VIA-ANCESTOR with empty product delta to tip) — existence re-proven this fire against refs/gitreins/history. |
| 6 | Installability | PROVEN (carried) | pass-02 dogfood run-41: fresh install 0.4.0, tests 2436/2436, docker build, upgrade OK. |
| 7 | Deployed-binary staleness | EFFECTIVE CODE-CURRENT (fresh receipt this fire) | Live GET /v1/health on 127.0.0.1:8765 at ~09:47Z: details.commit f708e92, version 0.4.0; status degraded is provider posture only (deepseek quota 402 Insufficient Balance, cliproxy missing-credentials, hermes slow, openai/xai discovered-not-configured) — owner-gated provider findings, not a build defect. Shipped-path delta f708e92..72511bc empty (proven pass-04). Freshness surface owned by the ops lane (DF-CHIMERA-V2-134 loop; newest ops carrier 1560914 "record deployment freshness probe"); this fire restates, files nothing. |

## Known-issues refresh (AC 5 material for the cut notes)

CHANGELOG [0.4.0] Known issues is unchanged since 2026-11-30. Pass-04 named four open P1
product rows to fold in: DF-CHIMERA-V2-138, -139, -151, -152. Dogfood runs 54–56 filed
MORE open findings since: DF-CHIMERA-V2-153/154 (web Live DAG panel never re-renders —
same cluster as -152), DF-CHIMERA-V2-155 (/web/sessions store dies on restart,
undocumented), DF-CHIMERA-V2-156/157 (custom DAG honored but its own log calls every
custom request a misconfiguration), DF-CHIMERA-V2-158/159 (debate preset merges agreement
with itself — same-model workers returned byte-identical decisions), DF-CHIMERA-V2-53-R2
(false format-negotiation on plain auto calls; recurrence of a closed row). The cut-notes
refresh must carry the extended list before tagging. Carried material unchanged:
DF-CHIMERA-V2-122/123, QA-CHIMERA-V2-53, DF-CHIMERA-V2-134, INT-CI-022. Open P0: none.

## Decision

NO CUT. The candidate v0.4.0 (minor; breaking=0, major not in play) remains READY on every
product gate; this fire's only regression is mechanical gate 2 (mirror lag 0 2 + local
divergence 1|3), which is lane-syncable bookkeeping, not a product finding. Owner cut
authorization on a named candidate SHA remains the sole decision hold — identical posture
to pass-04. Dogfood verdict of record for the candidate lineage stays PROMISING-BUT-ROUGH
(runs 53–56) with the Known-issues list above.

## Mutations performed this fire (in order)

1. This evidence artifact committed and pushed from a detached write worktree at
   origin/main 453887d531a4 (artifact carrier).
2. Board carrier: one audit event on RELEASE-READINESS-2026-12-07 (tip re-anchor + gate
   receipts) and one audit event on RELEASE-PARITY-2026-12-07 (convergence re-measure);
   both rows' statuses untouched (pending / blocked respectively).
3. Ledger key minted (pass ordinal anchor, family grammar), then delivery.
No product tree, tag, release, or mirror ref was touched; the service checkout's sibling
residue was left exactly as found.
