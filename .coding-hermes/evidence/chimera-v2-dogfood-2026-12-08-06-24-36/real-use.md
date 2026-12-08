# Dogfood real-use record — chimera-v2-dogfood-2026-12-08-06-24-36

Surface walked: the custom-DAG contract (README.md:841-862, docs/OPENAI_API.md:444-465,
"Custom DAG: Full Control") — the only documented user surface none of today's six prior
fires (04-01-54 fresh-user CLI/template, 04-56-24 OpenAI SDK, 05-32-00 web UI, 06-01-13
native REST/sessions, plus the earlier template/preset/library walks) had touched.

## How it was used (real user, not test suite)

Fresh git-archive install of HEAD c848e10 into scratch
(/home/kara/.hermes/cache/scratch/dogfood-customdag-20261208-0624), uv venv 3.12 +
`.[full]` 7.65 s, chimera 0.4.0, live config copied to scratch (never printed/committed),
scratch server on 127.0.0.1:8831 (live :8765 panel untouched; one keyless GET
/v1/health/live against it at open: 200).

A real custom-DAG user wants a specific pipeline, not the dispatcher's choice. Driven with
the official request shape (model=custom, allow_custom_dag=true, dag{stages,edges}),
stage models zai-coding-plan/glm-5.2 (the only live zai catalog id):

- A chain-cold: researcher -> critic -> final, 200 in 5.28 s wall.
- A chain-warm: identical body re-run, 200 in 4.92 s.
- B fan-out: seed -> {left,right} -> merge (4 stages, true fan-out edges), 200 in 7.48 s.
- 2-stage inspect run: 200 in 3.02 s.

Structure honored: chimera_degraded_reasons carries the CLIENT's stage ids
("final: token_limit" under my max_tokens cap); wall time scales with DAG size
(~+2.2 s/stage, serial zai inference). No dispatcher model call is made for custom
(PERF-2, engine.py docstring) — trace.dispatch is None by design.

Negative arms (all fast, all match the documented contract):
- dag without allow_custom_dag -> 400 {"detail": "Custom DAG requires
  allow_custom_dag=true"} (docs:464 exact string), 1.1 ms.
- model=custom without dag -> hard 404 (docs:876 documented), 0.8 ms.
- formation=custom on POST /v1/deliberate -> 422 "Unknown formation: custom"
  (README:845 documents the refusal), 0.8 ms.
- unknown model in a dag stage -> 400 in 1.9-2.2 ms with an excellent remediation
  message naming the models: catalog section requirement and docs/CONFIG.md.

Auth surface re-proven honest on this tree: /v1/models keyless 200 (documented keyless
list, docs/SECURITY.md:59), POST /v1/deliberate keyless 401.

## Findings (filed as board rows)

1. DF-CHIMERA-V2-156 (P2): every successful custom-DAG request logs
   {"formation": "custom", "using": "auto", "event": "unknown_formation", level:warning}
   — 5/5 requests reproduced. Mechanism: dispatcher.dispatch resolves the preset
   (src/chimera/dispatcher.py:1117 warn site) BEFORE the custom_dag branch, and 'custom'
   is never in config.formations. The product's own telemetry calls every legitimate
   custom request a misconfiguration; the unknown_formation signal that the typo-guard
   edges (web 422, DF-CHIMERA-0917-2) rely on is drowned in false positives.
2. DF-CHIMERA-V2-157 (P3): the README:841 "complete request body" example and
   docs/OPENAI_API.md:452 use stage model anthropic/claude-sonnet-4.6, absent from the
   shipped template catalog (chimera.yaml.example models: block) and the live catalog —
   the copy-paste example 400s. Same class as DF-CHIMERA-V2-144, different population
   (docs examples, not shipped preset workers).

## Perf (Step 2b, scoped and quiet)

Custom-DAG deliberation, the headline operation for this surface:
- cold (first custom request on fresh server): 5.28 s wall (3-stage chain)
- warm (identical re-run): 4.92 s wall
- stage-count scaling: 2-stage 3.02 s, 3-stage 4.9-5.3 s, 4-stage 7.48 s (~+2.2 s per
  serial stage of zai glm-5.2 inference).
No trace on the chat-completions surface (by design — trace is the /v1/deliberate
differentiator, docs/OPENAI_API.md:130,276), so wall-vs-trace overhead split is not
available here; the per-stage token events in the server log and the linear stage
scaling attribute the wait to provider inference, not product code. Nothing
user-noticeable in product code — no PERF row, no flamegraph.

## Install leg

COVERED, not silent: product delta 3e8575d..c848e10 is records-only (one
skills/chimera-usage doc); run 48's bunker battery (agent 00ab663e, tested 3e8575d) and
run 50's battery (9a580c5, fresh-install + tests + lint + docker + compose) stand. This
tick's independent local fresh install ran anyway (7.65 s, rc=0) and drove the whole
walk. No battery, no SKIPPED-install-bunker row.

Teardown: scratch server killed, port 8831 free, live :8765 untouched, repo tree clean of
this tick's writes except the records committed at closeout.
