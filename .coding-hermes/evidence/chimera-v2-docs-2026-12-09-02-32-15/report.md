# chimera-v2 docs-lane audit — tick chimera-v2-docs-2026-12-09-02-32-15

Audited revision: origin/main `fa40ddda85fe50f158ceecca90fa1f148f152f46` (detached worktree
`/home/kara/.hermes/stand-in/docs/chimera-v2/wt-origin-main`; the canonical checkout
`/home/kara/chimera-v2` is 3 ahead / 16 behind with foreign dirty files — all probes ran at the
published tip, not the checkout). Read-only audit; docs were not edited.

Board baseline BEFORE any write: `boardctl validate -C .coding-hermes/board` → `RESULT: OK
(406 warning(s))` (legacy warnings; two duplicate-event-id lines named in output are pre-existing).

## Scope and method

Derived the real surface from source at the tip, then diffed against README.md and docs/*.md:

- CLI verbs and flags: `src/chimera/cli/main.py` — group flags (-f/--formation, -v/--verbose,
  --quiet, --json, -c/--config, --allow-custom-dag, --dag, --stage-models), verbs run /
  formations / models / serve / mcp / config init.
- HTTP routes: `src/chimera/api/server.py` (10 routes: /metrics, /v1/health, /v1/health/ready,
  /v1/health/live, /health, /v1/formations, /.well-known/agent-card.json, /v1/models,
  /v1/deliberate, /v1/chat/completions) and `src/chimera/web/routes.py` (/web/sessions POST,
  /web/sessions/{id}/chat POST, GET + DELETE /web/sessions/{id}, /web/debug/reset POST,
  /web/sse/{id} GET, /web/ UI, /web/{asset}).
- MCP tools: `src/chimera/mcp/server.py` — chimera_deliberate, chimera_formations, chimera_models.
- Env vars: 14 read via os.environ/os.getenv (12 CHIMERA_* + DEEPSEEK_API_KEY + ZAI_API_KEY) —
  every one has >=1 doc hit.
- Config keys: every top-level ChimeraConfig field and sub-model field checked against
  docs/CONFIG.md + README.md + docs/USAGE.md + docs/operations.md.
- Rot probes: file/line anchors cited by docs, scripts/ and bin/ references, docs index vs tree,
  REPO_LAYOUT.md claims vs tree, formation preset names, default port, docs/README index.

## Surface checks that came back CLEAN (no row filed)

- All CLI flags documented: --dag/--allow-custom-dag (docs/USAGE.md:12-14, :333-334),
  --stage-models (docs/CLI_PROXY.md:73,198,242), --formation/--json/--quiet (README.md:35-57).
- All 10 API routes + 7 web routes documented (each route string greps >=2 doc files).
- All 3 MCP tool names documented (README, docs/USAGE.md, docs/INTEGRATION.md).
- All 14 env vars documented. All config fields documented, including
  server.health_endpoint_budget_s (docs/operations.md:161) and provider_discovery
  (README.md:456-457 CH-GAP-053 section + docs/CONFIG.md:795 example).
- Only one file:line anchor remains in docs (docs/LITELLM_PIN.md:15 → gateway.py:52) and that
  drift is already row DOC-80. No new anchor rot.
- scripts/ + bin/ references in docs all resolve; docs/README.md index clean;
  docs/REPO_LAYOUT.md matches the tree (tracked yaml variants, gitignored caches, tests/
  integration + compat subdirs all accounted for).
- docs/CLI_PROXY.md is explicitly config-driven ("configuration, not code", :9-16) — no code
  support required, none missing.
- Re-triage: the only open doc row at P1 is DOC-68 ("documented `chimera config init --force`
  destroys existing config") — that is the ruling's sanctioned destructive-command exception;
  priority left alone. No open doc rows at P2/P3. All other open doc rows already P4/P5.

## Findings (filed this tick)

### 1. X-Chimera-Timeout absent from the /v1/chat/completions integrator reference (DOC-85, P4)

Measured at the tip:

```
$ grep -rn "X-Chimera-Timeout" README.md docs/*.md
docs/CONFIG.md:545:  (`X-Chimera-Timeout`), and a request can only *lower* the configured ceiling.
$ grep -n "X-Chimera-Timeout" src/chimera/api/server.py   (relevant lines)
988:    timeout_header = request.headers.get("X-Chimera-Timeout", "")
2001:            _apply_timeout_header(request, timeout_overrides)
2004:            cache_key = "chat:" + json.dumps([key, request.headers.get("X-Chimera-Timeout", "")])
```

`_apply_timeout_header` runs in the chat handler (2001) and the shared chat executor
(_run_chat_deliberation :1375), with the same validation as deliberate (400 on unparsable /
`=`-missing / unknown-key parts, server.py:999-1023). The chat idempotency cache key includes the
exact header value (:2004) — CHANGELOG.md [0.4.0] Fixed (DF-CHIMERA-V2-116) states both facts.
The only doc mention anywhere is docs/CONFIG.md:545, inside the `timeout` config section, phrased
"available per request on the REST surface" — ambiguous about chat. docs/OPENAI_API.md — the
integrator reference that documents the chat idempotency headers (X-Idempotent-Replay /
X-Idempotent-Body-Match at :607-622) — never names the timeout header (grep: 0 hits; its only
"timeout" hits are unrelated fields at :187, :764, :768). A integrator cannot discover that the
chat surface accepts a per-request budget or that distinct budgets cannot replay one another's
cache entries. Row: DOC-85.

### 2. `chimera mcp` CLI subcommand undocumented (DOC-86, P4)

```
$ grep -rn "chimera mcp" README.md docs/*.md     -> 0 hits
$ grep -rln "chimera-mcp" README.md docs/*.md    -> 6 files (README.md docs/INTEGRATION.md
                                                    docs/LITELLM_PIN.md docs/README.md
                                                    docs/REPO_LAYOUT.md docs/USAGE.md)
```

`src/chimera/cli/main.py:1054` registers `@main.command() mcp` — runs the same stdio MCP server
as the `chimera-mcp` entry point but takes the config from the group-level `-c/--config` flag and
does not parse argv (`parse_argv=False`, :1061). The docs document only the `chimera-mcp` binary.
Both entry points ship in `[project.scripts]` (pyproject.toml), so the subcommand is a real,
working invocation path with zero doc coverage. Row: DOC-86.

### 3. Absolute home path in a copy-paste crontab (DOC-87, P5)

```
$ grep -n "/home/kara" docs/LITELLM_PIN.md
296:17 4 1 * * cd /home/kara/chimera-v2 && .venv/bin/python scripts/litellm_pin_check_cron.py --scratch >> /var/log/chimera-litellm-pin.log 2>&1
```

The install recipe for the pin-check cron hardcodes the author's machine path; a reader copying
it gets a broken crontab. Write `~/chimera-v2` or a `<checkout>` placeholder. Adjacent
same-class instance, not filed (inside a frozen example marker of a real past row in
docs/traceability-doctrine.md:126, whose path `~/.hermes/stand-in/...` is illustrative of the
filing lane, not an operator command): left as-is; a worker MAY normalize both in one pass.
Row: DOC-87.

## Repairs to existing rows (markers only, nothing closed)

- DOC-84 (pending, filed by the previous tick chimera-v2-docs-2026-12-09-01-06-33) carried no
  trace marker — a first marker appended to its foreman_note via `boardctl update --note`,
  status/priority/fields untouched. Evidence path it cites (its own tick's artifact) is tracked
  at the tip (`git ls-files` confirms). This is the markerless-repair case, not re-authoring:
  DOC-84 previously had zero markers.
- DOC-1..4, DOC-GAP-011/012, DOC-28, DOC-29 are also markerless but status=complete (closed) —
  left untouched; marker repair targets open rows.

## Id minting

`python3 ~/.hermes/scripts/board_next_id.py .coding-hermes/board/tasks.jsonl DOC --count 3`
→ DOC-85, DOC-86, DOC-87. Verified free before filing: 0 hits each in published tasks.jsonl
(jq select), events.jsonl, and `git log --all -S<id>`.

## UNVERIFIED / out of scope

- No live service was exercised (static source-vs-doc audit); no behavior claims beyond what
  source lines and CHANGELOG state are made.
- The GitHub mirror (github.com/totalwindupflightsystems/chimera) public/private status was not
  checked; DOC-87 is filed as portability rot, which holds either way.
- tests/ and specs/ content was not audited as documentation (the lane audits reader-facing
  docs; the board already covers spec work via other lanes).
- docs/dogfood/** and docs/releases/** receipts are evidence artifacts, not reference docs —
  skipped by design.
