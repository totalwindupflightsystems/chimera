# chimera-v2-ops-2026-12-08-05-22-57 — verification fire 2 for DF-CHIMERA-V2-134

Tick slug `chimera-v2-ops-2026-12-08-05-22-57` (fire ordinal 2 of the contract published by
`chimera-v2-ops-2026-12-08-04-53-37`, event id 3185). This slug counted 0 in published events at the
gate; the fired posture is the predecessor's next-fire contract: verification-only on the frozen row
DF-CHIMERA-V2-134, no restart, no redeploy.

## Re-entry gate (serial, before any other probe)

- Canonical checkout resolved from the scheduler registration (`chimera-v2-ops` workdir is the
  stand-in `/home/kara/.hermes/stand-in/pm-lane/chimera-v2`; owning checkout
  `/home/kara/chimera-v2`, remote `origin = gitlab.readydedis.com:totalwindup/chimera`, upstream
  `main...origin/main`).
- `git fetch origin main` -> rc 0. Published tip at gate: `90b3fd7`; local HEAD equal.
- `git show origin/main:.coding-hermes/board/events.jsonl | grep -c 'chimera-v2-ops-2026-12-08-05-22-57'`
  -> 0 (rc 1; positive control on the same blob: grep -c 'chimera-v2-ops-2026-12-08' -> 1, the
  predecessor id-3185 event). Fresh slug, no inherited recovery slug.
- Row read from the published blob: DF-CHIMERA-V2-134 `pending`, `updated_at 2026-11-28T13:57:00Z`
  — unchanged since fire 1 (contract loop-end (b) not reached).
- Scheduler census (sqlite3 -readonly on schedulerd's own open DB): running chimera-v2 ticks this
  instant = `chimera-v2-sync-2026-12-08-05-13-26`, `chimera-v2-ops-2026-12-08-05-22-57` (this fire),
  `chimera-v2-docs-2026-12-08-05-28-17`. No foreman/QA tick in flight against :8765.

## Live re-measurement (measured_head — tip 90b3fd7, 2026-12-08T05:32:00Z)

| Arm | Command | Value | Grade |
| --- | --- | --- | --- |
| identity | `ps -eo pid,lstart,etime,args \| grep '[c]himera serve'` | pid 443609, lstart `Mon Dec  7 05:46:40 2026`, etime 18:43:44 | identical pid AND lstart to fires of 01:00, 04:26, 04:53 — no restart |
| health | `curl -sS -m 10 http://127.0.0.1:8765/v1/health` | HTTP 200; `details.commit f708e92`, version 0.4.0, status degraded | unchanged |
| drift | `git rev-list --count f708e92..origin/main` | 65 (fire 1: 61; 10-25 fire: 17) | trajectory: board/docs-commits-only behindness grows, no code drift |
| ancestry | `git merge-base --is-ancestor f708e92 origin/main` | rc 0 | deployed commit is an ancestor of the tip |
| code diff | `git diff --numstat f708e92 origin/main -- src/ tests/` | empty; positive control `git log --oneline f708e92..origin/main -- src/ tests/ \| grep -c ''` -> 0, and the same range shows 171 numstat lines under `.coding-hermes/` — the verbs work and the zero is real | deployed build remains CODE-IDENTICAL to main; the stale-code headline trigger does not fire |
| docs diff | `git diff --numstat f708e92 origin/main -- docs/operations.md` | empty | AC2 arm unchanged |
| AC1 source | `git show origin/main:src/chimera/api/server.py \| grep -n -i -E 'branch\|expected\|_running_commit'` | `_running_commit() -> str` at line 61; no branch/expected comparison anywhere in the health path; `details` keys unchanged (age_s, commit, config_loaded, credential_sources, models_configured, providers, providers_configured, providers_discovered, version) | UNMET |
| AC2 docs | `docs/operations.md` at the tip | unchanged since f708e92: deploy commands named, stale-build semantics and upgrade-after-code-change section still absent (`stale` hits are provider verdicts) | PARTIAL |
| AC3 test | `git grep -c -i -E 'expected_sha\|branch_mismatch' origin/main -- tests/test_health_identity.py` | rc 1, zero hits | UNMET |
| AC4 | whole fire | nothing restarted/redeployed; owner command carried forward below | RESPECTED |

Loop-end conditions all unmet: (a) AC1-AC3 still not landed on main; (b) row status/updated_at
unchanged; (c) no new deployed process or commit. This fire stays verification-only.

## Carried-forward ledger-integrity finding (re-checked, unchanged)

- The destroyed `chimera-v2-ops-2026-12-08-04-26-53` event line is still absent from the published
  ledger: `git show origin/main:.coding-hermes/board/events.jsonl | grep -c '<04-26-53 slug>'` -> 1,
  but that single hit is the substring inside fire 1's own event id 3185 detail (the carried-forward
  contract quotes the destroyed slug); the line itself was never restored: id 3180 is still
  `{"event_type":"task_created","actor":"foreman","task_id":"DF-CHIMERA-V2-148",...}` at the tip.
- Duplicate ledger id 3053 still present: 2 lines carry id 3053 (1 total duplicate id across the
  ledger). Pre-existing debt; never hand-repaired per doctrine.
- The orphaned 04-26 evidence artifact remains tracked at the published tree
  (`.coding-hermes/evidence/chimera-v2-ops-DF-CHIMERA-V2-134-20261208-0426.md`) and remains
  unreferenced by any published event.
- New observation this fire (disclosed, NOT attributed or repaired): the canonical checkout
  `/home/kara/chimera-v2` carries an UNCOMMITTED deletion of that same 0426 artifact
  (`git diff --numstat HEAD -- <path>` -> `0 79`), alongside sibling work (modified pyproject.toml,
  uv.lock, reports/, tests/test_dev_extra_deps.py; untracked .gitreins/ residue and a new
  `chimera-v2-foreman-2026-12-07-22-48-50` wave manifest). If a sibling intends to commit the
  artifact removal, it should be judged WITH a restored reference from the published event id 3185's
  digest chain; this fire leaves the working tree exactly as found.

## Deliberately left alone / owner-run restart contract

- No restart of the :8765 process (AC4; the deployed build is already code-identical to main, so a
  restart only moves `details.commit`).
- Owner-run command, only if the live surface must match main:
  `kill 443609 && cd /home/kara/chimera-v2 && .venv/bin/chimera serve --host 127.0.0.1 --port 8765`
- Provider-health facts in the same payload (deepseek `Insufficient Balance`, cliproxy
  `missing_credentials`, hermes slow-probe, xai/openai unconfigured) — measured, unoperated.

## Next-fire contract (this slug's, identical to the 04-53 contract plus carry-forwards)

- Posture: verification-only, frozen row DF-CHIMERA-V2-134. Read this note first; re-run the gate.
- Re-derive: pid + lstart, `details.commit`, `rev-list --count <deployed>..origin/main`,
  `git diff <deployed> origin/main -- src/ tests/` plus the positive-control log count.
- Loop ends on: (a) AC1-AC3 landing (accept only a NEW health payload key comparing build SHA to a
  branch/expected ref AND a test asserting both stale and fresh); (b) row status/updated_at moves;
  (c) a new deployed process/commit. A NON-EMPTY src/tests diff is that fire's headline finding.
- Carry forward: lost 04-26-53 ledger line (never hand-splice), duplicate id 3053, orphaned 0426
  artifact reference state, and the canonical checkout's uncommitted 0426 deletion (attribute before
  acting on the next fire).
