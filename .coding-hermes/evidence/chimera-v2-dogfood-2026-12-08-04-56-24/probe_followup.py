"""Focused follow-up: idempotency body-mismatch detail + format-negotiation visibility."""
import json
import os
import time

import httpx
from openai import OpenAI, APIStatusError

BASE = os.environ["BASE"]
ROOT = BASE.rsplit("/v1", 1)[0]
client = OpenAI(base_url=BASE, api_key="not-needed", timeout=240, max_retries=0)


def emit(**kw):
    print(json.dumps(kw, default=str), flush=True)


# --- B1: chat idempotency, same key, DIFFERENT body: what does the client get?
KEY = "dogfood-0456-key-B1"
first = client.chat.completions.with_raw_response.create(
    model="simple",
    messages=[{"role": "user", "content": "Name the capital of France. One word."}],
    extra_body={"idempotency_key": KEY},
)
b1 = first.parse().model_dump()
emit(arm="B1-first", status=first.status_code, id=b1.get("id"),
     content=(b1["choices"][0]["message"]["content"] or "")[:120])

t0 = time.perf_counter()
second = client.chat.completions.with_raw_response.create(
    model="simple",
    messages=[{"role": "user", "content": "Name the capital of Japan. One word."}],
    extra_body={"idempotency_key": KEY},
)
ms = round((time.perf_counter() - t0) * 1000, 1)
b2 = second.parse().model_dump()
emit(arm="B1-mismatch", ms=ms, status=second.status_code,
     replay_header=second.headers.get("x-idempotent-replay"),
     body_match_header=second.headers.get("x-idempotent-body-match"),
     same_id_as_first=(b2.get("id") == b1.get("id")),
     content=(b2["choices"][0]["message"]["content"] or "")[:120],
     answered_japan=("japan" in (b2["choices"][0]["message"]["content"] or "").lower()
                     or "tokyo" in (b2["choices"][0]["message"]["content"] or "").lower()))

# --- B2: /v1/deliberate control — same key, different body must be 409
KEY2 = "dogfood-0456-key-B2"
r = httpx.post(ROOT + "/v1/deliberate", timeout=240,
               json={"prompt": "Name the capital of France. One word.", "formation": "simple",
                     "idempotency_key": KEY2})
emit(arm="B2-delib-first", status=r.status_code, id=(r.json() or {}).get("request_id"))
r = httpx.post(ROOT + "/v1/deliberate", timeout=240,
               json={"prompt": "Name the capital of Japan. One word.", "formation": "simple",
                     "idempotency_key": KEY2})
emit(arm="B2-delib-mismatch", status=r.status_code,
     body_match_header=r.headers.get("x-idempotent-body-match"),
     body=(r.text or "")[:200])

# --- B3: format negotiation on the chat surface, full body keys
CANARY = "cf-negotiation-check-B3"
schema = {"type": "object",
          "properties": {"severity": {"type": "string", "enum": ["P0", "P1", "P2"]},
                         "canary": {"const": CANARY}},
          "required": ["severity", "canary"]}
t0 = time.perf_counter()
resp = client.chat.completions.create(
    model="simple",
    messages=[{"role": "user", "content": "Classify this incident: a deploy emptied the user table."}],
    response_format={"type": "json_schema",
                     "json_schema": {"name": "incident", "strict": True, "schema": schema}},
)
ms = round((time.perf_counter() - t0) * 1000, 1)
b = resp.model_dump()
content = b["choices"][0]["message"]["content"] or ""
emit(arm="B3-format", ms=ms, top_keys=sorted(b.keys()),
     format_negotiation=b.get("chimera_format_negotiation", "<<ABSENT>>"),
     worker_failures=("present" if b.get("chimera_worker_failures") else "<<ABSENT/none>>"),
     finish_reason=b["choices"][0].get("finish_reason"),
     content_head=content[:200])

# --- B4: same, but force a schema-CAPABLE provider (zai) as the aggregator + workers
try:
    t0 = time.perf_counter()
    resp = client.chat.completions.create(
        model="simple",
        messages=[{"role": "user", "content": "Classify this incident: a deploy emptied the user table."}],
        response_format={"type": "json_schema",
                         "json_schema": {"name": "incident", "strict": True, "schema": schema}},
        extra_body={"worker_model": "zai-coding-plan/glm-5.2",
                    "aggregator_model": "zai-coding-plan/glm-5.2",
                    "allowed_models": ["zai-coding-plan/glm-5.2"]},
    )
    ms = round((time.perf_counter() - t0) * 1000, 1)
    b = resp.model_dump()
    content = b["choices"][0]["message"]["content"] or ""
    try:
        parsed = json.loads(content)
    except Exception:
        parsed = "<<NOT JSON>>"
    emit(arm="B4-format-capable", ms=ms,
         format_negotiation=b.get("chimera_format_negotiation", "<<ABSENT>>"),
         canary_present=(isinstance(parsed, dict) and parsed.get("canary") == CANARY),
         finish_reason=b["choices"][0].get("finish_reason"),
         content_head=content[:200])
except APIStatusError as exc:
    emit(arm="B4-format-capable", ok=False, err=type(exc).__name__,
         status=exc.status_code, body=exc.response.text[:300])
except Exception as exc:
    emit(arm="B4-format-capable", ok=False, err=type(exc).__name__, detail=str(exc)[:300])
