# chimera-v2 ops re-measure — DF-CHIMERA-V2-134 (tick chimera-v2-ops-2026-12-08-04-26-53)

Fire scope: verification-only continuation of the lane's frozen row. No row-status change, no
restart, no redeploy, no code or doc edit. All reads below were run by this tick at the published
tip `9a580c54c17374908fa904a4f3db4c0305508a9c` (origin/main, gitlab.readydedis.com:totalwindup/chimera).

## State captured

- Published tip: `git -C /home/kara/chimera-v2 rev-parse origin/main` -> 9a580c5 (re-fetched twice:
  at gate start and immediately before this append; both read 9a580c5).
- events.jsonl blob valid before the slug count:
  `git cat-file -s origin/main:.coding-hermes/board/events.jsonl` -> 1441943.
- Slug count: `git show origin/main:.coding-hermes/board/events.jsonl | grep -c 'chimera-v2-ops-2026-12-08-04-26-53'`
  -> 0 (grep rc=1 = no match on a valid, non-empty blob). FRESH SLUG.
- Row DF-CHIMERA-V2-134 read back id-exact from origin/main tasks.jsonl: status `pending`,
  updated_at 2026-11-28T13:57:00Z. Unchanged since the 2026-11-28 PM note.
- In-flight census: `sqlite3 -readonly ~/.hermes/coding-hermes/scheduler.db "select count(*) from ticks
  where project_name='chimera-v2' and status='running'"` -> 0.

## Live deployed instance (unchanged from the 2026-12-08-01-00 fire)

- `ps -eo pid,lstart,etime,args | grep '[c]himera serve'` ->
  `443609 Mon Dec  7 05:46:40 2026  17:42:42 /home/kara/chimera-v2/.venv/bin/python3 .../chimera serve --host 127.0.0.1 --port 8765`
  (identical pid and lstart as the predecessor fire: no restart between fires.)
- `curl -sS -m 10 http://127.0.0.1:8765/v1/health` -> HTTP 200, status `degraded`,
  details.commit `f708e92`, details.version `0.4.0`.
- `curl ... | jq -c '.details | keys'` ->
  `["age_s","commit","config_loaded","credential_sources","models_configured","providers","providers_configured","providers_discovered","version"]`
  — no branch-match / staleness key exists in the live payload even at version 0.4.0.

## Drift trajectory (bases differ between fires; quoted as a trajectory, not a refutation)

- Filing premise (2026-11-20): deployed f0a34a2, 6 behind HEAD 20e7598.
- 2026-11-28 ops fire: deployed 789ff3a, `git rev-list --count 789ff3a..HEAD` = 17.
- 2026-12-08 01:00 fire: deployed f708e92, 789ff3a..origin/main(38c2c06) = 39.
- This fire: `git rev-list --count 789ff3a..origin/main` = 89; `git rev-list --count f708e92..origin/main` = 57;
  `git -C /home/kara/chimera-v2 merge-base --is-ancestor f708e92 origin/main` -> rc 0 (the deployed
  build is an ancestor of the tip, i.e. genuinely behind in commit count, not divergent).
- Code identity: `git -C /home/kara/chimera-v2 diff --stat f708e92 origin/main -- src/ tests/` -> EMPTY
  output, rc 0; `git log --oneline 38c2c06..origin/main -- src/ tests/` -> no commits. The 46 commits
  that landed since the predecessor fire, and all 57 since the deploy, are board/docs/dogfood
  commits: the running service is CODE-IDENTICAL to the tip.

## Arm grades (re-graded from the tip tree and the live payload, not inherited)

- AC1 (health exposes the build commit AND whether it matches the deployed branch) — UNMET.
  Live `details` keys (above) carry no match field. Tip bind:
  `git grep -n -i 'branch' origin/main -- src/chimera/api/` -> three unrelated comment hits only
  (server.py:325, :1641, :2149).
- AC2 (deploy/upgrade path documented + what 'stale' looks like in the payload) — PARTIAL, unchanged.
  `git diff --stat c8dafb4 origin/main -- docs/operations.md` -> EMPTY (no doc change in 3 fires).
  The deploy section names exact commands and boot-time config semantics; only provider-probe
  staleness (`stale: true` + `age_s`) is documented. Build-staleness semantics cannot be documented
  before AC1 exists.
- AC3 (a test covers stale build SHA vs expected and the fresh case) — UNMET.
  `git grep -c -i -E 'stale|expected_sha|mismatch' origin/main -- tests/test_health_identity.py` -> rc 1
  (zero hits). The `stale` hits in tests/test_health_endpoint_budget.py grade *provider-probe*
  staleness, not build staleness. test_health_identity.py remains DF-CHIMERA-V2-48's
  version-field/fallback coverage.
- AC4 (restarting the deployed instance stays an owner action) — RESPECTED. No restart, redeploy,
  kill or config change was executed by this tick.

## Observed but out of this row's arms (frozen; recorded only)

- Provider health in the same payload: deepseek `quota: Insufficient Balance`, cliproxy
  `missing_credentials`, hermes `slow (11.0s)`, xai/openai `no models configured`. These are
  credential/quota facts, not build-staleness; no action taken and none filed from this tick.

## Owner-run command if the live surface must be rebuilt (NOT executed here)

    kill 443609 && cd /home/kara/chimera-v2 && .venv/bin/chimera serve --host 127.0.0.1 --port 8765

## Conclusion

The row's present-tense incident ("runs code that predates the fixes") is NOT live today: the deployed
build is code-identical to the tip, so dogfood/QA arms on :8765 grade current source. The row's real
gap is unchanged and is what keeps it pending — the payload still cannot self-report a stale build,
the docs cannot describe that state, and no test pins it. Implementation belongs to a foreman; this
lane holds detection-and-measurement only.
