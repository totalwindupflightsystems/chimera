"""C-arm: does the format-REMOVAL marker actually reach the client?

Forces the answer stage onto a FormatCapability.NONE provider (openrouter), which
docs/OPENAI_API.md says must surface `chimera_format_negotiation:
{"requested": "json_schema", "served": null}`.
"""
import json
import os
import time

from openai import OpenAI

BASE = os.environ["BASE"]
client = OpenAI(base_url=BASE, api_key="not-needed", timeout=240, max_retries=0)

CANARY = "cf-negotiation-check-C1"
schema = {"type": "object",
          "properties": {"severity": {"type": "string", "enum": ["P0", "P1", "P2"]},
                         "canary": {"const": CANARY}},
          "required": ["severity", "canary"]}


def emit(**kw):
    print(json.dumps(kw, default=str), flush=True)


t0 = time.perf_counter()
resp = client.chat.completions.create(
    model="simple",
    messages=[{"role": "user", "content": "Classify this incident: a deploy emptied the user table."}],
    response_format={"type": "json_schema",
                     "json_schema": {"name": "incident", "strict": True, "schema": schema}},
    extra_body={"worker_model": "openrouter/qwen/qwen3-coder",
                "aggregator_model": "openrouter/qwen/qwen3-coder"},
)
ms = round((time.perf_counter() - t0) * 1000, 1)
b = resp.model_dump()
content = b["choices"][0]["message"]["content"] or ""
try:
    parsed = json.loads(content)
except Exception:
    parsed = "<<NOT JSON>>"
emit(arm="C1-format-removed", ms=ms, top_keys=sorted(b.keys()),
     format_negotiation=b.get("chimera_format_negotiation", "<<ABSENT>>"),
     canary_present=(isinstance(parsed, dict) and parsed.get("canary") == CANARY),
     finish_reason=b["choices"][0].get("finish_reason"),
     content_len=len(content), content_head=content[:200])
