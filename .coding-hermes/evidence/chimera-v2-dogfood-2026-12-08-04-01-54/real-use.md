# Real-use walk — chimera-v2 dogfood, tick 2026-12-08-04-01-54

Executor: skill-driven dogfood loop (no driver script). Fresh-user simulation in
`/tmp/dogfood-0401` (outside the repo), CLI from the machine install
(`/home/kara/.local/bin/chimera`, `chimera 0.4.0`), REST API from a scratch
`chimera serve` on 127.0.0.1:8799. No code, board state, visibility or
credentials were changed by this walk; the live :8765 service was only read.

## 1. First command a new user runs, in a directory with no config

```
$ cd /tmp/dogfood-0401 && chimera formations
real 0m0.242s   rc=2
error: No chimera.yaml found. Copy chimera.yaml.example to chimera.yaml. Run `chimera config init` to create one from the shipped template (the wheel carries it, so this also works for pip installs).
stderr: blocked_models.py:640: UserWarning: blocked-models state outside any repo checkout: falling back to the machine-scoped ~/.chimera/blocked-models.json ...
```

Same for `chimera models` (rc=2, 0.252 s). The refusal is actionable and names
the remedy: good. `CHIMERA_CONFIG` (the documented pin) is still not offered —
DF-CHIMERA-V2-136's premise re-confirmed live. The raw `UserWarning` with an
absolute source path on every invocation is DF-CHIMERA-V2-124, still live.

## 2. Follow the remedy

```
$ chimera config init
real 0m0.248s   rc=0
Created chimera.yaml from /home/kara/chimera-v2/chimera.yaml.example.
```

Works. Note the shipped template sets `observability.log_level: warning`
(chimera.yaml line 117).

## 3. List what the product can do

```
$ chimera formations          # rc=0, 0.414s
auto | simple | speed | debate | quick-panel | audit

$ chimera models              # rc=0, 0.438s
3 models: deepseek/deepseek-v4-flash, deepseek/deepseek-v4-pro, zai-coding-plan/glm-5.2
```

stderr for EACH of those two commands (1477 bytes on `--quiet models` too):

```
UserWarning: blocked-models state outside any repo checkout ...
{"provider":"deepseek",...,"event":"api_key_source_fallback","level":"warning",...}   x3
{"source":"task-router",...,"event":"registry_source_selected","level":"info",...}
{"age_s":899,"providers":329,"event":"provider_cache_hit","level":"info",...}
{"providers":6,"models":9491,"unattributed":5675,"event":"provider_discovery_done","level":"info",...}
```

Three INFO-level events are emitted on a config that asks for `warning`.
`docs/RESILIENCE.md:60-63` states an info line "would be invisible on a stock
deployment" because `chimera.yaml.example` sets `log_level: warning`. It is not
invisible: pre-config provider discovery runs inside `load_config` before phase
2 applies the configured level (`src/chimera/cli/main.py:250-270`, phase 1
pins `Observability(use_stdout=False)` = INFO default). Filed as
DF-CHIMERA-V2-145.

## 4. Run a preset the product advertised -> it cannot run

```
$ chimera -f speed --json "Reply with exactly: OK"
real 0m0.393s   rc=2   stdout: empty
stderr: error: Stage 'worker_2' uses unknown model 'openrouter/qwen/qwen3-coder'
```

The shipped template's own `speed` (and `quick-panel`) formation name
`openrouter/qwen/qwen3-coder`, which is absent from the shipped catalog (3
entries: deepseek-v4-flash, deepseek-v4-pro, zai-coding-plan/glm-5.2). The
template comment above `models:` says "Entries are required for every model
referenced by defaults/formations (unknown ids are rejected at load)" — the
template violates its own invariant, and `chimera formations` lists both
presets with no validity signal. A new user's second command is a dead end.
Filed as DF-CHIMERA-V2-144.

## 5. A run that does work (default auto formation)

```
$ chimera --json "Reply with exactly: OK"
real 0m6.135s   rc=0
answer "OK" | total_duration_ms 5246 | total_cost USD 0.000638
trace.source=fallback | dispatch_fallback_reason="invalid_dag: dispatch produced no stages"
dispatch: model deepseek/deepseek-v4-flash, latency_ms 2093, response "{}", tokens 0/0
worker_1 + aggregator: zai-coding-plan/glm-5.2 (163 in / 39 out for the aggregator)
```

The product answers, but the promised "dispatcher-designed subtasks" did not
happen: the dispatch call went to the budget-exhausted deepseek lane, burned
2.09 s of the 5.25 s server time, returned `{}`, and the engine collapsed to a
generic single-worker formation. This is DF-CHIMERA-V2-139's mechanism
(dead dispatcher provider collapses every run) plus DF-138 (auto selects
budget-exhausted providers), confirmed live on todays tree; both rows pending,
no new row minted. The healthy lane was zai, which /v1/health/ready reported
healthy at the same moment.

## 6. REST surface, scratch instance (127.0.0.1:8799)

```
/v1/health/live   200  5.3 ms   73 B
/v1/health/ready  503  1501.7 ms  {"detail":"Not ready — probes still in flight (in_flight: cloudflare-ai-gateway, cloudflare-workers-ai, deepseek, gitlab, openrouter, zai)"}   (first ~5 s after start)
/v1/health/ready  200  0.8 ms / 1415.9 ms / 0.9 ms on consecutive calls after warm-up
/v1/health        200  148.8 ms   1227 B  status=degraded, unhealthy [deepseek, openrouter], zai healthy
/v1/models        200  0.9 ms     2697 B  {object,data[3],catalog}
/v1/formations    200  0.8 ms     814 B
```

Timing note (perf): readiness is 0.8-0.9 ms cached but 1.4-1.5 s whenever the
probe cache refreshes or the first warm-up gate is still in flight. That is a
probe-timeout hazard for an orchestrator with a 1 s readiness timeout, but a
single user never feels it: no PERF row. CLI startup/listing overhead is
0.24-0.44 s wall warm — not slow enough for a user to notice, and the one real
deliberation measured 6.1 s wall of which 2.1 s was the doomed dispatch call
(already owned by DF-138/139) and the rest provider inference on zai. Quiet
verdict, scoped to these workloads; a heavy-prompt deliberation was not
re-timed (run 37's 147.6 s / run 47's 40-52 s stand for the same product tree).

## 7. Fresh-machine install (ephemeral bunker, bunker-qa.sh)

```
$ BUNKER_QA_PROJECT_IDENTITY=chimera bunker-qa.sh launch /home/kara/chimera-v2
→ agent=00ab663e @ bunker-mvp   tested_sha=3e8575d8934e164969bf09a0005193f373a7c197
```

Remote ledger cells read on the agent (NOT a silent pass):

| cell | status | note |
|---|---|---|
| toolchain-bootstrap x5 | OK | go 1.27.4, python venv+pytest, gcc/g++, make, jq 1.8.2 |
| fresh-install | OK | pip install succeeded; chimera-deliberation-0.4.0 |
| lint | OK | ruff check . (rc=0) |
| remaining battery | RUNNING | not collected by this fire; teardown deferred by the guard |

Independent probe on the fresh agent:

```
$ ~/tools/venv/bin/chimera --version      -> chimera 0.4.0   rc=0
$ ~/tools/venv/bin/python -c "import chimera" -> /home/bunker-00ab663e/qa-chimera/src/chimera/__init__.py
```

It is an editable source install of tested_sha 3e8575d (= HEAD), not a PyPI
wheel. The same `blocked-models` UserWarning reproduces there, corroborating
DF-124 on a genuinely clean machine. The known wrapper bug printed again:
`bunker-qa.sh: line 2160: with:: command not found` (x2).
