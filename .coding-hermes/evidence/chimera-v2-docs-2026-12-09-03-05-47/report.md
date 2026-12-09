# chimera-v2 docs-lane audit — tick chimera-v2-docs-2026-12-09-03-05-47

Audited revision: origin/main `c5bda9c25cad4e4f7c274708d12899c20d262d90` (detached worktree
`/home/kara/.hermes/stand-in/docs/chimera-v2/wt-030547`, created fresh at that sha; the canonical
checkout `/home/kara/chimera-v2` carries foreign dogfood work with staged board files and was not
used for any probe or write). Read-only audit of the product; the only board mutations are two
metadata-only dedupe notes on DOC-36 and DOC-85 plus one audit event. Docs were not edited.
This tick id is distinct from the immediately preceding deliveries (02-32-15 full sweep + filing,
02-53-41 live-probe re-fire), so a fresh audit was owed; per lane doctrine prior findings were
rechecked first and the remaining surfaces were derived fresh.

## Why no new rows: the surface is unchanged

`git log --oneline --no-decorate fc0b864..origin/main` → exactly 5 commits, all docs-lane/releng
board+evidence carriers (c5bda9c DOC-85..87 filing, fa40ddd releng receipt correction, 23411c9
pass-10 sweep, bc65953 DOC-84 filing, d7b64b2 DOC-82..83 filing). Zero source or reader-facing
docs delta since the tip that tick 02-32-15's full surface sweep measured (its report: CLI
verbs/flags, 10 API routes + 7 web routes, 3 MCP tools, 14 env vars, config keys, anchors,
scripts/bin refs, docs index, REPO_LAYOUT — all clean except the 3 findings it filed).

## Premise re-verification (all HOLD, no new evidence needed)

| row | probe at c5bda9c | result |
|---|---|---|
| DOC-84 | `grep -n max_time .gitreins/config.yaml` → `:99: max_time: 45m`; `grep -niE 'untouched\|restored to\|max_time' .gitreins/COMPLETION-BUDGET.md` → present-tense 20m claims at :11 (`sets max_time: 20m deliberately — CH-MAINT-013; not changed`), :117 (`config restored to max_time: 20m`), :147 (`The 20m default ... is UNTOUCHED`) | mismatch stands |
| DOC-85 / DOC-36 | `grep -c X-Chimera-Timeout docs/OPENAI_API.md` → 0 | header still absent from the chat integrator reference |
| DOC-86 / DOC-70 | `grep -rn 'chimera mcp' README.md docs` → hits only under docs/dogfood/** (dated Aug run logs + diagnostics, explicitly historical per the index) | still undocumented in any current guide |
| DOC-87 | `grep -n /home/kara docs/LITELLM_PIN.md` → `296:17 4 1 * * cd /home/kara/chimera-v2 && ...` | hardcoded home path stands |
| DOC-43 | docs/README.md read in full vs `git ls-files docs` (73 tracked files) | index covers every tracked docs/ file except docs/README_RELEASE_REVIEW_2026-10-27.md — exactly DOC-43's finding; nothing new to widen |

Full-marker readback of DOC-36, DOC-84, DOC-85: each carries exactly one complete ten-field
trace marker (DOC-36/85 in reasoning, DOC-84 in foreman_note from the prior tick's first-marker
repair), and both cited evidence artifacts resolve at HEAD (`git cat-file -e HEAD:<path>` rc=0).

## Re-triage census (no action owed)

`census-030547.py` over the published board blob: 598 rows (461 complete, 135 pending, 2
blocked); 61 open DOC-family rows. Open rows at P1-P3 are all functional findings (DF-*, QA-*,
RELEASE-*, REVIEW-*) plus QA-CHIMERA-V2-DOCS-1 (QA evidence collection, not doc rot). The only
open P1-P3 documentation row is DOC-68 (`chimera config init --force` destroys config without
backup) — created 2026-12-08, i.e. after the 2026-09-30 ruling, and it is exactly the ruling's
sanctioned destructive-command exception. No demotions filed.

## Owned surfaces probed (both corroborated; no rows owed)

- Origin remote default: `git ls-remote --symref origin HEAD` → `ref: refs/heads/master`,
  `81819dbb...` — an unrelated 2026-09-24 history (no merge-base with main, verified both
  directions). `origin/main` = c5bda9c is the working contract (board header `git_branch: main`,
  `git_remote: origin`; all lanes file there). Owned by **pending RELEASE-IDENTITY-2026-12-08**.
- Public mirror (the documented clone source, README.md:696 / CONTRIBUTING.md:9):
  `git ls-remote --symref https://github.com/totalwindupflightsystems/chimera.git HEAD` →
  `ref: refs/heads/main`, `fc0b86415a7845459c1b216bb3a6af6cd2570b9e` — default branch is main
  (reader lands on the right branch), lagging origin/main by the same 5 board+evidence-only
  commits above. Owned by **pending RELEASE-PARITY-2026-12-07**. The github ssh remote is
  unreachable from this host; the HTTPS probe above is the witness.

## Amendment made: DOC-36 / DOC-85 dedupe

DOC-36 (filed 2026-12-08T02:30:46Z) and DOC-85 (filed 2026-12-09T02:47:49Z, by the previous
tick) cover ONE mechanism — X-Chimera-Timeout missing from integrator references — with disjoint
primary files (DOC-36 AC1: docs/INTEGRATION.md deliberate route; DOC-85 AC1-3: OPENAI_API.md
chat section + CONFIG.md:545 sentence) but OVERLAPPING chat coverage (DOC-36 AC2 ≈ DOC-85
AC1/AC2). Two parallel workers would edit the same OPENAI_API.md section. Repair: one
metadata-only `boardctl update --note` per row (field was null; help confirms `--note
S (appends)`), splitting ownership and ordering sequential landing; markers byte-untouched
(reasoning diff-verified identical; one marker per row before and after).

## Gates

- `boardctl -C <worktree> validate` before writes: `RESULT: OK (406 warning(s))` (598 tasks,
  1524 events) — matches the previous delivery's baseline. After notes + event: `RESULT: OK
  (406 warning(s))` (598 tasks, 1525 events) — zero delta, no new errors or warnings.
- `row-marker-integrity.py --board ... --repo ...`: baseline `RESULT FAIL (72)`; after the
  writes `RESULT FAIL (72)` with a byte-identical violation set (all pre-existing legacy-shape
  markers on old rows; DOC-36 and DOC-85 are not in the set; zero added). The 72 are inherited
  board debt (tracked by DOC-47 for the DOC-39/40 stand-in-pointer pair); a docs lane does not
  repair them.
- Audit event 3291 appended (type audit, actor foreman, detail = structured JSON naming this
  tick, filed_rows [], amended_rows [DOC-36, DOC-85]). Stored `task_id` came back as an empty
  string; repaired to JSON null pre-publication with the packaged line-preserving repair
  (line count 1525 preserved, exactly one line differs). Stored event contains zero occurrences
  of the trace-marker token.
- Worktree diff at commit time: `.coding-hermes/board/tasks.jsonl` 2 physical lines rewritten
  (DOC-36, DOC-85), `.coding-hermes/board/events.jsonl` +1 line (event 3291), plus this report.

## UNVERIFIED / out of scope

- No live chimera service or provider-backed deliberation was exercised this tick (T4 live-boundary
  probes of the product surface were done by the immediately preceding tick 02-53-41 at the same
  published tip; that lineage is disclosed, not re-claimed). The only live boundaries touched here
  are the two git remotes over ls-remote.
- Same boundary as prior deliveries: GitHub mirror Releases/public-object state beyond the
  default-branch probe; tests/ and specs/ as documentation (lane convention excludes them);
  docs/dogfood/** and docs/releases/** receipts (evidence artifacts by design).
- The 72 pre-existing marker-integrity violations and the 406 legacy board warnings are inherited
  state, quantified but not repaired.

STATUS: PARTIAL
TIER: T3/T4 — published-tip worktree probes (greps, blob cat-file, board writes + readbacks) and
two live remote boundary probes (origin + github ls-remote); no product runtime touched
TIER-NOTE: the static source-vs-docs differential itself is T2-grade; it is a byte-identical
re-measure of a surface fully swept at T2/T3 one tick earlier, so no new T2-only finding is filed
EVIDENCE: this report; commit adds it at .coding-hermes/evidence/chimera-v2-docs-2026-12-09-03-05-47/report.md
