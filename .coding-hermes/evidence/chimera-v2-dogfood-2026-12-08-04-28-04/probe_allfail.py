"""Negative control: what does a library integrator see when EVERY provider is down?

Uses dead.yaml (single provider pointed at a closed port). No credentials are read
or written; nothing billable can run.
"""
import asyncio
import json
import sys

from chimera import Engine, LiteLLMGateway, load_config

cfg = load_config("dead.yaml")
engine = Engine(cfg, LiteLLMGateway(cfg))
try:
    res = asyncio.run(engine.deliberate("What is 2+2?", formation="simple"))
except Exception as exc:  # noqa: BLE001 - this is the question under test
    print("RAISED", type(exc).__name__, str(exc)[:300])
    sys.exit(3)

payload = json.loads(res.model_dump_json())
print("RETURNED-NORMALLY")
print("answer repr:", repr(res.answer)[:300])
print("answer_degraded:", res.answer_degraded)
print("answer_error:", repr(getattr(res, "answer_error", None))[:300])
print("trace.degraded_reasons:", payload["trace"]["degraded_reasons"])
print("trace.worker_failures:", json.dumps(payload["trace"].get("worker_failures"))[:300])
print("trace.total_cost:", payload["trace"]["total_cost"], "total_tokens:", payload["trace"]["total_tokens"])
