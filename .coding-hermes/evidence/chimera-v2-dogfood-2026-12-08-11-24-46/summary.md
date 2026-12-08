# chimera-v2 dogfood tick chimera-v2-dogfood-2026-12-08-11-24-46 — MCP stdio conformance + real-use walk

## Provenance
- Tested surface: `chimera-mcp` (MCP stdio server), chimera 0.4.0, entry point `.venv/bin/chimera-mcp` in /home/kara/chimera-v2, cwd=repo root (.env + chimera.yaml local-only config).
- Server build: editable dev install; src/ clean at local HEAD 812ce58f (working tree carries SIBLING dirt: pyproject.toml, uv.lock, tests/test_dev_extra_deps.py modified by an in-flight deps change, disclosed; product src/ identical to the fresh-install battery tree 67120b9 — `git diff --stat 67120b9..HEAD -- src bin pyproject.toml ...` is empty).
- Clients: (a) raw newline-delimited JSON-RPC asyncio prober (protocol battery, `python3 3.14` + asyncio only); (b) official SDK client `mcp` 2.2.0 ClientSession (mcp 2.x — note: the SDK 2.x line works against the 1.28.1-built server); (c) bare-FastMCP attribution server on the same venv's mcp 1.28.1.
- Provider state tonight: deepseek Insufficient Balance (both `simple` workers remap), openrouter qwen3.7-max healthy.

## Protocol battery (conformance-results.json / -transcript.jsonl)
| probe | result |
|---|---|
| initialize | 2025-06-18 echoed; serverInfo chimera 0.4.0 (DF-CHIMERA-V2-9 fix verified live); capabilities tools+prompts+resources+experimental |
| initialized notification | silent, correct |
| tools/list | exactly 3 tools (chimera_deliberate, chimera_formations, chimera_models), inputSchema present; mcp 2.x client lists identically (list_tools 1.4ms) |
| prompts/list, resources/list | valid empty lists |
| ping ×3 | 50.3/50.2/50.2 ms, correct `{}` result |
| unknown method | **-32602 "Invalid request parameters"** (spec-correct would be -32601) — attributed UPSTREAM: bare FastMCP on the same bundled mcp 1.28.1 returns the identical -32602 (attribution-results.txt); disclosed, not filed |
| batch array (2025-06-18 removed batching) | **NO reply at all to either batched id** (client-level hang exposure) — also byte-identical on bare FastMCP → upstream SDK 1.28.1 behavior; disclosed, not filed |
| unknown notification post-init | silent (31-line pydantic dump on stderr only) |
| required-arg negative | FastMCP isError result with pydantic message; server survives |
| stdout purity | every stdout line parsed as JSON-RPC; loguru/registry/discovery noise confined to stderr |

## Timing (timing-results.json, client wall)
- Server spawn→initialize reply: 654ms (cache HIT) / 630ms (mcp2.x leg); **1912ms with a stale models.dev cache** (probe 1; discovery re-fetch 1.23s measured in server stderr 11:33:44.569→45.871; cache TTL-bound — hits at ages 222-529s, stale at 3762s).
- tools/call chimera_models: ~4ms; reply frame **155,282 bytes** single line (135-model catalog dump).
- Deliberation (formation simple, identical-prompt pair): cold wall **48.8s** (trace stages: deepseek 3.0s + 1.2s remap-failed, qwen3.7-max aggregator 45.1s; answer_degraded=true, cost $0.0164) vs "warm" repeat **114.0s** (3 qwen stages 39.5/48.9/65.1s, cost $0.0599, NOT the same answer). Pair classified NOISY, cold-faster-than-warm — provider-inference-bound; not a benchmark pair.
- SDK-path deliberation (fresh task): wall 67.05s ≈ trace total_duration_ms 67047 → client+product overhead ~6ms; stages qwen 23.3/24.8/40.1s, degraded_reasons=[], worker_failures=[], cost $0.0311, 7042 tokens.

## Findings
1. **(DF-CHIMERA-V2-162)** Tool replies are single newline-delimited frames up to 155,282 bytes (models listing; a deliberation reply measured 100,810 bytes). A raw-stdio JSON-RPC integration on asyncio's default 64KB readline limit **crashes** on them (LimitOverrunError — crash-evidence note in this dir; the first timing run died exactly there). Official SDK 2.2.0 client survives (models reply parsed in 32ms). No pagination/compact form exists for the listing.
2. **(DF-CHIMERA-V2-163)** Config-load provider discovery synchronously re-fetches models.dev when the cache is stale, before the MCP server answers initialize (and before CLI first byte): measured 1912ms stale vs 654ms warm initialize. Offline bound is code-read only: urllib timeout=30s in src/chimera/provider_discovery.py:331 before the stale-cache fallback — a stale-cache+offline cold start should hang up to that bound (not experienced live; disclosed).
3. Honest-remap mechanism verified live: `engine_quota_blocked_remap` events name original→remapped (deepseek→qwen, reason quota) and the answer delivered by the remapped panel. Corroborates DF-120 (degradation warnings) and DF-160-class behavior; the SDK-path trace showed stages as actually-served qwen with empty degraded_reasons — the remap visibility lives in stderr (operator channel), not in the client-visible trace flags.
4. DF-CHIMERA-V2-161's stderr chatter verified on the MCP surface too: 7 api_key_source_fallback warning lines + LiteLLM INFO lines per server session (stderr only — JSON-RPC stdout stays pure).

## Install leg (bunkered, per dispatch)
NOT a fresh run this tick — withheld to avoid a sibling duplicate: sibling battery qa-20261208T110648Z (tick chimera-v2-dogfood-2026-12-08-10-44-14, agent 5771d3a0 @ bunker-mvp, frozen HEAD 67120b9) ran 40 min before this tick and its manifest digest (ed6716fc…d99e98), target (/home/kara/chimera-v2) and tested tree (product delta 67120b9→HEAD = empty) were re-verified by this tick from /home/kara/.hermes/qa/evidence/chimera/qa-20261208T110648Z/. Its cells: 20 OK (fresh-install, lint, tests 2446/2446, ci-pass, docker_build, compose_config, upgrade, target-binding, launch, collect), 5 UNVERIFIED chaos cells (stage_accounting partial), 1 SKIPPED (docker-deploy safety gate), 1 N/A ui-probe. Teardown NOW verified: agent 5771d3a0 absent from `bunker list --server bunker-mvp --status all` (ttl expiry completed; five other agents from tonight's fires hold 5.9–9.7 GB each until their ttls expire ~12:04–14:37Z — observed, not cleaned: not this tick's state).

## Errors hit (diagnostics trail)
- Rig bugs (disclosed, not product findings): (a) first timing probe crashed on the 155KB frame (which IS how finding 1 was discovered), (b) probe-1's reader task died at the giant line making models/ping read as "no response" until transcript audit corrected it, (c) results field stdout_purity stayed unset because the reader was killed before EOF — purity verified from the transcript instead, (d) mcp 2.x client attr names (server_info/is_error vs serverInfo/isError) crashed two extraction lines after successful calls.
