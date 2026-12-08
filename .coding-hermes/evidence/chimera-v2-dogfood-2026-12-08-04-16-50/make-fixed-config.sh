#!/usr/bin/env bash
# Build a fixed copy of the shipped template: replace the model absent from the
# catalog (openrouter/qwen/qwen3-coder) with a catalog model, so the speed
# formation can load. This is the recovery a fresh user must discover; the tool
# itself offers no repair path.
set -u
SRC=/home/kara/.hermes/cache/scratch/dogfood-chimera-v2-041650/fresh-user/chimera.yaml
DST=/home/kara/.hermes/cache/scratch/dogfood-chimera-v2-041650/workspeed/chimera-fixed.yaml
mkdir -p "$(dirname "$DST")"
sed 's#openrouter/qwen/qwen3-coder#zai-coding-plan/glm-5.2#g' "$SRC" > "$DST"
grep -n 'openrouter/qwen\|worker_models' -A3 "$DST" | sed -n '1,20p'
