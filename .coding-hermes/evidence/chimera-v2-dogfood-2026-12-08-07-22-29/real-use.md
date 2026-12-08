# Run 56 — OpenAI-SDK consumer walk (tick chimera-v2-dogfood-2026-12-08-07-22-29)

## Promise under test

"A user with any OpenAI SDK can point `base_url` at Chimera and get a
team-of-models deliberation as a normal `chat.completion` — `model` selects a
formation, streaming is refused with a clear OpenAI-shaped 400, and the
response carries aggregate usage plus chimera-specific degradation fields."
(docs/OPENAI_API.md, "SDK Usage": "Any OpenAI SDK works — just change
base_url".)

## Environment

- Live deploy: `chimera serve` 127.0.0.1:8765, health = commit f708e92,
  version 0.4.0, 45 catalog models (CODE-CURRENT: product-path diff
  f708e92..HEAD e344313 is records-only — same material-path rule run 53
  established; provenance receipt chimera-v2-dogfood-2026-12-08-01-30-31).
- Client: fresh scratch venv outside the repo
  (~/.hermes/cache/scratch/dogfood-run56-chimera-v2/.venv), official
  `openai` SDK 3.66.0, `max_retries=0` so numbers are single-attempt.
- Auth: `CHIMERA_API_KEY` read from the server process env
  (/proc/443609/environ), used in-process, never printed; all captured
  outputs redacted by the rig before write.

## Arms and results

- Unauthenticated POST → 401 in 2.3 ms, body names both header options
  (Authorization: Bearer / X-API-Key). Honest, fast refusal.
- A. `client.models.list()` → 45 typed models, 18.2-29.6 ms across two runs.
- B. COLD `chat.completions.create(model="auto", messages=[...])` (circuit
  breaker explainer, README-sidebar brief) → 200 in **18,973 ms**, finish
  `stop`, answer quality good (2 sentences, correct content), usage 338 /
  1350 / 1688, `chimera_degraded_reasons: []`.
- C. WARM identical command → 200 in **22,932 ms**, usage 330 / 1312 / 1642.
- D. `"stream": true` → 400, OpenAI-shaped error, `code:
  stream_not_supported`, `param: "stream"` — exactly as documented.
- E. Catalog id as top-level `model` (deepseek/deepseek-v4-flash) → 404
  `model_not_found` with remedy — the DF-CHIMERA-0911-3 teaching fix holds.
- F. Unknown id in `worker_model` override → 400 naming the field — as
  documented.
- Control arm: `aggregator_model: zai-coding-plan/glm-5.2` → override
  silently discarded (deployed config `lock_aggregator: true`) and honestly
  disclosed via `chimera_discarded_overrides`; answer stage stayed on
  deepseek; 25,974 ms; the field under test persisted.

## Finding (filed as DF-CHIMERA-V2-53-R2, recurrence of complete DF-CHIMERA-V2-53)

Every plain call (no `response_format`) came back with
`chimera_format_negotiation: {"requested": "json_schema", "served": null}`
— 3/3 samples. docs/OPENAI_API.md ("chimera_format_negotiation: the
downgrade, on the response itself") says the field is **absent** when the
format was honored "or no `response_format` was sent"; the same contract is
in the code comments (src/chimera/api/server.py:1959-1962,
src/chimera/gateway.py:306-312) and enforced by
`response_model_exclude_none=True`. Mechanism: the dispatcher may author an
output schema even when the client sends none
(src/chimera/engine.py:1642-1646 `outcome.result.output_schema` is the
fallback), the aggregator then sends `response_format json_schema` on its
own gateway call (src/chimera/aggregator.py:834-842), the deployed
aggregator provider (deepseek, `FormatCapability.NONE`,
src/chimera/gateway.py:285-292) triggers the removal stamp
(src/chimera/gateway.py:346-348), and the compat edge surfaces it
unconditionally (src/chimera/api/server.py:1452). A client reading the
field per the docs concludes its own (nonexistent) schema was stripped.
Note: on this deployment the capability control cannot run — every
formation pins the aggregator to deepseek and `lock_aggregator: true`
blocks overrides — so the false report is unavoidable for plain calls here.

Slip-through: DF-CHIMERA-V2-53 was closed PASS (gitreins verdict
2026-09-25/28bd4857, tier2 item "Compat response surfaces the
format-negotiation ..."); the graded evidence covered the weaken path but
not the plain-call + dispatcher-authored-schema arm.

Bounding pair, same deploy/prompt/client: plain `model: "auto"` → field
present (3/3); plain `model: "simple"` (preset template, no dispatcher
design call) → field ABSENT (1/1, bound-simple.json, 19.1 s). Run 51's SDK
walk (tick 04-56-24) used `simple` + response_format arms and saw the field
absent — consistent with this mechanism; the auto-formation plain-call arm
was the uncovered input class.

## Perf (Step 2b) — quiet verdict

Headline op = the documented SDK `chat.completions.create` round trip:
cold 19.0 s, warm 22.9 s (fresh-process client; server warm, up 20 h+).
Consistent with runs 53/55 (12-15 s native REST auto; 47-66 s
debate/quick-panel): the wait is provider inference at the deployed
model tier, not product code — run 53 already bounded product overhead at
wall−trace ≤ 40 ms on this surface class. Nothing a user would call slow
beyond the known ~20 s deliberation cost; no PERF row (a row would send a
worker to fix code that is not slow).

## Install leg — COVERED, not silent

Product-path diff from the last battery's graded tree to HEAD e344313 is
empty (records-only commits only: 431bc04, 72511bc, 419b914 harvest,
df60f40/e344313 ops+docs records; verified via `git log 419b914..HEAD` and
the run 55 coverage derivation). Run 48/50/54 battery evidence stands per
the coverage rule; no battery launched, no SKIPPED row owed.

## Verdict

**PROMISING-BUT-ROUGH** — the SDK surface is the best-documented and
best-behaved client path in the product (all four documented error
contracts behaved exactly as written), but the one defect found is on this
surface's telemetry honesty, recurring on every plain call against the
deployed config.
