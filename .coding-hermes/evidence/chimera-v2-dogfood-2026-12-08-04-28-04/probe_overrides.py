"""Does the library honour per-call overrides an integrator needs?
timeout_total_s and max_tokens are the two that matter in an app.
"""
import asyncio
import json
import time

from chimera import Engine, LiteLLMGateway, load_config
from chimera.config import DeliberationOverrides

cfg = load_config()
engine = Engine(cfg, LiteLLMGateway(cfg))


async def run(label, **kw):
    t0 = time.perf_counter()
    try:
        res = await engine.deliberate("Write a 300-word explanation of TCP congestion control.", formation="simple", **kw)
        wall = time.perf_counter() - t0
        payload = json.loads(res.model_dump_json())
        completions = [s["tokens_output"] for s in payload["trace"]["stages"]]
        print(json.dumps({"label": label, "outcome": "returned", "wall_s": round(wall, 2),
                          "tokens_output_per_stage": completions,
                          "total_tokens": payload["trace"]["total_tokens"],
                          "answer_degraded": res.answer_degraded,
                          "answer_chars": len(res.answer)}))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"label": label, "outcome": type(exc).__name__, "wall_s": round(time.perf_counter() - t0, 2),
                          "detail": str(exc)[:200]}))


async def main():
    await run("baseline")
    await run("max_tokens=40", overrides=DeliberationOverrides(max_tokens=40))
    await run("timeout_total_s=2", overrides=DeliberationOverrides(timeout_total_s=2))


asyncio.run(main())
