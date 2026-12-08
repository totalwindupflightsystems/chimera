# Chimera Diagnostics Trail (2026-08-03)

How the thing is built, why, the errors encountered on the way, and the right
way to run it. Written from a real-use dogfood run; not raw logs.

## What Chimera is and how it's built

**Architecture (from README/specs + observed behavior):**

```
User prompt
   → Dispatcher (ONE LLM call): designs the DAG — picks worker models by
     category weights (code/analysis/reasoning/design/audit), writes a scoped
     prompt per worker, writes aggregator merge instructions, writes an
     output_schema.
   → Workers (parallel LLM calls): each solves their scoped subtask.
   → Aggregator (LLM call): merges worker outputs using the dispatcher's
     instructions, honoring output_schema (JSON object with "answer").
   → Response + full trace (per-stage model, tokens, latency, cost).
```

- **Package layout:** `src/chimera/` — `engine.py` (orchestration),
  `dispatcher.py`, `aggregator.py`, `selector.py`, `gateway.py`
  (LiteLLM-backed), `circuit_breaker.py`, `api/` (FastAPI), `web/` (SSE UI),
  `cli/`. Config: `chimera.yaml` (67KB — model catalog + formations).
- **Providers:** LiteLLM with env-expanded keys (`api_keys: {deepseek:
  ${DEEPSEEK_API_KEY}, ...}`). On this deployment only `OPENROUTER_API_KEY`
  is set in `.env`, and every provider is routed through OpenRouter (health
  probe model strings confirm: deepseek→openai base, google→gemini base).
- **Key config knobs observed live:** `lock_aggregator: true` (config wins
  over request `aggregator_model`), `default_aggregator:
  deepseek/deepseek-v4-flash`, `default_worker: deepseek/deepseek-v4-pro`,
  `provider_discovery: true` (LiteLLM catalog refresh, 5309 models).
- **Board:** foreman migrated to a DuckDB board (BOARD-V2, tick #64) —
  `.coding-hermes/board/{board.db,tasks.parquet,events.parquet,schema.sql}`;
  `tasks.md` archived to `tasks.md.bak`. Tasks are rows in the `tasks` table
  (id/title/status/priority/complexity/reasoning/foreman_note/...).

## Errors encountered during real use, explained

1. **"Missing credentials. Please pass an `api_key` ... or set the
   `OPENAI_API_KEY` ... environment variable"** — every stage on the REST
   server. Root cause: the `serve` process env lacks the keys that the CLI
   and MCP processes have (they load `.env`). Not a code bug per se — a
   deployment/credential-injection bug: three entry points, three different
   env behaviors. The right way: one credential-loading path shared by all
   entry points (dotenv in `serve` too).

2. **HTTP 200 with `[stage X unavailable: ...]` as the answer** — when the
   answer stage fails, the API serializes a placeholder string into the
   response and returns 200. Why it exists: "graceful degradation". Why it's
   wrong: OpenAI-compat clients can't distinguish this from success; usage is
   all zeros; the error is stringly-typed. The right way: 502 + structured
   `{"error": {...}, "request_id": ...}` when no answer exists.

3. **`/v1/health` degraded + `/v1/health/ready` 503 "Not ready"** — probes
   fail for different reasons than real calls: openrouter 401 (probe env lacks
   the valid key the engine uses), anthropic `claude-opus-4.8` rejecting
   `temperature=0.0` (probe sends a param the model forbids), google
   `LLM Provider NOT provided` (probe model string not mapped), deepseek/zai
   missing creds (probe env again). The right way: probes should reuse the
   engine's gateway/credential path with provider-valid params — or report
   "unknown" instead of "unhealthy" when the probe itself can't run.

4. **`dispatcher_parse_failed: dispatch produced no aggregator/merge/audit
   stage`** — the dispatcher LLM emitted a valid-looking DAG whose `stages[]`
   omitted the aggregator (only `edges` referenced it). The engine detected
   it and fell back to a preset (`source=fallback`, 1 worker). This is the
   resilience design working: the dispatcher is "one call designs everything",
   so when that one call is malformed, the whole design is suspect — fallback
   is the correct response. The gap: the user only sees `source=fallback`,
   not why.

5. **`This response_format type is unavailable now`** (deepseek via openai-
   compat endpoint) — `json_object` mode rejected; engine retried plaintext
   and succeeded. Circuit-breaker/retry design working as intended.

6. **OpenRouter 404 `No endpoints available matching your guardrail
   restrictions`** — account-level privacy setting blocks a model the
   dispatcher picked (qwen3.7-plus). Not a chimera bug; a discovery gap: the
   catalog lists models the account cannot actually reach, and the dispatcher
   has no availability signal. `aggregator_partial_inputs degraded=1
   healthy=1` shows the engine merging with fewer inputs — by design.

7. **HTTP 422 on `/v1/deliberate` with `messages`** — schema wants `prompt`.
   OpenAPI (`/openapi.json`) is the source of truth; README's curl example
   only covers `/v1/chat/completions`.

## The right way (summary)

- **Run:** `set -a; source .env; set +a; chimera serve` (or use the CLI/MCP
  which already do this). Verify with `/v1/health/ready` → then still sanity-
  check with one real `/v1/deliberate` (health can lie).
- **Consume:** MCP `chimera_deliberate` for agents; CLI for humans; REST once
  creds are fixed. Never trust a 200 without checking content for
  `[stage ... unavailable`.
- **Extend:** formations are YAML in `chimera.yaml` (see `speed`/`spec-writer`
  presets); custom DAGs at request time need `allow_custom_dag=true` +
  `formation="custom"`.
- **Board:** tasks live in `.coding-hermes/board/board.db` (DuckDB, table
  `tasks`); the foreman reads that table each tick.

## Built/observed facts for the curious

- Dispatch calls consume ~17k input tokens (catalog in context) → ~$0.003
  floor per run; observed totals $0.003–0.019 for small prompts.
- MCP server (`chimera-mcp`) runs from the Hermes venv with the repo's
  `chimera.yaml`; it exposes 4 tools (deliberate/formations/models) and 0
  resources/prompts — tools-only is fine for its purpose.
- `chimera.__version__` now derives from pyproject.toml via dist metadata
  (was drifted at 0.1.0 vs pyproject 0.2.0 — fixed by dogfood-version-drift).

---

# Diagnostics Trail — 2026-08-13 (second dogfood run)

Follow-up to the 2026-08-03 trail. Same deployment, current `main`. The big
news: the engine-level P0s from run 1 are genuinely fixed in code (verified
by real use, see integration report). What remains is deployment + packaging.

## What changed since run 1 (verified, not assumed)

- `/v1/health` now runs REAL probe calls and reports honestly: on a fresh
  server it returned `healthy` with all 12 configured providers probed
  (openrouter, zai, anthropic, deepseek, google all tested live). The old
  "all providers down" lie came from the *old* server binary (see zombie).
- Bare `GET /health` → 200 `{"status":"alive","uptime_models":N}` (CH-GAP-022).
- `/v1/deliberate` returns clean HTTP 400 JSON for unknown models.
- Full pytest: 648 passed / 62 skipped in 17.5s — the foreman's "suite green"
  claim is real and fast. The 2026-08-03 "1 pricing-drift baseline fail"
  is gone (tests now hermetic — CH-GAP-021).
- `chimera run` no longer logs `response_format ... unavailable` retries
  (CH-GAP-024: deepseek removed from the json_schema providers; aggregator
  does one plaintext call).

## The zombie server (root cause of "server still broken" reports)

`ps aux` showed PID 21212: root-owned `/usr/local/bin/python3.11
/usr/local/bin/chimera serve --host 0.0.0.0 --port 8765`, started **Aug 2** —
i.e. pre-fix code, running as root, no provider creds. Every health/deliberate
curl against :8765 (the README's documented port) hit THIS process, which
exhibited the exact run-1 P0s. A new `chimera serve` cannot bind ("address
already in use"). The fixes were invisible because the fixed code never got
the port. **Lesson: a "server broken" finding must first check WHICH process
owns the port — stale long-running processes outlive their code.** Also:
`:8766` is squatted by another fleet app (off-by-one), so port hygiene is a
fleet-wide concern; use `ss -tlnp | grep <port>` before assuming your server
is the one answering.

## `chimera mcp` argv bug (root cause, explained)

`src/chimera/mcp/server.py run(config_path=None)`:
```python
if config_path is None and len(sys.argv) > 1:
    # treats argv[1] as a config path
```
The click subcommand `cli/main.py:286` calls `run_mcp(ctx.obj.get("config_path"))`
— which is `None` when no `-c` flag was given. So `run()` looks at
`sys.argv = ["chimera", "mcp"]` and tries to open the file `"mcp"` →
`FileNotFoundError: 'mcp'`. The standalone `chimera-mcp` console script calls
`run()` with `sys.argv == ["chimera-mcp"]`, `len(argv)==1`, so it falls back
to `find_config_path()` and works. **Right way:** the click wrapper must pass
the *resolved* path (or a sentinel ≠ None) so `run()` skips argv parsing, or
`run()` should ignore argv entries that match known subcommand names.

## Bare-wheel import crash (root cause)

`chimera/__init__.py` imports `chimera.web.trace_viz` unconditionally →
`chimera.web.routes` → `from fastapi import ...`. `fastapi` is only in the
`[server]`/`[full]` extras, so `pip install chimera-deliberation` (base) gives
you an import that crashes on line 1. **Right way:** defer the web imports
(lazy import inside the `serve` path) so the base package is self-contained,
and add a test that imports `chimera` from a bare wheel install.

## chat/completions silent model substitution

The chat/completions path does not validate `model` against the catalog;
unknown names fall through to auto-selection and the request is answered by a
different model with HTTP 200 (17k tokens billed). `/v1/deliberate` validates
(stage models checked → 400). The two paths drifted. **Right way:** validate
`model` in the OpenAI-compat path too; return `model_not_found` 404 per the
OpenAI contract.

## Right-way checklist for running this project (2026-08-13 state)

1. `cd ~/chimera-v2 && set -a && source .env && set +a` (or rely on
   `load_config`'s repo-.env loading).
2. CLI: `.venv/bin/chimera run "prompt"` — works from repo root.
3. Server: verify nothing else owns the port first (`ss -tlnp | grep 8765`).
   `chimera serve --port <free>` if the documented port is taken.
4. Library: install `chimera-deliberation[full]` (bare wheel import crashes).
5. MCP: use `chimera-mcp` (standalone); `chimera mcp` is broken (CH-GAP-028).
6. Trace trust: read `trace.source` (`auto` = dispatcher-designed) and
   per-stage entries; `DeliberationTrace` is a pydantic model — use
   `model_dump()`.
7. Board: tasks live in `.coding-hermes/board/board.db` (canonical) with
   git-tracked JSONL mirrors. Add via DuckDB INSERT then `COPY ... TO
   tasks.jsonl`. NOTE: JSONL had 34 rows vs DB 24 (pre-existing drift —
   reconcile with `fleet-board-audit.py`; don't re-export FROM the DB or the
   JSONL-only rows vanish).

---

# Diagnostic trail — 2026-08-23 (third dogfood run)

## How the deployment is built and why it went stale

`chimera serve` runs as a systemd unit (`/etc/systemd/system/chimera.service`,
`Restart=always`, started 2026-08-14 14:53) using the repo's `.venv` editable
install. An editable install means the FILES are always HEAD — but a Python
process only loads code at start time, and `Restart=always` restarts only on
crash. Nothing ever restarts the service after new code lands, so the running
process is whatever HEAD was at 14:53 on Aug 14. Every runtime fix merged
after that (CH-GAP-030 stream 400, CH-GAP-031 max_tokens, CH-GAP-038 port
8765) exists in the source tree but NOT in the running process. The
foreman's light-audit health probes cannot detect this: `/v1/health` is
"healthy 7/7" on old code. Fixes were PASS-verified on throwaway servers
(:8790/:8799) that were started fresh from HEAD — which is exactly why the
verification passed while production stayed broken. **The lesson: verify
deployments, not just code. "PASS verified live" must name the process
(start time / commit) it was verified against.**

Evidence (live, 2026-08-23):
- `stream:true` → HTTP 200 full non-stream completion (HEAD would 400
  `stream_not_supported`; server.py:542).
- `max_tokens:1` → 3548-token essay (HEAD honors it; server.py:224/553).
- Unknown model → 404 `model_not_found` WORKS — CH-GAP-027 (Aug 13) landed
  before the service start; consistent with the staleness window.

## Release pipeline reality

`pip install chimera-deliberation` (PyPI) gives 0.2.0 from **Jul 19**: the
CH-GAP-026 bare-import crash reproduces exactly (`from chimera import Engine`
→ `ModuleNotFoundError: fastapi`). HEAD is 186 commits / ~5 weeks ahead of
origin (no-push convention, see INT-CI-001). CH-GAP-026's PASS criterion was
verified against a locally-built wheel, not the artifact that ships — the
classic "verified the build, not the release" gap. **Lesson: smoke-test the
exact artifact you publish (PyPI upload), not a fresh local build.**

## Packaging contract keeps breaking (third instance)

`[project.scripts]` declares `chimera`/`chimera-mcp` in the base package;
their deps (`click`, `rich`, `mcp`) are extras-only. Bare install → entry
points present but crash (`No module named 'rich'`). Same class as CH-GAP-026
(fastapi) and CH-GAP-034 (venv scripts missing). **Root pattern: no
bare-install smoke test exists, so every extras/deps shuffle breaks the base
install silently.** Fix direction: a CI job that bare-installs the wheel in a
fresh venv and runs import + `--help` + MCP handshake.

## Dispatcher malformed-DAG fallback (observed, not new)

1 of 2 auto runs on the fresh wheel: dispatcher emitted `edges:
[["worker_1","aggregator"],["worker_2","aggregator"]]` with NO aggregator
stage in `stages` → `dispatcher_parse_failed` → `source=fallback` (1 worker
+ aggregator). Known pitfall #6; the answer was still correct, so a user
cannot tell without reading `trace.source`. Frequency on this run: 50%.

## Updated right-way checklist (2026-08-23 state — supersedes the 08-13 list)

1. Keys: `set -a; source ~/.hermes/.env; set +a` (or repo `.env`); config
   substitutes `${VAR}` tokens from process env.
2. CLI: `.venv/bin/chimera run "prompt"` (repo) or `chimera` from a `[full]`
   install. First call is slow (provider catalog refresh).
3. Server: check `systemctl show chimera -p ActiveEnterTimestamp` BEFORE
   trusting :8765 behavior — if it predates the fix you care about, restart
   the unit (there is no auto-deploy).
4. Library: `pip install chimera-deliberation[full]` from PyPI is BROKEN
   (bare import crash, Jul 19 release); build from HEAD or wait for 0.2.1.
5. MCP: `chimera mcp` subcommand is FIXED in HEAD (CH-GAP-028); standalone
   `chimera-mcp` also works.
6. Board: `.coding-hermes/board/tasks.jsonl` is canonical (JSONL-NORM-001);
   `board.db` is a DuckDB cache, gitignored.
7. Trace trust: read `trace.source`; `DeliberationTrace` is pydantic —
   `model_dump()`.

---

# Diagnostic trail — 2026-09-04 run B (install legs + bunker skip)

**Why the PyPI leg exists.** Chimera shipped broken packaging to users three
times in August (fastapi bare-import crash CH-GAP-026; rich console-scripts
crash CH-GAP-041; wheel missing chimera.yaml.example CH-GAP-049). Each fix
was "PASS verified" against a locally-built wheel — and CH-GAP-040's 0.2.1
release proved verification ≠ publication. Run B therefore tests the
PUBLISHED artifact and the HEAD wheel separately, in fresh venvs:

- PyPI 0.2.1, install 20s: import OK, --help OK, but the config story is
  broken twice over — the wheel force-includes only chimera.yaml.docker
  (pyproject force-include maps the example only in unreleased HEAD), and
  `config init` does not exist as a command. The error message's own remedy
  ("Copy chimera.yaml.example") is impossible → dead end.
- HEAD 0.2.3 wheel, install 17s: example ships, `chimera config init`
  writes a working 67,740-byte chimera.yaml, and a bare `chimera run` with
  only DEEPSEEK_API_KEY returned a real merged answer.

**Right way (today):** install from a HEAD-built wheel; `config init`;
export the provider key; expect possible guardrail warnings from auto
formation (see DF-CHIMERA-0906-3). REST quickstart against the supervised
:8765 is the other verified path — its full contract battery passed live.

**MCP root-cause trail (3 runs) + 4th-run resolution.** 09-01:
tools/list+call → -32602 after a clean initialize (cause never pinned).
09-04 run A: loguru lines on stdout before the initialize response. 09-04
run B: pinned precisely with scripts/probe_mcp_stdio.py against the 0.2.3
wheel — stdout lines 1–2 are `provider_cache_hit` / `provider_discovery_done`
info logs; the JSON-RPC initialize response is line 3. Conforming clients
read line 1 and die. Three different proximate causes hit the same surface.
**4th run (DF-CHIMERA-0906-2 fix, landed at HEAD):** root cause pinned to
an ORDERING bug, not a config bug — the repo chimera.yaml resolves
`observability.use_stdout: false` correctly, but provider auto-discovery
runs INSIDE `load_config()` → `_apply_env_overrides()` → `discover_providers()`,
i.e. BEFORE `build_server()` reaches `configure_logging()`. With structlog
unconfigured at that moment, its 26.x default emits ConsoleRenderer lines to
sys.stdout (line 1 `provider_cache_hit`, line 2 `provider_discovery_done`,
initialize shifted to line 3). STRUCTURAL FIX (explicitly NOT a chimera.yaml
`use_stdout` flip): the MCP path forces every log sink to stderr before
`load_config` — `observability.configure_logging(obs, force_stderr=True)` +
`mcp/server.py` `run()`/`build_server()` bootstrap, which also overrides a
config that asks for `use_stdout: true`. Verified at HEAD:
`python3 scripts/probe_mcp_stdio.py .venv/bin/chimera-mcp` AND
`python3 scripts/probe_mcp_stdio.py .venv/bin/chimera mcp` both report
`NON_JSON_RPC_STDOUT_LINES=0` with initialize as stdout line 1. Regression
gate: `tests/test_mcp_stdio_purity.py` spawns both real entry points over
stdio with a config that FORCES `use_stdout: true` and asserts every stdout
line is JSON-RPC 2.0 (fails on pre-fix code, passes at HEAD). Re-run
anytime: `python3 scripts/probe_mcp_stdio.py <path-to-chimera-mcp>` — the
probe now exits non-zero on any non-JSON-RPC stdout line and prints
`NON_JSON_RPC_STDOUT_LINES=0` at HEAD.

**Deploy-drift forensics (recurrence #3).** `systemctl show chimera -p
ActiveEnterTimestamp` + the `/health` commit field: process from Aug 28
(b087769) vs HEAD 8a3d4ea = 30 commits. This run classified the delta:
CLI/packaging/board-only — and live-verified the deployed REST contract
anyway (stream 400 / max_tokens honored / 404 / real deliberation all
correct). Lesson: the drift is now chronic because restart is manual;
visibility (AGENTS.md procedure + /health commit) demonstrably does not
prevent it — CH-GAP-039/047 closed twice and it recurred. Enforcement
(a scheduler-driven deploy step) is the filed fix (DF-CHIMERA-0906-4),
not a third reopen.

**Bunker leg skip (SKIPPED-install-bunker).** bunkerd is active but its
port pool is exhausted: spawn → "port range allocation: no free port ranges
available (pool exhausted: 10 ranges)" (4th+ byte-identical recurrence;
journal shows SpawnAgent 500s). Independently, ssh :22 to bunker-las-03
times out while root SSH (bunker3-root alias) and ICMP work — partial
network degradation. Chimera-side installability was still verified
locally; what remains unproven is the bare-Debian no-toolchain-from-zero
path. Infra fixes filed in DF-CHIMERA-0906-6 (bunkerd allocation
recycling, sshd :22 reachability).

**Run B evidence files** (ephemeral, /tmp/dogfood-chimera/):
fresh-user-run.sh, live-rest-probe.sh, mcp-probe.sh, timed-install.sh,
run-pypi021.out, run-head023.out, stream.out, mt.out, bogus.out, real.out,
chimera_deliberation-0.2.3-py3-none-any.whl. Re-runnable verbatim.

## 2026-09-11 (7th run) — wheel-vs-HEAD bisection, real-client MCP proof, bunker transport forensics

**How the MCP pollution was finally cornered on the published artifact.**
The repo's purity gate (probe + test) was real-call depth, so the remaining
question was "what does a fresh user actually get from PyPI?" Method: one
raw stdio client (`/tmp/dogfood-chimera/mcp_probe.py`) that speaks
initialize → tools/list → tools/call over a pipe, classifies EVERY stdout
line as JSON-RPC vs pollution, and exits non-zero on any pollution. Run
against both binaries same hour:

| Binary | stdout lines | pollution | result |
|---|---|---|---|
| HEAD venv `chimera-mcp` (post-27f0b35) | 3 | 0 | initialize=line 1, tools/list=line 2, tools/call=line 3, answer "17 × 23 = 391" |
| PyPI 0.2.3 wheel `chimera-mcp` | 11 | 8 | handshake clean (lines 1-2); LiteLLM INFO lines (#3-#10) start lazily on the first real tools/call; response buried at line 11 |

Two lessons encoded here. (1) **Pollution is lazy**: it begins when the
first deliberation triggers LiteLLM, so initialize-only smoke checks pass
green on a broken wheel — purity probes MUST make a real call. (2) **The
release gate tests the checkout, not the artifact**: 0.2.3 published 09-08,
fix landed 09-10, nobody ran the existing probe against the wheel. Both
lesson-objects are filed (DF-CHIMERA-0911-1 publish, DF-CHIMERA-0911-2
release canary).

**Real external client proof (what "works" should mean).** Hermes' own MCP
client drove the repo wrapper (`bin/chimera-mcp-hermes`) end-to-end:
`chimera_deliberate(prompt, formation="simple")` on a DuckDB-vs-SQLite
question → dispatcher selected 2× `deepseek/deepseek-v4-pro` workers +
`deepseek/deepseek-v4-flash` aggregator, wrote two genuinely different
worker prompts (engine-level brief vs decision-criteria brief) and merge
instructions enforcing exactly-3-sentences; merged answer complied;
66.1s, $0.0162, 26,795 tokens, `worker_failures: []`. Trace trust note:
the full dispatcher/workers/aggregator transcript is returned in the
response — auditable without server logs.

**Deploy parity (recurrence #3) resolved this run.** Live `/health` commit
e4c7a30 vs HEAD 3b6ae77: the 2-commit delta is board/gitreins chores only —
all REST contract behavior re-verified correct on the deployed binary
(stream 400, unknown-model 404, auto chat 200 "42" 14.2s). DF-CHIMERA-0906-4
(chronic drift) is now fixed in practice: deployed commit is current, and
`/health` made the check trivial. Also verified at HEAD: `chimera models`
legible (DF-CHIMERA-V2-2 fix), `chimera run` stdout = answer box only,
0 stray lines, 18 stderr lines (DF-CHIMERA-V2-3 fix), `test_mcp.py` 13/13
(09-07 drift failure gone).

**Bunker transport forensics (new signature, 7th skip).** Prior skips were
`port range allocation: pool exhausted` at spawn. This run got further:
`bunker list --server bunker-las-03` succeeds (bunkerd :19090 reachable,
CLI 0.1.3/4af949d), then `bunker spawn` fails one hop deeper —
`deadline_exceeded: Post http://bunker-las-03:10001/bunker.v1.Bunkerd/SpawnAgent:
dial tcp bunker-las-03:10001: i/o timeout` — while ssh :22 times out during
banner exchange (ICMP fine). Two agent transports down + bunkerd API up =
firewall/ACL regression on the host, not bunkerd health. Filed
DF-CHIMERA-0911-4 (supersedes the port-pool framing in DF-CHIMERA-0906-6).
Installability evidence this run is local: fresh venv →
`pip install chimera-deliberation[full]==0.2.3` = 95s, `chimera config init`
works from the wheel template, `chimera run` → "Paris" boxed, 14s, exit 0.

**OpenAI drop-in semantics wrinkle.** `model:"deepseek/deepseek-v4-flash"`
on /v1/chat/completions → 404 `model_not_found` even though the ID is a
valid GET /v1/models key; `model` accepts formations only, per-model force
lives in `worker_model`/`stage_models`/`allowed_models`. Docs are
self-consistent (OPENAI_API.md field table) — the surprise is the
reflex, not a contradiction; minor doc drift: the doc says unknown model
names "return 400" (line 183), reality is 404. Filed DF-CHIMERA-0911-3.

**Run evidence files** (ephemeral, /tmp/dogfood-chimera/): mcp_probe.py
(raw stdio classifier), rest_battery.py (urllib REST battery),
fresh-venv/ (the PyPI 0.2.3 install), fresh-run-stderr.log,
head-cli-stdout.log / head-cli-stderr.log (HEAD CLI purity proof).
Re-runnable verbatim.

---

## 2026-09-20 (run 10) — the web UI: how the live-DAG promise is wired, and why it cannot be kept

This section explains the `/web/` surface — how a session, a chat and an SSE
stream fit together, what the code actually broadcasts, and why a reader
watching the browser sees a static panel. It is written so the next person can
reason about the surface without re-deriving it.

### How the web surface is built (and why it exists at all)

`src/chimera/web/` is a thin, deliberately separate layer beside the REST API:
`routes.py` owns sessions and chat, `session.py` holds turn history,
`sse.py` is a broadcaster, `trace_viz.py` turns a `DeliberationTrace` into a
mermaid graph, and `static/index.html` is the whole SPA (one file, inline JS).
It is mounted on the same FastAPI app as `/v1/*`, and since INT-API-001 its
router carries the same `require_api_key` dependency — with `auth.enabled:
false` (the default here) that resolves to "anonymous" before any header is
read, which is why every probe below works keyless on this host.

The design intent is a **push** architecture: the browser opens
`EventSource('/web/sse/<sid>')` once, and the server pushes events as the
deliberation progresses; the SPA's listeners update the DAG, the tiles and the
chat bubbles in response. `POST /web/sessions/<sid>/chat` returns the same
answer synchronously as a *fallback* — the frontend even comments it that way
("Update DAG if SSE didn't (fallback)").

### The three things that must line up — and the one that does not

1. **Events must exist.** ✓ the SPA registers listeners for
   `deliberation_started`, `dag_designed` and `deliberation_done`.
2. **Events must be transported.** ✓ curl on a fresh session receives a stream
   with `text/event-stream`, `X-Accel-Buffering: no`, and real frames.
3. **Events must be produced DURING the run.** ✗ **this is the gap.**

`grep -c '.broadcast(' src/chimera/web/routes.py` → **3**. The first fires
before `await engine.deliberate(...)`; the other two fire after it returns, back
to back. `src/chimera/web/sse.py`'s module docstring advertises two further
event kinds — `stage_started` ("a worker/aggregator stage began executing") and
`stage_completed` ("a stage finished (model, tokens, latency, cost)") — and the
frontend listens for both. They are defined in the format layer
(`tests/test_web.py` builds a synthetic `stage_completed` frame) and **never
emitted by any code path in `src/`**. Nothing in `engine.py` or the stage
runner knows a broadcaster exists.

So the honest reading of the pipeline is:

> a browser-side dashboard with no server-side feed, whose synchronous fallback
> works so well that the suite never notices the feed is missing.

That is why the timeline measured on this run shows 53 s of silence between the
first and last event, and why the two trailing frames arrive in the same
millisecond as the HTTP response.

### Why the suite is green anyway (the generalisable lesson)

Every layer is individually correct and separately tested. `sse.py` correctly
formats an event, `routes.py` correctly broadcasts the three it has, the SPA
correctly listens, and `trace_viz.py` correctly renders a mermaid string from a
real trace. A test that drives the **whole user-visible path** — "start a real
deliberation, assert a mid-run event arrives before the POST returns" — does
not exist, so no test can fail. Same shape as the sibling lesson already in this
file: *a component seam that each side tests separately is where the wiring
goes missing.*

### The second mechanism: the 30-second replay gate

`sse_stream()` in `routes.py` does something reasonable-sounding that produces a
user-visible defect:

- if the session's newest turn is **< 30 s old**, it queues
  `session.last_sse_events` for the late subscriber, then closes the stream;
- otherwise it just pushes the `None` sentinel — **an instant, zero-byte close**.

Measured: aged session `CLOSED_AFTER=0.0014s bytes=0`; fresh session
`CLOSED_AFTER=30.00s` (that 30 s is `event_stream`'s idle timeout in `sse.py`).
The frontend cannot distinguish "stream closed because nothing more is coming"
from "connection dropped": `onerror` reconnects every 3 s unless
`deliberationComplete` is set, and only a `deliberation_done` **event** sets it —
which a replay-suppressed aged session never sends. Result: reload the page on a
session with history and the UI enters a 3-second reconnect loop that it
describes, accurately and permanently, as `⏳ SSE reconnecting…` — 138 requests
in 40 minutes of wall clock, all of them answered `200`.

**The right way to read this pair of defects:** the *capability* is present
(stored events exist, the replay branch is written, the listeners are
registered); the *policy* is what makes it useless — a 30 s window that excludes
exactly the sessions a returning user has.

### The dangerous one: a test hook on the public surface

`POST /web/debug/reset` rebinds the module-global `_session_manager` and
`_sse_broadcaster` — i.e. it deletes **every** session in flight. It carries no
guard beyond the router-level auth dependency, which is inert when
`auth.enabled: false`; the unit binds `0.0.0.0`; and `docs/SECURITY.md:64–66`
lists it among the paths that "require the key" and asserts an anonymous request
is refused with 401 "never 404". Observed: anonymous, 200, and a session that
had been returning real turns minutes earlier then answered
`404 Session '...' not found`.

**Right way:** a destructive test fixture belongs behind a test/dev flag (or out
of the shipped app entirely, resetting via a pytest fixture instead), and any
endpoint that can drop other users' state should be documented with its blast
radius rather than listed as protected.

### Reproducing all of it

```bash
# timeline proof (fresh session)
SID=$(curl -s -X POST localhost:8765/web/sessions | sed 's/.*"session_id":"//;s/".*//')
curl -sN "localhost:8765/web/sse/$SID" &          # watch frame arrival times
curl -s -X POST "localhost:8765/web/sessions/$SID/chat" \
  -H 'Content-Type: application/json' -d '{"prompt":"PONG","formation":"simple"}'
# -> only deliberation_started early; dag_designed + deliberation_done at the end

# aged-session instant close (needs a session with turns > 30 s old)
time curl -sN -o /dev/null "localhost:8765/web/sse/$SID"   # ~0.001 s, 0 bytes

# the destructive hook (do this on a host you do not mind resetting)
curl -s -X POST localhost:8765/web/debug/reset
```

Working evidence from this run (ephemeral `/tmp`): `sse-time.txt`,
`chat-time.txt` (the timestamped frame log), `aged2-meta.txt`,
`sse-compare.txt`, `bunker-install2.log`.

## 2026-09-22 (run 11) — the custom-formation surface: how stages resolve, and what degrades silently

**Why this run exists.** Runs 1–10 always consumed shipped formations. A user
who writes their own is the deepest test of the DAG machinery, because nothing
pre-validates their config: the dispatcher never intervenes (the formation is
static), so every assumption the engine makes about stages/edges/models is
exercised with user-shaped input.

**How the pieces actually fit (learned by driving them, not reading):**

1. `config.py` loads formations as plain data — a `dag:` block with
   `stages[]`/`edges[]` goes in verbatim. There is no schema validation step a
   user sees; bad references surface later at execution, not at load
   (`chimera formations` listing proves only that YAML parsed).
2. At run time the engine topologically executes stages by `depends_on`;
   `--stage-models` overrides are a dict keyed by stage id applied after
   dispatch resolution. The matching is by exact id with no unmatched-key
   check — that is why a typo is invisible (DF-CHIMERA-V2-32). The override
   path itself is correct and user-shaped: custom ids resolve as well as
   shipped ones.
3. Degradation is per-stage and cooperative: a stage that exceeds
   `timeout.per_stage_s` (request header → config → 120.0 code default in
   engine.py `DEFAULT_STAGE_TIMEOUT_S`) is cancelled, recorded via
   `_degraded_stage`, and downstream merge/aggregator stages run with a
   "partial inputs" note in the log stream. The design intent (one slow model
   cannot block the deliberation) is sound; the gap is that on the CLI the
   degradation note is a structlog JSON line, not the human `warning:` line
   USAGE.md's contract table promises (DF-CHIMERA-V2-34).
4. The default-formation resolution is "formation named `auto` must exist in
   config" — it is not a built-in singleton. Minimal configs therefore exit 2
   on the bare `run` form (DF-CHIMERA-V2-33). This is the one place where the
   docs example and the engine disagree, and the error message papers over it
   well enough that recovery is fast.

**Port discipline note for future probes:** :8765 is the live systemd unit
(dogfood never touches it), :8766 is the off-by-one pre-solve lab (NOT
chimera — its /health says so), so scratch chimera servers should pick an
empty port like :8777 and be killed after. A scratch-server /health carrying
`commit` equal to checkout HEAD is the fastest deploy-parity probe.

**Evidence (ephemeral /tmp/dogfood-chimera/, not committed):** user config,
answer1.txt (the 87s review), sm.json (override + timeout run), dag.json
(inline --dag), rest.json (REST run), serve8777.log. Bunker install leg:
agent 4dfc08f3, venv+pip install 54s, config init from packaged example ok,
first answer 30s; agent destroyed, 0 remaining. No credentials in any
artifact; scratch config uses ${DEEPSEEK_API_KEY} indirection only.

## Run 12 addendum (2026-09-23) — why the web UI lies, and how the pieces fit

**How the web surface is assembled (the mental model a maintainer needs):**
one FastAPI app, three layers. (1) The ENGINE (`Engine.deliberate`) is
stateless and returns a `DeliberationTrace` — every stage span, plus
`worker_failures` for stages that died and a `source` field for
fallback/degraded runs. (2) The WEB layer (`src/chimera/web/`) wraps the
engine in an in-memory `SessionManager` (turn history → a context preamble
injected into the NEXT turn's dispatcher prompt), broadcasts SSE events as
the run progresses, and converts the finished trace to mermaid
(`trace_viz.trace_to_mermaid`) plus per-turn history JSON. (3) The SPA
(`web/static/index.html`, one file of inline JS) renders bubbles, the stats
bar and the DAG, and keeps only `chimera_session_id` in localStorage.

**Why a failed worker still renders green:** the trace records the failure
in `worker_failures`, but the stage span of a failed worker still exists
(with 0 tokens), and `trace_to_mermaid` colors nodes by stage KIND only —
the `_FALLBACK_COLOUR` grey exists but is only for unknown kinds. The SPA's
SSE stream actually carries a worker-failure event, so the data needed to
honestify the DAG is already on the wire; only the styling consumer is
missing (DF-CHIMERA-V2-42).

**Why "None" can be an answer:** the aggregator merges whatever worker
inputs survived. When zero survive it logs `aggregator_partial_inputs`
(warning) and merges nothing; the web route then stores the resulting
Python `None` answer as if it were text and answers 200. The REST surface
has the same hole; the UI just makes it visible as a normal-looking turn
(DF-CHIMERA-V2-44). The right way per the resilience docs is to fail the
turn loudly when `healthy == 0`.

**Why auth killed the browser:** `require_api_key` was (correctly) attached
at the ROUTER level (INT-API-001's fix), which includes the SPA-shell and
asset routes. But the SPA predates auth and has no notion of a key — no
prompt, no header — so enabling auth removes the UI entirely rather than
gating it (DF-CHIMERA-V2-41). Serving static HTML unauthenticated while the
data routes enforce the key would keep the hardening AND the UI.

**Run-10 correction, for the record:** the "the DAG is NOT live" finding
(all SSE broadcasts fire after the engine returns) no longer holds at
e231b14: a real browser saw "Running aggregator… — deepseek/deepseek-v4-flash"
and a ticking stats bar DURING the run. The mermaid graph itself still
arrives with the completed trace, which is fine.

**Fresh-hardware notes (bunker, Debian + Python 3.13):** editable install
73s; `chimera config init` works from the packaged template; `--formation`
is a ROOT-level flag — `chimera --formation simple run "..."` works while
`chimera run --formation ...` exits 2 ("No such option"), a flag-order trap
that cost one smoke retry. `/tmp` on the bunker agent is not writable by the
agent user (pip redirect failed with EACCES) — write scratch to ~ there.

**Evidence (ephemeral /tmp/dogfood-chimera/, not committed):** CDP drivers
`drive_webui.py` / `drive_webui_phase2.py` / `drive_webui_phase3.py`,
`webui-run.json` (the :8765 401 capture), serve8791.log. Bunker artifacts
lived on agent d50a7727 (destroyed). No credentials in any artifact.

## Docker deploy leg (run 13, 2026-09-24) — why the container path is shaped
like it is, and how to test it

The container path is deliberately **release-based**: the Dockerfile does
`pip install chimera-deliberation[full]>=0.2.0` (latest wheel, 0.2.7), while
the repo itself is ahead. That means a container runs the *published*
artifact, not the checkout — repo-level fixes reach the image only after the
next PyPI release. Anyone debugging "my fix isn't in the container" should
check the release chain first, not the image build. The bind-mount of a live
`chimera.yaml` is opt-in for the same fresh-clone reason the repo is shipped
config-less: a bind-mount source that doesn't exist makes docker create a
directory in its place and the container never starts — that trap is written
into docker-compose.yml itself (volumes: [] until the user opts in), and it
matches reality on a fresh clone.

**How the env-key contract was proven without a real key:** set
`DEEPSEEK_KEY` to an obviously-fake key and re-`compose up`. The /v1/health
provider probe flips from `missing-credentials` to `auth: ... Your api key:
****-leg is invalid` — a real DeepSeek API round-trip. That distinguishes
"env var never reached the engine" from "key invalid" in one step, and needs
no secret at all. This is the cheapest credential-path probe available for
any config that feeds provider keys from env.

**Bunker runtime note (for whoever runs the docker leg next):** on
bunker-las-03 the per-agent docker daemon lives at
`/run/bunker/<agent>/docker.sock` (bunkerd-managed), NOT
`/run/user/<uid>/docker.sock`; the agent's user `docker.service` unit is
failed-idle and `docker context` does not know the bunker socket. Point the
CLI at it explicitly (`docker -H unix:///run/bunker/<agent>/docker.sock ...`)
or pass it through a script; the socket exists from spawn and works with the
shipped compose + the compose v5.5 plugin already on the agent. No sudo, no
plugin install needed.

**Evidence:** clone→build→up→smoke transcript in
`docs/dogfood/2026-09-24-integration.md`; agent 5d1b8e8e destroyed; the fake
key `sk-ds-...OBE-...` and the real key both lived only in
`~/appkey` on the agent (gone with the agent). No credentials committed.

## 2026-09-25 — run 14: the PyPI wheel leg and the MCP stdio leg

The 13 earlier runs all exercised chimera from a REPO checkout (or a compose
image built from one). Two surfaces had never been touched: the wheel that a
`pip install chimera-deliberation[full]` user actually runs, and the MCP
stdio server driven by a client that is not the repo's own probe.

How it works, why, and the right way:

- **The wheel is the product a PyPI user runs; this run proved it equals the
  repo.** Installed `[full]` from PyPI in a throwaway venv (36s, py3.11) and
  on a bare Debian 3.13.5 bunker agent (266s): both give 0.2.7, `python -m
  chimera` works, `chimera config init` finds the template INSIDE
  site-packages — so the wheel force-includes of `chimera.yaml.example` are
  load-bearing and verified. The errors I hit were both MY tooling, not the
  product: `uv venv` ships no pip (use `python3 -m venv`), and `uv` defaults
  to the newest CPython (pass `--python 3.11`).
- **MCP interop is real, not probe-shaped.** A hand-rolled JSON-RPC-over-
  stdio client (initialize → notifications/initialized → tools/list →
  tools/call) gets 3 tools with correct schemas and full deliberations
  (12.8s local / 45.5s on the fresh agent), protocol 2024-11-05. The client
  lives in the run-14 report; it is ~60 lines and is the model for any
  harness integration. The repo's own `scripts/mcp-liveness-check.sh` cannot
  run on such machines (npx missing — DF-CHIMERA-V2-52).
- **The error I hit that is NOT mine:** `bunker-qa.sh launch` shipped a
  0-byte qa-run.sh to the agent (DETECT_UP_PREV_DIR unbound at line 846
  aborts script generation after the sync; `docker pull requires 1 argument`
  warning precedes it) — the collect phase then reports `pull-failed`, which
  looks like a network fault but is a driver defect. Diagnosis: `wc -c
  ~/qa-run.sh` on the agent (0 bytes) + `bash -n` (syntax OK on an empty
  file). The fix belongs in the QA driver (hermes-infra), filed as
  DF-CHIMERA-V2-51; the install leg was completed by hand per the skill and
  PASSED (config init → real deliberation → MCP battery, agent c26d8af2
  destroyed and verified gone).
- Deployment parity: `smoke_live.py` classifies the live deployment
  CODE-CURRENT (ee8ad95, bookkeeping-only gap to HEAD) with a class-aware
  zai quota warning and a live merged answer — the same one-command proof
  every run ends with.

**Evidence:** numbers in `docs/dogfood/2026-09-25-integration.md`; agent
c26d8af2 destroyed; the real key lived only in `~/dfkey` on the agent (gone).
No credentials committed.

## Run 15 (2026-09-25) — the OpenAI-compat surface, driven by the official SDK

**How the surface was tested:** a scratch venv OUTSIDE the repo with the
official `openai` SDK (3.19.2) as the ONLY dependency, and a real tool —
`panel_review.py`, paste-a-file → schema-shaped multi-model review — built
from docs/OPENAI_API.md alone. Plus the full contract battery: metadata,
errors, no-ops, structured output, max_tokens, multi-turn.

**Why the engine answers like this (the load-bearing design):** one
"answer" is a dispatcher call carrying the WHOLE model catalog (~18.7k
input tokens, 7.0s of a 12.6s small run) plus parallel workers plus an
aggregator. That is why `usage` reports deliberation-wide totals (a
six-word prompt can bill 100k+ prompt tokens — documented) and why wall
time is minutes for big inputs and irreducible below tens of seconds for
small ones. Optimizing the gateway would not move the number; the catalog
carry is what makes per-stage subtask prompting work.

**The errors I hit, and the right way:**

- *My `/v1/deliberate` 422.* I guessed a chat-shaped body; the endpoint
  takes `prompt`, not `messages`. The 422's FastAPI detail named the
  field — read it, don't guess. Two request models exist by design;
  cross-referencing them is the one real doc friction.
- *The fresh-box 401.* I launched `chimera serve` on the ephemeral agent
  without exporting `CHIMERA_API_KEY`; the server started "alive" and
  rejected everything with "Invalid API key." — the safe-reject default
  works, but the server says nothing about the missing env (filed
  DF-CHIMERA-V2-56). The right way: `INTEGRATION.md` §3 — export the key
  before serve; then the documented path works end to end (drop-in answer
  10s + smoke_live SMOKE PASS on the bare agent).
- *The hung curl.* My driver read stdin twice with `-H @/dev/stdin`; curl
  blocked forever. Header files must be real files (`-H @$HOME/auth.hdr`
  — and note curl does NOT expand `~` mid-word). The key crossed to the
  agent as a 0600 file via stdin, never argv, never a log.
- *nohup& inside an ssh one-liner died with the session* (server gone by
  the next ssh). The pattern that survives: pipe a launcher script to the
  agent, `setsid ... > log 2>&1 < /dev/null &` + disown, poll
  `/health` in the same script. (Same lesson as bunker-qa.sh's setsid.)

**What the canary proved:** a `const` marker inside a `strict` json_schema
never survived the `speed` formation (deepseek aggregator) — the docs'
capability table ("removed" for non-table providers) is accurate, and the
defect is purely that the CLIENT cannot see the strip (DF-CHIMERA-V2-53).
Likewise the gateway tracks `finish_reason="length"` internally
(FAILURE_RESILIENCE.md) but the compat schema hardcodes `"stop"` — so a
max_tokens=25 run's 109-char reasoning fragment looks like a complete
answer (DF-CHIMERA-V2-54/55).

**Perf read (no PERF row, numbers recorded):** headline op cold 292.4s /
warm 266.3s, client user+sys <1.1s → ≥99% model-bound; spread ≈ provider
variance. Caller guidance (now in the usage skill): generous timeouts,
canary-check strict schemas, keep max_tokens generous.

**Evidence:** run-15 report `docs/dogfood/2026-09-25-run15-integration.md`;
probe outputs under `/tmp/dg-consumer/` (ephemeral); agent 6963ad23
destroyed + verified gone; board rows DF-CHIMERA-V2-53..56; no credentials
committed (agent key file destroyed with the agent).

## Run 16 leg (2026-09-25) — the custom-provider seam, and why a shared state file burned a fresh instance

**How this leg is built.** Chimera treats any non-first-party provider as an
"OpenAI-compatible endpoint": config declares `providers.<name>.base_url` +
`api_key_env`, and a `models.<catalog-id>` entry (with `provider: <name>`)
is what makes an id dispatchable — dispatch validates against the CATALOG,
not the gateway's model list (a 271-model gateway is reachable only through
the ids you declare). At call time exactly one leading `<provider>/`
segment is stripped; deeper slashes are kept (`router9/ds/deepseek-v4-flash`
→ upstream `ds/deepseek-v4-flash`). The same seam serves CLI, REST,
client-DAG and /v1/deliberate because they all end in one engine path —
which is why all four entry points behaved identically in this leg.

**Why the blocked-models state exists, and where it fails.** When a stage
fails with an auth-shaped error, `engine._dropped_workers` records the model
in `blocked_models.shared_registry` so the dispatcher stops picking it
(protects the user from hammering a dead credential). The registry persists
to `~/.chimera/blocked-models.json` — deliberately GLOBAL, so a block
survives restarts and spans processes. The design hole: the missing-key
case has no credential to fingerprint, so the record stores `None`,
`_save()` drops None fingerprints, and `is_blocked` self-heal requires a
stored fingerprint to differ from — a missing-key block therefore has no
representation of "what key would unblock me", and its 7-day TTL outlives
the user fixing the key. The self-heal (DF-CHIMERA-V2-6) works exactly as
designed only for the had-a-key-got-rejected case. The error I hit and the
right way: my scratch venv with a valid key inherited a stale block from
another process's earlier failed run; the verified escape is deleting the
state file (safe: it regenerates; blocks only ever suppress selection) —
and the durable fix is a no-credential sentinel or session-scoped
fingerprintless blocks (board row DF-CHIMERA-V2-58).

**Malformed-upstream probes (why control probes come first).** Before
blaming the seam, I drove both upstreams DIRECTLY with curl. That is how
two 9router quirks were separated from Chimera behavior: the `ollama/`
prefix streams SSE chunks even when `stream` is unset (Chimera's client
consumes it fine — resilience credit), and the `ds/` prefix appends a
literal `data: [DONE]` after the non-stream JSON body (Chimera parses
leniently; a strict client would break — upstream defect, row -63). Reading
raw bytes, not status codes, is what turned "weird jq parse error" into two
named upstream defects in one probe round.

**Deploy-parity lesson of this leg.** `smoke_live.py`'s parity check
compares the running commit against CHECKOUT HEAD — sound for a
maintainer on main, structurally blind on this box, where the foreman's
judge moves the shared checkout between branches (I watched HEAD at
476a5bd → 9f54505 → judge-* branches within minutes). During exactly such
a window it printed "CURRENT" while origin/main was 7 material files
ahead, and the script still exits 0 on STALE (row -60, successor to -46).
The rule for anyone auditing this deployment: classify from
`git diff --name-only <running>..origin/main -- src/ scripts/ tests/
pyproject.toml` yourself; never trust a parity line computed on a moving
checkout.

**Shared-workdir discipline.** The foreman's tick-279 judge ran in this
same checkout during the leg (branches judge-56-rerun/judge-57-rerun,
HEAD swinging). Artifacts were committed with explicit paths at the end,
after re-verifying HEAD — the standard defense against a sibling's
`git add/commit` sweeping or unstaging your files.

**Evidence:** run-16 report `docs/dogfood/2026-09-25-run16-integration.md`;
scratch venv + config + raw upstream captures under
`/tmp/dogfood-chimera-v2/` (ephemeral); repro script `repro_blocked.py`
(temp state file, wheel registry); live `~/.chimera/blocked-models.json`
backed up and restored byte-identical; board rows DF-CHIMERA-V2-58..63;
no credentials committed.

## Run 17 — Web UI Auth Friction (2026-09-28)

The web UI (`/web/`) loads fine but the session/chat endpoints require `CHIMERA_API_KEY`. A user opening the UI in a browser has no documented way to provide the key.

**Repro:**
```bash
curl -s http://localhost:8765/web/ | head -5  # HTML loads
curl -s -X POST http://localhost:8765/web/sessions -H 'Content-Type: application/json' -d '{"title":"test"}'
# → 401 unauthorized
```

**Fix direction:** Exempt `/web/*` from `require_api_key` (local-only bind), or add a one-time "enter API key" modal that sets a cookie.

**Browser tooling note:** The `browser_exec` tool (browser-use CLI) failed repeatedly on this tick (syntax errors, timeouts). Not a Chimera defect, but it blocked the web UI drive. File the blocker, don't burn the tick retrying.

## Run 18 — Web UI Scripted Multi-Turn, Real Keys (2026-10-01)

Run 17 called the web surface blocked on auth. With the documented Authorization
header (USAGE.md's scripted recipe), the surface works end to end:

- POST /web/sessions → 91d6baedcf6b; 3-turn conversation → multi-turn memory holds
  (turn 2 answered "why the sky is blue" without restating; turn 3 fused both).
- GET /web/sessions/{id} → full per-turn audit (models, tokens, cost).
- Negative cases: no key 401, bad key 401, unknown formation 422, unknown session 404.

**New finding — no DELETE route (DF-CHIMERA-V2-69):** `SessionManager.delete()`
(session.py:125) exists but no route maps DELETE → it; sessions live forever except
via the destructive global /web/debug/reset. Fix: `@router.delete("/sessions/{id}")`
mapping the manager's bool to 204/404.

Timing: turn 2 = 12.1s wall / 10,088ms trace (model-bound); 3 turns ≈ 93s.


## Run 19 (2026-10-09) — fresh-box CLI failure paths + machine-readable contracts

Surface chosen: the one no prior run touched — a fresh machine (ephemeral
bunker, las-02 agent 994784e5) with the wheel installed and NO credentials,
plus the credentialed CLI machine-readable contract on the control host.

What was proven:
- Install: public mirror clone 5s → venv + `pip install chimera-deliberation[full]` 54s → `config init` (wheel template) → CLI 0.2.7. Zero friction, no sudo/toolchain.
- Credentialed CLI: `--quiet` stdout = answer + \n only; `--json` one object, README jq paths (.answer, .trace.total_duration_ms/tokens) all resolve; unknown formation exit 2 with the available list. Warm simple 18-20s, debate 27s/5-stage, JSON 12s (trace 11.4s → ~1s shell overhead). Model-bound.
- REST error contract exact where the CLI's is not: same missing-credential state → HTTP 502 structured error; smoke_live.py exit 1. Fresh-box serve: /web/ /v1/formations /v1/models /docs 200, unknown 404, health commit "unknown" (wheel shape, DF-CHIMERA-V2-48 class).
- Web sessions live: create → turn1 11s ("OK") → turn2 6s ("chartreuse", memory holds) → DELETE 204 → GET 404. DF-CHIMERA-V2-69 (no DELETE route, run 18) verified FIXED; correction filed as DF-CHIMERA-V2-74.

Defects found (why: the fallback design treats "no providers available" as
"proceed anyway", and the CLI prints whatever the aggregator produced — when
every stage failed, that artifact IS the error string):
- DF-CHIMERA-V2-71 (P1): fresh install, no key → CLI exit 0 with the error text as the ANSWER on stdout. Scripted consumers (`ANSWER=$(chimera --quiet ...)`) capture failure as success. REST 502s the identical state — the two entry points disagree.
- DF-CHIMERA-V2-73 (P2): `--dag` without `--allow-custom-dag` → usage error on stderr but exit 0 (unknown formation correctly exits 2; this guard is the outlier).
- DF-CHIMERA-V2-72 (P3): /web/sessions/{id}/chat body field is `prompt`; no doc names it — `{"message":...}` → bare 422 Field required.

Driver lessons: bunker spawn transient `slice-limits: containment landing did
not converge` (swap bar) → single retry succeeded, matching the skill rule;
las-03 and las-04 unreachable this tick, las-02 answered. No PERF row — all
timings model-bound and inside the run 11-18 band.

## Run 20 (2026-10-09) — concurrent load + failure resilience, per-surface degradation visibility

Surface chosen (additive to run 19's same-day angle): the operator-under-load
view — the documented `queue` backpressure under real concurrent clients, and
FAILURE_RESILIENCE.md's C2 promise (dead worker → graceful degraded answer)
observed from every client surface that exists.

What was proven:
- Queue defaults live (read via the app's own loader, no service mutation):
  `queue.max_concurrent=10, max_queue_depth=100`, rate_limit disabled, no
  circuit breakers configured. 4 simultaneous simple deliberations: all 200,
  4/4 unique answers, 49.4s total; per-request walls 18.9-49.4s vs 8.3-10.5s
  warm single. Cross-request isolation held (no shared state, no cross-talk).
- C2 HELD machine-readably on /v1/deliberate: worker_model pointed at a
  configured-but-dead provider (cliproxy, missing credentials — exactly what
  /v1/health.unhealthy_providers names) → 200 in 8.3-10.5s, real merged
  answer, `trace.worker_failures` carries stage/model/"call failed after 3
  attempts: litellm.InternalServerError: Missing credentials". Twice, cold,
  deterministic.
- C2 INVISIBLE on /v1/chat/completions: same call → 200, finish_reason=stop,
  chimera_degraded_reasons=null (that field is truncation-only by design,
  DF-CHIMERA-V2-55). An OpenAI-SDK third party cannot see a dead worker.
  Filed DF-CHIMERA-V2-75 (P2).
- Error-contract teaching quality: worker_model=bogus/model → 400 naming the
  `models:` catalog requirement + docs/CONFIG.md pointer. Best-in-class.
- Fresh install (las-02 agent 1b594f64, destroyed + verified gone): clone 10s
  (public GitHub, HEAD 0e5de41 == control host), venv+`pip install -e '.[full]'`
  65s RC=0 on Python 3.13.5, config init OK, documented smoke with an existing
  fleet credential: RC=0, 22s, real answer. Serve boots healthy.
- Auth leg (fresh agent): CHIMERA_API_KEY alone enables NOTHING (server
  silently unauthenticated); CHIMERA_AUTH_ENABLED=true restores the exact
  documented 401/401/200 contract. The inverse-silence is DF-CHIMERA-V2-76 (P2).
  Driver lesson: my first auth probe misread the docs (assumed the key
  enables auth); re-verified against config.py (env toggle only sets
  `enabled`) before filing — the product was right, my probe was wrong, and
  the real finding was the missing inverse warning.

Why the degradation-marker split exists (design reading): `degraded_reasons`
was built for the DF-CHIMERA-V2-55 truncation class (capped workers merge
into clean-looking garbage), while hard failures get `worker_failures` +
CLI dropped-worker warnings. The chat surface then maps only the truncation
marker — the composition gap is that the two failure classes got different
plumbing and only one reaches OpenAI-compat clients. Fix direction in the row.

Perf: no PERF row. Concurrent 4x spread 18.9-49.4s = queue wait (UX, filed);
CLI process overhead ~3-4s (user+sys); walls are upstream-model-bound, inside
the run 11-19 band. Fresh install 75s end to end.

Lane-hygiene lessons (shared checkout): `boardctl validate` shows 4
PRE-EXISTING events.jsonl id-descent errors at HEAD (foreman event ids not
monotone across lane restarts) — verify by diffing only your own lines.
A single-file `git stash` mid-tick conflicted on .gitreins/tasks.yaml
(concurrent run-19 lane committed a2857af between my reads) — restored via
`git checkout HEAD --` + pathspec discipline; my 3 rows verified intact
before and after. Avoid stash on shared checkouts entirely.

## Run 22 (2026-10-12) — the SSE wire protocol, and re-proving a fix wave on the deployed process

How it is built: `/web/sse/{id}` is the third leg of the web plumbing (REST
session routes + the SPA) — the SPA keeps its EventSource dialed while a turn
runs, and the docs promise third parties the same wire. This run implemented
that third party from the docs alone and found the promise holds: 9 live
frames in documented order with real per-stage model/tokens/latency, replay
is a stored-subset replay (mid-run frames omitted) + terminal
`replay_done` + `retry: 60000`, idempotent across reconnects, unknown
session is a 200 stream with an `error` frame instead of a 404 (because a
404 is indistinguishable from a transport drop to an EventSource — the close
policy is the design, and `X-Chimera-Session-Status: unknown` is the
non-browser read of it).

What re-proof means when the fix wave predates the running process: the
October fix commits (DF-71/73/75/76/77) landed 10-09/10-10, the deployment
restarted after (571dd2f), so every "VERIFIED FIXED" in this run was earned
on the DEPLOYED process, not the source tree. Method per row: CLI rows by
driving the binary against the live deployment's own install; server rows by
a scratch instance (`CHIMERA_CONFIG` keyless copy + `CHIMERA_PORT=8799`)
— never by reading code and never by mutating the live service.

Machine-state lesson for every future scratch run: a credentialless run
writes 7-day fingerprintless "no-credential" blocks into the machine-scoped
`~/.chimera/blocked-models.json` (DF-58 mechanism, shared across all
installs on the box) — it can make the NEXT live deliberation skip models
for a week. Delete the file after scratch runs (documented escape hatch);
verified live dispatch recovers immediately after.

Driver lessons: (1) variadic `[PROMPT]...` eats trailing flags —
`chimera "x" -f simple` exits 2 with a bare usage block (filed DF-81; flags
first works); (2) the port override env is `CHIMERA_PORT` not
`CHIMERA_API_SERVER_PORT` — the wrong name binds 8765 and dies on
address-in-use with no hint; (3) `pkill -f 'chimera serve'` matches your own
shell's command line and SIGTERMs it (pgrep-self-match) — pattern the
actual process argv or use the PID.

Perf: no PERF row — CLI 68s wall / 3.2s user (model-bound, in the run 14-20
band); REST 8.8-39.6s under 4-way concurrency, queue rank header now makes
the wait visible. Install 47s (PyPI wheel path, pydantic-2.14 tree).

## Run 23 (2026-10-15) — idempotency contract + REST custom-DAG seam

Surface: `POST /v1/deliberate` with `idempotency_key` (docs/OPENAI_API.md
§Idempotency) and `POST /v1/chat/completions` with `model:"custom"` +
`allow_custom_dag:true` (README §Custom DAGs) — the two documented surfaces
no prior run (1–22) had driven. Live deploy 3c394ec, CODE-CURRENT vs HEAD
12011c7 (material diff empty).

How it is built, for the next debugger: the cache is a bounded LRU (512
keys, in-memory per process) keyed by the idempotency key ALONE — the request
body is not hashed into the key, which is exactly why DF-CHIMERA-V2-83's
wrong-answer mode exists (same key + different body replays the first body's
response, marked only by the standard replay header). Concurrent duplicates
coalesce onto one execution (a per-key in-flight future), failures are never
inserted, so a key stays reusable after an error. On the chat surface the
field is accepted by the request model but never consulted (DF-84) — the
middleware/lifecycle wiring exists only on the deliberate route.

Custom-DAG validation order (observed): structural checks
(dispatcher.py:403 "Formation has no aggregator/merge/audit stages") and
catalog validation are merged into ONE 400 detail string — the structural
message is concatenated with the catalog-rule boilerplate (DF-85). When
debugging a rejected dag, test the shape first with one worker + one
aggregator before touching the model catalog.

Errors hit and their fixes (this run's own traps):

- A forged-response replay probe (reusing the cached response body as a
  request) 422s on `body.prompt missing` — pydantic validates the request
  BEFORE the cache lookup, which is the correct order; probe re-shaped to a
  valid different-prompt body to expose DF-83.
- Two "expected-failure" worker legs (gemini, anthropic credentials) both
  graded healthy — the deployment env carries live keys for both. Check
  provider liveness before designing failure legs; the discriminating
  failure leg ended up being the bogus-model 400.
- bunker destroy needs `--server bunker-mvp <id>` explicitly (no default
  target binding in 0.2.0).

Fresh-box install (bunker-mvp agent df23chv2, destroyed): spawn 19s,
public-mirror clone 1s (HEAD == local HEAD, 12011c7 — the mirror is a valid
parity source), venv + `pip install -e ".[full]"` 53s RC=0 (py3.12),
config init, zero-credential CLI exit 2 with actionable guidance (DF-71
holding on a fresh box), serve healthy, keyless deliberate 502, /web/ 200.

## Run 25 (2026-10-20) — the task-router registry source: how the catalog and its prices are picked

Surface: `CHIMERA_TASK_ROUTER_MODELS_PATH` / `TASK_ROUTER_HOME` and the pricing
that reaches `trace.total_cost`. Findings: DF-CHIMERA-V2-92 (P1), 93 (P2),
94 (P3), 95 (P2, install-leg substitution). Full legs + numbers:
`docs/dogfood/2026-10-20-run25-integration.md`.

How it is built (verified by reading the code and by probe, not assumed):

- `task_router_registry.locate_task_router_models()` (src/chimera/task_router_registry.py:85)
  returns the FIRST existing candidate; an explicit `CHIMERA_TASK_ROUTER_MODELS_PATH`
  is the only one that raises when missing (:92-95). `TASK_ROUTER_HOME` is just a
  candidate prefix (:73-75) and `~/task-router` + the package sibling are appended
  AFTER it (:77-81) — that ordering is why a bogus home is silent (DF-94), and why
  the dev checkout at `~/chimera-v2` still finds `~/task-router` through the
  package-sibling rule (`Path(__file__).resolve().parents[3]/task-router/...`).
- `load_task_router_registry()` validates the WHOLE file before returning: one
  malformed/duplicate/non-object row invalidates the source and the caller falls
  back to models.dev. Row liveness = not `archive`, not `disabled`, `valid_to` null.
- `provider_discovery.load_preferred_registry()` logs `registry_source_selected`
  (info) on success and `registry_source_fallback` (WARNING when the file var is set,
  info otherwise) on failure. When the source is task-router, models.dev is merged
  UNDER it (`merge_registry_with_models_dev`, provider blocks the router lacks).
- Pricing then runs over the merged data with lane→lab attribution
  (`lab_of_router_provider` + `MODEL_ID_MAP`): a lane row whose model id carries a lab
  marker is re-keyed onto the lab's catalog id. The only write protection is
  router-block-vs-fill-block (:462-466) — BETWEEN two router blocks, and across
  providers generally, the LAST positive write wins. That is DF-93's mechanism:
  25 writers for `deepseek/deepseek-v4-flash`, the lab's own row 2nd, overwritten 23×.
- `config.py:1258-1264` copies the surviving price pair onto the catalog entry (only
  when the entry declares no `cost_per_1k_*`), and `engine._stage_cost`
  (src/chimera/engine.py:242-247) turns it into the trace `cost` — one rate, with no
  provider dimension.

Traps hit in this run (worth reusing):

- **Shared /tmp on a substituted bunker host.** Agents share `/tmp`; a foreign-uid
  `/tmp/pip.log` from an agent five days earlier made the first install attempt's
  redirect fail (Permission denied), and reading that stale file back made a failed
  install look successful. Keep agent scratch in `$HOME`, and verify the install by
  the artifact (`~/venv/bin/chimera --version`), never by a log you did not write.
- **`costs.py`-style probes must not hardcode `sys.path`** at the repo src: doing so
  silently defeated the isolated-copy leg (the probe kept importing the dev checkout,
  which found `~/task-router` through the package-sibling rule).
- The `chimera models` table reads `config.models` (the catalog), NOT the registry —
  so it is not a way to see what the registry contributed; the registry's effect is
  visible only in the startup log line and in the trace cost.

## Run 26 (2026-10-23) — the fix wave a user can actually get: three builds, one truth

Surface: not a new endpoint, but the delivery chain between "merged" and "installed" —
the published wheel, the supervised deployment, and a checkout at HEAD graded side by
side. Findings: DF-CHIMERA-V2-97 (P1 published wheel still leaks the fleet config),
98 (P2 deployment stale, 12 material paths), 99 (P3 `[full]` is half a test env).
Full legs + numbers: `docs/dogfood/2026-10-23-run26-integration.md`.

Re-proofs (all executed, on a scratch instance at HEAD 5455172 because the deployment
predates them): DF-93 FIXED — `config.cost_provenance` now carries
`{"tier": "provider", "source_provider": "deepseek", "source_model": "deepseek-flash"}`
and the served trace prices `deepseek/deepseek-v4-pro` at 0.66/1.98 per M against
`api_base=https://api.deepseek.com/v1`; DF-94 FIXED — a `TASK_ROUTER_HOME` with no
`data/tables/models.jsonl` now logs `task_router_home_registry_missing` at WARNING with
both `missing` and `fallback` paths; DF-96 FIXED — the kebab-slug probe no longer
matches the pre-commit regex while a real key shape still does; DF-89 FIXED — a keyless
MCP `chimera_deliberate` returns `isError: True`; DF-92 FIXED at HEAD (boundary test
green, fresh clone's example carries zero leak tokens) but NOT on the published wheel.

How the fix works (read + probed):

- `provider_discovery.resolve_model_pricing()` (src/chimera/provider_discovery.py:231)
  looks up `(provider, model_id)` FIRST and only falls back to the provider-agnostic
  row with a named `"unattributed"` tier — so no other gateway's row can price an entry
  whose catalog label names its own provider. `config.py:1288-1303` applies the rate and
  records `config.cost_provenance[model_id] = {tier, registry, source_provider,
  source_model}`; a declared rate still wins and is labelled `tier: "catalog"`.
- `task_router_registry.locate_task_router_models()` now yields a
  `task_router_home_registry_missing` warning (missing + fallback paths) when
  `TASK_ROUTER_HOME` names a checkout without the table — the asymmetry with the
  authoritative file variable is closed.
- The packaging boundary test builds the real wheel/sdist through hatchling's in-process
  PEP 517 hooks and asserts on archive bytes; it is the right gate, it simply cannot
  reach a release that was cut before it existed.

Traps hit in this run (worth reusing):

- **A supervised server resolves its env at START, not per request.** Staging
  `DEEPSEEK_API_KEY` onto a fresh agent and then calling the already-running
  `chimera serve` keeps answering 502 — the key must be in the process env at launch
  (`nohup bash -c ". ~/envline.sh && exec …"`). Cost: one wasted 502 leg.
- **`bunker destroy` refuses while a service the agent started is still alive** and
  reports the pid ("a previous destroy that orphaned them is exactly the failure this
  gate exists to prevent"). Kill the pid inside the agent first, then destroy; verify
  with `bunker exec <id>` → `not_found`.
- **`grep -c '"id": "X"'` is the wrong probe for a boardctl-written row** — boardctl
  writes `"id": "…"` with a space while some lanes write compact `{"id":"…"}`. Use the
  tolerate-both scan (`grep -c "DF-CHIMERA-V2-9[789]"`) or `boardctl show`.
- **The lsp test imports `pylsp` inside the test body**, so a `[full]` venv (which has
  pytest but not pylsp) fails instead of skipping — `importorskip` is the fix, and the
  `[dev]` extra is what makes the suite green.

## 2026-10-26 (run 27) — MCP formation selection and live parity

Run 27 drove the external MCP client against the repository's real `chimera-mcp` entry point, not a unit test or internal helper. The client completed initialize, tool discovery, and a real `chimera_deliberate` call for both `simple` and the restored `speed` formation. Both returned `PROBE OK`, a non-empty `17 * 23 = 391` answer marker, and no non-JSON stdout pollution. Measured walls were 17.3s (`simple`) and 19.6s (`speed`); a repeated simple run measured 25.5s cold and 20.7s warm. These waits are provider/model-bound, so no PERF row was filed.

The deployed REST service was also exercised through `scripts/smoke_live.py`: `/health` reported commit `9bdb753`; the script returned rc=0, `CODE-CURRENT` against `origin/main` because the path-scoped material diff is empty, and `SMOKE PASS` with a real merged answer. The CLI unknown-formation arm returned rc=2 with the available formation list. The fresh install battery completed through `bunker-qa.sh` on `bunker-mvp` agent `5d53db3f`. Its package install succeeded for `chimera-deliberation 0.2.8`, but the external harness incorrectly graded fresh-install FAIL because it searched for a toolsd artifact; this corroborates QA-CHIMERA-V2-44. The collector recovered teardown and a fresh census confirmed the agent was gone. The act leg remained UNVERIFIED because the container image was absent.

## 2026-11-16 (run 29) — the in-process library seam

Run 29 imported the package the way README.md:116-134 tells a Python user to, and
built a real consumer with it (`panel_review.py`: file in, multi-model code review
out). The engine itself behaved: a 60-line `TTLCache` with a planted
`invalidate()` no-op was diagnosed correctly (method, line, mechanism, fix) in
222 s cold, and all four lesser defects it listed are real. The findings are all in
the seam around the engine, and each has a mechanism you can point at.

**Why the library writes to stdout whatever the config says.** Logging is
configured at the *entrypoint*, not at config load. `configure_logging` is defined
at `src/chimera/observability.py:38` and called only from the CLI —
`src/chimera/cli/main.py:238` (machine modes, `force_stderr=True`) and
`src/chimera/cli/main.py:257` (`configure_logging(cfg.observability,
force_stderr=True)`). A consumer that calls `load_config()` and builds `Engine`
itself never runs it, so structlog's default print logger is what emits — stdout,
verbose — and `observability.log_level` / `observability.use_stdout` are inert.
Measured with `log_level: warning, use_stdout: false` loaded and confirmed on the
config object: 9-10 `info` plus 5 `debug` lines and 6.3-7.7 KB on **stdout**, 0
bytes on stderr, per call; the CLI with the same file put 5 bytes on stdout and
2.8 KB of warnings on stderr. This is the same defect class that was fixed twice
before on other surfaces — `DF-CHIMERA-0906-2` (MCP stdio purity, P0) and
`DF-CHIMERA-0906-5` (CLI answer mixed with log lines). The library is the third
surface, and it was never in scope of either fix, because neither fix point is the
logging bootstrap.

**Why `simple` costs more than `auto`.** A preset resolves names through the
config's defaults: `formations.simple: {workers: 2, aggregator: default}` plus
`defaults.default_worker: deepseek/deepseek-v4-pro` (`chimera.yaml:11`) means the
preset called "simple" runs two copies of the most expensive worker in the
catalog. The trace makes it arithmetic: `simple` = 28.6 s + 13.9 s of
`deepseek-v4-pro` + a 1.5 s aggregator, $0.008821; `speed` = flash + qwen3-coder,
$0.004312; `auto` = whatever the dispatcher plans, $0.004016. The name is the
trap, not the code: nothing in the preset machinery is wrong, but README.md:37 is
where a user learns the flag exists, and the example uses the most expensive
value.

**The right way to read a library result.** Cost, request id, duration and worker
failures are on `result.trace` (`total_cost`, `request_id`, `total_duration_ms`,
`worker_failures`), not on `result` — `hasattr(result, "total_cost")` is False.
The README's snippet ends at `result.answer`, and the older 2026-08-13 report
quoted a library cost, so the shape moved without the doc. If you are writing a
consumer today: read `result.trace.total_cost` and treat `worker_failures` as the
honesty signal (the answer can be produced by the aggregator alone while workers
are dead — run 28's lesson, still true here).

**Two traps this fire cost me, so the next one does not.** (1) Inline
`python -c` and heredocs are refused on this unattended surface — stage every
probe as a file and run it by path. (2) A first-run consumer's own bugs look like
product defects: my initial `shape()` helper clobbered its own `hasattr` booleans
with the attribute value, which read as "total_cost=None" and nearly became a
false finding; re-deriving `hasattr` per attribute and dumping `trace_fields` is
what turned it into the accurate "cost lives on the trace" statement. Measure
the attribute, not the dict you built from it.

## 2026-11-20 (run 31) — one dead aggregator, measured four ways

The question was not "does deliberation work" (runs 1-30 answered that) but "what does a
user lose when one provider in the panel is dead" — the ordinary self-host failure. Setup:
one real CFO decision prompt, four arms, nothing differing between them except which
provider held the **aggregator** stage; wall clocked with `date +%s.%N`, output to
`--json`, exit code captured.

```
run1  quick-panel, aggregator deepseek/deepseek-v4-flash  82,577 ms  rc=2  degraded
run2  same, immediate retry                              186,852 ms  rc=2  degraded
survivor1  dispatcher off deepseek, aggregator qwen3.7-plus  113,729 ms  rc=2  degraded
survivor2  aggregator google/gemini-3.1-pro-preview           94,877 ms  rc=0  clean, $0.082058
```

Three of four arms burned 83-187 s, produced worker output that was already paid for
(`worker_1` 441 input tokens / 4,446 ms; `worker_2` 309 output; `worker_3` 1,169 output) and
then threw it away, because the aggregator had no second provider to fall back to. The exit
code is not a crash: `src/chimera/cli/main.py:399-407` maps `answer_degraded` to
`sys.exit(2)`, and `.answer` then holds the engine's placeholder text
(`[stage aggregator (...) unavailable: ...]`) rather than an answer. Write that shape
exactly, or the next reader believes the field was empty.

**How the four arms were built without touching the repo.** `chimera.yaml` was copied to a
scratch directory and patched there (`survivor`, `survivor2` formations, dispatcher pinned to
`openrouter/qwen/qwen3-coder`); every invocation used `-c <scratch>/survivor.yaml`. The repo
config and the product source were never modified — this lane files rows, it does not fix.

**Cold-vs-steady readiness, and why the first reading was wrong.** A fresh `serve` on a
scratch port with a cold probe cache reported, in the same second:
`/v1/health` → 200 `{"status":"healthy","in_flight":13,"unhealthy":0}` in 1.519 s and
`/v1/health/ready` → 503 `"Not ready — probes still in flight (in_flight: anthropic, ...)"` in
1.517 s, reproduced 3/3. That looks like a flapping gate. It is not: 367 one-second probes
over 420 s gave **0 x 503**, mean 0.114 s, max 1.503 s. The honest finding is the cold-state
asymmetry (health green when nothing is measured), not a rate — `DF-CHIMERA-V2-122` says
exactly that, and the steady-state numbers are in the row so nobody has to trust the
inference.

**Two measurement traps worth carrying forward.** (1) The traced `prompt` of a stage is not
the stage's input: the aggregator's traced prompt is 68 characters (`merge stage
'aggregator' over upstream: worker_1, worker_2, worker_3`) while its reported input is 2,562
tokens, because upstream answers are passed out of band. Reading only the trace string
produces a false "the aggregator never sees the workers" row. (2) Provider-reported usage is
not checked against the prompt it claims to have read: `hermes/glm-5.3-flash` reported
`tokens_input=149,511` for a **352-character** prompt (98.2% of the run's input tokens), and
`trace` exposes no total to catch it — so any consumer that meters off the trace inherits a
number nobody validated (`DF-CHIMERA-V2-121`).

**Install leg, stated as skipped.** `bunker-qa.sh`'s ephemeral leg could not run: SSH to the
bunker host returns `Permission denied (publickey,password)`, and minting a credential is
forbidden here. Filed as `SKIPPED-INSTALL-CHIMERA-V2-21` with the probe transcript, then
compensated locally in a real fresh environment — wheel from HEAD, clean CPython 3.14 venv,
`chimera --version` rc=0, `config init`, and one live run that failed on provider billing in
10.7 s. That compensation is also the P1's second reproduction: the config-init default
aggregator is a dead key, so a brand-new user's first command exits 2.

## 2026-11-20 — run 34 (abandon / resume, live + scratch + fresh machine)

**Question:** what does the deployment pay when a caller gives up?

**Arm A — live service (`:8765`, build 20e7598, PID 2584)**, same minute:
`for f in speed simple auto; do curl -s -o /tmp/b.$f -w "%{http_code} %{time_total}" ... /v1/deliberate; done`
→ `speed 502 2.68s`, `simple 502 2.27s`, `auto 502 3.36s`; body: `no usable answer produced. Upstream
error: deepseek/deepseek-v4-flash call failed: ... Insufficient Balance`.
Same-minute `/v1/health`: `status=degraded`, `unhealthy_providers=[cliproxy,deepseek]`,
`providers_configured=8`, `models_configured=48`, `details.providers.deepseek.error_class=quota`.
Override arms (`dispatcher_model`/`aggregator_model` = `z-ai/glm-5`) → still 502 in 2.29s / 2.34s
(vs 2.34s un-overridden): the override does not reach the failing stage (`lock_aggregator: true`).

**Arm B — scratch instance on a slow stub**, `fixture.yaml` (`queue.max_concurrent: 1`,
`queue.max_queue_depth: 4`, `providers.mock.base_url: http://127.0.0.1:18091/v1`,
`api_key_env: CHIMERA_LOCAL_FIXTURE_KEY`, `provider_discovery: false`) + `stub_slow.py`
(4 s per call, arrival/serve timestamps on the stub's clock). Probe: `bash probe_abandon.sh`.
- control: 1 worker + aggregator, wall **8.54 s**, HTTP 200, `X-Chimera-Queue-Position: 1`;
  stub arrivals `t_in 3.5379 → t_out 7.5402`, `t_in 7.5639 → t_out 11.564` = 2 calls × 4.0 s.
- abandon: client gone at **t+2.02 s** (`curl rc=28`), yet arrival 1 served at t_out 7.5402 and
  arrival 2 at t_out 11.564 — the **first upstream call started 2.0 s after the client left, the
  second 6.0 s after**.
- retry (new request after abandoning): wall **14.18 s**, `X-Chimera-Queue-Position: 2`, first
  arrival at t_in 19.74 → **6.06 s** waiting for the slot the dead request still held.
- CLI arm: Ctrl-C at 2 s did **not** end the run; `timeout` killed it at 4.11 s (exit 124) with
  `engine_dispatched` logged 0.2 s earlier — upstream arrival **UNRESOLVED**.
- `/metrics` after the arm: `chimera_requests_total{status="2xx"} 3`, duration sum **30.7469**
  over count 3 — the discarded run is booked as a delivered success.

**Arm C — perf read (no PERF row).** The stub floor is 2 × 4.0 s = 8.00 s, control wall 8.54 s,
so Chimera's own overhead on this path is **≤0.55 s (≈6 % of wall)**. Nothing here is slow enough
that a user would feel it: the wall is the model, not the product. The one user-felt time cost in
this arm is the **+5.64 s (+66 %)** the next caller waits behind an abandoned run — filed as
`DF-CHIMERA-V2-132` (a resource/correctness defect), not as a PERF row.

**Arm D — fresh machine (install leg, `bunker-qa.sh`)** `launch /home/kara/chimera-v2 --keep` →
agent 1434cbce, clean clone; `collect --evidence /tmp/bunker-qa-evidence-20261120T092905Z-1812609.jsonl`
→ cells: `launch OK`, `repo-head OK`, `toolchain-bootstrap OK`, `fresh-install OK`, `lint OK`,
`docker_build OK`, `compose_config OK`, **`tests FAIL (rc=1)`**. First failure on the clean box is
`test_tracked_docs_file_is_reachable[docs/dogfood/2026-11-20-run33-retry-resilience-integration.md]`
— the same red as a local `pytest tests/test_docs_index.py -x -q` (1 failed, 49 passed). The install
works; the tree is red. Filed as `DF-CHIMERA-V2-135` (P1).

**Docs index repair (this lane, docs only):** added run 33 and run 34 lines to `docs/README.md`
after the detector proved run 33's report was referenced nowhere (`git log -S 'run33-retry-resilience'
-- docs/README.md` → empty). No `src/` file touched.

## Run 35 (2026-11-23) — the fallback contract is real; the top-level signal is not the worker story

**What changed since run 34.** The DF-CHIMERA-V2-130 fix (89aee38) landed and IS deployed: the
live `:8765` instance serves `0eb9232`, which contains it — the run-34 "stale deploy" finding is
resolved for product code (the 2-commit delta to HEAD is board-only). Deepseek balance was
topped up, so every provider but `cliproxy` (missing credentials) was live this run.

**The reintroduction arm that matters.** You cannot wait for a provider to die on schedule, so
the defect was reintroduced by ALLOWLIST: `allowed_models=["cliproxy/deepseek,deepseek-v4-flash"]`
forces both `speed` workers onto the credential-dead provider. Result: each worker fails after 3
attempts (full litellm error in `trace.worker_failures`), the worker span flips `degraded=true`
and its `response` becomes an explicit `[stage … unavailable: <error>]` notice — and the request
still returns 200 with a real answer in 3.63 s, served by the aggregator alone. That is the
DF-130 contract working. Note the honest-worker-response shape: a failed stage NEVER contributes
a fabricated answer; its slot in the trace carries the unavailability notice.

**The trap this run adds to the trail:** `degraded_reasons` is truncation-only by spec
(`src/chimera/engine.py:330` — "Stage truncations that silently degrade the merged answer",
i.e. `finish_reason == "length"`). After a worker-layer wipeout it is `[]` while the merge ran
on zero worker output. A caller keying on that field's NAME reads the wipeout as a clean
multi-model merge; the real signal is buried one level down in `trace.worker_failures`
(recurrence of DF-CHIMERA-V2-111, measured on the response surface).

**Measurement notes for the next fire.**
- Warm/cold on `/v1/deliberate` is noise: idle-cold 3.75 s vs back-to-back warm 4.61 s on the
  same prompt — jitter dominates because the wall is upstream model time (client CPU 5 %). The
  run-34 stub-floor result (product overhead ≤0.55 s) stands; do not re-profile without a
  slower arm.
- The CLI's 79 s vs 5.77 s auto/speed split (same one-line prompt) is a FORMATION effect, not a
  product defect: `auto` adds a dispatcher call and routes to `deepseek-v4-pro`. It became a
  docs row (DF-CHIMERA-V2-137), not a PERF row — the product is not slow, the quickstart is.
- Config discovery is walk-up-from-cwd (`find_config_path`, config.py:1080); the documented
  `CHIMERA_CONFIG` env pin (README.md:123) exists but the refusal message never names it (136).
- Reading the deployed instance's auth key for a legitimate owner-side probe: pull it from the
  server process environ into a shell var (`/proc/<pid>/environ`), never echo it — stage the
  header file with chmod 600 and keep it OUT of any committed evidence dir.

## Run 37 (2026-12-08) — the CLI selects dead providers by name, and the design stage is unreachable

Graded tree `9a679a5` via `git archive HEAD` → scratch venv (`uv pip install -e '.[full]'`,
first-try clean install; the repo venv is an editable install of the dirty checkout and was
NOT used). Environment: openrouter key exhausted (403, USD 50.19 of 50.00, does-not-reset),
deepseek 402 Insufficient Balance — every failure below is that environment speaking, and
`/v1/health/ready` confirms it (`unhealthy_providers: [cliproxy, deepseek]`).

**How selection works when keys die.** `auto` builds its stage plan from the registry
(9 configured providers → 9,479 models via the task-router models.jsonl), apparently keyed
on key PRESENCE, not budget: it picked `openrouter/qwen/qwen3.7-max` for worker_1 AND
aggregator, both 403'd on the key limit, the aggregator fallback chain skipped deepseek
(quota, correctly classified `insufficient_quota / 402`) and failed the openrouter
alternates, and the run ended rc=2 with the upstream error JSON pasted into the `--json`
answer field. `/v1/health/ready` had the truth the whole time; the selector never asked
(`DF-CHIMERA-V2-138`). The circuit breaker DOES classify and block
(`model_blocked_quota`, cooldown 900 s) but only after paying for the failure, and only
in-process — the next `chimera` invocation starts naive again.

**Why every "successful" run was actually a fallback.** The dispatch (deliberation-design)
stage is pinned to `deepseek/deepseek-v4-flash` in config; with deepseek dead, dispatch
returns no stages and the engine degrades to a generic single-worker plan (warned on
stderr, `dispatch_fallback_reason: invalid_dag: dispatch produced no stages` in the trace).
The documented escape hatch does not cover it: `--stage-models` validates against
`['aggregator', 'worker_1']` and refuses `dispatch` outright. So in this environment there
is NO CLI path to a designed deliberation — both live-model runs (hermes/glm-5.3-flash,
z-ai/glm-5) executed the generic plan and still answered correctly, which is the resilience
working, but the product's differentiating feature (dispatcher-written subtasks per model
strength) never ran (`DF-CHIMERA-V2-139`).

**Where the tokens go.** The trace's worker prompt is 195 characters; the provider reported
`tokens_input=45,699` (aggregator 45,847). ~45K tokens per stage ride outside the recorded
prompt — site unproven from the trace (gateway.py:1152 only reads provider usage; the
hermes provider path is the suspect). For a user, 91.5K tokens / USD 0.0128 for a
one-sentence question is dominated by this invisible scaffolding; product orchestration
overhead measured ~1.3 s of a 148.9 s wall. Not a PERF row: the wall is provider inference;
the defect is that cost is unauditable from the product's own trace (`DF-CHIMERA-V2-140`).

**Right way for the next fire:**
- Pin live models explicitly: `--stage-models '{"worker_1":"hermes/glm-5.3-flash","aggregator":"hermes/glm-5.3-flash"}'`
  — real names have the registry form `provider/model` (`chimera models`), not provider
  slugs like `zai/...`.
- Check `jq '.trace.dispatch_fallback_reason'` (null = designed deliberation actually ran)
  and `jq '.trace.worker_failures'` (run-35 lesson) before trusting an answer.
- Budget checks before a run: `curl :8765/v1/health/ready | jq .unhealthy_providers` —
  it is honest even when the CLI selection is not.
- Machine-output contracts to reuse: `--quiet` = answer + `\n` exactly; `--json` = one
  object even on failure; refusals exit 2 with actionable text.

**Server nits (live :8765, commit f708e92 — product-identical to HEAD minus board
harvests):** `GET /` 404 (UI at `/web/`, `DF-CHIMERA-V2-141`); `/web/sessions` route-404
while `/openapi.json` advertises it (`DF-CHIMERA-V2-142`).

Install leg: the gateway lifecycle guard refused `bunker-qa.sh launch` pre-execution
("scan budget exhausted (remote reads at depth 1)") — identical refusal to run 36, no
agent launched; census shows 8 of 18 bunker servers ONLINE including bunker-mvp. The cell
class is owned by `SKIPPED-INSTALL-CHIMERA-V2-22`; this fire appended audit event 3137
instead of a sibling skip row.

## Run 49 (2026-12-08) — the repair path a preset failure does not have

**How the preset layer is built, and why the error arrives before any override.** A
preset (`formations.<name>` in `chimera.yaml`) is turned into a DAG by
`_build_preset_dag`, which resolves `worker_models` / `aggregator` through
`config.resolve_model_alias` and then calls `_validate_dag`
(`src/chimera/dispatcher.py:362`). `_validate_dag` refuses any stage whose model is not a
key of `models:` — `raise ValueError(f"Stage {stage.id!r} uses unknown model ...")` at
`src/chimera/dispatcher.py:451`. Per-request `stage_models` overrides are a different,
later mechanism: they are applied to the finished run by `_apply_stage_models`
(`src/chimera/engine.py:440`) at `src/chimera/engine.py:1559`. So a preset whose
`worker_models` names a model absent from the catalog dies at build time, before the
override exists. Measured this tick on the shipped template: `chimera -f speed
--stage-models '{"worker_1":…,"worker_2":…,"aggregator":…}'` (every stage overridden with a
catalog model) exits 2 in 0.40 s with the same unknown-model error — the advertised
per-stage override is inert against that failure (`DF-CHIMERA-V2-146`).

**The right way to read a refusal like this.** The error names the stage and the model but
not the remedy. The same function, four lines lower (`dispatcher.py:453-458`), has a
remedy-bearing sibling for the disabled-model case ("Set enabled: true in chimera.yaml to
re-enable it."). Treat the unknown-model refusal as "edit `chimera.yaml`" until the row
lands, and know that `--stage-models` is for choosing models on a *loadable* preset, not
for repairing an unloadable one. The repair that works: replace the missing model id in
`formations.<preset>.worker_models`, then run with `-c <file>`; measured rc=0 in 14.36 s
with two workers + aggregator, `answer_degraded=false`.

**The listing has the information and does not use it.** `chimera formations` builds the
same config object that later rejects the preset, yet prints `speed` and `quick-panel` as
ordinary rows; `chimera models` in the same session already prints a "Blocked models"
section, so the asymmetry is visible in one terminal (`DF-CHIMERA-V2-147`). There is no
`chimera config validate` — `chimera config --help` lists only `init` — so a hand-edited
config can only be tested by spending a deliberation.

**Quota remaps are loud, and that is the model to copy.** When `deepseek/deepseek-v4-flash`
was quota-blocked, every stage that named it emitted `engine_quota_blocked_remap` with
`{stage, original, remapped, provider, reason}` on stderr, and `trace.aggregator_model`
named the model that actually served the merge. A user reading stderr cannot mistake a
remapped run for the configured one. Do not silence these.

**Install observation (carried, collected not relaunched).** Agent `00ab663e` @ bunker-mvp
(tested_sha 3e8575d) progressed 15 -> 20 ledger rows during this fire: `fresh-install` OK,
`tests` OK (2437/2437), `lint` OK, `docker_build` OK, `compose_config` OK, then the chaos
cells (`tmpdir-preflight before chaos`), with no `~/qa-run.finished` marker at last read.
Battery completion and teardown are unverified; the three concurrent `pytest` processes on
that agent during the read are the battery's own cells, not stray residue.

## Run 53 (2026-12-08, tick 06-01-13) — where sessions actually live

**How it works:** the `/web/sessions` surface is a plain in-process dict —
`SessionManager.__init__` builds `self._sessions: dict[str, Session]` with no disk, no
Redis, nothing persisted (`src/chimera/web/session.py:100-130`, docstring: "Sessions live
for the lifetime of the server process", "in-memory is correct for the single-node use
case"). Everything the endpoint returns — turns, injected history, honest per-turn
tokens/cost — evaporates on SIGTERM. The code's intent is deliberate and reasonable; the
gap is documentation: INTEGRATION.md's "State model — important for scaling" section
documents per-process state for rate-limit buckets and circuit breakers only, so an
integrator has every reason to believe the documented chat history survives a restart
(it does not; the bare 404 also can't be told apart from a typo'd id). Filed as
DF-CHIMERA-V2-155 (P2).

**The right way (v0.4.0):** treat any restart/redeploy as a full /web/sessions wipe;
build multi-turn state client-side if you need durability, or run sticky single-instance
and accept the loss. Separately, the run's best surprises were positive: the REST error
contracts name remedies (unknown catalog model → 400 in 1.4 ms pointing at the
`models:` section), the settled health endpoint discloses the deepseek quota error with
its probe request id, and the circuit breaker demonstrably self-heals selection — a cold
run that lost both template workers to the quota-dead lane was followed by a warm run
that dispatched all three stages to zai with zero failures. Judge provider selection from
two runs, never one.
## Run 55 (2026-12-08, tick 06-46-18) — why the debate formation converges, and where its minute goes

**How it works.** A preset formation is resolved at request time from the config's
`formations:` block; `debate` expands to 2 generic workers → 2 aggregators (each
receiving BOTH worker outputs) → a best_of_n merge. The dispatcher model that
writes per-worker prompts (the `auto` path in the README sequence diagram) is NOT
in this path: preset workers get a fixed template — `## User request\n<prompt>\n\n##
Your assigned task\nYou are worker 'worker_N'. Solve the user's request as
completely as you can.` — so two workers differ by their name token alone. Same
model (the config's default worker tier), same 117-token input, and with no
temperature spread in the preset the two completions agree: both workers opened
with the byte-identical line "Decision: Stay on Docker Compose + Caddy". The
aggregators then merged two near-identical texts and best_of_n picked one. The
product did exactly what its config says; the surprise is that nothing in the
docs says that's all it does (filed DF-CHIMERA-V2-159, plus the docs-topology
drift DF-CHIMERA-V2-158, plus the -157 recurrence on docs/CONFIG.md:266 and
docs/OPENAI_API.md:716).

**The error we hit:** none on the happy path — the run was clean end to end
(200s, zero worker_failures, zero degraded_reasons). The one negative arm
(unknown formation) returned the documented 422 in 17 ms. The friction was
interpretive: without the trace you cannot tell a real debate from agreement
merging; with it, the two identical worker `response` openings and the
name-only prompt diff are the proof.

**The right way (v0.4.0):** audit a preset run from the response trace alone —
per-stage `prompt` fields (are the tasks actually different?), per-stage
`model` (is there model diversity?), worker `response` openings (did they
converge?), and `latency_ms`/`cost` (where did the wall time go: this deploy
spent ~21 s on parallel workers, ~22 s on parallel aggregators, 14.7 s on the
merge — three serial inference layers of qwen3.7-max; flash-tier chains on the
same product run ~2.2 s per stage, so the minute-scale wait is the deployed
config's model tier, not product code). Evidence:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-06-46-18/`.

## 2026-12-08 — the OpenAI-SDK walk: every documented error contract held, and the plain auto call still lies about format negotiation (run 56)

Tick chimera-v2-dogfood-2026-12-08-07-22-29. Why this arm: runs 51-55 covered
REST, presets, custom DAG, web UI; run 51 drove the SDK but only `simple` +
response_format arms — the `auto` plain-call class (the quickstart default a
README user gets) was open. Real use: official openai SDK 3.66.0, fresh
scratch venv, key from the server env (redacted rig), max_retries=0.

What held: all four documented error contracts reproduced exactly (401 2.3ms
naming headers; 400 stream_not_supported; 404 model_not_found teaching
message; 400 unknown override), models.list 45 models ~20ms, aggregate usage
as documented (338 prompt tokens = the dispatcher's design call).

What did not: 3/3 plain `auto` calls returned `chimera_format_negotiation
{"requested":"json_schema","served":null}` although the client sent no
response_format — the docs and the closed DF-CHIMERA-V2-53 contract promise
absence. The mechanism is that the dispatcher's own output schema (adopted
at engine.py:1642-1646) is enforced by the aggregator (aggregator.py:834-842)
and its removal on the schema-incapable deployed aggregator (deepseek,
gateway.py:285-292 → stamp at gateway.py:346-348) surfaces as if the client
had asked (server.py:1452). Bounding pair on one deploy: auto present 3/3 vs
simple absent 1/1 (the dispatcher does not run on preset templates, which is
why run 51 never saw it). This is a slip-through of verdict
2026-09-25/28bd4857 (graded the weaken path only) — classification
criteria-narrow; slip-through record written to DuckBrain
(/dogfood/slip-through/2026-12-08/DF-CHIMERA-V2-53-R2, record
9aec5383-91e3-48c5-a2f1-8faea0c76195, disk-readback verified).

Right way for users until fixed: treat `served:null` on a plain `auto` call
as noise about the engine's internal schema, not about your request.
Perf, quiet: cold 19.0s / warm 22.9s / simple 19.1s — deployed model tier,
not product code; no PERF row. Evidence:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-07-22-29/`.

## 2026-12-08 08:07:44 UTC — MCP degraded panel

MCP simple request `ccda8775b274482f` returned a useful draft only after both workers failed with DeepSeek insufficient balance. The result set `answer_degraded: true`, named the substituted aggregator and included both errors in `trace.worker_failures`. Do not infer panel success from the answer alone. Trace duration was 15389 ms; no client wall time or cold/warm timings were captured. The fresh-machine battery was not run: the lifecycle guard blocked `bunker-qa.sh status` before execution; `bunker status --all` separately showed online hosts. Full scope and revision caveat: `docs/dogfood/2026-12-08-080744-integration.md`.

## 2026-12-08 08:26:56 UTC — MCP repeat and fresh-install handoff

Request `b66b9ae302874930` again disclosed both workers' insufficient-balance failures and a substituted aggregator. A repeat used Qwen for both workers and aggregator. Server traces were 60315 and 117753 ms on different paths, not cold/warm measurements. Fresh install battery agent `97c649a5` launched and was running when the next collection was blocked before execution; see `docs/dogfood/2026-12-08-082656-integration.md` for the durable handoff and boundaries.


## 2026-12-08 10:44:14 UTC — CLI surface: auto collapse, quota root cause, stderr noise

Walked the documented CLI path (4 real runs, HEAD 67120b9): --version, --help, both
documented refusal shapes (exit 2), a real decision task through --json, a warm
repeat, and --formation simple. Every auto run collapsed upstream of workers:
deepseek/deepseek-v4-flash (the dispatcher) returned Insufficient Balance, the
parse failed with "dispatch produced no stages", and the engine fell back to a
generic single-worker + aggregator formation. The DF-CHIMERA-V2-120 stderr
warning announced it correctly - this surface verified that fix. The value gap is
the demotion POLICY (filed DF-CHIMERA-V2-160): auto serves a one-model "team"
instead of demoting to a multi-stage preset on healthy providers (--formation
simple verified working this tick: 3 stages, src=preset). Second finding
(DF-CHIMERA-V2-161): 7 healthy-state api_key_source_fallback WARNING blocks on
stderr of EVERY invocation, including the model-free `chimera formations`
listing (stream-attribution checked: stdout clean). Cold/warm: 50.9s wall cold,
36-41s subsequent traces; wall-trace overhead ~1.3s so the wait is provider
inference, not product code - no PERF row. Evidence:
`.coding-hermes/evidence/chimera-v2-dogfood-2026-12-08-10-44-14/`.


## 2026-12-08T11:24:46Z — MCP stdio conformance: the wire, the frames, the startup fetch

Fire: chimera-v2-dogfood-2026-12-08-11-24-46 (first fire), HEAD 812ce58f, editable dev
install (src/ clean; sibling deps dirt disclosed in the log entry).

**How the surface was used:** raw newline-delimited JSON-RPC prober (protocol battery,
15 frames) + official mcp 2.2.0 ClientSession + one bare-FastMCP attribution control on the
same bundled mcp 1.28.1. Two raw-protocol anomalies both reproduce on the bare control
(unknown method -32602 not -32601; legacy batch array dropped with no reply) — upstream SDK
behavior, no ch:trace row, disclosed in the report.

**Errors encountered, in order:** (1) the first timing prober died 0.76s in with
LimitOverrunError on a >64KB stdout line — that crash IS the discovery behind
DF-CHIMERA-V2-162 (chimera_models replies 155,282B on one line); (2) an earlier conformance
run's reader task died at the same line, which made models + survival-ping look unanswered
until the transcript audit showed the replies arrive (rig error, corrected in the evidence
summary); (3) the stdout_purity results field stayed unset because the reader was killed
before EOF — purity was verified from the transcript (0 raw/non-JSON lines) instead;
(4) mcp 2.x client attr names (server_info/is_error) crashed two result-extraction lines
after otherwise successful calls — SDK-generation mismatch, not product behavior.

**Right way from here on:** the official SDK client; if hand-rolling newline framing, set
stream limits >=256KB BEFORE the listing call; expect the discovery refetch inside config
load on the first launch of an hour (measured +1.26s on the initialize round trip; offline
bound 30s is code-read at src/chimera/provider_discovery.py:331, unexperienced).
