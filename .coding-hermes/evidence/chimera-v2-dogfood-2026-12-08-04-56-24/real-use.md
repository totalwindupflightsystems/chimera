# Real-use notes — tick chimera-v2-dogfood-2026-12-08-04-56-24

Surface: the OpenAI drop-in (`POST /v1/chat/completions` + `GET /v1/models`),
driven the way README/docs/OPENAI_API.md tell an integrator to drive it — the
OFFICIAL `openai` Python SDK (2.54.0) with a one-line `base_url` swap.

## Delivery census

- Scheduler: `GET /api/v1/ticks?project=chimera-v2-dogfood&limit=50` → 50 rows;
  exactly **1** row carries id `chimera-v2-dogfood-2026-12-08-04-56-24`
  (status `running`, spawned_at `2026-12-07T23:56:24-05:00`, completed_at empty).
- agent.log family: `grep -h -a turn_context ~/.hermes/logs/agent.log*` → **1**
  line names this tick id (206 / 724 / 638 / 0 / 709 / 0 / 630 / 578
  turn_context lines across the rotation family; the `0` members are the
  `.gz` files, matched by name only — disclosed, not lost deliveries).
- Distinct tick labels in the log family this evening: 03-47-27, 04-01-54,
  04-16-50, 04-28-04, 04-56-24 → this is a NEW tick, not a duplicate fire.
- Family census: 11 `chimera-v2*` scheduler rows, all `enabled=true`, empty
  `disabled_at`/`disabled_by` → no park, never-touch rule does not apply.

## What was built and used

Scratch root `/home/kara/.hermes/cache/scratch/cv2-0456` (outside the repo).

1. `git archive HEAD` (HEAD a320ad9 at the time; product tree byte-identical to
   9a580c5 — the run-50 tested SHA — and to the later tip 7bfc1b8, which is
   records-only) extracted to `src/`.
2. `uv venv --python 3.12` + `uv pip install "openai>=1.0" "src[full]"` →
   **8.18 s**, `chimera 0.4.0` (blocked-models UserWarning on every CLI call —
   DF-CHIMERA-V2-124, pending, live confirmation).
3. `chimera config init` (rc=0, 4564-byte shipped template).
4. `chimera serve --host 127.0.0.1 --port 8801` — `/v1/health/live` 200 within
   the 3.5 s poll window; `/v1/health/live` body:
   `{"status":"alive","uptime_models":3,"commit":"v0.4.0","version":"0.4.0"}`
   (commit is the version-shaped fallback for a non-git install — deliberate,
   DF-CHIMERA-V2-48; not filed).
5. Probe scripts (kept in the evidence dir): `probe_openai_sdk.py` (A-arms),
   `probe_followup.py` (B-arms), `probe_format_removed.py` (C-arm),
   `probe_contracts.py` (D-arms), `probe_alias.py` (E-arm).

Credentials resolved through the documented `hermes_dotenv_fallback` source
(`~/.hermes/.env`) — the live state of this host, disclosed; no credential was
created, read into the transcript, or committed.

## Arms and what actually happened

| Arm | What it did | Result |
|---|---|---|
| A1 | `GET /v1/health/live` | 200, 5.5 ms |
| A2 | `client.models.list()` (typed ListModelsResponse) | OK, 411 ms, 3 models, `owned_by`/extra keys parsed; `models.retrieve` → 404 (documented) |
| A3 | `model="simple"`, one sentence | 200 in 4434 ms, `finish_reason=stop`, `chimera_degraded_reasons=[]`, `chimera_worker_failures` present and honest: both deepseek workers `Insufficient Balance`, aggregator fallback answered |
| A4 | `max_tokens=40` | 200 in 3587 ms, `finish_reason=length`, `degraded_reasons=[worker_1, worker_2, aggregator: token_limit]`, answer 3 chars (DF-54/55 class, known) |
| A5 | `response_format` json_schema + canary | 200 in 22950 ms, prose (canary absent), `chimera_format_negotiation` ABSENT — see C-arm for why that is correct-by-design |
| A6a | idempotency, same key + same body | replay in 5.2 ms, `X-Idempotent-Replay: true`, same id |
| A6b / B1 | idempotency, same key + **different body** | **200 in 1.8 ms, same id, content "Paris" for a "capital of Japan" request** → DF-CHIMERA-V2-151 |
| B2 | control: `/v1/deliberate`, same key + different body | **409 + `X-Idempotent-Body-Match: false`** (the documented behaviour, present on the sibling surface only) |
| A7 | `stream: true` | 400 `stream_not_supported`, OpenAI-shaped error (documented) |
| A8 | catalog id as top-level `model` | 404 `model_not_found` + teaching message (documented) |
| B3 | schema via SDK on the shipped template | aggregator quota-remapped to zai; `structured=true` in the engine log; provider returned prose; negotiation field absent = pass-through (correct per doc) |
| B4 | schema + `worker_model`/`aggregator_model`=zai | same shape; `chimera_discarded_overrides` on the body because `lock_aggregator: true` (DF-CHIMERA-V2-131, complete — its fix is what surfaces the discard) |
| C1/C2 | force a FormatCapability.NONE aggregator (openrouter) | `gateway_format_removed` fires in the log (`requested_type=json_schema, provider=openrouter`); the call fails (OpenRouter key at its $50 cap, env), the zai fallback answers with the schema passed through → field absent is correct |
| D1 | `max_tokens=200` + `max_completion_tokens=20` | 101 completion tokens overall (dispatcher is not capped by design), no `token_limit` markers → **inconclusive**, alias precedence not isolated (see below) |
| D2/D3 | `model: ""` and `{}` | 422 with the documented FastAPI `detail` array shapes (`string_too_short` / `missing`) |
| D4 | plain call | 200, `X-Chimera-Queue-Position: 1` |

## The one honest finding

**DF-CHIMERA-V2-151 (P1)** — the chat surface caches and replays on the key
alone. Docs (docs/OPENAI_API.md:243-252 → the `/v1/deliberate` Idempotency
section, :613-619) promise the same body-mismatch guard on both surfaces;
`/v1/deliberate` honours it (409, measured), `/v1/chat/completions` does not
(`src/chimera/api/server.py:1996-2016` never hashes the body, while
:1930-1951 does). A retry framework with a stable per-task key silently gets
the previous question's answer with `X-Idempotent-Replay: true`, HTTP 200 and
`finish_reason=stop`.

Everything else the doc promised **held on this tree** — which is the point of
reporting it: one narrow regression in an otherwise honest contract.

## Performance (scoped, quiet)

Headline operation = one drop-in deliberation.

- warm `simple`, workers dead / aggregator fallback: **4434 ms** wall
- `simple` with the schema arm: 17092 / 19589 / 22950 ms
- replay path: **1.8–5.2 ms**; `models.list()` 411 ms; `/v1/health/live` 5.5 ms
- install (`uv pip` of the archive + openai SDK): 8.18 s; server to `/v1/health/live`
  200 inside the 3.5 s poll window
- product overhead ≈ 0: every deliberation's wall is its provider inference
  (trace agrees with wall to within ~50 ms in the A/B arms). Nothing a user
  would feel is Chimera's own cost → **no PERF row**, and no flamegraph: there
  is no hot path to profile when the wait is a remote model.

## Unverified clauses (stated, not hidden)

- `max_completion_tokens` precedence over `max_tokens` (D1) was not isolated:
  no stage hit a cap at 20 tokens, so the arm cannot distinguish "alias won
  and nothing was truncated" from "alias ignored". The follow-up arm (E) died
  because the scratch config's defaults had been switched to the
  OpenRouter key, which is at its spend cap (502, correctly reported).
- True cold cache for the SDK path (the host's `~/.hermes/.env` fallback is
  the only credential source that resolves an isolated HOME).
- Heavy-prompt / large-context arm not run.
- Auth-enabled 401 shape not re-walked this tick (covered by run 15/19;
  the shipped template ships `auth.enabled: false`).
