# chimera-v2 docs audit — tick chimera-v2-docs-2026-12-09-01-06-33

Base: `origin/main` = `d7b64b214be4ad4ee28f2479a7444d59f48b5d28` (2026-12-08 18:53:17 -0500),
audited in a detached worktree `/home/kara/.hermes/stand-in/docs/chimera-v2/wt-010633`

ch:trace row=DOC-84 spec=.gitreins/COMPLETION-BUDGET.md#1 wave=none test=none doc=.gitreins/COMPLETION-BUDGET.md prompt=none evidence=.coding-hermes/evidence/chimera-v2-docs-2026-12-09-01-06-33/report.md witness=path@origin:.gitreins/config.yaml verdict=none commit=1887ffc memory=none:duckbrain-not-read-this-tick

(`git worktree add --detach … origin/main`) because the primary checkout `/home/kara/chimera-v2`
carries foreign dirty paths (pyproject.toml, tests/test_dev_extra_deps.py, uv.lock, 6 untracked
dogfood partial receipts, roster/).

Interpreter: `/home/kara/chimera-v2/.venv/bin/python` with `PYTHONPATH=<worktree>/src` and
`CHIMERA_CONFIG=/home/kara/.hermes/stand-in/docs/chimera-v2/t010633-chimera.yaml`
(a copy of the worktree's `chimera.yaml.example`; `create_app()` otherwise raises
`FileNotFoundError: No chimera.yaml found` at `src/chimera/config.py:1086`).

## Filed this tick

### DOC-84 — evaluator time-cap documentation still says 20m; the shipped config says 45m

Commands and exact output:

```
$ grep -n 'max_time' .gitreins/config.yaml
99:  max_time: 45m
```

Comment block immediately above it (`.gitreins/config.yaml:80-98`) still argues for 20m:

```
85:  # (300.9 used) at 3181s. 20m keeps 1.4x headroom over the slowest healthy
86:  # run and fails 4.5x sooner than 90m.
90:  # "Time cap (20m) exceeded (20m elapsed). Increase max_time or simplify
91:  # criteria." — that string lands in the verdict summary, the partial verdict
97:  # in-call timer, so the real bound is ~20m + ~6m, not exactly 20m.
```

`.gitreins/COMPLETION-BUDGET.md` makes three present-tense claims:

```
11:  (chimera-v2 sets `max_time: 20m` deliberately — CH-MAINT-013; not changed).
117: - config restored to `max_time: 20m`; scratch clone removed after.
147: - The 20m default in chimera-v2 .gitreins/config.yaml is UNTOUCHED; no new
```

Attribution (the value is not a mystery, only the docs are stale):

```
$ git log --oneline -S'max_time: 45m' -- .gitreins/config.yaml
1887ffc chore(gitreins): raise tier2 judge time cap 20m -> 45m — RELEASE-READINESS
        5-criteria live-grading run graded 0/5 at the 20m wall …
$ git show -s --format='%ci' 1887ffc
2026-11-29 23:39:56 -0500
$ git merge-base --is-ancestor 1887ffc origin/main && echo yes
yes
```

Earlier arm (what the doc describes) is `51d153d fix: cap the tier2 evaluator at 20m … CH-MAINT-013`.

Ownership: no board row owns this file.

```
$ grep -c 'COMPLETION-BUDGET' .coding-hermes/board/tasks.jsonl
0
```

Operator consequence: an agent diagnosing a capped closeout is told the wall is 20m and that the
value is "UNTOUCHED", while the engine caps at 45m and quotes `Time cap (45m) exceeded`; the
documented worst-case overrun (`~20m + ~6m`) is really `~45m + ~6m`. The doc's own
"two-starvations rule: only raise max_time after a quiet-lane re-run" (:38) describes a decision
that has already been taken.

Not filed as an emergency: this is documentation severity P4 by Bane ruling 2026-09-30. No
documented command here destroys data.

## Probed and found CURRENT (no row filed)

| surface | probe | result |
|---|---|---|
| `docs/USAGE.md:83-93` streams/exit-code table | executed each cheap failing leg | matches: `--quiet --json` → exit 2, stdout empty, stderr `Error: --quiet and --json are mutually exclusive — pick one output mode.` (the doc quotes the message without the trailing clause — still a prefix match, not filed); unknown `--formation` → exit 2, `error: Unknown formation: nosuchformation. Available formations: audit, auto, debate, quick-panel, simple, speed. Run \`chimera formations\` to list them.`; missing `chimera.yaml` → stdout `error: No chimera.yaml found. Copy chimera.yaml.example to chimera.yaml. Run \`chimera config init\` …`, exit 2 |
| `USAGE.md:24` `--stage-models` unknown stage id | `--stage-models '{"bogus_stage":"…"}'` | exit 2, rejects before dispatch: `error: stage_models references unknown stage 'bogus_stage'; valid stages: ['aggregator', 'worker_1']` |
| `USAGE.md:12` `--dag` requires `--allow-custom-dag` | `--dag '<2-stage dag>'` without the flag | exit 2, `error: Custom DAG requires allow_custom_dag=True` — no silent run |
| `chimera --version` | `python -m chimera --version` | `chimera 0.4.0` (= `chimera.__version__`) |
| `docs/INTEGRATION.md:311-320` SSE event table | grepped every `event=` emitter in `src/chimera/web/` | exact match, no missing/extra event: `deliberation_started`, `stage_started`, `stage_completed`, `dag_designed`, `deliberation_done`, `error`, `replay_done` (= `TERMINAL_EVENT`) |
| `specs/web-ui.md:154-198` verification command | `PYTHONPATH=src python -m pytest tests/test_web.py tests/test_web_auth.py -q` | **61 passed in 2.84s** — documented verification path runs green at the audited tip |
| `specs/architecture.md:187-304` example catalog | `load_config()` on the fenced YAML | loads, 7 models (matches the spec's "loadable minimal catalog" claim) |
| `specs/architecture.md:174-176` MCP tool names | grepped `src/chimera/mcp/server.py` | `chimera_deliberate`, `chimera_formations`, `chimera_models` all present |
| `specs/architecture.md:132-161` request fields | `DeliberateRequest` model | `worker_model`, `aggregator_model`, `dispatcher_model`, `allowed_models`, `disallowed_models` all exist |
| dead path refs | skill `path_ref_census.py` | the two `docs/design-decisions.md` citations in `docs/traceability-doctrine.md` are **explicitly excluded** by DOC-65 (`SP-EVIDENCE`-style exclusion: illustrations, "must NOT be fixed by creating fake files") — deliberately not filed |
| docs index orphans | `doc_link_census.py`, index diff | already owned: `docs/README_RELEASE_REVIEW_2026-10-27.md` (DOC-43); `docs/dogfood/2026-12-08-112446-integration.md` (DOC-2-R2 lineage) |

## Left UNVERIFIED

- Provider-bound runtime paths (`run`/`deliberate` answering end to end, `answer_degraded`,
  `/v1/deliberate` 400s) — not exercised this tick; they need paid/provider seats. The
  documented *failure* legs that precede dispatch were exercised instead (above).
- `docs/INTEGRATION.md:118-120`'s `GET /web/sessions` → 405 claim vs DOC-33's 404 observation:
  still unresolved; no live server was started this tick.
- `.gitreins/JUDGE-LANE.md:195-208` dead `tests/*.py` citations and `.gitreins/COMPLETION-BUDGET.md:36`
  `data/answers/2798-…json`: hypothesis is that these name the *gitreins engine* repo, not
  chimera-v2 (misdirected reference, not rot). Not filed — needs an engine-side check.
- Env-key parity (`UNDOCUMENTED: 0`) remains regex-limited: `CHIMERA_WEB_DEBUG_RESET`
  (`src/chimera/web/routes.py:79,94`) and dynamic `api_key_env` reads
  (`config.py:581`, `provider_discovery.py:594`) are invisible to the literal-string probe.
- `README.md:928` / `docs/CONFIG.md:898` "323 models across 16 upstream prefixes (measured
  2026-10-19)" not re-measured against the live registry — the claim is self-dated, so it is not
  rot on its face, and a like-for-like registry is not available in-repo.

## Re-triage

None this tick: all 57 open DOC rows on this board already carry P4/P5 (filed after the
2026-09-30 ruling), so there is no pre-ruling P1-P3 documentation row to demote.
