# chimera-v2-ops-2026-11-29-11-58-52

Lane: chimera-v2-ops
Row: DF-CHIMERA-V2-134
Canonical checkout: /home/kara/chimera-v2
Published ref at probe time: origin/main

Finding: the live :8765 deployment remains stale and the health payload still exposes only the served commit, without a branch-match indicator. Since the previous ops audit, the serving process has not restarted; published main advanced from 21e894d to 891d937, increasing measured drift from 17 to 24 commits.

Read-only probes and literal outputs:

Command:
```text
curl -sS -m 10 -o /home/kara/.hermes/cache/scratch/chimera-ops-2026-11-29-11-58-52-health.json -w 'http=%{http_code} time=%{time_total}s size=%{size_download}\\n' http://127.0.0.1:8765/v1/health
```
Output:
```text
http=200 time=1.574744s size=1885
```
Exit code: 0.

Command:
```text
jq -c '{status,unhealthy_providers,commit:.details.commit,version:.details.version,age_s}' /home/kara/.hermes/cache/scratch/chimera-ops-2026-11-29-11-58-52-health.json
```
Output:
```text
{"status":"degraded","unhealthy_providers":["cliproxy","hermes"],"commit":"789ff3a","version":"0.3.0","age_s":null}
```
Exit code: 0.

Command:
```text
ps -eo pid=,lstart=,etime=,args= | grep '[c]himera serve'
```
Output:
```text
2126244 Tue Nov 24 16:15:23 2026  4-14:50:18 /home/kara/chimera-v2/.venv/bin/python /home/kara/chimera-v2/.venv/bin/chimera serve --host 127.0.0.1 --port 8765
```
Exit code: 0.

Command:
```text
ss -ltnp | grep ':8765'
```
Output:
```text
LISTEN 0      2048                                127.0.0.1:8765       0.0.0.0:*    users:(("chimera",pid=2126244,fd=13))
```
Exit code: 0.

Command:
```text
git rev-parse --short HEAD
```
Output:
```text
891d937
```
Exit code: 0.

Command:
```text
git rev-parse --short origin/main
```
Output:
```text
891d937
```
Exit code: 0.

Command:
```text
git rev-list --count 789ff3a..HEAD
```
Output:
```text
24
```
Exit code: 0.

Command:
```text
git merge-base --is-ancestor 789ff3a HEAD
```
Output:
```text

```
Exit code: 0.

Command:
```text
sqlite3 -readonly /home/kara/.hermes/coding-hermes/scheduler.db "select id,project_name,status,spawned_at,completed_at from ticks where project_name='chimera-v2' and status='running';"
```
Output:
```text

```
Exit code: 0. No chimera-v2 tick was in flight at the census.

Acceptance assessment at current published tree:
1. Partially satisfied only: health exposes commit 789ff3a, but it does not expose whether it matches the deployed branch. Current main is 891d937 and the served commit is an ancestor 24 commits behind.
2. Unmet: this ops probe does not change the undocumented deploy/upgrade path; the owner action remains required.
3. Unmet: stale/fresh test coverage is feature work outside this ops lane.
4. Preserved: no restart or redeploy was attempted. The named fault is stale code, and restarting alone is not a bounded fix; the row reserves redeploy as an owner action.

What this tick did not do:
- Did not restart or redeploy :8765; that is an owner action and would interrupt a live surface without fixing detection/documentation.
- Did not modify product code, tests, scheduler.db, or another project's repository.
- Did not clean up shared .gitreins residue; it is not proven regenerable and is outside this row.

Next owner action: implement the health branch-match signal, document the exact deployment/upgrade command and stale payload semantics, and add stale/fresh tests; separately redeploy :8765 through the project's documented owner-controlled path.
