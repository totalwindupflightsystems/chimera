#!/usr/bin/env bash
# Preset sweep on the SHIPPED template (what a fresh user actually has):
# every preset the product advertises, one trivial prompt each, rc + wall + stderr.
set -u
D=/home/kara/.hermes/cache/scratch/dogfood-chimera-v2-041650/fresh-user
cd "$D" || exit 99
for f in debate audit; do
  /usr/bin/time -f 'WALL=%e rc=%x' timeout 180 /home/kara/.local/bin/chimera --quiet -f "$f" \
    "Name one HTTP status code for 'not found'. One short sentence." \
    >"sweep-$f.out" 2>"sweep-$f.err"
  echo "=== $f rc=$? outlen=$(wc -c < "sweep-$f.out")"
  grep -a 'WALL=' "sweep-$f.err"
  grep -a 'error\|Error' "sweep-$f.err" | head -3
done
