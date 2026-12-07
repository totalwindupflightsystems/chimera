# Chimera README health sweep — tick chimera-v2-readme-2026-12-07-22-52-04

Frozen producer transcript. All probes run 2026-12-07 (UTC-05) against the
published public tip.

## Identity

- canonical checkout: `/home/kara/chimera-v2` (`git rev-parse --show-toplevel`)
- remotes: `origin` = gitlab.readydedis.com:totalwindup/chimera.git (internal mirror);
  `github` = github.com:totalwindupflightsystems/chimera.git (public surface)
- public default branch: `main` (github HEAD -> refs/heads/main)
- published tip: `f708e921182e54e712a9b6f9720488e33e3dc74f` (github/main = origin/main = local HEAD)
- README blob at tip: `d6a8a7c2d5d499b162fedd637f4f367e801dca41`;
  content sha256 `b8c530fe30a85991fed7ac9ea76047bc55cfef84984f947158ba731f040b2b66`
  (identical between working tree and published tip)
- origin's symbolic HEAD -> master @81819dbb (stale mirror branch, older than main; not graded)
- canonical checkout is dirty with FOREIGN paths (pyproject.toml, uv.lock,
  tests/test_dev_extra_deps.py, reports/model_sync_weekly.md modified; .gitreins/*,
  roster/, .vfs/.dirty untracked) -> all board writes done from a clean
  published-tip worktree, never in the canonical checkout.

## Release boundary

- tags (github): v0.2.0, v0.2.6, v0.2.7, v0.2.8, v0.2.9, v0.3.0
- latest tag: v0.3.0 -> 57e298c1d96dc7f90d06f9e31d3c34ec5bdbd9b5 (2026-11-21)
- main tip version (pyproject.toml at f708e92): `version = "0.4.0"`, tip commit 2026-11-30
- CHANGELOG at tip: `## [0.4.0] — 2026-11-30` present WITHOUT a published tag -> release-boundary
  discrepancy already owned by row RELEASE-READINESS-2026-11-27 (complete, "NO CUT — v0.4.0
  proposed, exact-candidate GitReins and version prep absent"). Not re-filed.
- PyPI latest (`GET https://pypi.org/pypi/chimera-deliberation/json`): `0.3.0` == tag v0.3.0.
- README "Release review (2026-10-27)" block pins v0.2.8 baseline — dated historical note, honest.

## Stranger-install probe (wheel)

- `pip download --no-deps --dest wheels chimera-deliberation` -> `chimera_deliberation-0.3.0-py3-none-any.whl`
- wheel contains `chimera/chimera.yaml.example` (4564 bytes) -> README L219/L119 claim
  "the copy inside the installed wheel" VERIFIED.
- METADATA: Name chimera-deliberation, Version 0.3.0, Requires-Python >=3.11 (badge "python 3.11+" consistent).

## Documented command matrix (executed)

| cmd | where | rc | observed |
|---|---|---|---|
| `chimera --version` | any cwd | 0 | `chimera 0.4.0` (UserWarning about machine-scoped blocked-models state on stderr, by design outside a checkout) |
| `python -m chimera --version` via pipx venv python (`/home/kara/.local/share/pipx/venvs/chimera/bin/python`) | stand-in | 0 | `chimera 0.4.0` — fallback claim VERIFIED |
| `chimera --quiet --json "test"` | any | 2 | `Error: --quiet and --json are mutually exclusive — pick one output mode.` — documented usage-error contract VERIFIED |
| `chimera --formation does-not-exist-probe-2026 "test"` | repo checkout (config present) | 2 | `error: Unknown formation: does-not-exist-probe-2026. Available formations: audit, auto, debate, panel, quick, quick-panel, simple, spec-writer, speed.` — exits 2 BEFORE any upstream call, as documented |
| `chimera config init` | fresh scratch dir (no walk-up config) | 0 | `Created chimera.yaml from /home/kara/chimera-v2/chimera.yaml.example.` — file created, 4564 bytes == wheel copy == repo example |
| `chimera --help` | repo | 0 | flags/subcommands match README table (run, config, formations, models, serve, mcp; --quiet/--json/--formation/--version/--verbose) |
| `from chimera import Engine, LiteLLMGateway, load_config` (pipx venv python) | stand-in | 0 | imports ok — README Python-snippet import surface VERIFIED (T2) |
| `chimera --quiet/--json` real deliberation | — | UNVERIFIED | costs provider credits; degraded-path contract not re-run this sweep |
| `python scripts/smoke_live.py --base-url http://localhost:8765` | — | UNVERIFIED | POSTs a real `/v1/deliberate`; cost-bearing probe skipped |
| `docker build -f Dockerfile.dev -t chimera-dev .` | — | UNVERIFIED | heavy image build not run this sweep |
| `/v1/health` degraded semantics | — | UNVERIFIED | probe runs a real completion per configured provider (documented cost); not re-run |

## Live server probes (lane-owned daemon, pid 443609, reports commit f708e92 == published tip, version 0.4.0)

- `GET http://127.0.0.1:8765/health` -> 200 application/json (liveness alias claim VERIFIED)
- `GET http://127.0.0.1:8765/v1/health/live` -> 200 `{"status":"alive","uptime_models":45,"commit":"f708e92","version":"0.4.0"}`
- `GET http://127.0.0.1:8765/metrics` -> 200 `text/plain; version=0.0.4` (Prometheus exposition claim VERIFIED)
- `GET http://127.0.0.1:8765/.well-known/agent-card.json` -> 200 application/json (agent-card claim VERIFIED)
- `GET http://127.0.0.1:8765/docs` -> 200 (OpenAPI docs claim VERIFIED)
- `GET http://127.0.0.1:8765/web/` -> 200 text/html (web UI claim VERIFIED)
- `GET http://127.0.0.1:8765/v1/models` -> `data` len 45, `catalog` len 45 (machine-readable catalog claim VERIFIED)
- `GET http://127.0.0.1:8765/v1/formations` -> [audit, auto, debate, panel, quick, quick-panel, simple, spec-writer, speed] (matches CLI error list; formation table consistent)

## Links, anchors, badges

- `check-md-anchors.py README.md` -> anchors_checked=12 broken=0 rc=0
- `readme-link-check.py /home/kara/chimera-v2` -> local_links=33 all OK, external_links=6;
  two shields.io badge URLs first returned 000/520, re-probe: both 200
  (transient shields flake — `curl -sSL` direct). Badge set clean. rc=1 driven by the
  transient probe only; no badge drift filed.
- `readme-structure-census.py README.md` -> 15 H2s, no TOC (parser warns: census artifact,
  not a finding); documented command table distinct=10, no duplicated commands.

## Reader-question structure

what/why (L1-16), install (L18-42), run (L32-42, Server & MCP), test (L706-710 pytest/ruff),
deploy (L720-748 Docker + serve), limits/known gaps (L751-784) — all questions covered.

## Findings (filed)

### F1 -> README-16 (P5) — malformed auth-header markdown, two sites

Byte-level readback (python repr, no harness display):

- L149: `b'needs \`Authorization: Bearer *** or \`X-API-Key: ***>\` \\xe2\\x80\\x94 see\\n'`
- L880: `b'When auth is enabled (\`CHIMERA_API_KEY\`), pass \`Authorization: Bearer ***'`
- L881: `b'or \`X-API-Key: ***>\` \\xe2\\x80\\x94 see\\n'`

Both render with an unbalanced inline-code span: the backtick before `X-API-Key` CLOSES the
span opened at `Authorization`, leaving the text `X-API-Key: ***>` in plain text with a stray
`>`. The intended form is the two header alternatives (e.g. `` `Authorization: Bearer <key>` ``
or `` `X-API-Key: <key>` ``). The `***` are literal committed bytes, not harness redaction
(proven by byte repr above). L590 (`-H "Authorization: Bearer ***"` inside a bash fence) and
L595 (`` `X-API-Key: ***` `` balanced) render correctly and are NOT part of the defect.

### F2 -> README-17 (P5) — stale line-range reference for quick-panel

README L615: "The tracked chimera.yaml.example defines `quick-panel` (lines 55–62)".
Re-measured at tip (`grep -n 'quick-panel\|^  audit:\|^  simple:' chimera.yaml.example`):
`simple:` L36, `quick-panel:` L55, `audit:` L64. The quick-panel block spans lines 55–61;
line 62 is the `# Post-hoc auditor stage.` comment belonging to the audit block, so the
documented range "55–62" overshoots by one line. Fix: "lines 55–61".

## Doc-severity re-triage census (Bane ruling 2026-09-30)

`readme-doc-severity-census.py --repo /home/kara/chimera-v2 --ref github/main`:
46 doc rows (README-,DOC-), 0 pending; by priority P1=4, P3=6, P4=30, P5=6; pending rows below
the P4/P5 ceiling: none; pre-2026-09-30 P1-P3 re-triage candidates: none. Duty satisfied —
demoting nothing is the measured answer.

## Board hygiene

- pre-write id occupancy verified by JSON parse; minter output: README-16, README-17.
- board files clean in canonical checkout; writes done in clean detached worktree at f708e92.

(The marker-form line count of this artifact: 0 — deliberately token-free; grep of final bytes
confirms 0 occurrences of the marker token, so no census inflation from this file.)
