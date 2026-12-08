"""Consumer probe 2 — what a real integrator needs from the library:
(a) correct trace fields (tokens/cost) after one call,
(b) behaviour when EVERY provider is down: exception or silent placeholder?
"""
import asyncio
import json
import sys

from chimera import Engine, LiteLLMGateway, load_config

OUT = sys.argv[1] if len(sys.argv) > 1 else "trace.json"


def dump(result, path):
    payload = json.loads(result.model_dump_json())
    with open(path, "w") as fh:
        json.dump(payload, fh, indent=1)
    stages = payload["trace"]["stages"]
    print("total_cost", payload["trace"]["total_cost"], "total_tokens", payload["trace"]["total_tokens"],
          "duration_ms", payload["trace"]["total_duration_ms"])
    for s in stages:
        print(" stage", s["stage_id"], s["kind"], "tokens_in", s["tokens_input"], "tokens_out", s["tokens_output"],
              "cost", s["cost"], "latency_ms", s["latency_ms"], "provider", s["provider"], "wire", s["wire_model"])


def main():
    cfg = load_config()
    engine = Engine(cfg, LiteLLMGateway(cfg))
    res = asyncio.run(engine.deliberate("What is 2+2? Answer with the number only.", formation="simple"))
    dump(res, OUT)
    print("answer_degraded", res.answer_degraded, "answer_error", getattr(res, "answer_error", None))
    print("worker_outputs keys", list(res.worker_outputs) if res.worker_outputs else res.worker_outputs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
