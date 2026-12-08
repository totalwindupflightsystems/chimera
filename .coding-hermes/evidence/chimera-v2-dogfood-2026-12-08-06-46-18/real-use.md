# Dogfood real-use record — chimera-v2-dogfood-2026-12-08-06-46-18

Sibling fire of lane chimera-v2-dogfood (19 completed fires today 00:22–06:24; this is
fire 20, tick 06-46-18, first delivery — scheduler tick row status=running at spawn
01:47:23-05:00). Product tree unchanged since run 54's tested tree c848e10:
c848e10..HEAD is records-only, and the live deploy (f708e92, pid 443609, chimera.service,
up 20h) carries src/ byte-identical to HEAD (f708e92..c848e10 has ZERO commits touching
src/, pyproject.toml, README.md, tests/ — proven by commit census). So the walk graded
the live deployed unit as a real user, with HEAD-equivalent code.

## Fresh surface chosen

Run 54 walked custom-DAG; runs 44–53 walked MCP, CLI fallback, shipped template,
preset LOADING, embedded library, OpenAI SDK drop-in, web UI, REST contracts,
formations/health/metrics, sessions. None judged the DELIVERABLE of a preset
formation on a real question — the headline promise "One API call. A team of
models. One answer." This tick: one real decision question through the shipped
`debate` preset (and `quick-panel` as contrast), grading the merged answer and
auditing the trace for contribution honesty.

## How it was used (real user, not test suite)

Real question asked of the deployed unit (both formations):

> We are a 4-engineer platform team running about 30 self-hosted internal services
> on 3 dedicated Hetzner servers. Decide: should we adopt Kubernetes now or stay on
> Docker Compose with a single Caddy reverse proxy? Pick one option, give the three
> tradeoffs that actually matter at this scale, and say what would change the decision.

- GET /v1/formations (keyless, documented): 9 shipped presets — audit, auto, debate,
  panel, quick, quick-panel, simple, spec-writer, speed.
- POST /v1/deliberate {prompt, formation:"debate"} Bearer-keyed: 200 in 58.7 s
  (cold), identical re-run 200 in 66.3 s (warm). 5-stage DAG:
  worker_1, worker_2 → aggregator, aggregator_2 → merge (both aggregators
  depends_on [worker_1, worker_2] — full fan-out). All 5 stages on
  openrouter/qwen/qwen3.7-max. total_cost $0.0685, total_tokens 11615.
  worker_failures [], degraded_reasons [], aggregator_fallbacks [] — honest trace.
- POST /v1/deliberate {formation:"quick-panel"}: 200 in 47.6 s, $0.037.
  Deployed config routed worker_1+aggregator to qwen3.7-max (19.9 s + 27.7 s),
  worker_2 qwen3-coder (2.4 s), worker_3 hermes/glm-5.3-flash (17.4 s) — NOT the
  flash tier the shipped example pins (local config diverges from example; ops
  attribution, not product).
- Negative arm: formation="not-a-real-formation" → 422
  {"detail":"Unknown formation: not-a-real-formation"} in 17 ms — documented exact
  contract, matches run 54's negative-family results.

## Deliverable judgment (the part no prior walk graded)

The MERGED ANSWER IS GOOD. Both formations returned a structured decision: a clear
verdict (stay on Compose + Caddy), exactly the three tradeoffs that matter at this
scale (ops tax vs team capacity; resource overhead on fixed hardware; multi-host
scheduling gap), and an explicit "what would change the decision" list (team ≥8,
services >80–100, customer-facing SLAs, multi-tenant isolation, autoscaling).
A real user gets a usable decision document in one call.

But the debate MECHANISM adds nothing: both workers' Decision lines are
byte-identical (`jq unique` on the extracted lines = 1 entry: "Decision: Stay on
Docker Compose + Caddy") because both prompts differ only in the worker-name token
(diff proof: line 5 of p1/p2 is the sole difference; both 117 input tokens, same
model). The "debate" is one model answering the same question twice, merged with
itself. Filed as DF-CHIMERA-V2-159.

## Findings (filed as board rows)

- DF-CHIMERA-V2-158 (P2): docs say debate = 3 workers (README mermaid ~:297
  "Debate (3 workers + merge)" with split edges; docs/CONFIG.md:261-269 workers:3
  + claude-sonnet-4.6 aggregator), shipped example (chimera.yaml.example:45-50)
  and the live product run 2 workers full fan-out. Docs contradict the shipped
  preset's own topology.
- DF-CHIMERA-V2-159 (P2): debate workers get the identical generic prompt (name
  token only), same model → converged verdicts; no adversarial diversity; 5
  same-model calls ≈ $0.07/60 s for what one call answers; undocumented that
  presets skip dispatcher-written per-worker prompts.
- DF-CHIMERA-V2-157-R2 (P3, recurrence of DF-CHIMERA-V2-157): claude-sonnet-4.6
  also cited at docs/CONFIG.md:266 and docs/OPENAI_API.md:716; measured absent
  from the live 45-model catalog (models-catalog.json) and the shipped example
  catalog — copy-paste of either docs example fails.

## Perf (Step 2b, scoped and quiet)

Headline operation = POST /v1/deliberate end-to-end on the deployed unit:
- debate: 58.7 s cold / 66.3 s warm (identical request; live process up 20 h —
  "cold" = first call of this formation from this client, provider chain not
  fresh; honest labels).
- quick-panel: 47.6 s / $0.037.
- Stage decomposition (debate): workers ~21 s (parallel), aggregators ~20.4+22.7 s
  (parallel best_of_n), merge 14.7 s → 3 serial inference layers × ~20 s, all on
  qwen3.7-max per the DEPLOYED local config. The wait is provider inference on the
  config's model tier, not product code (custom flash-tier chains measured ~2.2 s
  per stage in run 54 on the same product). Attribution = deployment config, not a
  code hot path → no PERF row (a row would send a worker to fix code that is not
  slow). A user does notice ~1 minute for a decision — worth a docs note on
  formation cost/time, covered by DF-CHIMERA-V2-159's documentation clause.

## Install leg COVERED (not silent)

Product delta c848e10..HEAD is records-only; run 48/50/54's install evidence stands
per the coverage rule (a covered leg earns neither a battery nor a SKIPPED row).
No bunker battery launched this tick.

## Board state at filing

Board FF'd to origin/main (df60f40) before minting (minter rule). The shared
checkout carried the docs lane's stranded uncommitted rows DOC-44..47 + events
3196-3199 (actor=foreman 06:50-06:54Z); origin's df60f40 independently landed its
own event id 3196 (ops audit, 06:57:22Z). Resolution: stash → ff → pop → renumber
the stranded docs events 3196-3199 → 3197-3200 (past origin max, unique ascending,
tail 3195..3200), keep origin's audit line. Pre-existing duplicate numeric event
ids 3053/3187 are on origin already (legacy, untouched). boardctl validate after
filing: RESULT OK (406 warnings = pre-existing baseline, 0 errors, none naming the
new rows). Rows verified pending on disk: DF-CHIMERA-V2-158, -159, -157-R2.
