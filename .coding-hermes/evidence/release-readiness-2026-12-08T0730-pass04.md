# chimera-v2 release readiness — pass-04 evidence artifact

Measured by tick chimera-v2-releng-2026-12-08-07-30-26 (pass-04), UTC window
2026-12-08T07:31:4xZ–08:0xZ, lane coding-hermes-releng (verify-only; no product code changed).

## Lineage (fire ordinal)

Prior fires of this lane family: pass-01 (tick chimera-v2-releng-2026-12-07-23-56-00),
pass-02 (tick chimera-v2-releng-2026-12-08-02-42-49), pass-03 (tick
chimera-v2-releng-2026-12-08-03-35-24) — ordinals carried by the
RELEASE-READINESS-2026-12-07 row foreman_note; none of them minted a ledger key
(family sweep scripts/ledger-fire-ordinal.sh returns only
/project/chimera/event/chimera-v2-releng-2026-11-27-15-59-30, and the
release-readiness-2026-12-08.md artifact carries no Ledger line). This fire is
pass-04 and mints its own ledger key to anchor the counter from here on.

## Identity resolution

- Tick-brief stand-in workdir /home/kara/.hermes/stand-in/releng-lane/chimera-v2 is
  board-only by design; its .coding-hermes/board readlink resolves to
  /home/kara/chimera-v2/.coding-hermes/board (product checkout). No identity correction
  row filed: the supplied product root /home/kara/chimera-v2 is real and correct.
- Product root: /home/kara/chimera-v2 (branch main == HEAD == origin/main at measurement time).
- Remotes: origin = git@gitlab.readydedis.com:totalwindup/chimera.git (private primary),
  github = git@github.com:totalwindupflightsystems/chimera.git (public mirror / release
  channel; GitHub Actions is the only CI surface; no .gitlab-ci.yml in the repo).
- Census quiet, contention attributed: the only processes owning this checkout are the
  deployed daemon itself (chimera serve, PID 443609, cwd /home/kara/chimera-v2) and two
  chimera-mcp helpers (PIDs 2263991/2323893) — ambient deployment, no competing
  build/test/judge/guard. GitReins guard/pytest legs seen in /proc belong to other
  repositories' worktrees (gitreins-INT-CI-103, musterflow-DF-070/072, cf-lane,
  boardctl worktrees) — ambient load only.
- The service checkout carries documented unowned residue (dirty pyproject.toml,
  uv.lock, tests/test_dev_extra_deps.py, reports/model_sync_weekly.md, a staged-class
  deletion of a chimera-v2-ops evidence file, untracked .gitreins/ + roster/ trees),
  listed verbatim in the wave manifest
  .coding-hermes/waves/chimera-v2-foreman-2026-12-07-22-48-50.json
  ownership_receipt.residue_preserved_untouched. Probes below therefore read the tree
  through git object paths (git show origin/main:<path> / ranges), not the dirty worktree.

## Candidate binding

- Candidate: v0.4.0 (minor). Semver census: carried from pass-01 —
  conventional-commit-census.py over v0.3.0..origin/main 2299b2e, feat=1 fix=11
  breaking=0, sum 88=88. BOUND-VIA-ANCESTOR to the current tip: the ship-surface delta
  since is empty —
    - 8915b4d61a59..72511bcc27c3 (pass-03 certified tip -> this tip) changed ONLY
      docs/dogfood/ run logs, docs/README.md, skills/chimera-usage/SKILL.md — prose
      paths; the wheel packages only src/chimera (+ two force-included yaml files), sdist
      excludes only chimera.yaml.fleet, README.md unchanged, so nothing here reaches the
      shipped artifact;
    - f708e92..72511bcc27c3 over src, pyproject.toml, CHANGELOG.md, tests = EMPTY
      (shipped surfaces and test tree unchanged since the deployed commit).
- Version surface at tip 72511bc: pyproject.toml version = 0.4.0, src/chimera/__init__.py
  _FALLBACK_VERSION = "0.4.0", CHANGELOG.md line 7 `## [0.4.0] — 2026-11-30` with a
  Known issues section naming 7 measured open findings (added pass-01; unchanged since).

## Gate table

| # | Gate | Status this fire | Evidence |
|---|------|------------------|----------|
| 1 | Owner cut authorization | ABSENT (sole remaining hold) | Standing gate RELEASE-READINESS-2026-11-27 AC1/AC4; no RELEASE-CUT row for 0.4.0. v0.3.0 precedent: explicit owner go preceded the tag. |
| 2 | Remote parity (origin == github) | RESOLVED this fire | github/main was a strict ancestor (37|0 lag) at 709082f; repository tooling scripts/push_remotes.py --branch main pushed main to both remotes, output: "github: ... parity=OK" / "origin: ... parity=OK" / "OK: 2/2 remotes pushed and in parity with 72511bcc27c3". Fresh fetch then `git rev-list --left-right --count github/main...origin/main` prints 0 0. Non-forced fast-forward only; no history discarded. |
| 3 | Exact-SHA CI on the authority tip | PRESENT, product legs GREEN | GitHub Actions run 48011860912 on 72511bcc27c3b5381701986af77d62a9596b1179: completed overall success; lint success, test 3.11 success, test 3.12 success, test 3.13 success, packaging-smoke success; integration job failure; publish/release-verify skipped (run off-tag). |
| 3b | Integration red attribution | Known red, not a product regression | Job 147293090739 step "Run integration tests": 35 failed / 19 passed in 364.60s; every failure is the deepseek quota class ("Insufficient Balance" 402 / 503 no_healthy_candidate on deepseek/deepseek-v4-flash|pro). Byte-identical failure shape (35/19) to run 47975967212 measured at pass-03. Same failing arm across product-identical provider posture — red of record = run 48011860912, owning row INT-CI-022 (provider funding is an owner decision), non-blocking by repo workflow design. |
| 4 | Tag preflight (never force-move) | RUNNABLE and PASSING | ls-remote on origin and github for refs/tags/v0.4.0: absent on both. When the cut is authorized, the annotated tag names one tree on both remotes (post-parity). |
| 5 | Version prep | PREPARED | see Candidate binding. Wheel+sdist 0.4.0 build PASS + fresh-venv quickstart 4/4 proven pass-02 (judge dir f7fa6ecf: passed=true, pass_class=degraded; binds 1887ffc, BOUND-VIA-ANCESTOR with empty product delta to tip). |
| 6 | Installability | PROVEN | pass-02 dogfood run-41: fresh-install 0.4.0, tests 2436/2436, docker_build, ci-pass, upgrade OK. |
| 7 | Deployed-binary staleness | EFFECTIVE CODE-CURRENT | Daemon PID 443609 serves 127.0.0.1:8765; /v1/health live probe at ~07:57Z reports details.commit f708e92, version 0.4.0; shipped-path delta f708e92..72511bc EMPTY (above). Status degraded is provider posture (deepseek quota Insufficient Balance; cliproxy missing-credentials; xai/openai no models configured; hermes slow) — owner-gated provider findings, not a build defect. |

## Decision

NO CUT. Mechanical gates 2/3/4/5/6/7 are now ALL satisfied at tip 72511bcc27c3; the only
remaining hold is owner cut authorization (gate 1), same class as the v0.3.0 cut. The
candidate is READY for a v0.4.0 (minor) cut the moment the owner confirms the named SHA.
Per the tick contract, major/breaking is not in play: census breaking=0.

Recommended cut-notes Known-issues refresh (4 open P1 product rows landed since the
pass-01 notes draft): DF-CHIMERA-V2-138 (auto formation re-attempts budget-dead
providers), DF-CHIMERA-V2-139 (dispatch stage not overridable via --stage-models),
DF-CHIMERA-V2-151 (chat-surface idempotency replays across different prompts),
DF-CHIMERA-V2-152 (web UI Live DAG panel stops re-rendering). Carried material:
DF-CHIMERA-V2-122/123, QA-CHIMERA-V2-53, DF-CHIMERA-V2-134, INT-CI-022. Open P0: none.

## Mutations performed this fire (in order)

1. Fast-forward mirror synchronization via the repository's own scripts/push_remotes.py
   (branch main, both remotes; parity receipt quoted above — no force, no tag writes).
2. This evidence artifact committed and pushed (artifact carrier).
3. Board carrier: pass-04 receipts appended to RELEASE-READINESS-2026-12-07 and
   RELEASE-PARITY-2026-12-07; parity row discharged (status set by boardctl in the board
   carrier — the artifact states the row status as the board carries it, see row note).
4. Ledger key minted (pass ordinal anchor), then delivery.
