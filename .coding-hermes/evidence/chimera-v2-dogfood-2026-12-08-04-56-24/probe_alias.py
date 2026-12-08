"""D5: does `max_completion_tokens` really WIN over `max_tokens` (docs)?"""
import json
import os

from openai import OpenAI

client = OpenAI(base_url=os.environ["BASE"], api_key="not-needed", timeout=240, max_retries=0)


def run(**kw):
    resp = client.chat.completions.create(
        model="simple",
        messages=[{"role": "user", "content": "List ten prime numbers and explain each briefly."}],
        **kw)
    b = resp.model_dump()
    print(json.dumps({
        "kw": kw,
        "finish_reason": b["choices"][0].get("finish_reason"),
        "usage_completion": (b.get("usage") or {}).get("completion_tokens"),
        "degraded": b.get("chimera_degraded_reasons"),
        "content_len": len(b["choices"][0]["message"]["content"] or ""),
        "content": (b["choices"][0]["message"]["content"] or "")[:80],
    }, default=str), flush=True)


run(max_tokens=200, max_completion_tokens=5)   # alias should win -> tiny cap
run(max_tokens=8)                              # control: max_tokens alone
