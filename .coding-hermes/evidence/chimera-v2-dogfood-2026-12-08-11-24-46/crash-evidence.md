# Crash evidence: 155,282-byte single-line frame vs asyncio default limit

Reconstructed from the first timing-probe run (crashed; transcript + traceback captured in the
session record before the probe was fixed and re-run with limit=2**29 — the fix is in
probe_mcp_timing.py, the crash run itself left no full output file: stdout went to the console
and /usr/bin/time stderr was overwritten by the successful rerun; the traceback below is quoted
verbatim from the captured session record).

asyncio.exceptions.LimitOverrunError: Separator is not found, and chunk exceed the limit
(chained FileNotFoundError-level traceback ends in probe_mcp_timing.py read loop →
proc.stdout.readline(); runtime: /usr/bin/time -v python3 probe_mcp_timing.py 2> timing-time.txt;
Elapsed (wall clock) time: 0:00.76 — died 0.76s in, before any timing sample)

Frame measured by the fixed rerun (timing-results.json stdout_big_lines):
  {"size": 155282, "head": "{\"jsonrpc\":\"2.0\",\"id\":2,\"result\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\n  \\\"deepseek/deepseek-v4-flash\\\": {\\n    \\\"catego\"...  ← chimera_models reply
  {"size": 100810, "head": "{\"jsonrpc\":\"2.0\",\"id\":4,\"result\":{\"content\":[{\"type\":\"text\",\"text\":\"{\\n  \\\"answer\\\": ...             ← deliberation reply, same session

Official SDK client (mcp 2.2.0) on the same server: call_tool("chimera_models") completed
in 32.3ms (sdk-results.json) — i.e. the framing is survivable by buffered SDK transports,
deadly for default-limit newline readers (asyncio streams default 64KB readline cap).
