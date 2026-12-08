"""A real consumer: an integrator's code-review helper built on the chimera library.

Uses only the public API documented in README/INTEGRATION (load_config, Engine,
LiteLLMGateway, deliberate) plus the library-only `output_schema` keyword that
appears in the Engine.deliberate signature.

Prints structured evidence: per-call wall time, result fields, trace fields.
"""
import asyncio
import dataclasses
import json
import sys
import time

from chimera import Engine, LiteLLMGateway, load_config

SNIPPET = '''def apply_discount(price, pct):
    # pct is "10%" or 10
    if pct.endswith("%"):
        pct = pct[:-1]
    return price - price * float(pct) / 100
'''

PROMPT = (
    "Review this Python function for bugs. Reply with JSON only:\n"
    '{"verdict": "ok"|"buggy", "issues": [{"line": int, "problem": str}]}\n\n'
    + SNIPPET
)

SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["ok", "buggy"]},
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"line": {"type": "integer"}, "problem": {"type": "string"}},
                "required": ["line", "problem"],
            },
        },
    },
    "required": ["verdict", "issues"],
}


def fields_of(obj):
    if dataclasses.is_dataclass(obj):
        return [f.name for f in dataclasses.fields(obj)]
    mf = getattr(type(obj), "model_fields", None)  # pydantic v2
    if mf:
        return list(mf)
    return None


def describe(obj, depth=0):
    if dataclasses.is_dataclass(obj):
        return {f.name: describe(getattr(obj, f.name), depth + 1) for f in dataclasses.fields(obj)}
    names = fields_of(obj)
    if names:
        return {n: describe(getattr(obj, n, None), depth + 1) for n in names}
    if isinstance(obj, dict):
        return {k: describe(v, depth + 1) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [describe(v, depth + 1) for v in obj[:3]]
    if isinstance(obj, str):
        return obj[:200]
    return obj


def call(engine, label, **kw):
    t0 = time.perf_counter()
    result = asyncio.run(engine.deliberate(PROMPT, formation="simple", **kw))
    wall = time.perf_counter() - t0
    trace = getattr(result, "trace", None)
    print(f"== {label}: wall={wall:.2f}s")
    print("   result fields:", fields_of(result) or type(result))
    if trace is not None:
        tf = fields_of(trace) or type(trace)
        print("   trace fields:", tf)
        for k in ("request_id", "formation", "cost_usd", "total_cost_usd", "usage", "latency_ms", "degraded", "answer_degraded", "degraded_reasons"):
            if hasattr(trace, k):
                print(f"   trace.{k} = {describe(getattr(trace, k))!r}"[:400])
        stages = getattr(trace, "stages", None)
        if stages:
            for s in stages:
                print("   stage:", describe({k: getattr(s, k, None) for k in ("stage_id", "kind", "model", "latency_ms", "prompt_tokens", "completion_tokens", "cost_usd", "status")}))
    print("   answer[:180]:", result.answer[:180].replace("\n", " "))
    try:
        json.loads(result.answer)
        print("   structured-output: answer parses as JSON")
    except Exception as exc:
        print("   structured-output: answer NOT JSON:", exc)
    return result, wall


def main():
    cfg = load_config()
    t_engine = time.perf_counter()
    engine = Engine(cfg, LiteLLMGateway(cfg))
    print(f"engine_construct={time.perf_counter() - t_engine:.2f}s")

    r1, w1 = call(engine, "call1 warmup (plain)")
    r2, w2 = call(engine, "call2 (plain)")
    r3, w3 = call(engine, "call3 (output_schema)", output_schema=SCHEMA)

    # concurrency: one Engine, two simultaneous calls
    async def both():
        t0 = time.perf_counter()
        rs = await asyncio.gather(
            engine.deliberate("Name one benefit of unit tests.", formation="simple"),
            engine.deliberate("Name one risk of unit tests.", formation="simple"),
        )
        return time.perf_counter() - t0, rs

    try:
        wall, rs = asyncio.run(both())
        print(f"== concurrent pair: wall={wall:.2f}s answers={[r.answer[:40].replace(chr(10),' ') for r in rs]}")
    except Exception as exc:
        print(f"== concurrent pair FAILED: {type(exc).__name__}: {exc}"[:300])

    # bounded call: an integrator's only way to cap latency is asyncio.wait_for
    async def bounded():
        t0 = time.perf_counter()
        try:
            await asyncio.wait_for(engine.deliberate("Say OK.", formation="simple"), timeout=1.0)
            return "completed-within-1s", time.perf_counter() - t0
        except asyncio.TimeoutError:
            return "TimeoutError raised", time.perf_counter() - t0

    outcome, wt = asyncio.run(bounded())
    print(f"== bounded(1s): {outcome} after {wt:.2f}s")

    # does anything still bill after cancellation? wait and re-check quota state is out of scope;
    # instead confirm the engine is still usable
    r4, w4 = call(engine, "call4 after cancellation")
    print("SUMMARY", json.dumps({"walls": [round(w1, 2), round(w2, 2), round(w3, 2), round(w4, 2)]}))


if __name__ == "__main__":
    sys.exit(main())
