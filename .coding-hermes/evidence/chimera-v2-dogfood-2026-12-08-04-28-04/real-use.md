# Real use — embedded library consumer (tick chimera-v2-dogfood-2026-12-08-04-28-04)

Tree: HEAD `9a580c5` (= origin/main; `src/` clean). Fresh user, outside the repo.

## Setup, as a real integrator would do it

```
mkdir consumer && uv venv --python 3.12 && uv pip install <git archive of HEAD>
  real 0m3.801s   (warm uv cache; chimera-deliberation 0.4.0 + deps)
chimera config init      -> rc=0, wrote 4564-byte chimera.yaml from the packaged template
python -c "import chimera" -> resolves to .venv/lib/python3.12/site-packages/chimera/__init__.py
```
Import cost in the consumer venv: 0.21 / 0.22 / 0.23 s (3 runs) — negligible.
`chimera config init` prints the known blocked-models UserWarning outside a checkout (DF-CHIMERA-V2-124, still live).
Credentials resolved by the documented fallback (`api_key_source_fallback` -> ~/.hermes/.env, logged as warnings on stderr; no key values touched).

## Arm 1 — the README Python recipe, verbatim (readme_snippet.py)

rc=0. WALL=29.10 s, MAXRSS=249808 KB, stdout 49 lines / 3657 bytes (a real answer).
stderr: 3 `api_key_source_fallback` warnings, then the known dead-dispatch sequence
(`budget_exhausted` deepseek-v4-flash -> `dispatcher_call_failed` -> `dispatch produced no stages`) and two
`engine_quota_blocked_remap` warnings — DF-CHIMERA-V2-138/139 confirmed live on this tree, no new row.

## Arm 2 — a genuine app (app.py): code-review helper with structured output

| call | wall | notes |
|---|---|---|
| call1 plain | 13.39 s | workers 10293/6076 ms, agg 3096 ms |
| call2 plain | 11.58 s | workers 7649/5956, agg 3927 — wall == 7.649 + 3.927 exactly |
| call3 `output_schema=` | 9.88 s | answer parses as JSON against the schema |
| concurrent pair (`asyncio.gather`, one Engine) | 9.58 s total | both calls ran in parallel; no error |
| bounded `asyncio.wait_for(..., 1.0)` | TimeoutError at 1.00 s | engine still usable afterwards |
| call4 after cancellation | 11.79 s | rc=0 |

`result` is a pydantic model: `answer, trace, answer_degraded, answer_error, answer_degraded_reason, worker_outputs`.
`trace` carries `stages[]`, `total_cost`, `total_tokens`, `total_duration_ms`, `worker_failures`,
`degraded_reasons`, `credential_sources`. Per-stage token/cost accounting is real (probe_trace.py:
worker_1 58/73 tok $0.0004024, worker_2 58/53 $0.0003144, aggregator 243/147 $0.000987; total 632 tok,
$0.001704, 6064 ms; `provider: zai`, `wire_model: openai/glm-5.2`).

## Arm 3 — worst case: every provider down (dead.yaml, no credentials, no billing)

`RETURNED-NORMALLY`; `answer` == `'[stage aggregator (fake/m1) unavailable: fake/m1 call failed after 3 attempts: ...]'`;
`answer_degraded True`; `answer_error` set; `trace.worker_failures` lists both workers. Wall 7.86 s / 7.08 s.
No exception. The documented recipe prints `.answer` -> finding DF-CHIMERA-V2-148.

## Arm 4 — per-call controls (probe_overrides.py)

- baseline (300-word request): 77.22 s, stages 616/2710/6738 output tokens, 11275 total
- `DeliberationOverrides(max_tokens=40)`: 3.41 s, stages 40/40/40, 471 tokens, answer 2 chars (truncation; class owned by DF-CHIMERA-V2-54/55)
- `DeliberationOverrides(timeout_total_s=2)`: returned at 4.01 s, `answer_degraded True`, `timed out after 2s` placeholder
  -> the object is undocumented (DF-CHIMERA-V2-149) and the "total" multiplies per stage (DF-CHIMERA-V2-150).

## Arm 5 — timeout semantics (probe_timeout.py, re-run twice, same values)

| timeout_total_s | wall | stage latency ms |
|---|---|---|
| 1 | 3.77 s | 1757 / 1006 / 1001 |
| 2 | 4.01 s | 2001 / 2001 / 2002 |
| 3 | 6.00 s | 3000 / 3000 / 3002 |

Mechanism: engine.py:1993-1999 clamps per stage; one `asyncio.wait_for` per stage; no deadline across stages.

## Perf verdict (coding-hermes-perf method, scoped)

- Headline operation = one `engine.deliberate()` on the `simple` formation.
- Warm samples: 13.39, 11.58, 9.88, 11.79, 6.06 s (provider-bound, zai glm-5.2).
- Product overhead = wall - (max worker latency + aggregator latency): call2 11.58 vs 11.576; call3 9.88 vs 9.876;
  probe_trace 6.06 s with 3363/1737 + 2700 ms stages. Overhead is inside measurement noise (<0.05 s).
- Cold-ish first call in a fresh process: 29.10 s, but 4.5 s of it is the dead-dispatcher attempt and the rest is
  provider inference; import 0.21-0.23 s; engine construct 0.00 s.
- Nothing product-side is user-noticeably slow -> NO PERF row. Unmeasured: true cold cache (an isolated HOME
  removes the documented key fallback), heavy prompts (>78 s baseline is provider time), concurrent load beyond a pair.

## Findings filed

- DF-CHIMERA-V2-148 (P2) library failure contract undocumented — README recipe prints the placeholder
- DF-CHIMERA-V2-149 (P3) library override object (`DeliberationOverrides`) documented nowhere user-facing
- DF-CHIMERA-V2-150 (P2) `timeout_total_s` / `timeout.total_s` is a per-stage clamp, not an end-to-end cap

Live confirmations (no new row): DF-124 (blocked-models warning outside checkout), DF-138/139 (auto dispatch to a
budget-exhausted provider collapses the run), DF-54/55 (small max_tokens truncates to a 2-char answer).
