# chimera-v2 dogfood tick chimera-v2-dogfood-2026-12-08-10-44-14 — CLI surface summary

Tested tree: HEAD 67120b9 (worktree; product src/ clean; records-only files dirty from sibling fires, disclosed in the log entry).
CLI: .venv/bin/chimera 0.4.0 (editable dev install in the canonical checkout).

## Invocation matrix (4 real runs)
| run | cmd | rc | wall | trace ms | source | dispatch_note | answer_degraded | stages (models) | cost |
|---|---|---|---|---|---|---|---|---|---|
| 1 (cold) | --json, auto, real decision task | 0 | 50.89s | 49561 | fallback | invalid_dag: dispatch produced no stages | false | 1 wkr + aggr, openrouter qwen3.7-max | 0.016883 |
| 2 (warm, identical cmd) | --json, auto, same prompt | 0 | (lost — -f format had no %e; trace 36613) | 36613 | fallback | invalid_dag: dispatch produced no stages | false | 1 wkr + aggr qwen3.7-max | 0.014542 |
| 3 (clean prompt) | --json, auto | 0 | 38.18s | 36889 | fallback | invalid_dag: dispatch produced no stages | false | 1 wkr + aggr qwen3.7-max | — |
| 4 | --formation simple --json | 0 | 41.21s | 39972 | preset | none | false | 3 stages qwen3.7-max | — |

## Refusal shapes (free)
- chimera --formation no-such-formation "hi" → rc=2 (README-promised)
- chimera --quiet --json "hi" → rc=2 (mutually exclusive)

## Root cause of the auto collapse (stderr evidence, cli-clean-time.txt)
dispatcher_call_failed: Budget exhausted for model 'deepseek/deepseek-v4-flash' (provider: deepseek): ... Insufficient Balance → using=fallback, reason=quota
dispatcher_parse_failed: dispatch produced no stages
warning: dispatch degraded — source=fallback (invalid_dag: dispatch produced no stages); the deliberation collapsed to a generic single-worker formation

## Perf (Step 2b)
cold 50.89s wall / 49.56s trace → product overhead ≈1.3s; warm/subsequent 36-41s. Provider inference-bound at deployed tiers (same attribution as runs 53/55/56). No PERF row: nothing is product-code slow.

## Corroborations (no new rows)
- stderr degradation warning class works as DF-CHIMERA-V2-120 designed → collapse is NOT silent.
- run 1 aggregator negotiated_format {"requested":"json_schema","served":null} on a plain CLI auto call → pending DF-CHIMERA-V2-53-R2 mechanism recurs on this surface.
- 7 healthy-state api_key_source_fallback WARNING lines on stderr of every invocation incl. model-free `chimera formations` (stdout clean) → filed DF-CHIMERA-V2-161.
- dispatcher over-quota → auto never demotes to a multi-stage preset on healthy providers → filed DF-CHIMERA-V2-160.

## Files
- .warm.json / .clean.json / .simple.json — full --json payloads (runs 2-4). Run 1's full JSON hit the session transcript (quoting error, disclosed) → cold-run-transcribed.json carries its key fields verbatim.
- cli-cold-time.txt / cli-warm-time.txt / cli-clean-time.txt / cli-simple-time.txt — /usr/bin/time captures incl. root-cause stderr (no credentials; prompts are the operator's own).
