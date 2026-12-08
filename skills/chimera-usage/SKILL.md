---
name: chimera-usage
description: >-
  How to actually USE the Chimera multi-model deliberation gateway (CLI, MCP,
  REST). Entry points, working recipes, common failure modes and their fixes.
  Load this before running any deliberation. Written from the 2026-08-03
  dogfood run — everything here was executed for real. v1.1.0 adds the
  2026-09-16 run-9 lessons: OpenAI SDK compatibility limits, the MCP
  keep-stdin-open harness rule, fresh-clone config gotcha, bunker install.
  v1.2.0 adds the 2026-09-20 run-10 web-UI section (`/web/` recipes, the
  not-live DAG, the reconnect banner, the destructive debug hook).
  v1.3.0 adds the 2026-09-22 run-11 custom-formation section: authoring a
  user formation, `--stage-models` on custom stage ids, the degraded-merge
  observability gap, and the fresh-install quickstart proof on 0.2.7.
  v1.4.0 adds the 2026-09-23 run-12 REAL-BROWSER web-UI section: a
  headless-Chrome CDP recipe for driving the SPA, what live-updates mid-run,
  the auth.lockout of the browser, the green-failed-node DAG, the doubled
  answer bubble, and the "None" degraded turn.
  v1.11.0 adds the 2026-10-09 run-20 CONCURRENCY + FAILURE-RESILIENCE
  section: what the queue does under 4 simultaneous clients, what a dead
  worker looks like on each surface (/v1/deliberate exposes it,
  /v1/chat/completions hides it), the CHIMERA_API_KEY-without-auth
  silent-open trap, and the fresh-install numbers (clone 10s + install 65s).
  v1.5.0 adds the 2026-09-24 run-13 DOCKER deployment section: compose
  build/up/smoke numbers on fresh hardware, the DEEPSEEK_KEY vs
  ${DEEPSEEK_API_KEY} naming split, the fake-key credential probe, the
  release-based image caveat, and the bunker docker-socket recipe.
  v1.6.0 adds the 2026-09-25 run-14 PYPI-WHEEL + INDEPENDENT-MCP section:
  installing from PyPI (no repo) on this box and a bare 3.13 agent, config
  init from the wheel's site-packages template, and a ~60-line raw
  JSON-RPC stdio client that proves MCP interop without npx or the repo's
  own probe.
  v1.7.0 adds the 2026-09-25 run-15 OFFICIAL-OPENAI-SDK section: driving
  the OpenAI-compat drop-in surface the way a migrated OpenAI user would
  (SDK-only scratch venv), the exact error-contract behavior, the two
  silent-contract traps (schema stripping, finish_reason truncation), and
  the fresh-box bootstrap order (auth env + .env auto-load).
  v1.8.0 adds the 2026-09-25 run-16 CUSTOM-OPENAI-COMPATIBLE-PROVIDER
  section: pointing Chimera at your own gateways (base_url + api_key_env +
  REQUIRED catalog entry), per-entry-point field-tested recipes, the
  workers-vs-stages formation trap, and the blocked-models
  stale-credential trap with its verified escape (the state file is
  per-install since CHIMERA-V2-REVIEW-03).
  v1.9.0 adds the 2026-10-01 run-18 section: the scripted multi-turn web
  session recipe is REAL and works with the documented auth header —
  multi-turn memory, per-turn audit, negative contracts all hold; DELETE
  /web/sessions/{id} is live as of 2026-10-09 (204, DF-CHIMERA-V2-69 fixed).
  v1.12.0 adds the 2026-10-12 run-21 SSE-CLIENT section: consuming
  GET /web/sse/{id} live and replay per docs/INTEGRATION.md (event order,
  replay_done marker, ?live=1, ?api_key=), the queue-position header under
  concurrency, re-proof that the DF-71/73/75/76 fixes hold on the deployed
  0.2.7 process, and the variadic-prompt flag-order trap.
  v1.13.0 adds the 2026-10-15 run-23 IDEMPOTENCY + REST CUSTOM-DAG section:
  idempotency_key replay/coalescing/failure-not-cached recipes (and the
  DF-83 first-write-wins wrong-answer trap), the custom-DAG-over-HTTP
  recipe, and the chat-surface idempotency gap (DF-84).
  v1.14.0 adds the 2026-10-20 run-25 MODEL-CATALOG-SOURCE section: pointing
  Chimera at a task-router models.jsonl (env contract + what the logs say),
  and the price-provenance trap — the trace cost of a catalog model can come
  from an unrelated gateway (DF-93), plus the TASK_ROUTER_HOME silent
  fallback (DF-94) and the wheel template still shipping the operator config
  (DF-92).
  v1.15.0 adds the 2026-10-23 run-26 WHICH-BUILD-AM-I-ON section: the three
  builds differ (PyPI 0.2.7 / deployed / checkout), DF-93/94/96/89 are fixed
  at HEAD and verified by execution, the published wheel still leaks the
  operator config (97), the deployment is stale (98), and `[full]` is not a
  test environment (99) — install `[dev]` before running the suite.
  v1.17.0 adds the 2026-11-20 run-31 PROVIDER-RESILIENCE section: the
  aggregator has no fallback provider (one dead key = workers paid and
  discarded, exit 2 after 83-187s, retry 2.3x slower), how to check
  provider health before spending a run, the health-vs-readiness cold-cache
  asymmetry, and why trace token counts are provider-reported and must not
  be billed off.
  v1.18.0 adds the 2026-11-20 run-33 RATE-LIMIT section: one logical call
  costs 3 upstream requests per attempt (inner SDK retries), retry jitter is
  correlated across concurrent callers, a recovered 429 leaves no log line
  and no metric, and a provider's Retry-After overrides retry.base_delay_ms
  with no cap — with the arrival-count method that produced the numbers.
  v1.19.0 adds the 2026-11-20 run-34 WALK-AWAY section: an abandoned
  request keeps the only concurrency slot and keeps buying upstream calls,
  your retry waits behind it (+66% wall), /metrics books it as a delivered
  2xx, and Ctrl-C on the CLI does not end the run — plus the
  queue-position/timing method that produced those numbers.
  v1.20.0 adds the 2026-12-08 run-37 CLI-DEGRADED-CREDENTIALS section:
  what auto-mode does when openrouter/deepseek keys are dead (rc=2, error
  text in the answer field), the dispatch stage is not CLI-overridable
  (--stage-models rejects it) so runs collapse to the generic single-worker
  plan, real model-name forms for --stage-models, and the CLI timing/
  contract numbers (quiet purity, json-on-failure, refusals).
version: 1.20.0
category: software-development
---

# Chimera Usage — Field-Tested Recipes

Chimera = one prompt → dispatcher designs a DAG of scoped LLM worker tasks →
workers run in parallel → aggregator merges with dispatcher-written
instructions → one answer + a full trace (per-stage model/tokens/cost).

## Entry points (fastest → slowest)

| Entry | Command / tool | Verdict (2026-08-20 re-verified) |
|---|---|---|
| **MCP** (for agents) | `chimera_deliberate(prompt=..., formation="auto")` | ✅ best path — full trace, works |
| **CLI** | `chimera run "prompt"` (or `-v` for trace) | ✅ works, boxed trace table |
| **REST** | `POST :8765/v1/deliberate` / `/v1/chat/completions` | ✅ works — live-verified 2026-08-20: `/v1/health` healthy (7/7 providers), `/v1/health/ready` 200, real deliberation answered |
| Web UI | `http://localhost:8765/web/` | ✅ served (HTTP 200); SSE session-based |

## Working recipes

### MCP (agent integration) — the flagship

```python
# auto formation: dispatcher designs the whole deliberation
r = chimera_deliberate(prompt="Compare X and Y for use case Z", formation="auto")
answer = r["answer"]          # merged answer
r["trace"]["total_cost"]      # ~$0.003–0.02 per small run
r["trace"]["source"]          # "auto" = dispatcher designed it; "fallback" = degraded

# custom DAG: you define structure, dispatcher writes the prompts
r = chimera_deliberate(
    prompt="...",
    formation="custom",
    allow_custom_dag=True,
    dag={"stages": [
        {"id": "researcher", "kind": "worker",     "model": "deepseek/deepseek-v4-flash", "depends_on": []},
        {"id": "critic",     "kind": "aggregator", "model": "deepseek/deepseek-v4-flash", "depends_on": ["researcher"]},
        {"id": "final",      "kind": "aggregator", "model": "deepseek/deepseek-v4-flash", "depends_on": ["critic"]},
    ], "edges": [["researcher","critic"], ["critic","final"]]},
)
```

### CLI

```bash
cd <path-to-chimera-v2>   # .env must be here and in the process env
chimera run "Your prompt"
chimera -v run "Your prompt"    # trace table: stage | model | tokens | latency | cost
chimera formations              # simple, debate, audit, speed, spec-writer, auto
chimera serve                   # REST + web UI on :8765
```

### REST (verified working 2026-08-20)

```bash
curl -X POST http://127.0.0.1:8765/v1/deliberate \
  -H 'Content-Type: application/json' \
  -d '{"prompt": "Your prompt", "formation": "auto"}'
# NOTE: body uses "prompt" (string), NOT OpenAI-style "messages" — that 422s.
```

## Pitfalls (all hit for real)

1. **REST creds issue — RESOLVED on this deployment (2026-08-20).** The old
   failure mode was: every request returns HTTP 200 whose content starts
   `[stage aggregator ... unavailable: ... Missing credentials ...]` because
   `serve` didn't load the repo `.env` (the MCP/CLI did). Current deployment
   runs `chimera serve` as a supervised service with full creds —
   `/v1/health` = healthy (7/7 providers), `/v1/health/ready` = ready. If a
   fresh manual `serve` ever shows the symptom again: `set -a; source .env;
   set +a; chimera serve`, then verify `curl /v1/health/ready` == ready.
   (Historical task: dogfood-http-server-no-creds; CH-GAP-037 re-verified)
2. **Failed deliberation → HTTP 502 (RESOLVED 2026-08-23).** The old failure
   mode (HTTP 200 with `[stage ... unavailable` error text as assistant
   content) is gone: `server.py` raises `_NoUsableAnswerError` when
   `result.answer_degraded` and the handler returns 502 with an
   OpenAI-compatible structured error body (both `/v1/deliberate` and
   `/v1/chat/completions`). Re-verified live 2026-08-23: unknown model →
   404 `model_not_found`, unknown formation → 422; no 200-with-bracketed-error
   path remains. (Tasks: dogfood-error-200-as-success, CH-GAP-043)
3. **`/v1/health` lies — RESOLVED 2026-08-23.** The old failure mode (health
   reporting all providers down while real calls succeed) is fixed: probes
   now run real per-provider LLM pings with the same creds/params as the
   engine. Re-verified live 2026-08-23: `/v1/health` = healthy 7/7 with
   per-provider `model_tested` in details. If it reads `degraded`, that is a
   REAL signal now (transient under concurrent probes — re-probe
   sequentially 2-3× before escalating). (Tasks: dogfood-health-lies,
   CH-GAP-043)
4. **`lock_aggregator: true` silently beats request overrides.** Set
   `aggregator_model` in the request and it will be ignored if config locks
   the aggregator. Read chimera.yaml first. (Task: dogfood-lock-aggregator-silent-override)
5. **OpenRouter 404 `No endpoints available matching your guardrail
   restrictions`** = the account's privacy settings block that model; the
   dispatcher may keep picking it. The engine degrades to a partial merge —
   usable but check `trace` for dropped workers. (Task: dogfood-model-guardrail-404)
6. **`source=fallback`** in the trace means the dispatcher's DAG was
   malformed (e.g. missing the aggregator stage) and a single-worker preset
   was used instead. Retry; usually dispatches cleanly. (Task: dogfood-dispatcher-malformed-dag-fallback)
7. **First CLI call is slow** (~30–60s): it refreshes the provider catalog
   (models.dev unioned with the task-router registry — ~5.5k model entries,
   5537 measured 2026-10-19) and warms the LiteLLM import. The entry count is
   dynamic: it grows as providers publish models, so treat 5.5k as
   approximate. Later calls hit the cache (~2–20s).
8. **Cost floor ~$0.003** — the dispatcher call carries the full model catalog
   in context (~17k input tokens). Per-run totals: $0.003–0.02 for small prompts.

## The "right way" patterns

- Always read `trace.source` and `trace.workers` before trusting an answer.
- For agent use, prefer MCP over REST (MCP handles creds/contract details for you).
- For deterministic pipelines, use custom DAGs + `formation="custom"` and pin
  models you know the account can reach.
- Keep prompts small unless you need the multi-model depth — each worker call
  costs money and the dispatcher always pays the catalog-token tax.

---

## Update 2026-08-13 (second dogfood run) — what changed

The engine-level P0s from run 1 are FIXED in current code (verified by real
use): `/v1/health` reports honestly (real probe calls, `healthy` with 12/12
providers), `/health` alias works, `/v1/deliberate` returns proper 400s, full
suite 648 passed / 62 skipped in 17.5s. **But three NEW traps, all hit for
real:**

### New pitfalls (2026-08-13)

9. **Port squatting on :8765 — RESOLVED.** A stale root-owned `chimera serve`
   (PID 21212, started Aug 2, pre-fix code) used to squat :8765 on this
   machine: `chimera serve` → "address already in use"; every curl on :8765
   returned HTTP 200 whose content starts `[stage aggregator ... unavailable:
   ... Missing credentials ...]`. That zombie was killed and the port is now
   owned by the supervised service (verified healthy 2026-08-20). Keep the
   habit anyway: `ss -tlnp | grep 8765` + `ps -o lstart -p <pid>` before
   trusting the port; test on `--port 8790`+ if a stranger owns it.
   (Task CH-GAP-025; CH-GAP-037 re-verified)
10. **Bare `pip install chimera-deliberation` then the README Python snippet
    crashes**: `from chimera import Engine` → `ModuleNotFoundError: fastapi`
    (web routes imported unconditionally). Must install `[full]`. (Task
    CH-GAP-026)
11. **`/v1/chat/completions` silently substitutes models — RESOLVED
    2026-08-23.** Unknown `model` → HTTP 404 `model_not_found` with a
    structured OpenAI-style error (re-verified live 2026-08-23); no silent
    substitution remains. (Task CH-GAP-027)
12. **Use `chimera-mcp` (standalone), NOT `chimera mcp` — FIXED in HEAD
    (2026-08-23).** The subcommand crashed with `FileNotFoundError: 'mcp'`
    (argv bug, CH-GAP-028); the handshake now works via `chimera mcp` too —
    the standalone entry point remains preferred for agent use. (Task
    CH-GAP-028)
13. **Custom DAGs go to `/v1/chat/completions` with `model:"custom"`** —
    `/v1/deliberate` rejects `formation:"custom"` with a bare 422. (Task
    CH-GAP-029)
14. **`result.trace` is a pydantic `DeliberationTrace`** — use
    `model_dump()`, not dict access.

### Updated "right way" patterns

- Server: verify port ownership first; the supervised deployment on :8765 is
  healthy (7/7 providers, live-verified 2026-08-20).
- Library consumers: always `pip install "chimera-deliberation[full]"`.
- Agent integration: MCP still best (standalone `chimera-mcp`).
- Check `trace.source` and per-stage entries; `source=auto` = dispatcher
  designed the DAG.

---

## Update 2026-08-23 (third dogfood run) — what changed

Re-ran everything for real against HEAD wheel (486a409) + live :8765.

### New pitfalls (all hit for real)

15. **The live :8765 service runs STALE code.** systemd `chimera.service` has
    been up since 2026-08-14 14:53; every fix merged after that (stream 400,
    max_tokens, port default) is NOT in the running process. Live symptoms on
    :8765: `stream:true` → 200 non-stream full completion; `max_tokens:1` →
    3548-token essay. HEAD code behaves correctly — the deployed process
    doesn't. **Always check `systemctl show chimera -p ActiveEnterTimestamp`
    before trusting live behavior; restart the unit to get HEAD.** (Task
    CH-GAP-039)
16. **PyPI 0.2.0 (Jul 19) is the July product.** `pip install
    chimera-deliberation` → `from chimera import Engine` →
    `ModuleNotFoundError: fastapi` (CH-GAP-026 fix never shipped). Install
    from a HEAD-built wheel or wait for 0.2.1. (Task CH-GAP-040)
17. **Bare install's console scripts crash**: `chimera --help` after bare
    install → `ModuleNotFoundError: rich` (click/rich/mcp are extras-only but
    the entry points ship in the base package). Always install `[full]`.
    (Task CH-GAP-041)
18. **README.md ends with a literal `# test comment`** — ignore it; it's a
    leftover artifact. (Task CH-GAP-042)

### Stale pitfalls from earlier runs — re-verified 2026-08-23 (CH-GAP-043)

- Pitfall #2 ("failed deliberation returns HTTP 200 with error text") —
  **RESOLVED**: 502 structured error now (verified above).
- Pitfall #3 ("/v1/health lies") — **RESOLVED**: health honest 7/7 with
  per-provider `model_tested` (verified above).
- Pitfall #12 ("use `chimera-mcp`, NOT `chimera mcp`") — **FIXED in HEAD**:
  `chimera mcp` handshake verified working 2026-08-23 (CH-GAP-028).
- Pitfall #11 (silent model substitution) — **RESOLVED**: 404
  `model_not_found` live-verified 2026-08-23 (CH-GAP-027).
- Pitfall #6 (`source=fallback`): observed on 1 of 2 auto runs 2026-08-23 —
  still true; more common than "rare"; retry once (Task CH-GAP-044).
- Pitfall #5 (OpenRouter guardrail 404): not re-hit 2026-08-23, but it is an
  account-setting failure mode, not a code bug — keep as-is (Task
  dogfood-model-guardrail-404).
- Pitfall #9 (port squatting): supervised service owns :8765, unit active —
  habit (ss/ps check) still recommended (CH-GAP-025/037).
- Pitfall #10 (bare install fastapi crash): FIXED at HEAD (CH-GAP-026 lazy
  import) but STILL TRUE for PyPI 0.2.0 (Jul 19) — install from a HEAD-built
  wheel until 0.2.1 publishes (Task CH-GAP-040).
- Pitfall #13 (custom DAGs only via `/v1/chat/completions` model:"custom"):
  still true 2026-08-23 — deliberate rejects formation custom with 422
  (live-verified; CH-GAP-029).
- Pitfall #14 (`result.trace` is a pydantic `DeliberationTrace`): still true
  2026-08-23 — use `model_dump()`, not dict access.

### Verified-still-true (2026-08-23)

- Pitfalls #1 (creds — the supervised service has full creds; 7/7 healthy),
  #4 (lock_aggregator), #7 (first call slow), #8 (cost floor ~$0.003).
- Custom DAG via library: `engine.deliberate(prompt, formation="custom",
  dag=..., allow_custom_dag=True)` works and returns excellent results —
  but a 3-stage sequential DAG took **4m15s** wall. Budget minutes.

---

## Update 2026-09-04 (runs A + B) — MCP BROKEN, then FIXED at HEAD; REST remains a verified path

Re-verified everything live against the deployed :8765 (b087769) and a fresh
HEAD 0.2.3 wheel install. The entry-point verdict table above is STALE:

| Entry | Status 2026-09-04 | Evidence |
|---|---|---|
| **REST :8765** | ✅ **USE THIS** | stream:true→400, max_tokens:1→honored, unknown model→404, real deliberation 200 "Paris" 18.6s, health 7/7 |
| Web UI /docs | ✅ works | HTTP 200 both |
| CLI (HEAD wheel) | ✅ works, noisy | answer + loguru logs interleave on stdout; no --quiet |
| CLI (PyPI 0.2.1) | ❌ dead-end | no chimera.yaml.example in wheel + no `config init` |
| **MCP** | ✅ **FIXED at HEAD** (DF-CHIMERA-0906-2) | stdout is pure JSON-RPC again — initialize is line 1, no structlog/SDK lines; both `chimera-mcp` and `chimera mcp` verified via scripts/probe_mcp_stdio.py (NON_JSON_RPC_STDOUT_LINES=0); regression test tests/test_mcp_stdio_purity.py |
| PyPI 0.2.1 quickstart | ❌ dead-end | README `cp chimera.yaml.example` impossible; fixes unreleased (0.2.3 local only) |

### New pitfalls (2026-09-04)

19. **chimera-mcp stdout pollution — RESOLVED at HEAD (DF-CHIMERA-0906-2).**
    Root cause: provider auto-discovery logs (`provider_cache_hit` /
    `provider_discovery_done`) fire inside `load_config()`/`_apply_env_overrides`
    BEFORE `configure_logging()` runs, so structlog's unconfigured default
    wrote ConsoleRenderer lines to stdout (initialize shifted to line 3).
    Structural fix: the MCP path forces EVERY log sink to stderr before
    `load_config` (`observability.configure_logging(force_stderr=True)` +
    `mcp/server.py`), overriding even a config that asks for
    `use_stdout: true` — not a chimera.yaml flip. Regression gate:
    `tests/test_mcp_stdio_purity.py` (spawns both real entry points;
    fails on pre-fix code). Agents may resume MCP as the flagship path;
    REST `POST /v1/chat/completions` remains a verified alternative.
20. **PyPI lags HEAD by weeks — the fixes you read about may not be
    published.** PyPI latest 0.2.1 (Aug 23) still dead-ends the README
    quickstart; the repair (wheel ships example + `config init`) exists in
    HEAD 0.2.3 but is unreleased. Build/install from a HEAD wheel:
    `pip wheel --no-deps -w dist . && pip install dist/*.whl`.
21. **Auto formation picks models your key cannot reach — RESOLVED at HEAD
    (DF-CHIMERA-0906-3).** Default `auto` formation now restricts the
    dispatcher catalog AND the executed worker stages to models whose
    provider has resolved credentials (`auto_formation.restrict_to_credentialed_providers: true`
    by default), so a DEEPSEEK_API_KEY-only install designs DeepSeek-only
    formations. Named presets/custom DAGs and explicit request overrides
    (`allowed_models`/`worker_model`/`stage_models`) are unaffected. Set the
    flag to `false` (or `CHIMERA_AUTO_ALLOW_ALL_CATALOG=true`) to opt back
    into the full enabled catalog. On older builds the symptom is
    `model_blocked_guardrail` → 300s cooldown → `aggregator_partial_inputs`;
    the workaround there is pinning `worker_model`/`stage_models`.
22. **Check deploy parity before trusting live behavior.** `/health` exposes
    the running commit; compare with `git rev-parse --short HEAD`. Found
    30 commits behind on 2026-09-04 (third recurrence; delta was
    CLI/packaging-only that time, REST contract was correct — but you must
    check, not assume). Restart `chimera.service` to load HEAD.
23. **The supervised :8765 REST surface remains a verified alternative** —
    every OpenAI-compat contract behavior re-verified live 2026-09-04
    (stream 400, max_tokens honored, unknown-model 404, honest health).
    With DF-CHIMERA-0906-2 fixed, MCP is the flagship again for agents;
    REST stays verified for deployments that prefer HTTP.

## Update 2026-09-11 (7th run) — MCP flagship CONFIRMED by a real external client; PyPI quickstart fixed IN THE WHEEL; wheel-MCP caveat

Re-verified every entry point live (deployed :8765 = e4c7a30, 7/7 providers
healthy; repo HEAD 3b6ae77). The entry-point verdict table as of this run:

| Entry | Status 2026-09-11 | Evidence |
|---|---|---|
| **MCP (HEAD venv / `bin/chimera-mcp-hermes`)** | ✅ **FLAGSHIP — works from a real third-party client** | Hermes' own MCP client ran `chimera_deliberate` end-to-end: correct 3-sentence merged answer, 2× v4-pro workers + v4-flash aggregator, 66.1s, $0.0162, `worker_failures: []`; raw stdio probe = 3 stdout lines, 0 pollution |
| CLI (HEAD venv) | ✅ works, CLEAN stdout | stdout = answer box only (0 non-box lines), 18 log lines on stderr; `chimera models` legible (model/provider/tier); `test_mcp.py` 13/13 |
| REST :8765 | ✅ works | stream:true→400 `stream_not_supported`; unknown model→404; `model:"auto"`→200 "42" in 14.2s |
| PyPI 0.2.3 quickstart | ✅ **FIXED IN THE PUBLISHED WHEEL** | fresh venv: install 95s → `chimera --help` → `config init` → `chimera run` → "Paris" in 14s |
| **MCP (PyPI 0.2.3 wheel)** | ❌ **STILL POLLUTED — do not use the wheel's chimera-mcp** | raw probe: handshake clean (lines 1-2), but the real tools/call response is line 11 buried under 8 LiteLLM INFO lines on stdout. Pollution is LAZY — handshake-only smoke tests give a false green. Fix 27f0b35 (09-10) postdates the 09-08 release → use repo venv MCP until 0.2.4 publishes (DF-CHIMERA-0911-1) |

### New pitfalls (2026-09-11)

24. **The published wheel can be days behind the fix you read about —
    probe the wheel, not the checkout.** 0.2.3 shipped 09-08; the MCP
    stdout fix landed 09-10. `scripts/probe_mcp_stdio.py` already does
    real-call depth (tools/call, not just initialize) and exits non-zero
    on any non-JSON-RPC stdout line — run it against a fresh
    `pip install chimera-deliberation` venv when judging what users
    actually get. Release-canary task: DF-CHIMERA-0911-2.
25. **`model` on /v1/chat/completions takes FORMATION names, not model
    IDs.** POSTing `model:"deepseek/deepseek-v4-flash"` (a valid
    GET /v1/models key) 404s with `model_not_found` — the natural
    OpenAI-drop-in reflex dead-ends (DF-CHIMERA-0911-3). To force models,
    use `worker_model` / `stage_models` / `allowed_models` (docs/OPENAI_API.md).
26. **bunker-las-03 agent transports are down (:22 banner timeout AND
    gRPC :10001 dial timeout) while bunkerd :19090 responds** — the
    ephemeral-install leg stays SKIPPED (7th run; new signature narrows it
    to firewall/ACL, not bunkerd health; DF-CHIMERA-0911-4). Local
    fresh-venv install batteries stand in.

### Verified-still-true (2026-09-11)

- The dispatcher's per-worker prompt specialization is real value: for the
  DuckDB-vs-SQLite question it wrote an engine-level brief and a
  decision-criteria brief plus "exactly 3 sentences" merge instructions —
  and the merged answer complied, first try, no worker failures.
- Cost envelope for small deliberations: $0.003–0.02 (this run: $0.0162
  for a 2-worker auto/simple formation; $0.016 total_tokens ≈ 26.8k).
- `bin/chimera-mcp-hermes` wrapper (repo-root-resolving, explicit config)
  is the durable way to wire agents to the repo venv MCP server.

### Run-9 lessons (2026-09-16, field-tested on the PUBLISHED wheel + fresh clone)

27. **Use the official OpenAI SDK, not curl, when testing "OpenAI-compatible"
    claims.** `client.models.list()` now works: GET /v1/models serves the
    OpenAI `ListModelsResponse` envelope (`object`/`data`) with the legacy
    keyed map kept, additively, under `catalog` (INT-API-004, fixing
    DF-CHIMERA-0916B-2; before it the bare map made `page.data` None →
    TypeError: NoneType has no len). chat.completions itself works through
    the SDK (model="simple" → "Paris" in 27s).
28. **MCP probes MUST keep stdin open until the response lands.** A
    printf-pipe closes stdin after the request; the server hits EOF and
    exits BEFORE a long deliberation responds, so naive probes report a
    truncated session (looks like a broken server — it isn't). Driver
    pattern: Popen + background feed thread + readline loop until the
    request id answers; see docs/dogfood/2026-09-16-runB-integration.md.
29. **Fresh git clone ships the live chimera.yaml** — `chimera config init`
    refuses ("already exists. Use --force"). On a repo clone just use the
    shipped config (keys are ${VAR} refs); `config init` is for pip/wheel
    installs only. Rename tracked → gitignored is pending (DF-CHIMERA-0916B-4).
30. **Publish-vs-HEAD gap is a LIVE class again**: `chimera --version`
    documented in README works at HEAD (d6f144c) but not on the 0.2.5 wheel
    (shipped 09-12, flag added 09-14). Before trusting any README quickstart
    line against a release, check the flag exists in the PUBLISHED version.
31. **Fresh-box install is PROVEN (run 9)**: clone → venv → `pip install -e
    ".[full]"` = 68s, shipped config + one env var → real answer in 11s on
    a bare Debian box (las-bunker-03, agent destroyed after). The 7-run
    bunker SKIPPED streak was infra, not the project.

## Update 2026-09-20 (run 10) — the WEB UI: how to drive `/web/` and what not to trust

Run 10 was the first dogfood of the browser surface. The engine, CLI, REST, MCP
and the fresh install all still behave as the sections above describe. This
section adds only what a user of `/web/` needs.

### Driving it

```bash
chimera serve --host 127.0.0.1 --port 8765     # REST + SPA on one process
# open http://localhost:8765/web/  (form picker, prompt box, LIVE DAG panel)
```

The whole SPA is one file (`src/chimera/web/static/index.html`, inline JS) served
from the same app. If `/web/` answers 404 with "Static files not found", the
`[web]` extra is not installed — `pip install chimera-deliberation[full]`.

Scripted path (no browser) — session, then chat, both plain JSON:

```bash
SID=$(curl -s -X POST localhost:8765/web/sessions | sed 's/.*"session_id":"//;s/".*//')
curl -s -X POST "localhost:8765/web/sessions/$SID/chat" \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"Compare React and Vue","formation":"simple"}'
# -> {answer, trace, turn_number, mermaid}   (the mermaid string IS the DAG)
curl -s "localhost:8765/web/sessions/$SID"    # turn history + per-turn tokens/cost
```

Known-good keyboard-free recipe for a multi-turn session: reuse the same `SID`
for every `POST /chat`; past turns are injected into the dispatcher's prompt as
history. Verified live: turn 2 answered "distributed monolith" purely from turn
1's context. Session ids survive a browser reload (stored in `localStorage`).

### What works (verified 2026-09-20)

- Session creation, multi-turn memory, per-turn history with tokens + cost.
- The DAG **after** a run: correct mermaid with per-node model / tokens / latency.
- **Clicking a DAG node** opens a detail modal (kind, model, latency, input/output
  tokens, and the stage's output text). This is the nicest part of the UI.
- Node-click handlers only bind on nodes of `.mermaid svg` inside the rendered
  panel; if a click does nothing, the node was from a stale/duplicated SVG — one
  run leaves **two** SVG copies in the DOM (16 `g.node` for 8 real stages).

### What not to trust

- **The DAG is NOT live** (board `DF-CHIMERA-V2-18`). All three SSE broadcasts
  fire after `engine.deliberate()` returns, so the panel shows the placeholder
  for the whole run (measured 53 s of silence, then both trailing frames in the
  same millisecond as the HTTP response). Nothing is wrong with your prompt or
  your browser — the UI simply has no mid-run events. Wait for the answer.
- **`⏳ SSE reconnecting…` is normal on a session with turns**
  (`DF-CHIMERA-V2-19`). Sessions whose newest turn is older than 30 s get their
  SSE stream closed instantly with zero bytes, and the SPA retries every 3 s
  forever. It is a false alarm, not a degraded connection.
- **`POST /web/debug/reset` is a destructive test hook** (`DF-CHIMERA-V2-20`).
  Never call it on a server anyone is using: it rebinds the global session
  manager and wipes every live session. docs/SECURITY.md describes it as
  requiring the API key; on a default (`auth.enabled: false`) host it needs
  nothing.
- **`POST /web/sessions/{id}/chat` skips the REST queue/rate limiter**
  (`DF-CHIMERA-V2-22`), so browser sessions are not covered by
  `max_concurrent` / `max_queue_depth`.
- The DAG renderer is loaded from `cdn.jsdelivr.net` at page load
  (`DF-CHIMERA-V2-21`) — on a host with no egress the DAG panel stays blank and
  reports nothing.

### Smoke test for this surface (30 s, no browser)

```bash
curl -s localhost:8765/health                       # expect {"status":"alive","commit":"<HEAD>"}
curl -s -o /dev/null -w '%{http_code}\n' localhost:8765/web/     # expect 200
SID=$(curl -s -X POST localhost:8765/web/sessions | sed 's/.*"session_id":"//;s/".*//')
curl -s -X POST "localhost:8765/web/sessions/$SID/chat" -H 'Content-Type: application/json' \
  -d '{"prompt":"Reply with exactly: PONG","formation":"simple"}' | head -c 120
```
A 200 with an answer means the surface runs; it does **not** mean the DAG is
live — that needs the event stream timestamps, which is the run-10 finding.

## Update 2026-09-22 (run 11) — custom formations: author your own multi-stage DAG

The surface runs 1–10 never touched: a user-defined formation. Everything below
was executed for real against 0.2.7 @ faf78b4 (CLI, REST on a scratch port, and
a fresh bunker install).

### The recipe that works (custom formation)

```yaml
# chimera-user.yaml (scratch; point at it with --config or CHIMERA_CONFIG)
defaults:
  dispatcher: deepseek/deepseek-v4-flash
  default_worker: deepseek/deepseek-v4-pro
  default_aggregator: deepseek/deepseek-v4-flash
  lock_aggregator: true          # stops the dispatcher from re-picking your models
formations:
  code-review:
    dag:
      stages:
        - {id: security,    kind: worker, model: deepseek/deepseek-v4-flash, depends_on: []}
        - {id: performance, kind: worker, model: deepseek/deepseek-v4-flash, depends_on: []}
        - {id: verdict,     kind: merge,  model: deepseek/deepseek-v4-flash, depends_on: [security, performance]}
      edges: [[security, verdict], [performance, verdict]]
```

```bash
chimera --config chimera-user.yaml formations          # verify it loads (0.25s)
chimera --config chimera-user.yaml --formation code-review --json run "Review: ..."
# verify which stage ran on which model:
chimera --config ... --formation code-review --json run "..." | jq '.trace.stages'
```

Measured: 2 reviewers + merge = 86.9s cold / 31.9s warm (deepseek flash);
REST `POST /v1/deliberate {formation:"code-review"}` = 18.4s, 0 failures.
Output quality on a seeded-bug snippet was genuinely good (11 graded findings,
prioritized, plus a rewritten fixed function; the merge synthesized rather
than concatenated).

### New pitfalls (2026-09-22, all hit for real)

- **The default run path wants an `auto` formation your config may not define.**
  A minimal config with only your own formation: `chimera run "..."` →
  `error: Unknown formation: auto` exit 2. Always pass `--formation <name>` in
  scratch configs (or add `auto: {mode: auto}`). CONFIG.md's custom-formation
  example omits `auto` — copying it verbatim reproduces the exit 2.
  [DF-CHIMERA-V2-33]
- **`--stage-models` keys are matched against stage ids silently.** A typo'd
  id (`nosuchstage`) is dropped without warning, error, or exit-code change —
  the override just does not apply. After any override, check
  `.trace.stages[].model` to confirm it landed. [DF-CHIMERA-V2-32]
- **Degraded merges look like healthy answers.** If a worker stage times out
  (default 120s per stage), the merge proceeds on partial inputs, RC=0, and
  the only signals are JSON structlog lines on stderr (`engine_stage_timeout`,
  `aggregator_partial_inputs`) plus `worker_failures` in the `--json` trace —
  NOT the plain `warning:` lines USAGE.md's table promises. For pipelines
  where a half-reviewed answer is dangerous, parse `worker_failures` or gate
  on it. [DF-CHIMERA-V2-34]
- **Per-stage timeout knob:** `timeout.per_stage_s` in chimera.yaml (request
  header `X-Chimera-Timeout` overrides; engine falls back to 120.0). Not
  mentioned in CONFIG.md's formation/model sections — if your fan-out models
  are slow, raise it there. [DF-CHIMERA-V2-34 detail]
- **Category weights are percent (0–100), not fractions.** The CONFIG.md
  example itself writes 0.90 and triggers `category_scale_normalized`
  (×100 rescale) warnings on every load. Write 90. [DF-CHIMERA-V2-35]

### Verified-still-true (2026-09-22)

- Fresh-install quickstart on a bare Debian bunker: venv +
  `pip install chimera-deliberation[full]` = 54s → `config init` works from
  the PACKAGED example (run-9's already-exists trap is gone on 0.2.7) →
  first answer with only DEEPSEEK_API_KEY in 30s. [DF-CHIMERA-V2-36]
- PyPI 0.2.7 == repo version == live :8765 server commit (`/health` carries
  the running git commit; it matched checkout HEAD faf78b4).
- Custom formations serve over REST unchanged (`/v1/formations`,
  `/v1/deliberate`) when the server is started with the same scratch config.
- Inline `--dag '{"stages":[...],"edges":[...]}' --allow-custom-dag` works
  exactly as USAGE.md documents (40.2s, 2 stages, $0.005). Trace labels the
  formation `auto` — cosmetic.

## Update 2026-09-24 (run 13) — the DOCKER deployment path

**Proven end-to-end on a fresh bunker box (bare Debian user, agent 5d1b8e8e,
destroyed):** clone public repo (4s) → `docker compose build` (106s) →
`DEEPSEEK_KEY=<key> docker compose up -d` (<1s, container healthy) →
POST /v1/deliberate simple → `"Paris"` with full trace (34s cold / 32s, 30s
warm). `docker run --rm <image> --version` → `chimera 0.2.7`. No sudo, no
compose-plugin install, no toolchain prep needed — compose v5.5 is already on
bunker agents.

Recipes:

```bash
docker compose build                        # image: pip install chimera-deliberation[full]>=0.2.0
DEEPSEEK_KEY=sk-... docker compose up -d    # env keys only, no YAML edit needed
curl localhost:8765/v1/health               # degraded + per-provider classes until keys are set
curl -o /dev/null -w '%{http_code}' localhost:8765/web/   # 200
```

Pitfalls (all hit for real):

1. **The image is release-based**: it installs the latest *PyPI wheel*
   (0.2.7), not your checkout. Repo fixes reach the container only after the
   next release. Debug the release chain first when "the fix isn't in the
   container".
2. **Key-name split**: Dockerfile/compose docs say `DEEPSEEK_KEY`; the shipped
   `chimera.yaml.docker` template expands `${DEEPSEEK_API_KEY}`. Both names
   currently work (`config._apply_env_overrides` maps both), but the docker
   leg should pin the short Docker-friendly name the docs use.
3. **Credential-path probe without a secret**: put an obviously-fake key in
   `DEEPSEEK_KEY` and re-up. /v1/health flips the provider from
   `missing-credentials` to `auth: ... api key ****-x is invalid` — a real
   provider round-trip proving the env var reached the engine.
4. **`commit: "unknown"` in /health inside a container** is expected (wheel
   install has no git metadata); the container still reports model/provider
   counts and works.
5. **Sessions wipe on container restart** — in-memory by design; the compose
   `restart: unless-stopped` policy is for crashes, not data.
6. **Bunker docker socket**: `/run/bunker/<agent>/docker.sock`, not
   `/run/user/<uid>/docker.sock`; use `docker -H <socket>` (a DOCKER_HOST env
   export may trip control-host gates) — compose works as-is against it.

## Update 2026-09-25 (run 14) — the PYPI WHEEL and an INDEPENDENT MCP client

Runs 1-13 always ran chimera from a repo checkout or a compose image. Two
surfaces were never touched: the wheel a `pip install
chimera-deliberation[full]` user actually runs, and the MCP server driven by
a client that is not this repo's probe.

PyPI-wheel install (proven twice, including a bare Debian 3.13.5 agent):

```bash
python3 -m venv venv && venv/bin/pip install 'chimera-deliberation[full]'
chimera config init        # template found INSIDE site-packages — no repo needed
chimera --quiet "…"        # real merged answer; python -m chimera also works
```

- Numbers: 36s install + 29s first answer (py3.11, warm box); 266s install +
  18s answer (bare 3.13 agent). Warm CLI ≈11s, wall == trace duration_ms
  (model-bound, zero client overhead).
- Tooling traps (mine, not the product's): `uv venv` ships no pip — use
  `python3 -m venv`; `uv` defaults to the NEWEST CPython — pass
  `--python 3.11`.

Independent MCP client (no npx, no repo code): ~60 lines of stdio JSON-RPC —

```python
p = subprocess.Popen(["chimera-mcp"], stdin=PIPE, stdout=PIPE, text=True)
send {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{...}}}
send {"jsonrpc":"2.0","method":"notifications/initialized"}          # notification, no id
send {"jsonrpc":"2.0","id":2,"method":"tools/list"}                  # 3 tools
send {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"chimera_deliberate","arguments":{"prompt":"..."}}}
```

- initialize 0.5s; tools `chimera_deliberate` (prompt required;
  formation/stage_models/dag optional), `chimera_formations`,
  `chimera_models`; full trace comes back inside the content text.
- Full client: `docs/dogfood/2026-09-25-integration.md` (run 14). Works
  identically local and on a fresh agent — interop is not machine-specific.
- The repo's `scripts/mcp-liveness-check.sh` needs npx and cannot run on
  wheel-only machines (DF-CHIMERA-V2-52); use the raw client instead.

## Update 2026-09-25 (run 15) — the OFFICIAL OpenAI SDK against the compat surface

A consumer with only `pip install openai` (v3.19.2 tested) can use Chimera
as an OpenAI replacement. Proven end to end; the traps below are the ones
the docs describe but the response cannot show.

**The working recipe (SDK-only, no chimera imports):**

```python
import os
from openai import OpenAI
c = OpenAI(base_url="http://127.0.0.1:8765/v1",
           api_key=os.environ["CHIMERA_API_KEY"], max_retries=0)
r = c.chat.completions.create(model="auto",            # formation, NOT a model id
                              messages=[{"role": "user", "content": "..."}])
answer = r.choices[0].message.content
```

- `client.models.list()` returns 42 typed model objects. Formations are
  learned from `GET /v1/formations` (open endpoint) or the teaching 404.
- Multi-turn history works (memory probe answered "Paris" correctly).
- Documented no-ops never error: `temperature`, `top_p`, `n` (always 1
  choice back), `max_completion_tokens` alias accepted.
- Error contracts, verified 5/5 against docs/OPENAI_API.md:
  `stream:true` → 400 `stream_not_supported` naming the param;
  model-id-as-formation → 404 with a message pointing at formations;
  wrong key → 401; empty `model` / empty `messages` → 422 FastAPI detail.
- Set `max_retries=0` (or a big timeout) for long formations: a full-file
  `auto` review ran 266-292s. All latency is model-bound.

**Trap 1 — structured output can be silently unvalidated (DF-CHIMERA-V2-53).**
If the resolved aggregator is deepseek (the default), `response_format`
json_schema is REMOVED before the call. The docs' capability table is
accurate — but the response gives no signal: you get 200, JSON-shaped
text, and your enum/`required` guarantees are gone. Detect it client-side
by sending a canary (`const` field) and checking it survives; or pin a
schema-capable aggregator (`aggregator_model`).

**Trap 2 — small `max_tokens` returns garbage marked `stop`
(DF-CHIMERA-V2-54/55).** The cap IS honored per stage (CH-GAP-031), but
truncation never surfaces as `finish_reason:"length"` in the compat
response: with caps ≈25-60 the final answer is the aggregator's truncated
reasoning ("We need answer user...") with `finish_reason:"stop"`. Keep
caps generous (500+) or treat tiny caps as unsupported.

**Trap 3 — request-shape split.** `POST /v1/chat/completions` takes OpenAI
`messages`; `POST /v1/deliberate` takes `prompt`. Mixing them 422s with a
schema dump that names the right field.

**Fresh-box bootstrap order (proven on a bare Debian agent, install 71s):**
1. `pip install "chimera-deliberation[full]"` → 2. `chimera config init`
(wheel template) → 3. **export CHIMERA_API_KEY before `chimera serve`** if
your config has `auth.mode: env` — otherwise the server starts "alive" and
401s everything with no hint why (DF-CHIMERA-V2-56) → 4. put provider keys
in a `.env` NEXT TO `chimera.yaml` (auto-loaded; `DEEPSEEK_API_KEY`
minimum) → 5. verify with the repo's `smoke_live.py --api-key ...`.

## Update 2026-09-25 (run 16) — CUSTOM OPENAI-COMPATIBLE PROVIDERS: point Chimera at your own gateways

Any non-first-party provider is a `base_url` + `api_key_env` pair. The seam
was driven for real against a local Hermes gateway (:8642) and a fleet
9router (:20128) through all four entry points — everything below was
executed, not read.

**Config recipe (field-tested):**

```yaml
defaults:                       # point defaults AT custom models if your
  dispatcher: hermes/glm-5.3-flash        # first-party key is ever blocked
  default_worker: router9/ds/deepseek-v4-flash
  default_aggregator: hermes/glm-5.3-flash
formations:
  simple: {workers: 2}          # workers: — NOT stages: (see trap 2)
providers:
  hermes:  {base_url: http://127.0.0.1:8642/v1, api_key_env: API_SERVER_KEY}
  router9: {base_url: http://myhost:20128/v1, api_key_env: ROUTER9_API_KEY}
models:                         # the catalog entry is REQUIRED (trap 1)
  hermes/glm-5.3-flash: {provider: hermes, cost_tier: budget}
  router9/ds/deepseek-v4-flash: {provider: router9, cost_tier: budget}
```

**What works (measured):**

- Live REST: `POST /v1/chat/completions` with
  `"model":"simple","worker_model":"router9/ds/deepseek-v4-flash"` →
  correct merged answer, 10.9s, finish stop.
- CLI: `chimera --formation simple --stage-models
  '{"worker_1":"router9/ds/…","worker_2":"hermes/…"}'` → 3 stages, 0
  failures, $0.02, 14.6s cold / 25.6–31.1s warm (model-bound).
- Client DAG: `--allow-custom-dag --dag '{...}'` with EVERY stage on custom
  providers → 61.0s sequential (custom DAGs are dependency-ordered, not
  parallel), correct structured answer, source=custom.
- `/v1/deliberate` with `stage_models` → 9.5s. Takes `prompt`, not
  `messages` (chat/completions takes `messages`).
- Malformed upstreams: a gateway that streams SSE when `stream` is unset is
  consumed cleanly; a body with a trailing `data: [DONE]` after non-stream
  JSON parses (lenient client). Both quirks exist on 9router lanes today.

**Traps (all hit for real):**

1. **The `models.<id>` catalog entry is REQUIRED for dispatch.** A
   custom-provider model the gateway actually serves still gets
   `400 Unknown model/formation: worker_model references unknown model …`
   if you did not declare it. Dispatch validates against your catalog, not
   the gateway's `/v1/models`. One leading `<provider>/` segment is
   stripped at call time; deeper slashes are kept (`router9/ds/x` →
   upstream `ds/x`).
2. **Formation scalar is `workers:`.** Writing `stages: 2` is accepted
   silently and the preset degrades to an auto-mode preset; the later
   failure says "Cannot build a structural DAG from an auto preset" —
   nothing names the real typo (DF-CHIMERA-V2-59).
3. **Blocked-models state is per-install since CHIMERA-V2-REVIEW-03: a
   checkout keeps its own `.chimera/blocked-models.json` (gitignored), so a
   fresh clone no longer inherits the host's stale blocks.** Two residues of
   the old machine-scoped era remain: (a) a block recorded while NO key was
   set still never self-clears (7-day TTL; `credential_fingerprints` carries
   only the `no-credential` marker so the "self-clears when the key changes"
   remedy has nothing to compare — DF-CHIMERA-V2-58); (b) the legacy
   `~/.chimera/blocked-models.json` is still read when running OUTSIDE any
   checkout (with a UserWarning) and is no longer read from inside one.
   Verified escape for a wedged block: delete the state file `chimera
   models` names (it regenerates; blocks only ever suppress model
   selection) — or route everything through custom-provider defaults as in
   the recipe above.
4. **`${VAR}` substitution in chimera.yaml resolves to the EMPTY string
   when the var is unset** (config still loads; every call to that provider
   fails auth). Resolution order: process env → repo `.env` next to
   chimera.yaml → `~/.hermes/.env`. Export before running.
5. `/v1/deliberate` → `prompt`; `/v1/chat/completions` → `messages`.
   Mixing them is the classic cross-endpoint 422.

## Run-18 (2026-10-01): scripted multi-turn web sessions — WORKS

The web surface run 17 called blocked works with the documented auth header
(USAGE.md "Scripted path"): `SID=$(curl -s -X POST localhost:8765/web/sessions -H
"Authorization: Bearer $KEY" | sed ...)`, then POST `/web/sessions/$SID/chat`
(prompt field) per turn. Verified for real: multi-turn memory holds across 3
turns (turn 2 recalled the turn-1 topic unprompted; turn 3 fused both);
GET /web/sessions/$SID returns the full per-turn audit (models, tokens, cost);
no key 401 / bad key 401 / unknown formation 422 / unknown session 404.

- **Session DELETE is LIVE (verified 2026-10-09, DF-CHIMERA-V2-69 fixed;
  correction row DF-CHIMERA-V2-74):** `DELETE /web/sessions/{id}` → 204,
  subsequent `GET` → 404. (Run 18 saw 405 — deployed code has since wired
  `SessionManager.delete()`.) The bulk `POST /web/debug/reset` still exists
  and stays destructive.
- **Fresh-install CLI failure contract is BROKEN (DF-CHIMERA-V2-71, P1,
  verified 2026-10-09 on a zero-credential box):** with no API key, `chimera
  --quiet "…"` exits 0 and stdout IS the upstream error string. A scripted
  consumer captures failure as success. Detect it: grep stdout for
  `[stage ` / `unavailable:` before trusting `--quiet` output, or prefer
  `--json` (worker_failures/answer_stage_id in the trace) or the REST
  surface (correctly 502s the same state). Also: `--dag` without
  `--allow-custom-dag` prints a usage error but exits 0 (DF-CHIMERA-V2-73).
- `/web/sessions/{id}/chat` request body field is `prompt` (not `message` —
  DF-CHIMERA-V2-72): `{"prompt": "..."}`; a wrong field gives a bare 422
  `Field required` naming `prompt`.
- Timing: turn wall ≈ trace total_duration_ms + ~1-2s; a 3-turn conversation ≈
  93s (57.6/12.1/23.4s) — model-bound, not user-actionable slowness.

## Update 2026-10-09 (run 20) — CONCURRENCY and FAILURE RESILIENCE: what an operator sees

### Concurrent clients (the documented `queue` backpressure, verified live)

Defaults (confirmed through the app's own config loader on 0.2.7):
`queue.max_concurrent=10`, `queue.max_queue_depth=100`, rate limiting OFF,
no per-provider circuit breakers unless you configure them.

4 simultaneous `POST /v1/deliberate` (simple formation): all 200, all answers
unique, 49.4s total wall; per-request walls 18.9-49.4s vs 8.3-10.5s warm
single. **The queue works but is silent** — no wait feedback, header, or log
reaches the client (DF-CHIMERA-V2-77). Budget wall-time, not latency, when
firing N concurrent panels.

### A dead worker: what each surface tells you

Point `worker_model` at a configured-but-broken provider (e.g. one listed in
`/v1/health` -> `unhealthy_providers`):

| Surface | What you see |
|---|---|
| `/v1/deliberate` | 200 + real merged answer in ~9-11s; `trace.worker_failures[]` carries stage/model/error; dead stage rows show 0 tokens. **Trustworthy.** |
| `/v1/chat/completions` | 200, `finish_reason=stop`, `chimera_degraded_reasons=null` (that field is token-limit-truncation-only). **The dead worker is invisible** (DF-CHIMERA-V2-75). Parse `usage` vs expected panel size if you need a heuristic. |
| CLI | dropped-worker warnings on stderr beside the answer (documented, verified in runs 9-11). |

`chimera_degraded_reasons` covers ONLY `finish_reason=length` truncations
(DF-CHIMERA-V2-55 class). Hard worker failures are a different list
(`trace.worker_failures`) that the chat surface does not map — until
DF-CHIMERA-V2-75 is fixed, an OpenAI-SDK client cannot see them at all.

### Error contract worth copying

`worker_model: "bogus/model-does-not-exist"` -> HTTP 400 with the catalog
requirement spelled out ("must be declared in the `models:` catalog section
of chimera.yaml (a `providers.<name>` entry alone is not enough)… see
docs/CONFIG.md"). Unknown-model rejection is up-front, no provider call, no
billing.

### The CHIMERA_API_KEY trap (fresh-install, hit for real)

Exporting `CHIMERA_API_KEY=...` **enables nothing by itself**. Auth turns on
ONLY with `auth.enabled: true` in the YAML or `CHIMERA_AUTH_ENABLED=true` in
the env. Key-without-toggle = server binds, /health says alive, and every
endpoint — including POST /v1/deliberate — answers unauthenticated, with zero
warnings (DF-CHIMERA-V2-76). The DF-CHIMERA-V2-56 pre-flight warning covers
the opposite direction only. Correct recipes:
- env-only: `CHIMERA_AUTH_ENABLED=true CHIMERA_API_KEY=k chimera serve`
- yaml-only: `auth: {enabled: true, mode: env}` + exported key

Verified the enabled path end to end on a fresh agent: no key 401, wrong key
401, valid key 200. `/v1/models` and `/health` are unguarded by design.

### Fresh-install numbers (bunker-las-02 agent, Debian 13.7, Python 3.13.5)

Public GitHub clone 10s (HEAD == control host) -> `python3 -m venv .venv &&
.venv/bin/pip install -e '.[full]'` 65s RC=0 -> `config init` -> real
`chimera --quiet -f simple run` 22s RC=0. Zero sudo/compose/toolchain
friction. Serve boots healthy on the same tree.

### Perf summary (run 20)

CLI process overhead ~3-4s (user+sys); all deliberation walls model-bound
(consistent with runs 11-19). Concurrent spread is queue-wait, not compute.
No PERF row — nothing code-fixable that a user feels.

## SSE client (run 21, 2026-10-12) — consuming deliberations live off the wire

`docs/INTEGRATION.md` § SSE is complete enough to implement a client from
alone; this recipe is that client, field-tested on the live 0.2.7 deployment.

```bash
# 1. session
SID=$(curl -s -X POST :8765/web/sessions -d '{}' -H 'Content-Type: application/json' | jq -r .session_id)
# 2. open the live stream FIRST (mid-run frames are not stored — a stream
#    opened after the turn only replays), then fire the turn:
curl -s -N ":8765/web/sse/$SID?live=1" &            # live stream, stays open
curl -s -X POST ":8765/web/sessions/$SID/chat" -d '{"prompt":"..."}'
# stream frame order: deliberation_started → stage_started/stage_completed
# (per stage, live only) → dag_designed → deliberation_done (terminal).
# 3. replay later (page reload): same URL WITHOUT ?live=1 gives
#    started → dag_designed → done → replay_done (data:{} + retry:60000),
#    byte-identical on every reconnect; close on the marker.
# 4. unknown session: HTTP 200 + error{reason:unknown_session} + replay_done
#    + header X-Chimera-Session-Status: unknown — treat as "drop the id".
```

- EventSource cannot send headers → this route (only) also takes
  `?api_key=`; every other /web route stays header-only (a state-changing
  call with `?api_key=` answers 401 by design).
- `?live=1` values parse tolerantly: garbage means false, never a 422.
- Empty session + no flag = open silent stream (idle timeout closes it, no
  marker) — don't wait for a frame that never comes.
- Queue feedback (DF-CHIMERA-V2-77, live-verified 4-way): every
  POST /v1/deliberate and /v1/chat/completions response carries
  `X-Chimera-Queue-Position` (1-based arrival rank at queue entry).
- Variadic-prompt trap (DF-CHIMERA-V2-81): `chimera "prompt" -f simple`
  exits 2 — flags AFTER the positional prompt are eaten as prompt text.
  Flags first: `chimera -f simple "prompt"`.
- Scratch credentialless runs poison machine-scoped
  `~/.chimera/blocked-models.json` with 7-day "no-credential" blocks (DF-58
  class); delete the file to escape — live dispatch recovers immediately.

## Idempotency + REST custom-DAG (run 23, 2026-10-15) — retry safety and your own DAG over HTTP

The `idempotency_key` body field (docs/OPENAI_API.md §Idempotency) and the
REST custom-DAG seam (README §Custom DAGs: `POST /v1/chat/completions` with
`model: "custom"` + `allow_custom_dag: true` + a `dag` object) were driven
end-to-end on the live 0.2.7 deploy (running 3c394ec).

What HELD (use these as the working recipes):

- **Replay:** repeat the byte-identical `POST /v1/deliberate` with the same
  `idempotency_key` → 200 in <1s, `X-Idempotent-Replay: true`, response body
  byte-identical (same answer AND same `trace.request_id`) — no re-run, no
  re-billing. Treat the replayed trace as a snapshot, not a new run.
- **Concurrent coalescing:** N simultaneous POSTs with the same key → one
  execution (all responses share one `request_id`); all but the executing
  request carry `X-Idempotent-Replay: true`. Safe to fire retries blindly.
- **Failures are never cached:** a 400 (e.g. bogus model id) does not poison
  the key — retry the same key with a corrected body and it executes fresh.
- **Custom DAG over REST:** send your stage graph exactly as documented
  (worker → aggregator chain; every dag needs at least one
  aggregator/merge/audit stage); the dispatcher writes the prompts, your
  structure is preserved, `finish_reason: stop`, 47s for a 3-stage
  flash→pro→luna chain. `formation: "custom"` on `/v1/deliberate` is 422 by
  design; `allow_custom_dag:false` with a dag is 400 — both exact.

What to WATCH (filed as DF-CHIMERA-V2-83/84/85):

- **DF-CHIMERA-V2-83 (P2):** the cache is keyed by the key ALONE. Same key +
  a different prompt silently returns the FIRST body's cached answer with
  `X-Idempotent-Replay: true` and no warning. Until a marker lands, derive
  keys from the request content (hash of prompt+params) or use unique UUIDs
  per logical request — never reuse a key across different requests.
- **DF-CHIMERA-V2-84 (P3):** `idempotency_key` is accepted but IGNORED on
  `/v1/chat/completions` (replay exists only on `/v1/deliberate`). Don't
  port retry-safety to the OpenAI-compatible surface and assume it works.
- **DF-CHIMERA-V2-85 (P3):** a worker-only dag (no aggregator stage) fails
  with a 400 whose detail mixes the structural reason with the model-catalog
  rule. If your dag SHAPE is wrong, ignore the catalog sentence.
- Fresh-box note: a fresh agent's clone of the PUBLIC GitHub mirror tracks
  local HEAD exactly (both `12011c7` this run) — fresh-box HEAD proofs are
  valid parity evidence without any repo-permission changes.
- Failure-leg design: check provider liveness first — this run's two
  "expected-failure" worker legs (gemini, anthropic) both had live
  credentials in the deployment and returned healthy answers.

## Model catalog source (run 25, 2026-10-20) — pointing Chimera at a task-router registry

Chimera prefers a task-router-generated `models.jsonl` over models.dev when one is
reachable. Two env vars, both documented in `docs/CONFIG.md`:

```bash
# explicit table — AUTHORITATIVE: wins even when the file is missing (loud warning)
CHIMERA_TASK_ROUTER_MODELS_PATH=/path/to/task-router/data/tables/models.jsonl chimera models
# a checkout — registry read from <home>/data/tables/models.jsonl
TASK_ROUTER_HOME=/srv/task-router chimera models
# default order when neither is set: ~/task-router/data/tables/models.jsonl,
# then a task-router checkout sibling to the installed package
```

Read the selection back from **stderr** (structlog, info level):

```
registry_source_selected   path=/…/models.jsonl providers=25 source=task-router
registry_source_fallback   preferred=task-router fallback=models.dev reason='configured table does not exist: …'
```

Verified on the real 1992-row fleet registry: 838 live rows / 25 provider blocks read
faithfully (no silent drops), and every malformed-input class fails **loud and precisely**
— missing explicit file, malformed JSON (names the line), duplicate live row, all-archived
table, empty file, non-string provider, non-object row — all rc=0 with models.dev fallback.
An UNSET file variable stays quiet at info level (a normal machine without task-router is
not a warning).

### What to WATCH

- **Build matters more than version string (run 26).** Three builds can all report
  `version: 0.2.7` and behave differently: PyPI 0.2.7 (2026-09-21), a deployed service
  whose `/health.commit` is old, and a checkout at HEAD. Before trusting any behavior
  below, run `curl -s localhost:8765/health | jq -r .commit` and compare it with
  `git rev-parse --short origin/main`; `python scripts/smoke_live.py` prints
  STALE / CODE-CURRENT / CURRENT / UNVERIFIABLE and exits non-zero on STALE.
- **DF-CHIMERA-V2-93 (P2) — FIXED at HEAD (19a86df), still live on the deployed build.**
  The price behind a trace cost used to be provider-agnostic and last-writer-wins
  (deepseek/deepseek-v4-flash billed at clinepass 0.44/1.32 per M while the call went to
  api.deepseek.com at 0.15/0.60). At HEAD `config.cost_provenance[model_id]` records
  `{"tier": "provider"|"unattributed"|"catalog", "source_provider", "source_model"}` and
  the per-(provider, model) lookup wins. On an older build, recompute the cost yourself.
- **DF-CHIMERA-V2-94 (P3) — FIXED at HEAD (e1b4bb8).** A `TASK_ROUTER_HOME` without
  `data/tables/models.jsonl` now logs `task_router_home_registry_missing` at WARNING with
  both the `missing` and `fallback` paths instead of silently serving another checkout.
- **DF-CHIMERA-V2-92 (P1) — open on the PUBLISHED artifact (run 26, row 97).** The fix
  (4f9b514 + a boundary test) is merged and green at HEAD, but no release has been cut
  since 0.2.7: `pip install chimera-deliberation[full]==0.2.7` + `chimera config init`
  still writes an 83,677-byte operator config (master001:20128, 42 models) because the
  wheel's `chimera.yaml.example` is byte-identical to `chimera.yaml.fleet`. If you are on
  a PyPI wheel, do NOT treat the generated `chimera.yaml` as a starter — take the repo's
  ~120-line `chimera.yaml.example` instead.
- **`[full]` is not a test environment (run 26, row 99).** It ships pytest/ruff but not
  `python-lsp-server` or `pytest-timeout`, so `pytest tests/` on a `[full]` venv is
  1 failed (`ModuleNotFoundError: pylsp`) while `pip install -e ".[dev]"` gives 2163
  passed. Install `[dev]` before running the suite.
- The dev checkout at `~/chimera-v2` makes the *package-sibling* candidate resolve to
  `~/task-router`, so "there is no registry on this machine" is not reproducible from the
  dev tree — copy the package out of the checkout (or install the wheel) to test the
  portable models.dev path.

## Which build am I on (run 26, 2026-10-23) — the delivery chain is the surface

Before reporting or debugging any behavior above, identify the build. Three of them
exist at once and all say `version: 0.2.7`:

```bash
curl -s localhost:8765/health | jq -r .commit          # what the SERVICE runs
git -C ~/chimera-v2 rev-parse --short origin/main      # what the CHECKOUT holds
python ~/chimera-v2/scripts/smoke_live.py; echo rc=$?  # STALE => rc=1, with the paths
python3 -m venv /tmp/v && /tmp/v/bin/pip install -q "chimera-deliberation[full]"  # the WHEEL
```

Measured 2026-10-23: PyPI = 0.2.7 uploaded 2026-09-21; deployed `:8765` = 635d282
(started 10-19 15:42); HEAD = 5455172, **12 material paths** ahead. Every fix from the
2026-10-20 wave runs only in the third one.

What that means in practice, per surface:

| you want | use | why |
|---|---|---|
| the documented behavior of DF-93/94/96/89 | a checkout at HEAD (`chimera serve --port <free>`) | the deployed process predates all four |
| a starter config | the repo's `chimera.yaml.example` | the PyPI wheel's copy is the 83 KB operator config |
| to run the test suite | `pip install -e ".[dev]"` | `[full]` lacks pylsp/pytest-timeout → 1 false red |
| a real answer on a fresh box | `nohup bash -c ". ./envline.sh && exec .venv/bin/chimera serve …"` | the server reads env at start, not per request |

Re-proofs executed at HEAD (all pass): DF-93 provider-scoped pricing with
`cost_provenance` provenance and a served trace priced against
`api_base=https://api.deepseek.com/v1`; DF-94 `task_router_home_registry_missing`
warning; DF-96 kebab-slug no longer matching the pre-commit regex while a real key shape
still does; DF-89 keyless MCP `isError: true`; DF-92's boundary test green and a fresh
public clone's example free of internal topology. The fix wave is real — it just has not
been released or deployed.

## Run 27 — MCP formation selection (2026-10-26)

Use the external probe or an equivalent JSON-RPC client against the actual `chimera-mcp` console script. Both the default `simple` formation and the named `speed` formation completed real tool calls on the current tree, with clean JSON-RPC stdout and a non-empty merged answer. Measured walls were 17.3s (`simple`) and 19.6s (`speed`); repeated simple calls were 25.5s cold and 20.7s warm, so the wait is provider-bound rather than local MCP overhead.

```text
python scripts/probe_mcp_stdio.py --formation=simple .venv/bin/chimera-mcp
python scripts/probe_mcp_stdio.py --formation=speed .venv/bin/chimera-mcp
```

The negative CLI contract is also usable: `chimera --formation definitely-not-real run '2+2'` exits 2 and lists the available formations. Before diagnosing a live result, check `/health`'s commit and run `scripts/smoke_live.py`; the service can be CODE-CURRENT against `origin/main` even when its short commit differs because only board/docs paths are ahead.

Run 27 install lesson: `bunker-qa.sh` currently reported `install rc=0 but no artifact found (toolsd...)` after successfully installing `chimera-deliberation 0.2.8` on a fresh agent. For Chimera, the relevant post-install checks are the `chimera` and `chimera-mcp` console scripts plus `chimera --version`; a toolsd result is harness identity evidence, not a Chimera install verdict. Preserve the complete evidence path and classify the battery as untrusted until the external detector is fixed (current recurrence candidate: QA-CHIMERA-V2-44-R2).

## Run 28 — is a live Chimera actually healthy? (2026-11-16)

Scraping `/metrics` cannot answer that. A deliberation in which **every worker model failed** still lands as a clean `2xx`: measured on a fresh instance with a deliberately invalid provider key, `formation=simple` returned HTTP 200 in 9.08 s with `trace.worker_failures` carrying 2 entries (both stages dead, the aggregator alone produced the answer) while `/metrics` showed one `status="2xx"` counter, one duration observation, and no error series at all. No metric carries formation, outcome or worker failures.

So, per surface:

| question | ask |
|---|---|
| is the process up, and which build? | `GET /health` (adds `commit` + `version`), `GET /v1/health/live` — both ~2 ms |
| is the panel actually deliberating? | the response body: `trace.worker_failures` on `/v1/deliberate`, `chimera_worker_failures` / `chimera_degraded_reasons` on `/v1/chat/completions`. Empty list = every stage answered. |
| which provider is sick? | `GET /v1/health` — `details.providers[name].error_class` (`missing_credentials`/`slow`/`timeout`/`auth`/`quota`/`api`) plus `latency_s`; `credential_sources` says where the key came from |
| is it slow because of Chimera? | no: deliberation wall time matches `trace.total_duration_ms` and is provider-bound; the only Chimera-owned waits are the health probes (below) |

Do not gate a deploy on `GET /v1/health/ready` with a short timeout. It re-probes providers on **every** call and takes as long as the slowest one — measured 11.03 s and 11.00 s on consecutive calls while one provider sat in the `slow` class. Use `/v1/health/live` for liveness (that is what the Dockerfile healthcheck uses), and `/v1/health` for a cached view (60 s TTL, so poll at an interval that is not exactly 60 s).

Two smaller facts worth knowing before you write a probe: hostile paths are safe for cardinality (25 bogus nested paths produced zero `route=` series, all folded into `route="<unmatched>"`), and an SSE connection is timed as the whole request, so an idle stream shows up as a 20 s "request" — scope any latency query to the route you actually care about.

Related open rows: DF-CHIMERA-V2-110 (unvalidated `allowed_models` → 500), DF-CHIMERA-V2-111 (metrics blind to degradation), DF-CHIMERA-V2-112 (SSE duration in the shared histogram), PERF-1 (`/v1/health/ready` latency pinned to the slowest provider).

## Run 29 — using Chimera as a Python library (2026-11-16)

The four lines in README.md:116-134 are real and they work — `load_config()` →
`Engine(config, LiteLLMGateway(config))` → `await engine.deliberate(prompt)` →
`result.answer`. Run 29 built a code-review tool with exactly that and the panel
found a planted `TTLCache.invalidate()` no-op with the correct method, line,
mechanism and fix. If you are embedding Chimera, that is the shape to use:

```python
import asyncio
from chimera import Engine, LiteLLMGateway, load_config

async def main():
    config = load_config()                      # CHIMERA_CONFIG, or walk-up from cwd
    engine = Engine(config, LiteLLMGateway(config))
    result = await engine.deliberate(prompt, "auto")   # 2nd arg = formation
    print(result.answer)
    print(result.trace.total_cost, result.trace.request_id,
          len(result.trace.worker_failures))    # cost/id/degradation live HERE

asyncio.run(main())
```

Four things the docs do not tell you, measured:

- **Cost and request id are on `result.trace`, not `result`.** `hasattr(result,
  "total_cost")` and `hasattr(result, "request_id")` are both False; use
  `result.trace.total_cost` / `.request_id` / `.total_duration_ms` /
  `.worker_failures`.
- **The one-argument call runs `formation=auto`**, not `simple`. Auto plans per
  prompt: a one-word answer cost 2-3 stages and ~13 s, a 35-line code review cost
  5 stages (3 workers → aggregator → auditor), 26,686 stage tokens and **222 s**,
  where the fastest worker alone had the right answer in 14.5 s.
- **Do not pick `simple` when you want cheap.** Same prompt, same process:
  `auto` 13.4 s / $0.004016, `speed` 12.0 s / $0.004312, `simple` **38.3 s /
  $0.008821** — `simple` is `workers: 2` resolved through
  `defaults.default_worker` (`deepseek/deepseek-v4-pro`). `speed` pins cheap models;
  `auto` adapts.
- **`observability.log_level` and `observability.use_stdout` do not apply in-process.**
  Logging is configured by the CLI entrypoint only
  (`src/chimera/cli/main.py:238,257`). A library call emits info+debug lines to
  **stdout** (6.3-7.7 KB per deliberation, 0 bytes on stderr) even with
  `use_stdout: false, log_level: warning` in the loaded config, so a consumer's own
  JSON on stdout gets corrupted. Until DF-CHIMERA-V2-113 is fixed, call
  `chimera.observability.configure_logging(config.observability, force_stderr=True)`
  yourself right after `load_config()`, or keep the consumer's structured output
  off stdout.

## Run 31 (2026-11-20) — surviving a dead provider (v1.17.0)

Read this before your first paid run: **the aggregator stage has no fallback provider.** If
the model a formation names as its aggregator is dead — capped plan, zero balance, vendor
outage — the workers still run, you still pay for them, and then the run exits **2** with the
failure text in `answer`. Measured on `d274585`, same prompt, same box, same hour:

| what held the aggregator | wall | exit | result |
|---|---|---|---|
| `deepseek/deepseek-v4-flash` (no balance) | 82,577 ms | 2 | degraded, worker output discarded |
| same, immediate retry | 186,852 ms | 2 | degraded — retry cost 2.3x |
| `openrouter/.../qwen3.7-plus` (unavailable) | 113,729 ms | 2 | degraded |
| `google/gemini-3.1-pro-preview` (live) | 94,877 ms | 0 | clean answer, $0.082058 |

Recipes:

- **Check the provider before you spend the run.** `curl -s 'http://127.0.0.1:8765/v1/health?refresh=1' | jq -r '.details.providers | to_entries[] | "\(.key) \(.value.healthy) \(.value.error_class // "-")"'`
  — provider detail lives under `.details.providers` (top-level `.providers` is null).
- **Treat `rc=2` as "no answer", not "bad answer".** `.answer` on that path is a placeholder
  of the form `[stage aggregator (...) unavailable: ...]`. Check `answer_degraded` before you
  show a user anything, and print `answer_error` — it is usually one line naming the real
  cause (`Insufficient Balance`, `unavailable`).
- **Pin the aggregator to something you know is alive** when the answer matters. In your own
  `chimera.yaml` a formation is a plain mapping: give `aggregator:` a model whose plan you
  control, and edit it once rather than re-running a dead panel. Editing config is safe (a
  scratch copy plus `-c` is enough for a one-off).
- **`/v1/health` can say `healthy` while `/v1/health/ready` says 503** — for the first ~1.5 s
  of a cold or refreshed probe cache, health excludes in-flight providers, so green there
  means "nothing known yet". Steady state is genuinely fine (367 probes over 420 s: 0 x 503,
  mean 0.114 s). If you gate a pod on readiness, set `timeoutSeconds` above the 1.5 s probe
  budget; the docs never say so (`DF-CHIMERA-V2-123`).
- **Do not bill or budget off `trace.stages[].tokens_*`.** They are provider-reported and
  unvalidated: one worker reported 149,511 input tokens for a 352-character prompt. `trace`
  also has no `total_tokens_input`/`total_tokens_output` — use `trace.total_cost`, which is
  computed from price tables, not from those counts.
- **Tracing shows the stage label, not the stage input.** The aggregator's traced `prompt` is
  the string `merge stage 'aggregator' over upstream: worker_1, worker_2, worker_3` (68 chars)
  while its reported input is thousands of tokens — upstream answers are passed out of band.
  Do not conclude from the trace string that the aggregator never saw the workers.
- **Fresh install (`config init`) defaults its aggregator to a model whose key may be dead**,
  so the first command can exit 2 in ~11 s. Edit the aggregator before the first real run.
  The `blocked-models state outside any repo checkout` UserWarning on every invocation is
  benign — pin it with `CHIMERA_BLOCKED_MODELS_PATH` if it bothers your stdout parsing
  (`DF-CHIMERA-V2-124`).

Open rows from this run: `DF-CHIMERA-V2-120` (no aggregator fallback), `-121` (trace token
accounting), `-122` (health vs readiness cold asymmetry), `-123` (readiness timeout docs),
`-124` (blocked-models warning on a fresh install), plus `SKIPPED-INSTALL-CHIMERA-V2-21`
(ephemeral bunker leg skipped — no accepted SSH key from this box; compensated with a clean
CPython 3.14 wheel install). Evidence and re-run recipe:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-11-20-06-01-48/run31-provider-resilience/`.

**One more, run-29 library note:** outside a repo checkout, imports take the machine-scoped
`~/.chimera/blocked-models.json` registry (a `UserWarning` at import says so). Set
`CHIMERA_BLOCKED_MODELS_PATH` to pin it — a poisoned shared registry blocks models
for every project on the box for 7 days (DF-CHIMERA-V2-58).

Evidence and the re-runnable probes:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-11-16-05-02-33/library-consumer/`
(`run_evidence.py` is the arm that writes the numbers; `probe5.py` isolates the
stream/level split). Open rows from this run: DF-CHIMERA-V2-113 (observability
knobs inert in-process), -114 (`simple` is the premium preset),
-115 (result-field and formation-default docs gaps).

## Run 33 (2026-11-20) — what a 429 actually costs you (v1.18.0)

Read this before you tune `retry:` in `chimera.yaml`, and before you tell anyone a Chimera call
equals `max_attempts` provider requests. It does not. Measured on `f47c0e4` with a metering stub
upstream that timestamps every arrival on its own clock (so nothing here trusts Chimera's logs —
there are none for retries):

| `retry.max_attempts` | upstream requests | wall (always-429) |
|---|---|---|
| 1 | 3 | 4.81 s |
| 3 (default) | 9 | 11.0 s |
| 5 | 15 | 19.8 s |

Recipes:

- **Count upstream requests, not retries.** The multiplier is 3× because the OpenAI SDK's default
  `max_retries=2` is still active inside litellm on Chimera's production call path —
  `num_retries=0` is set only on the prewarm call (`src/chimera/gateway.py:128`). Budget
  `max_attempts × 3` provider calls, and do not read `docs/RESILIENCE.md` F7 as a request count
  (`DF-CHIMERA-V2-126`).
- **A transient 429 is silent.** One blip turned a 0.11 s call into **2.1077 s** with zero
  `gateway_retry` log lines and no retry/attempt/rate-limit series in `/metrics` (the exposition has
  requests, errors and duration only). If your alerting depends on knowing a provider wobbled, it
  cannot know (`DF-CHIMERA-V2-128`).
- **Your `retry.base_delay_ms` is not in charge when the provider sends `Retry-After`.** It wins,
  linearly and uncapped: `Retry-After: 1` → 2.113 s, `Retry-After: 5` → 10.114 s for one blip,
  while the config asked for a 500 ms first delay. A provider can set your p95; cap it at your edge
  or expect the header's value (`DF-CHIMERA-V2-129`).
- **The jitter now spreads per call, not per attempt.** It used to be `hash(str(attempt))` — a
  process-wide constant per attempt — so concurrent callers shared one delay: 4 in-flight calls
  landed within 0.2–0.9 ms of each other with identical `delay_ms` (385, 385, 385, 385), and
  `PYTHONHASHSEED` hid it across processes. `DF-CHIMERA-V2-127` replaced it with an independent
  `random.uniform(0.75, 1.25)` draw per retry, so in-process callers decorrelate. The exponential
  delay is still capped BEFORE jitter, so one actual delay can reach 125% of `max_delay_ms`.
- **Credit where it is due:** recovery always produced a real answer (or an honest 502 — never a
  fabricated one), and the served process has a working prewarm, so a clean call is 0.1048 s cold /
  0.1117 s warm. The retry layer is survivable; it is only unbounded and invisible.

Open rows from this run: `DF-CHIMERA-V2-126`/`-128`/`-129` (`-127` closed by the per-call jitter fix). Install leg this time was
**proven on a clean machine** (bunker battery: fresh-install OK, 2234 tests passed, lint OK,
docker_build OK; `ci-pass` FAIL is `act` dying in `setup/index.js`, not a red repo). Evidence and
re-runnable probes:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-11-20-06-01-48/run33-retry-resilience/`
(`stub429.py` + `probe_retry.py` for arrivals, `retry_after.sh` for the header arms).

## Update 2026-11-23 (run 35) — the DF-130 fallback is REAL, and three surfaces timed

Verified against the LIVE deployed instance (`:8765`, commit `0eb9232`, contains the DF-130 fix;
board-only delta to HEAD):

- **A credential-dead provider no longer sinks a deliberation.** Force it with
  `allowed_models=["cliproxy/deepseek,deepseek-v4-flash"]`: both workers fail after 3 attempts,
  the request still returns **200 with a real answer in 3.63 s** (aggregator-only merge). Failed
  worker spans carry `degraded=true` and a literal `[stage … unavailable: <full upstream error>]`
  response — never a fabricated partial.
- **Read `trace.worker_failures`, not `degraded_reasons`, for failure stories.** The top-level
  `degraded_reasons` is truncation-only by spec (`engine.py:330`): after a worker-layer wipeout it
  is `[]` and the answer still reads as a normal multi-model merge (`DF-CHIMERA-V2-111-R2`).
- **Auth:** `/v1/deliberate` and `/v1/chat/completions` need `Authorization: Bearer` or `X-API-Key`
  (env-mode `CHIMERA_API_KEY`); missing key = honest 401 naming both. `/v1/health`, `/v1/models`,
  `/v1/formations`, `/openapi.json` are open.
- **Latency cheat-sheet (one-line prompts):** REST `speed` 3.75 s cold / 4.61 s warm; CLI
  `--formation speed` 5.77 s; CLI default `auto` **79 s** (dispatcher + `deepseek-v4-pro`). The
  quickstart's first command is the slow one — pick the formation before you pick a fight with
  the clock (`DF-CHIMERA-V2-137`). Warm/cold is jitter, not product: overhead stays ≤0.55 s
  (run 34 stub floor).
- **Config:** discovery is walk-up-from-cwd; from `~` you get a one-line refusal. The documented
  pin is `CHIMERA_CONFIG=<path>` (README.md:123) — but the refusal only names `chimera config
  init` (`DF-CHIMERA-V2-136`).
- **Error contracts verified exact:** unknown formation REST 422 / CLI exit 2 with the available
  list; malformed `X-Chimera-Timeout` 400; missing prompt 422; `--json --quiet` exit 2.

Rows this run: `DF-CHIMERA-V2-136` (P5), `DF-CHIMERA-V2-137` (P2), `DF-CHIMERA-V2-111-R2` (P2,
recurrence). No PERF row — nothing user-felt is the product's own cost. Evidence:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-11-23-14-28-25/run35/`; install leg on bunker
agent `24c5ae12` (bunker-mvp), verdict in the run-35 dogfood-log entry.

## Update 2026-12-08 (run 37) — the CLI in a degraded-credential environment

Graded tree `9a679a5` (fresh venv from `git archive HEAD`; scratch venv install of `.[full]`
works first try). Environment truth this run: openrouter key over its USD 50 limit (403,
does-not-reset) and deepseek 402 Insufficient Balance — the exact case a real user hits
mid-month. What the CLI does then:

- **`chimera "…"` (auto) fails with rc=2 and puts the provider error inside the
  `--json` answer field.** Auto picked `openrouter/qwen/qwen3.7-max` for worker AND
  aggregator; the fallback chain then skipped deepseek (quota) and failed both openrouter
  alternates. 8.0 s wall, 0 tokens billed, no answer. `/v1/health/ready` already names
  `unhealthy_providers` — selection never consults it (`DF-CHIMERA-V2-138`). Breaker state
  (`model_blocked_quota`, cooldown 900 s) is in-process only: every fresh CLI invocation
  re-pays the dead-provider attempts.
- **The dispatch stage cannot be redirected.** `--stage-models '{"dispatch": …}'` is
  refused: `valid stages: ['aggregator', 'worker_1']`. With the dispatcher's provider dead,
  dispatch produces no stages and the engine falls back to a generic single-worker plan —
  stderr warns `dispatch degraded … collapsed to a generic single-worker formation`, and
  `trace.dispatch_fallback_reason` carries the reason. Both "successful" runs this fire
  actually ran that generic plan (`DF-CHIMERA-V2-139`). Check whether you got a designed
  deliberation BEFORE reading the answer: `jq '.trace.dispatch_fallback_reason'` should be
  null.
- **`--stage-models` wants registry names, not provider slugs.** `zai/glm-5.3-flash` is
  refused without suggestions. Real forms: `hermes/glm-5.3-flash`, `z-ai/glm-5`,
  `zai-coding-plan/glm-5.2`, `openrouter/z-ai/glm-5.3` (`chimera models` lists 1,178; no
  liveness column — `DF-CHIMERA-V2-143`).
- **Contracts that held (byte-verified):** `--quiet` stdout is exactly answer + `\n`;
  `--json` prints exactly one object even on failure (rc=2); unknown formation exits 2
  listing all 9 names; `--quiet --json` exits 2. Diagnostics stay on stderr as JSON lines.
- **Timing (warm, live models, one-line prompt):** wall 148.9 s = dispatch 3.9 s +
  worker 77.5 s + aggregator 66.3 s; product overhead ~1.3 s. A `formations`/`models`
  call costs ~2.5 s cold provider discovery, ~0.2 s warm. Trace honesty gap: the recorded
  worker prompt was 195 chars while the provider reported 45,699 prompt tokens
  (`DF-CHIMERA-V2-140`) — budget your runs on `total_cost`, not on the visible prompt.
- **Server surface nits (live :8765):** `GET /` is 404 (UI is `/web/`, no redirect,
  `DF-CHIMERA-V2-141`); `GET /web/sessions` route-404s while `/openapi.json` advertises it
  (`DF-CHIMERA-V2-142`).

Evidence: `.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-00-22-22/` (cold/warm
traces + stderr journals, quiet byte transcript, dispatch-override refusal, bunker census,
server curls). Install leg: SKIPPED — gateway lifecycle guard scan-budget refusal again
(owned by `SKIPPED-INSTALL-CHIMERA-V2-22`; bunker-mvp ONLINE, census committed).

## Update 2026-12-08 (run 49) — presets that cannot load, and the repair that actually works

**Read this before choosing a preset.** On the shipped template (`chimera config init` in
an empty dir) two of the six presets the product advertises refuse to load:

| preset | works? | note |
|---|---|---|
| `auto` | rc=0 | dispatch may degrade to one worker when the dispatcher lane is dead (DF-138/139) |
| `simple` | rc=0, ~5.8 s | 2 workers + aggregator, the safe default for a quick answer |
| `debate` | rc=0, ~9.0 s | |
| `audit` | rc=0, ~8.0 s | |
| `speed` | **rc=2** | `error: Stage 'worker_2' uses unknown model 'openrouter/qwen/qwen3-coder'` |
| `quick-panel` | **rc=2** | same error |

**`--stage-models` will NOT fix that.** The flag is documented as per-stage model
overrides and it does work on a loadable preset, but the refusal happens while the preset
DAG is validated (`src/chimera/dispatcher.py:362` / `:451`), before overrides are applied
(`src/chimera/engine.py:1559`). Overriding every stage still exits 2 in ~0.4 s. Repair by
editing the config: put a catalog model into `formations.speed.worker_models` (and
`quick-panel`'s), then run with `-c <file>`. Verified working recipe:

```bash
sed 's#openrouter/qwen/qwen3-coder#zai-coding-plan/glm-5.2#g' chimera.yaml > chimera-fixed.yaml
chimera -c ./chimera-fixed.yaml --json -f speed "Compare SQLite and PostgreSQL for a small web app"
# rc=0, wall 14.36 s, trace 13406 ms, USD 0.006055, answer_degraded=false
```

**Reading `--json` as an integrator.** Worker text lives at `trace.stages[].response`
(`stages[].output` does not exist); top-level `worker_outputs` is `{}` on success (it is
the failure-path carrier from `docs/CONFIG.md:234`); top-level `request_id` is `null` —
use `trace.request_id`. `trace.aggregator_model` names the model that actually served the
merge, which can differ from the preset's configured aggregator.

**Quota remaps are announced on stderr** as `engine_quota_blocked_remap` with
`{stage, original, remapped, provider, reason}` — a run can silently jump from deepseek to
zai, so grep stderr when you care which model answered.

**Trust check:** `chimera config init` never overwrites an existing file (it refuses
without `--force`, hash unchanged) — safe to re-run.

Rows: `DF-CHIMERA-V2-146` (override cannot repair an unresolvable preset; error names no
remedy), `DF-CHIMERA-V2-147` (formations listing carries no validity signal; no
`chimera config validate`). Evidence:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-04-16-50/`.

## Update 2026-12-08 (run 51) — the OpenAI drop-in, driven by the official SDK

**What the promise covers, and what it costs.** With `pip install openai` and one line of
configuration the whole chat path works — `client.models.list()` parses into typed objects
(411 ms, three models; `models.retrieve(id)` is a documented 404), `stream:true` raises a
`BadRequestError` with the documented `stream_not_supported` body, a catalog id in `model`
raises a 404 `model_not_found` that teaches the formation concept, `max_tokens=40` returns
`finish_reason="length"` plus `chimera_degraded_reasons: [worker_1/worker_2/aggregator: token_limit]`,
and a plain ask on the shipped template answers in **4.4 s** with `usage` 565 completion tokens.

```python
from openai import OpenAI
c = OpenAI(base_url="http://127.0.0.1:8765/v1", api_key="unused")  # api_key is not validated by default
r = c.chat.completions.create(model="simple", messages=[{"role": "user", "content": "hi"}])
r.chimera_degraded_reasons, r.chimera_worker_failures   # extra keys land on the SDK object
```

**The one trap: idempotency on `/v1/chat/completions` is body-blind.** The cache key is the
`idempotency_key` (+ `X-Chimera-Timeout`) only. Reuse a key with a *different* prompt and you
get the earlier answer back, HTTP 200, in ~2 ms, with `X-Idempotent-Replay: true` and no other
signal (`finish_reason` says `stop`). `/v1/deliberate` does the right thing — 409 with
`X-Idempotent-Body-Match: false` — so the surfaces disagree (DF-CHIMERA-V2-151).

Until that is fixed: **derive the key from the body** (e.g. `sha256(json.dumps(body, sort_keys=True))`)
or omit it. Never use a stable per-conversation or per-task key for requests whose prompt can change.

```python
import hashlib, json
def idem(body):                      # safe key = key over the exact request
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()
```

**`response_format` json_schema is passed through, not enforced.** On the shipped template the
schema reaches the aggregator (`structured: true` in the engine log) and prose comes back —
`chimera_format_negotiation` is *absent*, which is correct: the field only reports a lossy
negotiation on the answering stage, and a provider that ignores the parameter is not a
negotiation. Use the documented canary:

```python
schema = {"type": "json_schema", "json_schema": {"name": "x", "strict": True,
          "schema": {"type": "object", "properties": {"marker": {"type": "string"}},
                     "required": ["marker"], "additionalProperties": False}}}
# ask for {"marker": "CANARY-9f3a"} and assert the literal appears; if it does not, the
# provider dropped your schema and you must validate the output yourself.
```

**Who actually answered.** `trace.aggregator_model` does not exist on this surface; read
`chimera_worker_failures` (per-stage provider errors) and `chimera_discarded_overrides` (named
overrides dropped because a formation locks that stage) off the response body, and grep the
server log for `engine_quota_blocked_remap` / `gateway_format_removed` — those are `log.info`,
so a server started at the default `log_level: warning` has no audit trail of either.

**Extra response keys not in `docs/OPENAI_API.md`:** `moderation`, `service_tier`,
`system_fingerprint`, `chimera_discarded_overrides` (0 doc hits each). The SDK tolerates them;
a strict allow-list client will not.

**Materials.** `.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-04-56-24/` —
`probe_openai_sdk.py` (A-arms), `probe_followup.py` (B-arms), `probe_format_removed.py`,
`probe_contracts.py`, their JSONL output, and the server logs with the negotiation stamps.
Row: `DF-CHIMERA-V2-151` (P1, chat-surface body-mismatch).

## Run 52 (2026-12-08) — the web UI: what a browser user actually gets

Drive `/web/` with a real browser on a scratch port (`chimera serve --port 8821` from a
fresh `git archive HEAD` install). Answers, the transcript, per-stage token/cost stats and
the session API are honest; keyless servers are detected correctly. But:

- **The Live DAG panel never renders after its first paint (DF-CHIMERA-V2-152, P1).**
  The panel shows raw Mermaid markup text on every turn (SSE path, POST fallback path,
  even a fresh page load of a session with turns), while the small per-message DAG in the
  transcript renders fine. Mechanism: the panel element is reused and its Mermaid
  `data-processed` attribute survives every `textContent` overwrite, so `mermaid.run`
  succeeds *by skipping*. Nothing is logged; Fit/zoom/collapse are inert. When hacking on
  the UI, check `document.getElementById('dag-viz').getAttribute('data-processed')` before
  blaming the Mermaid string. Fix direction: clear the attribute before each rerun of
  `#dag-viz` (`index.html:941`, `:1175`), or render the panel into a fresh element per
  update the way `addMessageBubble` already does.
- **Formation labels are hardcoded lies about cost (DF-CHIMERA-V2-153, P3).**
  `simple` is labeled "single worker" (`index.html:570`) but the shipped preset is
  `workers: 2` (`chimera.yaml.example:36-38`, `/v1/formations` agrees). Trust
  `GET /v1/formations`, not the label.
- **Trust `/metrics` over UI claims** — it is keyless, Prometheus 0.0.4, and its
  `chimera_requests_total` counters reflect real traffic exactly; use it as ground truth
  when the page shows something odd.
- **Timings** (scratch server, trivial prompt, glm-5.2 via zai): page doc 93 ms cold /
  29 ms warm (72.9 KB); `/web` chat 14.40 s cold / 12.94 s warm with trace elapsed
  12,942 ms — product overhead ≈0-9 ms, provider inference is the whole felt wait.

**Materials.** `.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-05-32-00/` —
`real-use.md` (instrumented walk), `health.json`/`health-settled.json` (in-flight vs
settled), `webchat-cold/warm.json`, `session-final.json`, `formations.json`,
`metrics.txt`, `ui-defect-raw-mermaid.png`. Rows: `DF-CHIMERA-V2-152` (P1),
`DF-CHIMERA-V2-153` (P3), `DF-CHIMERA-V2-154` (P3, README health semantics vs
operations.md).

## Run 53 (2026-12-08) — the native REST multi-endpoint workflow, and the session store that dies on restart

- **Native `/v1/deliberate` is the best-behaved surface in the product.** Unknown
  formation → 422 naming the formation; unknown model in `allowed_models` → **400 in
  1.4 ms with the repair in the message** ("must be declared in the `models:` catalog
  section of chimera.yaml… see docs/CONFIG.md") — unlike the CLI preset path (DF-146)
  the REST surface never enters provider work with a bad id. Missing prompt → 422 FastAPI
  detail array exactly as documented.
- **The circuit breaker is real and self-heals the template config.** Cold run: both
  `simple` workers failed on quota-dead deepseek (honest `worker_failures` + placeholder
  stage responses, zai aggregator answered alone); warm run: all three stages went zai and
  succeeded. If your first run degrades, the second one usually does not — do not judge
  selection from one sample.
- **Sessions do not survive a restart (DF-CHIMERA-V2-155).** `POST /web/sessions` → chat
  turns (history injection verified: turn 2 accurately summarized turn 1) → everything
  lost after a server restart with a bare 404 indistinguishable from a typo. The code
  knows (`src/chimera/web/session.py:100-111`, "sessions live for the lifetime of the
  server process") but no user doc says it — INTEGRATION.md's State model section
  documents in-memory state only for rate-limit buckets and circuit breakers. Plan for
  restarts to drop all `/web/sessions` state in v0.4.0.
- Wall − trace ≤ 40 ms on two deliberations (12.12 s / 15.44 s wall): product overhead ≈ 0,
  provider inference is the felt wait, as in every run since 47.

**Materials.** `.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-06-01-13/` —
`real-use.md` narrative, arm-a (catalogs), arm-b/b2 (cold/warm deliberate), arm-c1..c3
(error contracts), arm-d1..d5 (session lifecycle incl. post-restart 404), arm-e metrics,
arm-f settled health. Row: `DF-CHIMERA-V2-155` (P2).

## Run 54 — custom-DAG surface (tick chimera-v2-dogfood-2026-12-08-06-24-36, HEAD c848e10)

The custom-DAG contract (`model: "custom"` + `allow_custom_dag: true` + `dag{stages,
edges}` on `POST /v1/chat/completions`; README:841, docs/OPENAI_API.md:444) is the
surface to reach for when you need a SPECIFIC pipeline instead of the dispatcher's
choice. It works, and it is cheap: no dispatcher model call is spent on your structure
(PERF-2 — the plan is synthesized deterministically). Measured: 3-stage chain 5.28 s
cold / 4.92 s warm, 4-stage fan-out 7.48 s, ~2.2 s per serial stage of zai glm-5.2
inference on a fresh scratch install of HEAD.

- **Your structure is honored** — degraded reasons and stage events carry YOUR stage
  ids (`"final: token_limit"` names the client's aggregator id), and wall time scales
  with DAG size. Verify structure via `chimera_degraded_reasons`; the chat surface
  returns no trace (trace is the `/v1/deliberate` differentiator by design).
- **Ignore the `unknown_formation` warning in your server log (DF-CHIMERA-V2-156).**
  Every successful custom request logs `{"formation": "custom", "using": "auto",
  "event": "unknown_formation", level: warning}` because dispatcher.dispatch resolves
  the preset before the custom_dag branch (src/chimera/dispatcher.py:1117). The request
  is fine; the warning is a false positive until fixed. Do NOT build alerts or log
  accounting on `unknown_formation` while this is open — legitimate custom traffic
  trips it 5/5.
- **Do not copy the README example's model ids (DF-CHIMERA-V2-157).** The documented
  custom-DAG example uses `anthropic/claude-sonnet-4.6`, which no shipped catalog
  defines — the copy-paste body 400s. Take stage ids from `GET /v1/models` or your
  config's `models:` block (a `providers.` entry alone is not dispatchable; the 400's
  remediation text is excellent and says exactly this).
- **Error arms, all measured 2026-12-08 on c848e10:** `dag` without
  `allow_custom_dag` → 400 `"Custom DAG requires allow_custom_dag=true"` (1.1 ms);
  `custom` with no `dag` → hard 404 (0.8 ms); `formation: "custom"` on
  `/v1/deliberate` → 422 "Unknown formation: custom" (0.8 ms); unknown stage model →
  400 in ~2 ms with the catalog remedy. Custom DAGs are chat-completions-only.

**Materials.** `.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-06-24-36/` —
`real-use.md`, `customdag-arms.jsonl` (8 arms), error bodies E/C/D,
`serve-log-custom-warnings.txt`, `install-and-teardown.txt`. Rows: DF-CHIMERA-V2-156
(P2), DF-CHIMERA-V2-157 (P3). Report: `docs/dogfood/2026-12-08-062436-integration.md`.
## Run 55 — preset-formation deliverable (tick chimera-v2-dogfood-2026-12-08-06-46-18, HEAD df60f40, live deploy f708e92)

The one question no earlier run graded: is the MERGED ANSWER of a shipped preset
actually good on a real question? Asked the deployed unit a genuine platform
decision (Kubernetes vs Docker Compose for 4 engineers / 30 services / 3 servers)
through `debate` and `quick-panel`. The deliverable IS good: a verdict, the three
tradeoffs that matter at this scale, and an explicit "what would change the
decision" list, in one call, with a fully itemized honest trace. Measured: debate
58.7 s cold / 66.3 s warm ($0.069, 11615 tokens), quick-panel 47.6 s ($0.037).
Negative arm clean: unknown formation → 422 documented exact string in 17 ms.

- **`debate` is NOT an adversarial debate (DF-CHIMERA-V2-159).** Both workers get
  the same generic prompt ("You are worker 'worker_N'. Solve the user's request…"
  — diff of the two prompt fields is the name token ONLY, both 117 input tokens,
  same model), so both returned the byte-identical Decision line and the merge
  merged agreement with itself. Reach for `debate` when you want best-of-n
  robustness, not opposing positions; for real diversity use quick-panel/panel
  (multi-model workers) or a custom DAG with per-stage models.
- **Docs describe a debate that is not shipped (DF-CHIMERA-V2-158).** README's
  Formation Types mermaid says "Debate (3 workers + merge)" with split edges and
  docs/CONFIG.md says workers: 3 + claude-sonnet aggregator; the shipped example
  (chimera.yaml.example:45-50) and the live product run 2 workers with a full
  fan-out. Configure from chimera.yaml.example / GET /v1/formations, not from
  the README/CONFIG prose.
- **claude-sonnet-4.6 in doc examples still bites (DF-CHIMERA-V2-157-R2).** Two
  MORE doc surfaces cite it beyond owner row -157's population:
  docs/CONFIG.md:266 (debate preset example) and docs/OPENAI_API.md:716
  (formations example dict). Absent from the live 45-model catalog (measured
  this run) and every shipped catalog. Take ids from GET /v1/models.
- **Formation waits are config-tier, not product latency.** All heavy stages on
  this deploy ran qwen3.7-max (~20 s per serial inference layer: workers →
  aggregators → merge); flash-tier chains on the same product measured ~2.2 s
  per stage (run 54). Read the trace's per-stage latency_ms/cost to see where a
  slow call spent its time before blaming the product.

**Materials.** `.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-06-46-18/` —
`real-use.md`, `formations.json`, `delib-debate-cold.json`, `delib-debate-warm.json`,
`delib-quickpanel-1.json`, `neg-unknown-formation.json`, `models-catalog.json`.
Rows: DF-CHIMERA-V2-158 (P2), DF-CHIMERA-V2-159 (P2), DF-CHIMERA-V2-157-R2 (P3).
Report: `docs/dogfood/2026-12-08-064618-integration.md`.

## Run 56 — OpenAI-SDK surface, auto formation (tick chimera-v2-dogfood-2026-12-08-07-22-29, HEAD e344313, live deploy f708e92)

**How to use the SDK path for real (what worked).** Official `openai` 3.66.0,
`base_url` + `max_retries=0`; `models.list()` 45 models ~20 ms; plain
`chat.completions.create(model="auto")` answers a real two-sentence brief in
19.0 s cold / 22.9 s warm, `finish_reason="stop"`, aggregate `usage`
(338 prompt tokens for a six-word prompt — the dispatcher's catalog-bearing
design call, exactly as the Usage Reporting section documents). Every
documented error contract held live: missing key → 401 in 2.3 ms naming both
headers; `stream:true` → 400 `stream_not_supported`; catalog id as top-level
`model` → 404 `model_not_found` teaching message; unknown `worker_model`
override → 400 naming the field.

**The defect (DF-CHIMERA-V2-53-R2, recurrence of complete -53).** Plain
`auto` calls carried `chimera_format_negotiation
{"requested":"json_schema","served":null}` 3/3 — but the docs say the field
is ABSENT when no `response_format` was sent. Trigger: the dispatcher authors
an output schema even on plain calls, the aggregator enforces it internally,
the schema-incapable deployed aggregator (deepseek) stamps a removal, and
`server.py:1452` surfaces it as if it were the client's format. Bounding
pair on one deploy: `auto` → present 3/3, `simple` → absent 1/1 (run 51's
`simple`-based SDK walk could not see this). Reading guide until fixed:
`served: null` on an `auto` call with no `response_format` in your request
is noise about the ENGINE's internal schema, not about your request.

**Deployment notes a fresh integrator needs:** `lock_aggregator: true`
discards `aggregator_model` overrides and discloses them via
`chimera_discarded_overrides` (honest, and it means every formation on this
deploy answers through deepseek, which caps what the capability table can
ever do here). Perf quiet: the ~20 s wait is the deployed model tier, not
product code. Report: `docs/dogfood/2026-12-08-072229-integration.md`.
Rows: DF-CHIMERA-V2-53-R2 (P2).

### MCP degraded-result handling, 2026-12-08

Inspect `answer_degraded` and `trace.worker_failures`, not just `answer`. In request `ccda8775b274482f`, both simple-formation workers failed for insufficient provider balance and a substituted aggregator returned an answer. The result disclosed degradation, but it was not a multi-worker panel. MCP bridge configuration is cached independently of the live HTTP service, so HTTP health's commit does not establish the MCP bridge revision. See `docs/dogfood/2026-12-08-080744-integration.md`.

For request `b66b9ae302874930` the same failure class recurred, while an identical repeat returned two workers and an aggregator all on Qwen. Inspect each stage's resolved `model`; no worker failures does not establish model diversity. See `docs/dogfood/2026-12-08-082656-integration.md`.


### CLI surface, auto-formation collapse and quota demotion, 2026-12-08

Prefer an explicit `--formation simple` when you need a guaranteed multi-stage
panel: the default `auto` rides on the dispatcher model, and when that provider
is over quota every auto call collapses to a generic single-worker + aggregator
formation (still a real merged answer, announced by a stderr
"dispatch degraded" warning, exit 0). File DF-CHIMERA-V2-160 tracks demotion to
a working preset. On any run, grep stderr for `dispatch degraded` before
claiming the panel reflects multi-model debate; also read `trace.source`
(fallback vs preset) and count stages' models when diversity matters. Two
shaped refusals: unknown formation exits 2, `--quiet --json` conflicts exit 2.
Expect 7 healthy-state `api_key_source_fallback` JSON blocks on stderr of every
invocation from the hermes-dotenv resolver (filed DF-CHIMERA-V2-161) - they are
noise, not key failures. Wall cost ~36-51s per deliberation (provider-bound).
See `docs/dogfood/2026-12-08-104414-integration.md`.


## Update 2026-12-08 (fire 11:24) — the MCP wire: what to expect before you integrate

- Official SDK works across generations: mcp 2.x client against this server (built on
  mcp 1.28.1). Server version in the handshake is honest (`chimera 0.4.0`).
- Mind FRAME SIZES if you hand-roll stdio framing: `chimera_models` replies are one
  newline-JSON line of ~155KB, a deliberation reply with full trace reached 100KB
  (default asyncio 64KB readers crash — filed DF-CHIMERA-V2-162). Buffered SDK
  transports are fine (~4-32ms for the same listing).
- Cold starts pay a models.dev discovery refetch inside config load when the ~1h cache is
  stale: initialize answered 1,912ms vs 654ms warm (filed DF-CHIMERA-V2-163).
- Two upstream (mcp 1.28.1, verified on bare FastMCP — not chimera bugs you can fix here):
  unknown tools/methods answer -32602 instead of -32601, and a legacy batch-array frame is
  dropped with NO reply (don't batch; a batching client hangs).
- Deepseek out of budget tonight: stages remap at dispatch (`engine_quota_blocked_remap`
  stderr events, original->remapped named); the panel completes on the healthy provider.
  Read trace.stage models before trusting run diversity.
