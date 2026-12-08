# Run 49 real-use record — preset surface walk (tick chimera-v2-dogfood-2026-12-08-04-16-50)

Everything below was executed as a fresh user from scratch dirs outside the repo:
`/home/kara/.hermes/cache/scratch/dogfood-chimera-v2-041650/{fresh-user,workspeed,init-twice}`.

Product identity: `chimera` at /home/kara/.local/bin/chimera, version 0.4.0,
importing from /home/kara/chimera-v2/src (editable). Repo HEAD af32223 at start
(cda9afc after a sibling docs commit landed mid-run; product paths byte-identical).

## 1. Fresh-user bootstrap

```
chimera config init                      -> rc=0, "Created chimera.yaml from .../chimera.yaml.example"
chimera models                           -> rc=0, 3 catalog models; deepseek/deepseek-v4-flash listed
                                            under "Blocked models (quota)"
chimera formations                       -> rc=0, six presets incl. speed + quick-panel, no validity signal
```

## 2. Preset matrix (shipped template, one-line prompt)

```
/usr/bin/time -f 'WALL=%e rc=%x' chimera -f <preset> "Name one HTTP status code ..."
```
- speed        rc=2  0.45 s  `error: Stage 'worker_2' uses unknown model 'openrouter/qwen/qwen3-coder'`
- quick-panel  rc=2  ~0.40 s same error
- simple       rc=0  5.79 s  trace 4902 ms, $0.001262, 3 stages served by zai glm-5.2
- debate       rc=0  9.00 s
- audit        rc=0  7.99 s

## 3. The documented repair flag does not repair it

```
chimera -f speed --stage-models '{"worker_2":"zai-coding-plan/glm-5.2"}' ...        -> rc=2 0.40 s, same error
chimera -f speed --stage-models '{"worker_1":..,"worker_2":..,"aggregator":..}' ... -> rc=2, same error
```
The override is applied post-run (src/chimera/engine.py:1559); the preset DAG is validated
at build (src/chimera/dispatcher.py:362, raise :451).

## 4. The repair that works

```
sed 's#openrouter/qwen/qwen3-coder#zai-coding-plan/glm-5.2#g' chimera.yaml > chimera-fixed.yaml
/usr/bin/time -f 'WALL=%e rc=%x' chimera -c ./chimera-fixed.yaml --json -f speed "Compare SQLite and PostgreSQL for a small web app."
```
rc=0, WALL 14.36 s, trace.total_duration_ms 13406, total_cost 0.006055,
answer_degraded=false, stages: worker_1 5910 ms / worker_2 4115 ms / aggregator 7495 ms,
all zai-coding-plan/glm-5.2 after loud `engine_quota_blocked_remap` warnings for the two
deepseek-v4-flash stages. Answer 760 chars, sensible, recommends SQLite with WAL for the
described app.

`--json` key set: aggregator_model, answer, answer_degraded, answer_degraded_reason,
answer_error, trace, worker_outputs. `worker_outputs` = {} (success path);
worker text = `trace.stages[].response`; `request_id` null at top level,
`trace.request_id` = b940c62a59414c70.

## 5. Trust check on `config init`

```
chimera config init      -> rc=0
echo "# MY EDIT" >> chimera.yaml ; md5 fa58e722...
chimera config init      -> rc=1, "error: chimera.yaml already exists. Use --force to overwrite it."
md5 unchanged fa58e722...
```

## 6. Timings (perf, quiet verdict)

Refusals 0.40–0.45 s (load-time validation, no provider call). Successful presets
5.8–14.4 s wall with product overhead ≈0.5–1.0 s (wall − trace); the rest is provider
inference on the stages. Nothing user-noticeably slow in product code -> no PERF row.
Not measured this fire: cold-cache arm, heavy-prompt arm.

## 7. Install leg (collected, not relaunched)

Agent `00ab663e` @ bunker-mvp, tested_sha 3e8575d8934e164969bf09a0005193f373a7c197:
ledger progressed 15 -> 20 rows while this fire ran. Cells read on the agent:
toolchain-bootstrap x8 OK (incl. compose/buildx/node/HARNESS-COMPOSE/HARNESS_NODE),
fresh-install OK (chimera-deliberation-0.4.0, editable), tests OK (rc=0, 2437/2437 from
tests.log), lint OK (ruff rc=0), docker_build OK (rc=0, legacy builder, ~33 MB context),
compose_config OK, then `tmpdir-preflight` (before chaos). No `~/qa-run.finished` at last
read; battery completion + teardown UNVERIFIED. Three concurrent pytest processes were
the battery's own cells.
