# Dogfood run 52 — web UI walk (fresh browser, scratch server from git archive HEAD)

Tick: chimera-v2-dogfood-2026-12-08-05-32-00 (fire 1 of this label; exactly 1 agent.log
turn_context line at 2026-12-08 00:32:11,003 -0500 = 05:32:11Z; session 3d36ccba).

Tested tree: HEAD 90b3fd7 at session start (product sources byte-identical to the
9a580c5 tree run 50 proved installable; delta 9a580c5..90b3fd7 is records-only:
.coding-hermes/, docs/dogfood/, docs/README.md index, skills/chimera-usage). The
shared checkout then fast-forwarded under me to 0e8d5c3 (ops fire) and e4af3c2
(docs DOC-41/42) before closeout — both records-only, product surface unchanged.

## Install leg — COVERED, no battery run

Run 50 proved fresh-install OK on bunker agent d634c6ed at 9a580c5 (fresh-install,
tests 2437+/2439, lint ruff rc=0, docker_build, compose_config, upgrade OK; ci-pass
FAIL owned by QA-CHIMERA-V2-51, chaos-corruption FAIL owned by QA-CHIMERA-V2-53,
teardown unverified). Product surface byte-identical since → per skill, a covered leg
earns neither a battery nor a skip row. Independent local fresh install of the same
archive ran this tick anyway and is the driver of everything below:

    git archive HEAD -> scratch install/ ; uv venv --python 3.12 ; UV_LINK_MODE=copy
    uv pip install --python .venv/bin/python '.[full]'
    -> Resolved 108 packages in 367ms, installed in 2.80s (chimera-deliberation 0.4.0)
    .venv/bin/chimera --version -> chimera 0.4.0 (rc=0)
    chimera config init -> Created chimera.yaml (rc=0)

DF-CHIMERA-V2-124 (blocked-models UserWarning outside any checkout) reproduced on
every CLI call of the fresh install — class confirmed live, no new row.

## Server + surfaces driven (real-user path, scratch port 8821)

Live :8765 is the owner's panel (pid 443609) — untouched. Own server:
`chimera serve --host 127.0.0.1 --port 8821` from the scratch config.
/v1/health/live -> 200 in 5.8 ms at boot. Page: GET /web/ 72,934 bytes.

1. Web UI via a real browser (this was the fresh arm: last walked by a real browser
   on the 2026-09-23 tree, run 12; ui-probe scored N/A in both batteries):
   - Fresh load, keyless posture correct: sidebar shows "Session: …", "🔓 No API key";
     the auth overlay stays hidden because the server has auth disabled. 4 formations
     offered (auto/simple/debate/audit).
   - Turn 1 (simple, analytics compare question): POST /web/sessions/<id>/chat -> 200;
     answer rendered in the transcript (1041 chars, good content); stats honest
     (2,697 tok, $0.009032). TWO worker stages + aggregator ran.
   - Turn 2 (auto, median question): dispatcher designed a 1-worker DAG; 200; ~7 s.
   - The Live DAG panel showed RAW Mermaid markup (`flowchart TB\n worker_1[...]`),
     no SVG, in every observed state. Three instrumented turns + a fresh reload:
     #dag-viz keeps stale data-processed="true" with no svg child; every
     mermaid.run({nodes:[#dag-viz]}) resolves OK but silently skips (mermaid v11
     semantics); the app overwrites textContent without clearing the attribute.
     In-page remedy demo: removeAttribute('data-processed') + one rerun rendered
     7 g.node — while the per-turn message-bubble copy (fresh element each turn)
     renders correctly every time. Fit/zoom/collapse and node handlers query
     '#dag-viz-scroll .mermaid svg' and no-op forever. Zero console errors — the
     failure is silent. -> filed DF-CHIMERA-V2-152 (P1).
     Evidence: ui-defect-raw-mermaid.png (panel state after a completed turn).
   - Cross-checks vs server ground truth: GET /web/sessions/<id> returns honest
     summary fields (total_tokens, total_cost, worker_models, answer) for both turns;
     /v1/formations workers counts match the DAGs the UI drew.
   - Simple-label check: /v1/formations and chimera.yaml.example:36-38 define
     simple = workers: 2, but the select label (index.html:570) says
     "Simple — single worker". -> filed DF-CHIMERA-V2-153 (P3).
2. /web chat API timings (curl, the UI's own endpoint):
   - Cold (new session, trivial prompt): POST -> 200, wall 14.40 s.
   - Warm (same session, trivial prompt): POST -> 200, wall 12.94 s; trace
     elapsed_ms 12942 (wall≈trace, product overhead ≈1-9 ms); stages worker 5655 ms
     + worker 1953 ms (concurrent) + aggregator 5285 ms, all openai/glm-5.2 @ zai.
   - Page document: cache-disabled reload 93 ms / warm 29 ms (72.9 KB).
3. /v1/health semantics: first call ~6 s after boot answered status:"healthy" while
   every detail read {healthy:false, error_class:"in_flight"}; settled state later
   read status:"degraded" (deepseek=quota, zai=healthy, 3 discovered providers
   unhealthy). server.py:1643 + operations.md:164-169 document the deliberate
   exclusion; README.md:401-410 still promises "healthy means every configured
   provider's live probe succeeded". -> filed DF-CHIMERA-V2-154 (P3).
4. /metrics: keyless 200, text/plain 0.0.4; chimera_requests_total counters match
   this run's traffic exactly (4× POST /web/sessions/{id}/chat 2xx, 1× 4xx probe,
   etc.). Scrape surface honest.

## Perf verdict (Step 2b)

Nothing in the product is slow enough to feel: page doc 29-93 ms, /metrics ~ms,
product overhead ≈0 (wall−trace ≤9 ms in the warm leg). The felt wait is provider
inference (zai glm-5.2, 12.9-14.4 s for a small deliberation) — the same attribution
as runs 47-51. No PERF row, no flamegraph: a win nobody can feel is not a finding.
Unmeasured this fire: heavy-prompt arm, cold cache (isolated HOME removes the
credential fallback by design), load beyond one UI session.

## Judgement

Does it work? The deliberation pipeline works end to end from a real browser and the
per-stage accounting is honest. Is it useful? Yes — the same quality engine as the
CLI/SDK/MCP surfaces, now reachable by a non-technical user. Is it usable? The one
surface built for that user (the DAG visualization) silently fails after its first
render — the "live DAG" is the marketing claim and it is dead in practice. Is it
trustworthy? Health endpoint, metrics and session API are honest; the formation
label is not (charges 2 workers, advertises 1). Verdict: PROMISING-BUT-ROUGH
(unchanged from runs 47-51), first P1 on the web surface.

## Unverified clauses

- Session durability across server restart (in-memory store assumed) — not walked.
- MCP surface re-walk: run 46 walked it 4 hours ago on an older tree; product
  surface byte-stable since 9a580c5; not re-walked this fire.
- Live :8765 deployment not re-probed (prior fires' health parity stands).
- Bunker battery: covered leg (above), not run; teardown from run 50 still unverified.
