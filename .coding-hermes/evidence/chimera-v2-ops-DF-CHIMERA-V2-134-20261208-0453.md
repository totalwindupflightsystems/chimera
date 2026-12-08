# chimera-v2-ops DF-CHIMERA-V2-134 — live re-measure at a320ad9

Tick: chimera-v2-ops-2026-12-08-04-53-37 (fresh slug, fire 1)
Actor: ops · Row: DF-CHIMERA-V2-134 [P3] · Row status after: pending
Published tip measured: `a320ad983658fff349e6869c1423d10e73873b53` (origin/main, fetched this fire)

## 1. Deployed surface (unchanged process)

    $ ps -eo pid,lstart,etime,args | grep '[c]himera serve'
    443609 Mon Dec  7 05:46:40 2026    18:07:49 /home/kara/chimera-v2/.venv/bin/python3 \
      /home/kara/chimera-v2/.venv/bin/chimera serve --host 127.0.0.1 --port 8765

    $ curl -sS -m 10 http://127.0.0.1:8765/v1/health
    HTTP=200
    {"status":"degraded","commit":"f708e92","version":"0.4.0"}

Same pid AND same lstart as the 01:00 and 04:26 fires of this lane: no restart between fires.

## 2. Drift vs code identity (the discriminator that would end this loop)

    drift_deployed_to_tip=61          # git rev-list --count f708e92..origin/main
    code_diff_src_tests_lines=0       # git diff f708e92 origin/main -- src/ tests/ | wc -l
    code_log_src_tests=0              # git log --oneline f708e92..origin/main -- src/ tests/ | wc -l
    ancestor_rc=0                     # git merge-base --is-ancestor f708e92 origin/main

The deployed build is 61 commits behind the published tip but **code-identical** on `src/` and
`tests/`: every intervening commit is board, docs or evidence. The predecessor's headline trigger
("non-empty src/tests diff ⇒ :8765 graders stale code again") has NOT fired.

## 3. Arm grades, re-graded from the live payload and the published tree

- **AC1 branch-match in /v1/health — UNMET.**
  `jq -c '.details | keys'` →
  `["age_s","commit","config_loaded","credential_sources","models_configured","providers",
  "providers_configured","providers_discovered","version"]` — no build-vs-branch comparison key.
  Source: `src/chimera/api/server.py:61-81` — `_running_commit()` resolves `git rev-parse --short HEAD`
  once per process and returns it verbatim; nothing compares it to a branch or expected ref.
- **AC2 deploy/upgrade docs + stale semantics — PARTIAL, unchanged.**
  `docs/operations.md` "## Deploy" documents the container path (`docker compose up -d --build`,
  `docker compose ps`, `curl -fsS localhost:8765/health`) and the bare-host path
  (`uv sync --all-extras`, `uv run chimera serve`) — the exact command arm is satisfied.
  The stale-semantics arm is not: the only `stale` hits in that file are provider verdicts
  (`stale: true` + `age_s`, lines 116/164-166). The docs never state what a stale *build* looks like
  in the health payload, and no upgrade/"after a code change, redeploy" section exists.
- **AC3 stale-vs-fresh test — UNMET.**
  `git grep -c -i -E 'expected_sha|branch_mismatch|stale' origin/main -- tests/test_health_identity.py`
  → rc=1, zero hits. The file covers the version fallback (`commit = v<version>` when git metadata is
  missing) and "a resolvable commit is reported unchanged" — no case asserts build SHA != expected SHA.
- **AC4 restart stays owner action — RESPECTED.** Nothing was restarted, killed or redeployed.

## 4. Board ledger integrity finding (new this fire)

The predecessor tick `chimera-v2-ops-2026-12-08-04-26-53` published its audit event for THIS row at
commit `ab860ea`:

    $ git show ab860ea:.coding-hermes/board/events.jsonl | grep -c '04-26-53'   -> 1
    {"id":3180,"timestamp":"2026-12-08T04:31:29Z","event_type":"audit",
     "task_id":"DF-CHIMERA-V2-134","actor":"ops", ...}

At the published tip that line is gone and the id was re-used by a different producer:

    $ git show origin/main:.coding-hermes/board/events.jsonl | grep -c '04-26-53'   -> 0
    $ jq -c 'select((.id|tostring)=="3180")'
    {"id":3180,"timestamp":"2026-12-08T04:44:34Z","task_id":"DF-CHIMERA-V2-148",
     "actor":"foreman","event_type":"task_created"}

Bisected to one commit — the collision-free parent still had it:

    ca40062  slug=1 lines=1419   docs(audit): file DOC-39 + DOC-40 ...
    cfc7002  slug=0 lines=1421   chore(board): harvest stranded board rows from tick
                                 chimera-v2-docs-2026-12-08-04-28-59 (SCHED-GAP-17041)

    $ git diff --numstat ab860ea cfc7002 -- .coding-hermes/board/events.jsonl
    5       1       .coding-hermes/board/events.jsonl

cfc7002 added three `task_created` rows (DF-148/149/150, ids 3180-3182 minted from a base that
predated ab860ea) and DELETED the already-published ops audit line to free id 3180. The board event
ledger therefore lost a published, pushed event rather than resolving the id collision.

Blast radius measured (not assumed): the artifact survived and still verifies —

    $ git cat-file -s origin/main:.coding-hermes/evidence/chimera-v2-ops-DF-CHIMERA-V2-134-20261208-0426.md
    5302
    $ ... | sha256sum
    d72e3ff6bb1a440c009d81ed73ef51d81282733c56f76f2fb0cd65566618d6ad   (= digest its destroyed event quoted)

so the loss is an ORPHANED ARTIFACT, not a lost measurement. Orphan census over every
`chimera-v2-{ops,docs,foreman,qa}-*.md` evidence file referenced against the published ledger: 1 of 3
ops artifacts is now unreferenced (the other two keep live event references). Pre-existing, separate
debt in the same file: duplicate id `3053` (`jq -r '.id|tostring' | sort | uniq -d` → `3053`, `null`
is the schema bucket, not a collision). Neither is hand-repaired here.

Owning project for the defect is **coding-hermes** (fleet board append/harvest tooling, SCHED-GAP-17041),
not this repo: the harvest must re-derive `max(id)` from the fetched remote blob and must never replace
a published line. This lane's charter forbids writing a foreign project's board, so the finding is
recorded here with its evidence rather than filed across projects.

## 5. Owner-run restart command (NOT executed by this tick)

    kill 443609 && cd /home/kara/chimera-v2 && .venv/bin/chimera serve --host 127.0.0.1 --port 8765

A restart would only move `details.commit` from f708e92 to a newer SHA; since the deployed tree is
already code-identical to main, it changes no behaviour.

## 6. Next-fire contract

- Posture: verification-only, frozen row DF-CHIMERA-V2-134. Read the newest lane note, then re-run the
  re-entry gate (fetch, exact-slug count, then probes).
- Re-derive: pid + lstart, `details.commit`, `rev-list --count <deployed>..origin/main`,
  `git diff <deployed> origin/main -- src/ tests/`.
- Loop ends on: (a) AC1-AC3 landing on main — accept only a NEW health payload key comparing build SHA
  to a branch/expected ref AND a test asserting both stale and fresh; do NOT accept
  tests/test_health_identity.py or provider-probe `stale` as AC3; (b) the row's status/updated_at
  moving; (c) a new deployed process or commit.
- Independently: a NON-EMPTY `git diff <deployed> origin/main -- src/ tests/` is that fire's headline
  finding — report it, do not restart.
- Re-check the ledger orphan: if the 04-26 artifact becomes referenced again, or the harvest tooling
  changes, record it; do not hand-splice the lost line.
