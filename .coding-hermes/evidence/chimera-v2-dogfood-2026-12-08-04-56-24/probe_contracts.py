"""D-arms: cheap documented-contract checks on the drop-in surface."""
import json
import os

import httpx
from openai import OpenAI, BadRequestError

BASE = os.environ["BASE"]
ROOT = BASE.rsplit("/v1", 1)[0]
client = OpenAI(base_url=BASE, api_key="not-needed", timeout=240, max_retries=0)


def emit(**kw):
    print(json.dumps(kw, default=str), flush=True)


# D1: max_completion_tokens (documented alias that "wins when both are sent")
try:
    resp = client.chat.completions.create(
        model="simple",
        messages=[{"role": "user", "content": "List ten prime numbers."}],
        max_tokens=200,
        max_completion_tokens=20,
    )
    b = resp.model_dump()
    emit(arm="D1-max-alias", finish_reason=b["choices"][0].get("finish_reason"),
         usage=b.get("usage"),
         degraded_reasons=b.get("chimera_degraded_reasons"),
         content_len=len(b["choices"][0]["message"]["content"] or ""))
except Exception as exc:
    emit(arm="D1-max-alias", ok=False, err=type(exc).__name__, detail=str(exc)[:200])

# D2: empty model string -> documented 422 with a detail ARRAY
r = httpx.post(ROOT + "/v1/chat/completions", timeout=30,
               json={"model": "", "messages": [{"role": "user", "content": "hi"}]})
emit(arm="D2-empty-model", status=r.status_code, body=r.text[:300])

# D3: no messages -> documented 422 detail[{loc:[body,messages],type:missing}]
r = httpx.post(ROOT + "/v1/chat/completions", timeout=30, json={})
emit(arm="D3-no-messages", status=r.status_code, body=r.text[:300])

# D4: queue-position header on a normal drop-in call
resp = client.chat.completions.with_raw_response.create(
    model="simple", messages=[{"role": "user", "content": "Say OK."}])
emit(arm="D4-queue-header", status=resp.status_code,
     queue_pos=resp.headers.get("x-chimera-queue-position"),
     replay=resp.headers.get("x-idempotent-replay"))
