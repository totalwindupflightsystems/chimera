"""Dogfood probe: the docs/OPENAI_API.md contract, driven by the OFFICIAL openai SDK.

A real integrator's path: one base_url swap, then trust the documented response
fields. Each ARM prints one JSON line so a later reader can grade it without the
transcript. Nothing here mutates the repo.
"""
import json
import os
import sys
import time

import httpx
from openai import OpenAI, NotFoundError, BadRequestError, APIStatusError

BASE = os.environ["BASE"]          # e.g. http://127.0.0.1:8801/v1
ROOT = BASE.rsplit("/v1", 1)[0]
out = []


def emit(**kw):
    out.append(kw)
    print(json.dumps(kw, default=str), flush=True)


def body_of(exc):
    try:
        return exc.response.json()
    except Exception:
        try:
            return exc.response.text[:400]
        except Exception:
            return None


client = OpenAI(base_url=BASE, api_key="not-needed", timeout=240, max_retries=0)

import openai as openai_mod
emit(arm="A0-sdk", openai_version=openai_mod.__version__)

# --- A1: health/live cold-start probe (server already up; this is the probe cost)
t0 = time.perf_counter()
r = httpx.get(ROOT + "/v1/health/live", timeout=10)
emit(arm="A1-live", ms=round((time.perf_counter() - t0) * 1000, 1), status=r.status_code,
     body=r.text[:200])

# --- A2: models.list() typed through the official SDK (ListModelsResponse)
try:
    t0 = time.perf_counter()
    page = client.models.list()
    ms = round((time.perf_counter() - t0) * 1000, 1)
    ids = [m.id for m in page.data]
    first = page.data[0]
    emit(arm="A2-models-list", ok=True, ms=ms, n=len(ids), first_id=first.id,
         first_owned_by=getattr(first, "owned_by", None),
         has_catalog_attr=hasattr(first, "catalog"),
         extra_keys=sorted((getattr(first, "model_extra", None) or {}).keys()))
except Exception as exc:
    emit(arm="A2-models-list", ok=False, err=type(exc).__name__, body=body_of(exc))

# --- A3: basic call, model="simple" (a formation name, per docs)
try:
    t0 = time.perf_counter()
    resp = client.chat.completions.create(
        model="simple",
        messages=[{"role": "user", "content": "In one sentence: what is a quorum?"}],
    )
    ms = round((time.perf_counter() - t0) * 1000, 1)
    b = resp.model_dump()
    emit(arm="A3-basic", ok=True, ms=ms, model=b.get("model"),
         finish_reason=b["choices"][0].get("finish_reason"),
         content_len=len(b["choices"][0]["message"]["content"] or ""),
         usage=b.get("usage"),
         degraded_reasons=repr(b.get("chimera_degraded_reasons", "<<ABSENT>>")),
         worker_failures=repr(b.get("chimera_worker_failures", "<<ABSENT>>")),
         format_negotiation=repr(b.get("chimera_format_negotiation", "<<ABSENT>>")),
         content_head=(b["choices"][0]["message"]["content"] or "")[:160])
except Exception as exc:
    emit(arm="A3-basic", ok=False, err=type(exc).__name__, body=body_of(exc))

# --- A4: max_tokens cap -> docs promise finish_reason "length" + degraded_reasons
try:
    t0 = time.perf_counter()
    resp = client.chat.completions.create(
        model="simple",
        messages=[{"role": "user", "content": "Write a 300-word essay on cache invalidation."}],
        max_tokens=40,
    )
    ms = round((time.perf_counter() - t0) * 1000, 1)
    b = resp.model_dump()
    emit(arm="A4-max-tokens", ok=True, ms=ms,
         finish_reason=b["choices"][0].get("finish_reason"),
         content_len=len(b["choices"][0]["message"]["content"] or ""),
         degraded_reasons=repr(b.get("chimera_degraded_reasons", "<<ABSENT>>")),
         worker_failures=repr(b.get("chimera_worker_failures", "<<ABSENT>>")),
         usage=b.get("usage"))
except Exception as exc:
    emit(arm="A4-max-tokens", ok=False, err=type(exc).__name__, body=body_of(exc))

# --- A5: response_format json_schema with a canary (the doc's own client recipe)
CANARY = "cf-negotiation-check-0456"
schema = {
    "type": "object",
    "properties": {
        "severity": {"type": "string", "enum": ["P0", "P1", "P2"]},
        "canary": {"const": CANARY},
        "reason": {"type": "string"},
    },
    "required": ["severity", "canary", "reason"],
}
try:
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
    try:
        parsed = json.loads(content)
    except Exception:
        parsed = "<<NOT JSON>>"
    emit(arm="A5-json-schema", ok=True, ms=ms, content_len=len(content),
         format_negotiation=repr(b.get("chimera_format_negotiation", "<<ABSENT>>")),
         canary_present=(isinstance(parsed, dict) and parsed.get("canary") == CANARY),
         parsed_head=str(parsed)[:240])
except Exception as exc:
    emit(arm="A5-json-schema", ok=False, err=type(exc).__name__, body=body_of(exc))

# --- A6: idempotency — same key/body replays; same key/DIFFERENT body -> 409
KEY = "dogfood-0456-key-1"
msg = [{"role": "user", "content": "Name three colors. One word each."}]
try:
    t0 = time.perf_counter()
    r1 = client.chat.completions.with_raw_response.create(
        model="simple", messages=msg, extra_body={"idempotency_key": KEY})
    ms1 = round((time.perf_counter() - t0) * 1000, 1)
    b1 = r1.parse().model_dump()
    t0 = time.perf_counter()
    r2 = client.chat.completions.with_raw_response.create(
        model="simple", messages=msg, extra_body={"idempotency_key": KEY})
    ms2 = round((time.perf_counter() - t0) * 1000, 1)
    b2 = r2.parse().model_dump()
    emit(arm="A6a-idempotent-replay", ok=True, ms_first=ms1, ms_replay=ms2,
         replay_header=r2.headers.get("x-idempotent-replay"),
         same_id=(b1.get("id") == b2.get("id")))
except Exception as exc:
    emit(arm="A6a-idempotent-replay", ok=False, err=type(exc).__name__, body=body_of(exc))

try:
    t0 = time.perf_counter()
    client.chat.completions.create(
        model="simple",
        messages=[{"role": "user", "content": "Name three animals. One word each."}],
        extra_body={"idempotency_key": KEY})
    emit(arm="A6b-idempotent-mismatch", ok=False, note="second body was ACCEPTED (expected 409)")
except APIStatusError as exc:
    emit(arm="A6b-idempotent-mismatch", ok=True, err=type(exc).__name__,
         status=exc.status_code,
         body_match_header=exc.response.headers.get("x-idempotent-body-match"),
         body=body_of(exc))
except Exception as exc:
    emit(arm="A6b-idempotent-mismatch", ok=False, err=type(exc).__name__, body=body_of(exc))

# --- A7: stream:true -> documented 400 stream_not_supported
try:
    client.chat.completions.create(
        model="simple", messages=msg, stream=True)
    emit(arm="A7-stream", ok=False, note="stream=True was ACCEPTED (docs promise 400)")
except BadRequestError as exc:
    emit(arm="A7-stream", ok=True, err=type(exc).__name__, status=exc.status_code,
         body=body_of(exc))
except Exception as exc:
    emit(arm="A7-stream", ok=False, err=type(exc).__name__, body=body_of(exc))

# --- A8: catalog id as top-level model -> documented 404 model_not_found
try:
    client.chat.completions.create(model="deepseek/deepseek-v4-flash",
                                   messages=[{"role": "user", "content": "hi"}])
    emit(arm="A8-model-not-formation", ok=False, note="catalog id ACCEPTED (docs promise 404)")
except NotFoundError as exc:
    emit(arm="A8-model-not-formation", ok=True, err=type(exc).__name__,
         status=exc.status_code, body=body_of(exc))
except Exception as exc:
    emit(arm="A8-model-not-formation", ok=False, err=type(exc).__name__, body=body_of(exc))

# --- A9: models.retrieve -> documented 404
try:
    client.models.retrieve("deepseek/deepseek-v4-flash")
    emit(arm="A9-models-retrieve", ok=False, note="retrieve returned a model (docs promise 404)")
except Exception as exc:
    emit(arm="A9-models-retrieve", ok=True, err=type(exc).__name__,
         status=getattr(exc, "status_code", None), body=body_of(exc))
