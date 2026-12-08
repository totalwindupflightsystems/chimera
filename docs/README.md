# Chimera Documentation

- [README](../README.md) — overview, quickstart, architecture diagrams
- [CONFIG.md](CONFIG.md) — full `chimera.yaml` configuration reference
- [CLI_PROXY.md](CLI_PROXY.md) — run a local CLI proxy (`claude-code-router`, `one-api`/`new-api`) as a provider: contract, base_url/key wiring, model-id mapping, measured example
- [OPENAI_API.md](OPENAI_API.md) — OpenAI-compatible endpoint + custom DAG + SDK examples
- [DEPS_REFRESH_2026-10-01.md](DEPS_REFRESH_2026-10-01.md) — dependency refresh record: landed groups, bound-blocked majors, remaining outdated census
- [LITELLM_PIN.md](LITELLM_PIN.md) — the load-bearing `litellm<1.100` pin: why it exists, the freshness check (`scripts/litellm_pin_check.py`) and its cron wrapper, the three verdicts, and how to lift the cap safely
- [USAGE.md](USAGE.md) — CLI, REST API, MCP, Python SDK patterns
- [INTEGRATION.md](INTEGRATION.md) — integrate into your app: deployment, clients, auth, errors
- [SECURITY.md](SECURITY.md) — security model and credential handling
- [EDGE_CASES.md](EDGE_CASES.md) — critical edge cases and handling
- [RESILIENCE.md](RESILIENCE.md) — retries, backpressure, format negotiation
- [FAILURE_RESILIENCE.md](FAILURE_RESILIENCE.md) — partial failures, token limits, budget exhaustion
- [LOCAL_CI.md](LOCAL_CI.md) — reproduce the hosted CI workflow locally with `act` (runner image pin, per-job commands)
- [operations.md](operations.md) — deploy, supervision/restart policy, health probes, the `/metrics` families and scrape config, incident path
- [REPO_LAYOUT.md](REPO_LAYOUT.md) — tracked repo-root layout, plus the intentional local-only exceptions (live config, harness state, ignore-rule policy)
- [GITREINS.md](GITREINS.md) — the quality gate: lanes, DEGRADED-PASS/skip semantics, the staged-diff verdict-ordering trap
- [traceability-doctrine.md](traceability-doctrine.md) — the `ch:trace` marker grammar, close-out tiers, and the evidence/witness contract
- [model-catalog.yaml](model-catalog.yaml) — generated model catalog: category weights + cost tiers
- [CONTRIBUTING.md](../CONTRIBUTING.md) — dev setup, tests, PR process
- [CHANGELOG.md](../CHANGELOG.md) — release history
- [releases/v0.3.0-notes.md](releases/v0.3.0-notes.md) — v0.3.0 release notes: what shipped, upgrade notes, verification evidence

## Historical / archived

Early, dated artifacts kept for history. They are **not** current documentation
— the README and the guides above are authoritative.

- [PRD.html](PRD.html) — early, dated product-requirements draft (HTML), kept for history
- [Chimera-PRD.html](Chimera-PRD.html) — early, dated product-requirements draft (HTML), kept for history
- [audit-2026-08.md](audit-2026-08.md) — 2026-08 eleven-point audit snapshot, historical

## Dogfood run logs

- [dogfood/2026-12-08-104414-integration.md](dogfood/2026-12-08-104414-integration.md) — CLI surface walked with a real decision task (run 57-tick chimera-v2-dogfood-2026-12-08-10-44-14): both documented refusal shapes held (exit 2), the DF-CHIMERA-V2-120 stderr `dispatch degraded` warning verified honest, but 3/3 `auto` calls collapsed upstream of workers — deepseek dispatcher Insufficient Balance → no stages → generic single-worker fallback — while `--formation simple` delivered a real 3-stage panel (DF-CHIMERA-V2-160: demote to a working preset on healthy providers; DF-CHIMERA-V2-161: 7 healthy-state `api_key_source_fallback` WARNING blocks on stderr of every invocation incl. the model-free `chimera formations`); corroboration: pending DF-CHIMERA-V2-53-R2's format stamp recurs on this surface; cold 50.89 s / warm 36-41 s = provider tier, no PERF row; fresh-install battery at HEAD 67120b9: install/lint/tests 2446/2446/ci 5-5 OK, chaos cells unverified (2026-12-08)

- [dogfood/2026-12-08-072229-integration.md](dogfood/2026-12-08-072229-integration.md) — run 56, the OpenAI-SDK consumer walk (official openai 3.66.0, the auto plain-call class run 51's `simple`-based arms could not see): every documented error contract held live — 401 in 2.3 ms naming headers, 400 `stream_not_supported`, 404 `model_not_found` teaching message, 400 unknown override, aggregate usage as documented — but 3/3 plain `auto` calls carried `chimera_format_negotiation {"requested":"json_schema","served":null}` although the client sent no `response_format` (DF-CHIMERA-V2-53-R2, recurrence of complete DF-CHIMERA-V2-53: the dispatcher's own output schema is enforced internally and its removal on the schema-incapable deployed aggregator surfaces as if the client asked; bounding pair auto 3/3 present vs simple 1/1 absent); SDK round trip 19.0 s cold / 22.9 s warm = deployed model tier, not product latency (2026-12-08)
- [dogfood/2026-12-08-064618-integration.md](dogfood/2026-12-08-064618-integration.md) — run 55, preset-formation deliverable walked with a real decision question (K8s vs Compose): the merged answer is genuinely good (verdict + scale-appropriate tradeoffs + what-would-change list, one call, honest itemized trace), but `debate` is not a debate — both workers get name-token-only prompt differences on the same model and return byte-identical Decision lines (DF-CHIMERA-V2-159), docs describe a 3-worker topology the shipped product does not run (DF-CHIMERA-V2-158), and `claude-sonnet-4.6` in doc examples recurs at CONFIG.md:266/OPENAI_API.md:716 against every catalog (DF-CHIMERA-V2-157-R2); debate 58.7 s cold / 66.3 s warm $0.069, quick-panel 47.6 s $0.037 — minute-scale waits are the deployed config's model tier, not product latency (2026-12-08)
- [dogfood/2026-12-08-062436-integration.md](dogfood/2026-12-08-062436-integration.md) — run 54, custom-DAG surface walked end to end: your structure is honored exactly with zero dispatcher-model spend, negative arms all documented-contract-fast; two gaps — every successful custom request logs a false `unknown_formation` warning (DF-CHIMERA-V2-156, dispatcher.py:1117 reached before the custom_dag branch) and the README/docs example's stage model `anthropic/claude-sonnet-4.6` is absent from every shipped catalog so the copy-paste body 400s (DF-CHIMERA-V2-157); 5.28 s cold / 4.92 s warm 3-stage chain (2026-12-08)
- [dogfood/2026-12-08-060113-integration.md](dogfood/2026-12-08-060113-integration.md) — run 53, native REST multi-endpoint workflow: deliberate cold/warm with wall−trace ≤ 40 ms, actionable 400/422 contracts, web-sessions history injection verified, metrics counters exact; one gap — the /web/sessions store dies on restart undocumented (DF-CHIMERA-V2-155), post-restart 404 indistinguishable from an unknown id (2026-12-08)
- [dogfood/2026-12-08-053200-integration.md](dogfood/2026-12-08-053200-integration.md) — web UI walked by a real instrumented browser: the Live DAG panel silently never renders after its first paint (stale mermaid `data-processed`; raw markup shown, Fit/zoom inert, zero console errors), the formation select under-labels `simple`'s two workers, and README's `/v1/health` semantics contradict the shipped in-flight behavior; deliberations, stats and metrics all honest; 93 ms page load, 14.4 s cold / 12.9 s warm chat (2026-12-08)

- [dogfood/2026-12-08-045624-integration.md](dogfood/2026-12-08-045624-integration.md) — OpenAI drop-in walked by the official `openai` SDK: stream/model/token/422/idempotency-replay contracts all held, but `/v1/chat/completions` idempotency is body-blind — a reused key with a different prompt returns the earlier answer (200, `X-Idempotent-Replay: true`) while `/v1/deliberate` 409s; measured 4.4 s warm deliberation, 1.8 ms wrong-answer replay (2026-12-08)

- [dogfood/2026-12-08-042804-integration.md](dogfood/2026-12-08-042804-integration.md) — embedded-library walk: the library works (README snippet verbatim, structured output, concurrent calls) but its failure contract is undocumented, `DeliberationOverrides` is documented nowhere, and `timeout_total_s` clamps per stage (2 s budget -> 4.01 s); fresh bunker install at HEAD with 2439/2439 tests (2026-12-08)

- [dogfood/2026-12-08-041650-integration.md](dogfood/2026-12-08-041650-integration.md) — preset walk: `speed`/`quick-panel` cannot load on the shipped template and `--stage-models` cannot repair them; the repair that does, plus scoped timings (2026-12-08)

- [dogfood/2026-12-08-040154-integration.md](dogfood/2026-12-08-040154-integration.md) — fresh-user walk of the shipped template: unusable speed/quick-panel presets and info-level discovery logs; fresh bunker install at HEAD (2026-12-08)

- [dogfood/2026-12-08-034727-integration.md](dogfood/2026-12-08-034727-integration.md) — configured CLI fallback and timing evidence (2026-12-08)

- [dogfood/2026-11-26-150341-install-harvest.md](dogfood/2026-11-26-150341-install-harvest.md) — bunker installation harvest and evidence limits (2026-11-26)
- [dogfood/2026-12-07-232913-mcp-consumer.md](dogfood/2026-12-07-232913-mcp-consumer.md) — raw stdio MCP consumer probes on a live server (2026-12-07)
- [dogfood/2026-12-07-235921-mcp-partial.md](dogfood/2026-12-07-235921-mcp-partial.md) — partial MCP walk: official SDK results and open clauses (2026-12-07)
- [dogfood/2026-12-07-run36-mcp-integration.md](dogfood/2026-12-07-run36-mcp-integration.md) — run-36 MCP integration report; install blocked by launcher guard (2026-12-07)
- [dogfood/2026-12-08-integration.md](dogfood/2026-12-08-integration.md) — run-37 CLI real use: dead-provider selection and unreachable dispatch stage; six rows filed (2026-12-08)

Historical run logs: each file is a dated snapshot of one real-use dogfood run
against the live deployment, **not** a description of current behavior.

- [dogfood/2026-08-03-integration.md](dogfood/2026-08-03-integration.md) — run 1 integration report (2026-08-03)
- [dogfood/2026-08-13-integration.md](dogfood/2026-08-13-integration.md) — run 2 integration report (2026-08-13)
- [dogfood/2026-08-23-integration.md](dogfood/2026-08-23-integration.md) — run 3 integration report (2026-08-23)
- [dogfood/2026-09-04-runB-integration.md](dogfood/2026-09-04-runB-integration.md) — run 6, release-lag + deploy-parity focus (2026-09-04)
- [dogfood/2026-09-11-integration.md](dogfood/2026-09-11-integration.md) — run 7 integration report (2026-09-11)
- [dogfood/2026-09-16-runB-integration.md](dogfood/2026-09-16-runB-integration.md) — run 9B, real-SDK + bunker-install focus (2026-09-16)
- [dogfood/2026-09-20-runB-integration.md](dogfood/2026-09-20-runB-integration.md) — run 10, web-UI (`/web/`) live-DAG focus (2026-09-20)
- [dogfood/2026-09-22-integration.md](dogfood/2026-09-22-integration.md) — run 11, custom-formation authoring focus (2026-09-22)
- [dogfood/2026-09-23-integration.md](dogfood/2026-09-23-integration.md) — run 12, real-browser web-UI pass (2026-09-23)
- [dogfood/2026-09-24-integration.md](dogfood/2026-09-24-integration.md) — run 13, docker deploy surface on fresh hardware (2026-09-24)
- [dogfood/2026-09-25-integration.md](dogfood/2026-09-25-integration.md) — run 14, PyPI wheel install + independent MCP client (2026-09-25)
- [dogfood/2026-09-25-run15-integration.md](dogfood/2026-09-25-run15-integration.md) — run 15, official OpenAI SDK compat surface (2026-09-25)
- [dogfood/2026-09-25-run16-integration.md](dogfood/2026-09-25-run16-integration.md) — run 16, custom OpenAI-compatible provider seam focus (2026-09-25)
- [dogfood/2026-09-28-run17-integration.md](dogfood/2026-09-28-run17-integration.md) — run 17, web UI auth friction (2026-09-28)
- [dogfood/2026-10-01-run18-integration.md](dogfood/2026-10-01-run18-integration.md) — run 18, web UI scripted multi-turn (2026-10-01)
- [dogfood/2026-10-09-run19-integration.md](dogfood/2026-10-09-run19-integration.md) — run 19, fresh-machine install + CLI machine-readable failure contracts (2026-10-09)
- [dogfood/2026-10-09-run20-integration.md](dogfood/2026-10-09-run20-integration.md) — run 20, operator-under-load: concurrent panels + failure resilience per surface (2026-10-09)
- [dogfood/2026-10-12-run21-integration.md](dogfood/2026-10-12-run21-integration.md) — run 21, re-proof of the run-20 fix wave + REST-vs-chat failure-visibility parity (2026-10-12)
- [dogfood/2026-10-12-run22-integration.md](dogfood/2026-10-12-run22-integration.md) — run 22, SSE wire protocol client implemented from docs/INTEGRATION.md alone (2026-10-12)
- [dogfood/2026-10-15-run23-integration.md](dogfood/2026-10-15-run23-integration.md) — run 23, idempotency + REST custom-DAG seam (2026-10-15)
- [dogfood/2026-10-15-run24-integration.md](dogfood/2026-10-15-run24-integration.md) — run 24, chimera-mcp (MCP stdio surface) as a real client (2026-10-15)
- [dogfood/2026-10-20-run25-integration.md](dogfood/2026-10-20-run25-integration.md) — run 25, task-router registry source: contract holds, price provenance broken (2026-10-20)
- [dogfood/2026-10-23-run26-integration.md](dogfood/2026-10-23-run26-integration.md) — run 26, delivery chain: published wheel vs deployed service vs HEAD (2026-10-23)
- [dogfood/2026-10-26-run27-integration.md](dogfood/2026-10-26-run27-integration.md) — run 27, fresh-install artifact identity + live API re-proof (2026-10-26)
- [dogfood/2026-11-16-run28-integration.md](dogfood/2026-11-16-run28-integration.md) — run 28, operator's view of the monitoring plane: /metrics + health probes (2026-11-16)
- [dogfood/2026-11-16-run29-library-integration.md](dogfood/2026-11-16-run29-library-integration.md) — run 29, in-process Python API: Engine + LiteLLMGateway as a library (2026-11-16)
- [dogfood/2026-11-16-run30-budget-perf-integration.md](dogfood/2026-11-16-run30-budget-perf-integration.md) — run 30, per-stage budget surface + the cost of an explicit formation (2026-11-16)
- [dogfood/2026-11-20-run31-provider-resilience-integration.md](dogfood/2026-11-20-run31-provider-resilience-integration.md) — run 31, provider resilience: one dead aggregator discards the whole run (2026-11-20)
- [dogfood/2026-11-20-run33-retry-resilience-integration.md](dogfood/2026-11-20-run33-retry-resilience-integration.md) — run 33, retry layer: one call is three upstream requests, a recovered 429 is invisible (2026-11-20)
- [dogfood/2026-11-20-run34-abandon-resume-integration.md](dogfood/2026-11-20-run34-abandon-resume-integration.md) — run 34, walking away: the abandoned run keeps the slot, keeps spending, and is counted as a success (2026-11-20)
- [dogfood/2026-11-23-run35-fallback-auth-integration.md](dogfood/2026-11-23-run35-fallback-auth-integration.md) — run 35, live fallback: a credential-dead provider returns 200 with an aggregator-only answer, auth and error contracts verified, three surfaces timed (2026-11-23)
- [dogfood/diagnostics.md](dogfood/diagnostics.md) — build/diagnostic trail behind the 2026-08-03 run
