"""Pin the timeout_total_s semantics: is the 'total' budget per request or per stage?"""
import asyncio
import json
import time

from chimera import Engine, LiteLLMGateway, load_config
from chimera.config import DeliberationOverrides

cfg = load_config()
engine = Engine(cfg, LiteLLMGateway(cfg))

PROMPT = "Write a 300-word explanation of TCP congestion control."


async def run(budget):
    t0 = time.perf_counter()
    res = await engine.deliberate(PROMPT, formation="simple", overrides=DeliberationOverrides(timeout_total_s=budget))
    wall = time.perf_counter() - t0
    p = json.loads(res.model_dump_json())
    print(json.dumps({
        "budget_s": budget,
        "wall_s": round(wall, 2),
        "trace_duration_ms": p["trace"]["total_duration_ms"],
        "stage_latency_ms": {s["stage_id"]: s["latency_ms"] for s in p["trace"]["stages"]},
        "degraded": res.answer_degraded,
        "degraded_reasons": p["trace"]["degraded_reasons"],
        "answer": res.answer[:120],
    }))


async def main():
    for budget in (1, 2, 3):
        await run(budget)


asyncio.run(main())
