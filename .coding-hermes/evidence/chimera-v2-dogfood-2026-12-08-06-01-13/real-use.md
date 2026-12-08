# Real-use narrative — run 53, tick chimera-v2-dogfood-2026-12-08-06-01-13

Tree: git archive HEAD 938046b → scratch; uv venv 3.12 + `uv pip install ".[full]"`;
`chimera config init`; operator `.env` copied beside it (never printed/committed).
Server: `chimera serve --host 127.0.0.1 --port 8831` on the archive tree (owner's :8765
untouched except one keyless GET /v1/health/live for deploy parity).

Arms (files in this dir):

- arm-a-formations.json / arm-a-models.json — GET /v1/formations (200, 1.1 ms, six
  formations, simple=workers:2 honest) and GET /v1/models (200, 1.0 ms, data list 3 +
  catalog object 3).
- arm-b-deliberate-cold.json — POST /v1/deliberate, formation=simple, real prompt. 200,
  12.123 s wall / 12,087 ms trace; both workers failed deepseek Insufficient Balance
  (honest worker_failures), zai aggregator answered alone; 1,248 tok, $0.004159.
- arm-b2-deliberate-warm.json — distinct prompt. 200, 15.438 s wall / 15,435 ms trace;
  0 worker failures — all three stages zai (circuit breaker self-heal from the cold
  failures); 2,177 tok, $0.007944.
- arm-c1-badformation.json — 422 detail "Unknown formation: no-such-formation".
- arm-c2-badmodel.json — 400 in 1.4 ms naming the remedy (models: catalog, docs/CONFIG.md).
- arm-c3-noprompt.json — 422 FastAPI missing-prompt detail array.
- arm-d1-session.json — POST /web/sessions → {"session_id":"dd57ee3c8822"}.
- arm-d2-turn1.json — chat turn 1, 200, 10.702 s, 1,226 tok, $0.003912.
- arm-d3-turn2.json — chat turn 2 "summarize our conversation", 200, 8.056 s, answer
  accurately summarizes turn 1 (history injection verified), 1,527 tok, $0.003878.
- arm-d4-session-get.json — GET /web/sessions/dd57ee3c8822: turn_count 2 + honest per-turn
  tokens/cost.
- arm-d5-after-restart.json — after SIGTERM + relaunch: GET same id → **404**; all turns
  lost. THE FINDING (DF-CHIMERA-V2-155): store deliberate in-memory
  (src/chimera/web/session.py:100-111) but undocumented in any user doc; restart 404
  indistinguishable from unknown id.
- arm-e-metrics.txt — /metrics counters matched walk traffic exactly (deliberate 1×2xx +
  3×4xx, chat 2×2xx, sessions 1+1, models/formations/live 1 each).
- arm-f-health-settled.json — settled health: degraded; deepseek error_class quota with
  probe request id; openrouter unhealthy; zai healthy.
- boardctl-validate.txt — post-filing board validation: RESULT OK (406 pre-existing
  legacy warnings, none naming DF-CHIMERA-V2-155).
- live-8765-health.json — owner panel GET /v1/health/live → 200 (deploy parity spot check).

Install leg: COVERED — product tree byte-identical to run 50's tested 9a580c5
(`git diff --stat 9a580c5..HEAD` over src/pyproject.toml/uv.lock/tests/Dockerfile/
docker-compose.yml/chimera.yaml.example/chimera.yaml.fleet/chimera.yaml.docker/bin/
scripts/specs/namespaces is empty; delta 9a580c5..HEAD is records-only). Run 50's fresh
bunker battery at 9a580c5 proved install + tests 2439/2439 + lint + docker_build +
compose_config. No battery re-run, no skip row.

Perf (Step 2b): cold 12.12 s / trace 12,087 ms; warm 15.44 s / trace 15,435 ms; wall −
trace ≤ 40 ms → product overhead ≈ 0, provider inference dominates; listings 1.0-1.1 ms.
No PERF row (nothing user-noticeable in product code).
