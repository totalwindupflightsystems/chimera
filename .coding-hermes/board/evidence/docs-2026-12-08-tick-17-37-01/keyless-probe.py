import asyncio
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

for key in ("OPENAI_API_KEY", "OPENAI_KEY"):
    os.environ.pop(key, None)

from chimera.config import ChimeraConfig, Defaults, ModelEntry, Provider, provider_api_key_env
from chimera.gateway import LiteLLMGateway

requests_seen = []

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(size) or b"{}")
        requests_seen.append({"path": self.path, "authorization": self.headers.get("Authorization"), "model": body.get("model")})
        payload = json.dumps({
            "id": "chatcmpl-doc-audit",
            "object": "chat.completion",
            "created": 1,
            "model": body.get("model"),
            "choices": [{"index": 0, "message": {"role": "assistant", "content": "LOCAL-OK"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 2, "completion_tokens": 1, "total_tokens": 3},
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()

try:
    base = f"http://127.0.0.1:{server.server_port}/v1"
    cfg = ChimeraConfig(
        defaults=Defaults(dispatcher="localdoc/fixture", default_worker="localdoc/fixture", default_aggregator="localdoc/fixture"),
        providers={"localdoc": Provider(base_url=base)},
        models={"localdoc/fixture": ModelEntry(categories={}, cost_tier="budget", provider="localdoc")},
    )
    print("provider_api_key_env=", provider_api_key_env(cfg, "localdoc"))

    async def arm(key):
        cfg.api_keys["localdoc"] = key
        before = len(requests_seen)
        try:
            response = await LiteLLMGateway(cfg).complete("localdoc/fixture", [{"role": "user", "content": "ping"}], max_tokens=4)
            outcome = {"text": response.text, "finish_reason": response.finish_reason, "is_empty": response.is_empty}
        except Exception as exc:
            outcome = {"exception_type": type(exc).__name__, "exception": str(exc).splitlines()[0]}
        print(json.dumps({"arm": key or "no-key", "requests_delta": len(requests_seen) - before, "outcome": outcome}, sort_keys=True))

    asyncio.run(arm(None))
    asyncio.run(arm("local-placeholder"))
    print("requests_seen=", json.dumps(requests_seen, sort_keys=True))
finally:
    server.shutdown()
    server.server_close()
