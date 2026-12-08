# Chimera MCP dogfood — 2026-12-07

Tick: chimera-v2-dogfood-2026-12-07-22-57-39. Product source tested: f708e921182e54e712a9b6f9720488e33e3dc74f; existing editable venv, MCP SDK 1.30.0. The checkout had unrelated uncommitted changes to dependency metadata; this was not a clean install. The MCP subprocess used the local configuration and existing credentials, including the configured Hermes dotenv fallback; it also wrote to its normal shared quota-block state. This is not an isolated fresh-user test.

## Promise and result

Chimera promises an agent can use `chimera-mcp` over stdio to list formations and models and run a multi-model deliberation. Two raw JSON-RPC `chimera_deliberate` calls with the `speed` formation returned answers and trace payloads: first call 33.945 s, second 39.685 s. A third call took 44.402 s, of which its trace reports 44.399 s. These are provider-dependent single samples, not a benchmark distribution; the first call is cold to the server process, not a cold OS or caches. No performance finding is justified on this evidence.

The official MCP SDK 1.30.0 client initialized, listed three tools, called `chimera_formations`, and received `isError=true` for an unknown tool and missing required prompt. It did not run the real deliberation; that was the raw client. Raw `ping` returned an empty result, initialized and cancelled notifications received no reply within three seconds, and closing stdin exited 0. A batch array produced an internal-error notification; conformance impact remains unverified because no SDK reproduction or specification-based adjudication was completed. `resources/list` returned an empty list, not an unknown-method error.

The live REST twin returned HTTP 200 in 10.942 s with a usable answer; its trace reported 10.903 s and one worker failure due to provider insufficient balance. This verifies only that response, not general reliability. The server reported commit f708e92 at initial measurement; the checkout and remote advanced during the run.

## Fresh install — not verified

The authorized `bunker-qa.sh launch` attempt was blocked before execution by the gateway lifecycle guard: scan budget exhausted at remote reads depth 1. `bunker status --all` showed bunker-mvp online; the refusal is not evidence of a host or product failure. No agent was launched by the blocked command. `SKIPPED-INSTALL-CHIMERA-V2-22` was added to the working-tree board and validated, but had not been confirmed committed or published when this report was written.

## Reproduction and limits

The documented entrypoint is `chimera-mcp` with a configured `chimera.yaml`. An integrator initializes the MCP stdio session, sends `notifications/initialized`, calls `tools/list`, then calls `chimera_deliberate` with `prompt` and optionally `formation`. Check the tool result's `isError` and inspect its trace and worker failures; an HTTP 200 or an answer alone does not establish every worker succeeded. Do not copy local credentials or response traces into public artifacts. The raw transcripts and probe scripts for this run are in ephemeral scratch, not committed evidence; they may be pruned.
