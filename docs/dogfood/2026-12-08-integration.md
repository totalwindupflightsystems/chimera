# Chimera Dogfood Integration — CLI surface, real use (2026-12-08)

Tick: `chimera-v2-dogfood-2026-12-08-00-22-22`. Graded tree: `9a679a5` (git archive
HEAD into a scratch root, fresh venv, `uv pip install -e '.[full]'`). This run
walked the CLI surface — the README's headline workflow — which no prior
dogfood fire had touched (run 35: REST/auth, run 36: MCP stdio).

## Verdict: PROMISING-BUT-ROUGH

The engine works and is honest when it reaches a live provider: real answers,
full per-stage trace, sane refusals, machine-readable contracts hold. But in a
credential-degraded environment (openrouter key over its USD 50 limit,
deepseek 402) the out-of-the-box `chimera "…"` experience is rc=2 with no
answer, and every run that does succeed silently collapses to a generic
single-worker plan because the dispatcher stage is pinned to the dead
provider and cannot be redirected from the CLI.

## Install (local, committed tree)

```bash
git archive HEAD | tar -x -C /tmp/chimera-head && cd /tmp/chimera-head
uv venv .venv && uv pip install -p .venv/bin/python -e '.[full]'
.venv/bin/chimera --version   # chimera 0.4.0
cp /path/to/your/chimera.yaml .   # config is local-only, never committed
```

Clean install from the committed tree works first try. The ephemeral-bunker
install leg remains UNVERIFIED: the gateway lifecycle guard refused the QA
launcher with "scan budget exhausted (remote reads at depth 1)" on both this
fire and run 36 (same refusal, owned by SKIPPED-INSTALL-CHIMERA-V2-22;
bunker census committed, bunker-mvp ONLINE).

## What worked (verified, with numbers)

| Probe | Result |
|---|---|
| `chimera --version` | `chimera 0.4.0`, rc=0 |
| `chimera formations` | 9 formations, table; triggers provider discovery (~2.5s cold, ~0.2s warm) |
| `chimera models` | 1,178 rows with category weights |
| unknown formation | rc=2, error lists all 9 names + points to `chimera formations` — exemplary |
| `--quiet --json` together | rc=2 (mutually exclusive, as documented) |
| `--json` on a FAILED run | still exactly ONE JSON object on stdout; diagnostics on stderr |
| `--quiet` on a successful run | stdout is exactly the answer + `\n` (32 bytes, byte-verified) |
| real deliberation (hermes/glm-5.3-flash) | rc=0, answer correct, $0.0128, 91,569 tokens, full trace |
| circuit breaker | `model_blocked_quota`, cooldown 900s after a 402 — works in-process |

## What broke or degraded (rows filed)

1. **DF-CHIMERA-V2-138 (P1)** — auto-mode selects budget-dead providers
   (openrouter 403 key-limit, deepseek 402), the fallback chain exhausts, and
   rc=2 arrives with the provider error text inside the `--json` answer
   field. `/v1/health/ready` already knows the providers are unhealthy but
   selection never consults it, and breaker state does not persist across
   CLI processes, so every fresh run re-pays the dead-provider attempts.
2. **DF-CHIMERA-V2-139 (P1)** — the dispatch (deliberation-design) stage is
   not overridable: `--stage-models '{"dispatch": …}'` is refused with
   `valid stages: ['aggregator', 'worker_1']`. With the dispatcher's
   provider dead, every run degrades to the generic single-worker plan —
   the core "team of models with custom subtasks" promise never executes.
   stderr does warn (`dispatch degraded … collapsed to a generic
   single-worker formation`) and the trace carries
   `dispatch_fallback_reason`, so the behavior is discoverable but not
   fixable by the user.
3. **DF-CHIMERA-V2-140 (P2)** — trace honesty: `.trace.stages[0].prompt` is
   195 chars while the provider reports 45,699 prompt tokens; ~45K tokens
   per stage are injected outside the recorded prompt (site unproven).
   Cost auditing from `--json` is impossible.
4. **DF-CHIMERA-V2-141 (P2)** — `chimera serve` answers 404 on `/`; the UI
   is at `/web/` with no root redirect.
5. **DF-CHIMERA-V2-142 (P2)** — `GET /web/sessions` (and trailing-slash
   form) answer route-level 404 while the served `/openapi.json` advertises
   the route.
6. **DF-CHIMERA-V2-143 (P2)** — `chimera models` has no liveness/budget
   column; users cannot pre-flight which models are usable before burning a
   run (first `--stage-models` attempt with a plausible-but-wrong name
   `zai/glm-5.3-flash` was refused without suggesting valid names — real
   names look like `hermes/glm-5.3-flash`, `z-ai/glm-5`, `zai-coding-plan/glm-5.2`).

## Performance (Step 2b, measured, no PERF row filed)

Headline operation: `chimera --json "What is the capital of France? …"`
with live models pinned.

- Wall (warm): 148.9 s. Trace: dispatch 3.9 s + worker_1 77.5 s +
  aggregator 66.3 s = 147.6 s; product overhead ≈ 1.3 s (wall − trace).
  RSS ≈ 247 MB. Cost USD 0.0128.
- Cold start adds ~2.5 s provider discovery (`provider_fetch_ok` at age
  2465 ms); warm cache ~0.2 s.
- Refusal path (dead aggregator): 8.0 s wall — the expensive work happens
  before the cheap check, see DF-CHIMERA-V2-138.

Verdict per the perf doctrine: nothing the product itself controls is
user-felt slow (~1.3 s orchestration overhead); the felt latency is
provider inference on heavyweight prompts. The prompt-weight question
(where 45K tokens per stage come from) is filed as DF-CHIMERA-V2-140
because its defect is auditability, not a profiled hot path — a flamegraph
of local code would not move the number, the provider round-trips own it.

## Evidence

`.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-00-22-22/` — cold/warm
JSON traces + stderr journals, the quiet-mode byte transcript, the
dispatch-override refusal, the worker prompt text, the bunker census, and
the server curl transcript. Scratch root (not committed):
`~/.hermes/cache/scratch/dogfood-chimera-20261208/`.
