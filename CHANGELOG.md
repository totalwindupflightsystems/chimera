# Changelog

All notable changes to Chimera will be documented in this file.

## [Unreleased]

## [0.4.0] — 2026-11-30

### Added

- **Every upstream retry is logged and counted** (DF-CHIMERA-V2-128). Gateway retries — a rescued 429 — were invisible: no log event, no counter. `src/chimera/gateway.py` now emits structured retry events and `src/chimera/metrics.py` counts retries, so a saved call is observable.

### Fixed

- **`X-Chimera-Timeout` is honoured and validated on `/v1/chat/completions`** (DF-CHIMERA-V2-116). The header was documented for the REST surface but the OpenAI-compatible chat route silently ignored it, so a caller asking for a smaller budget paid the full unbounded wall time. It now applies with the same validation as `/v1/deliberate`, and chat idempotency keys include the exact timeout header so distinct budgets cannot replay one another.
- **Retry jitter is decorrelated per call** (DF-CHIMERA-V2-127). Backoff jitter was seeded from the attempt number (`hash(str(attempt))`), so every concurrent caller drew the same delay and retried in lock-step — 4 in-flight requests retried within 0.2 s of one another. Each call now draws its own jitter, and the pre-jitter cap is preserved rather than re-clamped, keeping retry timing semantics unchanged.
- A quota-dead provider's auto-dispatch refusal now classifies as `no_healthy_candidate` with the machine-readable 503 envelope instead of an opaque failure (RELEASE-FINDING-2026-11-21-002).
- release-verify classifies provider-billing quickstart failures instead of failing opaquely (RELEASE-FINDING-2026-11-21-001).
- Release acceptance evidence binds to the exact tag target commit (RELEASE-FINDING-2026-11-21-006).

### Changed

- README names the `use_stdout` observability default and its remedy in the Python recipe block (README-15).
- Cold-cache mypy no longer double-stacks the src-layout package base (GUARD-MYPY-001).
- The tier-2 judge evaluator is capped at 20 minutes so a stuck judge fails loudly instead of burning the 90-minute ceiling (CH-MAINT-013).

### Known issues

- `/v1/health` can read `degraded` while deliberations succeed elsewhere: cliproxy missing credentials, hermes gateway queue_full, 6/9 providers healthy (INT-PROV-HEALTH-2026-11-25) — external provider state, not a code defect.
- A stale deployed process is invisible: `/v1/health` prints `details.commit` but nothing compares it to the branch, and the deploy/upgrade path is undocumented (DF-CHIMERA-V2-134).
- A worker-layer wipeout still returns 200 with top-level `degraded_reasons=[]`; only `trace.worker_failures` tells the truth (DF-CHIMERA-V2-111-R2).
- Trace token/cost accounting trusts provider-reported usage and can over-report (DF-CHIMERA-V2-121).
- An abandoned client's deliberation keeps the concurrency slot, pays upstream calls, and metrics book it as a delivered 2xx (DF-CHIMERA-V2-132, DF-CHIMERA-V2-133).
- The default `auto` formation trades wall time and cost for quality: the README quickstart's first command takes ~79 s vs ~5.8 s with `--formation speed`, and the quickstart does not say so (DF-CHIMERA-V2-137).
- Provider `Retry-After` headers override `retry.base_delay_ms` entirely and are uncapped (DF-CHIMERA-V2-129).

## [0.3.0] — 2026-11-21

### Added

- **Prometheus `GET /metrics` on the API listener** (CHIMERA-V2-OPS-001). A dependency-free registry — request counter, latency histogram, and an error counter split by cause — rendered in the Prometheus text format 0.0.4 and served from the same listener as the API. Labels are route *templates* and an unmatched request collapses to `<unmatched>`, so a scanner cannot mint one time series per hit; the scrape endpoint is excluded from its own counters and the middleware is pure ASGI, so SSE bodies are never re-framed. Ships with `docs/operations.md`: deploy path, supervision and restart policy, the probe/health routes, the metric families, a `prometheus.yml` scrape block, and the incident path.
- **Rank-then-fuse aggregation, opt-in** (DF-CHIMERA-V2-102). A formation can set `rank: true` (plus `kappa`, default 3, and an optional `rank_model`) to have one cheap scorer call score every upstream output and send only the top-`kappa` to the merge prompt, each tagged `[rank i/n, score s]` with the omitted count named. Default `false`, so every existing formation merges exactly as before. Best-effort by construction: a failed or unparseable scorer pass feeds every output and records `rank_error`, so a cheap pass can never silently drop a worker's work, and unscored candidates sort after every scored one. The aggregator span carries `ranked_candidates` (dropped candidates included), `rank_kappa`, `rank_model`, the rank token counts and `rank_cost` in the run totals; `docs/CONFIG.md` documents the new keys.
- **Ordered merge fallback chain** (DF-CHIMERA-V2-120). `defaults.aggregator_fallbacks` and a per-formation `aggregator_fallbacks` list give the merge stage an ordered set of catalog models, and the engine walks it instead of retrying a single substitute: each entry is served, failed with its upstream error and class, or skipped for a recorded reason at zero provider latency. Real calls are bounded (4 per run), a quota-class failure demotes that account's entries rather than dropping its siblings, and omitting the key inherits the defaults while an explicit empty list disables the chain. This removes the retry tail that ended 3 of 4 measured runs at rc=2 after 83-187s with no answer while all three workers had already been billed; `trace.aggregator_model` names the model that actually served the merge (`null` when the stage degraded).

### Fixed

- **A quota-exhausted provider no longer sinks a deliberation** (DF-CHIMERA-V2-130). `/v1/health` already reported `error_class: quota` truthfully, but model selection built its candidate set from credential *presence* only, so a provider whose key exists and whose balance is empty was chosen, every stage call failed, and 3 of 4 measured runs ended in a 502 or an empty answer — while the aggregator retry pointed at the same dead `defaults.default_aggregator`. Selection now consults the health snapshot and a new short-lived `quota` block class (15 min, separate from the 7-day guardrail/credential blocks, never written on a timeout or a 5xx) at the start of every run, remaps quota-dead **worker and aggregator/merge/audit** stages onto the next healthy candidate, and answers 200 with stages served by that provider. When nothing healthy is left the run answers a machine-readable `503` (`error.type: no_healthy_candidate`) naming every skipped candidate's provider, model and failure class, instead of a bare 502. `/v1/health` keeps reporting `degraded`/`quota` while deliberations succeed elsewhere. `docs/CONFIG.md` documents the three block classes and their remedies.
- **A locked model no longer silently swallows a request's override** (DF-CHIMERA-V2-131). `lock_aggregator` / `lock_dispatcher` used to absorb `aggregator_model` / `dispatcher_model` with a 200 and no signal, so a caller whose configured aggregator was dead could not escape it through the API and a 502 named only the locked model. A first-class `discarded_overrides` field now carries a structured record (field, locked value, requested value) on both the success and the refusal surfaces — `NoHealthyCandidateError` / `LaneUnreachableError` included — through one shared clause builder, while the prose dispatch note and CLI output stay byte-identical.
- **`allowed_models` ids outside the catalog are rejected with 400** (DF-CHIMERA-V2-110). The bogus id used to be remapped onto a worker stage and die as an unhandled `KeyError` — HTTP 500, plain-text body, no `request_id`. Membership is now validated at both engine seams, before the dispatcher, so a rejected request costs zero upstream calls, and the sibling error-envelope work gives every 500 a JSON body with its `request_id`.
- **Malformed `X-Chimera-Timeout` values are rejected with 400** (DF-CHIMERA-V2-117). An unparsable value, a bare token with no `=`, and an unknown key were silently dropped, so a caller who asked for a smaller budget paid the full unbounded wall time. Each now answers 400 naming the offending pair verbatim; the header is validated into a local dict before anything is applied, so a mixed header (`total=5,per_stage=abc`) applies no part at all, and `nan` / `inf` are refused rather than sailing past the ceiling check.
- **Chimera is the only retry budget** (DF-CHIMERA-V2-126). LiteLLM's own two-retry ladder ran underneath every Chimera attempt, so one gateway attempt cost three upstream requests: measured against a 429-forever stub, `max_attempts` 1/3/5 cost 3/9/15 requests and a health probe documented as one attempt cost 3. `num_retries=0` is now declared after `**kwargs` in the production call — the authoritative directive, so a caller cannot resurrect a hidden ladder with `max_retries` either — and a caller that asks for a different budget is logged (`gateway_caller_retry_ignored`) instead of silently obeyed.
- **A failed merge retries on a proven in-run worker** (DF-CHIMERA-V2-120). Successful in-run stage models are appended after the configured and implicit fallback candidates as a bounded survivor call, and the trace names where the answering candidate came from.
- `chimera serve` honours the global `--config` flag and refuses an ambiguous config path instead of silently serving a different configuration (DF-CHIMERA-V2-119).
- An in-process `Engine` applies `observability.log_level` and `observability.use_stdout`; embedded callers previously had both ignored, with lines landing on stdout (DF-CHIMERA-V2-113).
- `credential_sources` reports the configured credential source instead of missing, with `docs/CONFIG.md` and `docs/OPENAI_API.md` updated to match (CHIMERA-V2-REVIEW-08).
- `CHIMERA_PORT` governs the container port again — the image `CMD` no longer pins `--port`, which had made the documented variable inert (README-13).

### Changed

- `/v1/health` and `/v1/health/ready` are bounded by a new `server.health_endpoint_budget_s` (default 1.5s) over a stale-while-revalidate single-flight probe: uncached `/v1/health` went 11.028s → 1.502s and `/v1/health/ready` 11.012s → 1.501s against a hanging provider, and a 60s poll no longer pays the full wait (PERF-1). Partial answers stay honest — `stale: true` with per-provider `age_s`, and a provider that has never answered reads `error_class: "in_flight"`.
- Explicit formations skip the dispatcher LLM call: a config-defined DAG or a named non-auto preset is now synthesized deterministically, so a run that paid 17969ms and $0.0013677 in dispatcher time issues no dispatcher call at all (trace 25997ms → 10418ms) (PERF-2). A formation can set `dispatch_prompts: true` to opt back in.
- `chimera.yaml.example` is back inside its 120-line minimal budget; fleet-operator settings moved to `chimera.yaml.fleet` (CH-MAINT-012).
- The local OpenAI-compatible provider seam is documented end to end in `README.md` and `docs/CONFIG.md`, covering the custom provider base-URL path and credential-source precedence (CHIMERA-V2-REVIEW-09).
- `docs/operations.md` joins the documentation index, and the README states that `CHIMERA_PORT` governs the container port (README-13).
- The 2026-11-16 run-28 and run-29 dogfood logs are indexed, so a fresh checkout passes the docs-index gate (INT-CI-014-R3).
- `CODE_OF_CONDUCT.md` carries the maintainer contact that was left as a placeholder, and the README badge names Contributor Covenant 2.0 to match the file (README-11/12).
- gitlab and github main are reconciled onto a single mainline, so either remote now serves the same release candidate (RELEASE-PARITY-2026-11-16).
- **The integration CI leg is non-blocking on the unfunded provider account** (INT-CI-022). It still runs on `main`; a failure that carries the provider-billing signature is classified as the recorded billing state, and a failure *without* that signature is annotated as a code regression instead of being mistaken for one. Every product leg — ruff, the 3.11/3.12/3.13 suites and the built-artifact packaging boundary — still gates a tag.
- **The public example documents the operator's fast path.** `chimera.yaml.example` gains the `quick-panel` formation (three flash-tier workers plus one small aggregator — the model tier is the budget cap), the `quick` alias the 9router upstream lane uses, a pro-tier `panel` escalation with `best_of_n` over two aggregators, and an auth block that ships disabled; `docs/operations.md` gains the "Internal service lane" section covering formation shapes, measured cost and latency, tailnet exposure via `tailscale serve`, which routes stay keyless, and the 9router wiring.

## [0.2.9] — 2026-10-30

### Fixed

- `chimera config init` templates include the `speed` formation again — v0.2.8's release gate failed its `--formation=speed` leg with `unknown_formation`.
- CI classifies the integration math-proof failure class instead of failing opaquely (INT-CI-018).

### Changed

- Seventeen in-bounds dependencies refreshed; the seven major upgrades (openai, mcp, huggingface_hub, importlib_metadata, pyflakes, python-dateutil, litellm) are held with verified caps.
- README gains Build and Limits/Known Gaps sections plus a post-0.2.8 release-surface review; docs document the `act` emulation limitation (docs/LOCAL_CI.md) and dogfood run 27 fresh-install evidence (install-gate rough).

## [0.2.8] — 2026-10-25

### Added

- Response-format negotiation, queue feedback, credential-source observability, and A2A agent discovery for OpenAI-compatible and operational clients.
- A minimal public configuration example separated from the operator-only fleet reference.

### Fixed

- Built-artifact packaging now blocks the operator fleet configuration from entering wheel and sdist releases.
- Provider/model pricing provenance, blocked-model state scope, MCP degraded-answer signaling, idempotency replay handling, and non-stream response sentinel handling are corrected.
- CI and documentation gates now prevent unindexed dogfood logs and verify the built package boundary before PyPI upload.
- The full installation extra now includes the dependencies required by the documented test suite.

### Changed

- Health reporting, registry fallback diagnostics, model-sync freshness, and CLI error exit codes now expose clearer machine-readable behavior.

### Fixed

- **Blocked-models state is per-install, not machine-wide**
  (CHIMERA-V2-REVIEW-03). The registry persisted to
  `~/.chimera/blocked-models.json`, so every chimera process on the host
  shared one file and a fresh clone inherited blocks it never recorded —
  e.g. `provider key rejected` warnings for deepseek/openrouter models a
  mock-only config had never configured. The default path is now resolved
  at registry construction: `$CHIMERA_BLOCKED_MODELS_PATH` when set, else
  `<repo>/.chimera/blocked-models.json` of the nearest enclosing checkout
  (walk-up to the first `pyproject.toml`; the directory is gitignored),
  else the legacy home path with a `UserWarning` for bare pip installs.
  Blocks recorded before this change remain in the legacy file, unread;
  `chimera models` and the `credential failure` hint now render the
  registry's actual state file instead of a hardcoded location.

## [0.2.7] — 2026-09-21

### Fixed

- **A provider that cannot answer inside the probe budget is reported `slow`
  instead of permanently degrading `/v1/health`** (DF-CHIMERA-V2-27). Measured
  live: the `hermes` gateway injects a ~43.6k-token system prompt, so a
  `max_tokens=1` probe took 108.3s against the 10.0s budget while the gateway
  answered `/v1/models` in 0.33s and the same model called directly upstream
  answered in 1.9s — a bare `timeout` verdict made `status` read `degraded`
  forever, which made a REAL hermes outage indistinguishable from the standing
  condition. A probe that never lands now reports `error_class: "slow"` with
  the measured wait (`latency_s`, plus the wait in the `error` text) and is
  named in the new top-level `slow_providers` array; it does NOT degrade
  `status` and is NOT in `unhealthy_providers`, because nothing about that
  provider was measured beyond its latency. Every other failure — connection
  refused, HTTP 5xx, auth, quota — keeps its class and still reads
  `healthy: false` / `degraded` exactly as before. `slow_providers` and
  `probe_skipped_providers` are additive fields, so existing consumers are
  unaffected; the class-aware smoke report prints `slow` and `probe_skipped`
  providers as INFO rather than as a degradation warning.

### Added

- **`providers.<name>.health_probe: false`** (DF-CHIMERA-V2-27) skips the live
  connectivity probe for that provider entirely (no upstream call, no tokens);
  it is reported `probe_skipped`, named in the top-level
  `probe_skipped_providers`, and does not satisfy `/v1/health/ready` — the
  omission stays visible rather than reading as healthy.

## [0.2.6] — 2026-09-17

### Added

- **`chimera --version`** (and `python -m chimera --version`) now report the
  installed version, which the README quickstart documents (DF-CHIMERA-V2-4).

### Fixed

- **An unknown formation is rejected at the user-facing edge** instead of
  silently falling back to `auto`: the CLI and MCP surfaces exit 2 / return an
  error before any provider call (DF-CHIMERA-V2-7), and the `/web` session chat
  surface returns HTTP 422 (DF-CHIMERA-0917-2), matching the REST
  `/v1/deliberate` behaviour (422).
- **Models whose provider credential fails auth are blocked from selection**
  with an actionable remedy instead of surfacing as an opaque provider error
  (DF-CHIMERA-V2-6).
- **`bin/chimera-mcp-hermes` is venv-agnostic** (QA-CHIMERA-V2-12): the wrapper
  execs the repo-local `.venv/bin/chimera-mcp` only when that interpreter is
  live, falls back to a `chimera-mcp` found on `PATH` when the repo venv is
  missing or dead (fresh install), and exits 1 naming both attempted paths when
  neither exists.
- **The drop-in `/v1/chat/completions` 404 explains that the `model` field
  selects a FORMATION**, not a catalog model id (DF-CHIMERA-0911-3).
- **The dogfood run log for 2026-09-16 is indexed**, restoring the docs index
  test at HEAD (DF-CHIMERA-0917-1).

### Changed

- **The live `chimera.yaml` is no longer tracked in the public repo** (the repo
  ships `chimera.yaml.example` only), so fresh clones can run
  `chimera config init` (DF-CHIMERA-0916B-4).
- **Local CI (`act`) pins the runner image and the ruff version** so local runs
  reproduce hosted CI, and the docs state the local-vs-hosted job boundary
  (QA-CHIMERA-V2-7).
- **Every `docs/` file is indexed from the README/docs index**, and that index
  is enforced by a test (CH-GAP-052); the `python -m chimera` module entry point
  is documented (DOC-1).
- **The release gate asserts the README quickstart CLI surface against the
  PUBLISHED pinned wheel** in `release-verify`, so a wheel that cannot run a
  documented command fails CI (DF-CHIMERA-0916B-3).

### Security

- **Private host addresses were scrubbed from published content** and a leak
  guard (with an explicit CIDR allowance) now blocks recurrence (INT-CI-005).

## [0.2.5] — 2026-09-11

### Fixed

- **LiteLLM's stdout debug banners are suppressed on every deliberation path**
  (DF-CHIMERA-0911-1). A real `formation=speed` deliberation on the published
  0.2.4 wheel emitted three ANSI
  `Provider List: https://docs.litellm.ai/docs/providers` lines straight onto
  stdout — i.e. into the MCP JSON-RPC wire — while `formation=simple` stayed
  clean, which is why the 0.2.4 gate (simple only) missed it. Both LiteLLM
  print paths are gated on the process-global `litellm.suppress_debug_info`,
  which defaults to `False` and which Chimera never set:
  `litellm_core_utils/get_llm_provider_logic.py` (the ANSI banner, reached via
  LiteLLM's own internal provider lookups — e.g. OpenRouter's
  `get_supported_openai_params` → `utils.supports_reasoning` — so it fires even
  on a *successful* call) and `litellm_core_utils/exception_mapping_utils.py`
  (the `Give Feedback / Get Help` block printed for every mapped provider
  error).

  `chimera.gateway` — the single module that calls LiteLLM — now sets
  `suppress_debug_info = True` (and `set_verbose = False`) through
  `ensure_litellm_quiet()` immediately before **every** completion, in the
  async path and the sync fallback. That covers MCP, CLI and HTTP-API callers
  without patching site-packages or redirecting process stdout globally, and it
  runs before the exception-mapping path, which executes inside
  `completion()`/`acompletion()`. Regression coverage:
  `tests/test_litellm_stdout_suppression.py` (ordering with an injected litellm
  module, exception-path ordering, and a behavioural test that drives the real
  gateway against an unroutable model and asserts no banner reaches stdout).

### Changed

- **The release probe can drive any formation** (DF-CHIMERA-0911-1):
  `scripts/probe_mcp_stdio.py` now accepts `--formation=NAME` (a single
  probe-owned token that is stripped from the child command, so it can never be
  confused with the server argv) or the `CHIMERA_PROBE_FORMATION` environment
  variable; the default stays `simple`. The release gate verifies **both**
  `simple` and `speed` — the leak was formation-dependent. Offline contract
  tests: `tests/test_probe_mcp_stdio.py`.
- The `litellm>=1.50.0,<1.100` cap stays: it and the suppression above guard
  two *different* regressions (see the corrected 0.2.4 entry).

## [0.2.4] — 2026-09-11

### Fixed

- **First published artifact carrying the CLI/MCP stderr pin** (fix 27f0b35,
  DF-CHIMERA-V2-3): the two-phase `configure_logging(..., force_stderr=True)`
  pin on the CLI path — which stops provider auto-discovery / structlog lines
  from polluting stdout ahead of real output — shipped in-repo after the
  0.2.3 upload, so no published wheel contained it. 0.2.4 is the first PyPI
  release whose `chimera` / `chimera-mcp` entry points are stdout-clean.

- **`litellm` capped below 1.100** (found by the strengthened probe,
  DF-CHIMERA-0911-1): the first fresh-venv run of the probe against the 0.2.4
  wheel failed with 8 non-JSON-RPC stdout lines. `litellm>=1.50.0` let a clean
  install resolve **1.100.1**, which replaced its stderr
  `logging.StreamHandler()` with `LevelRoutingStreamHandler` (routes every
  record *below* WARNING to `sys.stdout`). `force_stderr` only pins chimera's
  own sinks, so the first real `completion()` re-polluted the MCP JSON-RPC
  wire for any consumer — the exact failure the release probe exists to catch.
  The requirement is now `litellm>=1.50.0,<1.100`; regression tests pin both
  the range and the lockfile version.

  **Correction (0.2.5):** this entry originally claimed 1.99.0 was "verified
  stderr-only". That is false, and the 0.2.5 gate proved it: the cap only
  removes the 1.100+ *logging-handler* regression, while 1.99.0 keeps the
  separate, always-on `suppress_debug_info=False` bare-`print()` banner path
  that leaked three ANSI lines onto the MCP stdout wire on `formation=speed`.
  Both guards are needed — the cap **and** the suppression added in 0.2.5.

### Changed

- **Release probe reaches a real deliberation call** (DF-CHIMERA-0911-1):
  `scripts/probe_mcp_stdio.py` now drives its depth call against
  `chimera_deliberate` (deterministic `17 * 23` prompt, formation=simple)
  instead of the catalog-only `chimera_models` call. A handshake/catalog
  call never triggers the lazy LiteLLM import, so the published 0.2.3 wheel
  passed the old probe while still polluting stdout on a real deliberation.
  The probe now fails unless the call returns JSON with a non-empty merged
  answer; offline contract tests live in `tests/test_probe_mcp_stdio.py`.

## [0.2.3] — 2026-09-08

### Added

- **`chimera config init`** (CH-GAP-050): first-run without a config is no
  longer a dead-end raw traceback — the CLI prints a friendly remedy and
  `chimera config init` scaffolds a working `chimera.yaml` from the shipped
  template.
- **`chimera.yaml.example` ships inside the wheel** (CH-GAP-049,
  force-include) so the README Quickstart `cp chimera.yaml.example
  chimera.yaml` works for every pip/pipx consumer.
- **MCP stdio purity** (DF-CHIMERA-0906-2): the `chimera-mcp` entry point
  forces every log sink to stderr, so stdout carries ONLY JSON-RPC frames —
  real MCP clients no longer die on structlog lines before the initialize
  response. Regression-covered by `tests/test_mcp_stdio_purity.py`
  (subprocess handshake against the real console scripts).
- **Durable MCP wrapper** (DF-CHIMERA-V2-1): `bin/chimera-mcp-hermes` execs
  the repo venv binary instead of dead-exec'ing a missing one.

### Fixed

- **README Quickstart is live again for pip consumers** (DF-CHIMERA-0906-1):
  fresh venv + `pip install chimera-deliberation[full]` → `chimera config
  init` → bare `chimera run` with only `DEEPSEEK_API_KEY` returns a merged
  answer.

## [0.2.1] — 2026-08-23

### Fixed

- **Bare install works again** (CH-GAP-026/041): `from chimera import Engine`
  no longer crashes with `ModuleNotFoundError: fastapi` (lazy web imports),
  and the `chimera` / `chimera-mcp` console scripts work on a bare wheel
  install (click/rich/mcp moved into base dependencies).
- **`stream:true` is rejected with HTTP 400 `stream_not_supported`**
  (CH-GAP-030) instead of silently returning a non-stream completion.
- **`max_tokens` is honored** (CH-GAP-031) — no more 3548-token essays when
  `max_tokens:1` is requested.
- **Unknown models return HTTP 404 `model_not_found`** (CH-GAP-027) instead
  of silently substituting another model.
- **Server default port is 8765** (CH-GAP-038).
- **Health endpoints expose the running git commit** (CH-GAP-039) so a
  stale deployment is visible (`/v1/health` → `details.commit`).
- **CI packaging smoke gate** (CH-GAP-041): fresh venv + bare wheel install
  → import + `chimera --help` + `chimera-mcp` initialize handshake.

## [0.1.0] — 2026-06-18

### Added

- **Core engine**: Dynamic DAG deliberation — dispatcher designs formation, workers execute in parallel, aggregator merges
- **Auto formation**: Dispatcher auto-designs custom DAGs based on prompt complexity and model catalog
- **Preset formations**: `simple` (2 workers), `debate` (3 workers), `audit` (worker + reviewer)
- **Custom formations**: Define arbitrary DAG presets in `chimera.yaml`
- **Category-weighted model selection**: Models scored by category with configurable bandwidth offsets
- **Budget-first defaults**: All roles default to budget models; overridable per-request
- **Client-defined custom DAG**: `dag` + `allow_custom_dag` — clients send full DAG definitions
- **Per-stage model overrides**: `stage_models` field forces models per stage
- **Structured output**: `output_schema` with provider-aware `json_schema → json_object → text` negotiation
- **Web UI**: Session-backed multi-turn chat with live Mermaid DAG rendering via SSE
- **MCP server**: 3 tools (`chimera_deliberate`, `chimera_formations`, `chimera_models`)
- **OpenAI-compatible endpoint**: `POST /v1/chat/completions`
- **Resilience**: Circuit breakers, retry with exponential backoff, request queue with backpressure, rate limiting, API key auth
- **Observability**: `structlog` JSON logging, `RequestId`, `StageSpan`, `DeliberationTrace`, optional Langfuse tracing
- **CI/CD**: GitHub Actions (3.11/3.12/3.13 matrix), auto-publish to PyPI on version tags
- **Pre-commit**: GitReins Tier 1 (secrets scan, lint, tests)
- **Packaging**: `pipx install chimera-deliberation[full]`, extras: `[server]`, `[cli]`, `[mcp]`, `[web]`

### Supported Providers

- DeepSeek (V4 Flash, V4 Pro) — budget defaults
- OpenRouter (Claude Sonnet 4, Gemini 2.5 Flash, Kimi K2.7, MiniMax M3)
- Z.AI Coding Plan (GLM-5.2)
- Any OpenAI-compatible provider via LiteLLM
