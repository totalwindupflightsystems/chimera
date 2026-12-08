#!/usr/bin/env bash
# Capture listing honesty + exact rc for the broken presets WITHOUT piping the
# product's own exit code away (rc comes from the command, not from a filter).
set -u
D=/home/kara/.hermes/cache/scratch/dogfood-chimera-v2-041650/fresh-user
cd "$D" || exit 99
C=/home/kara/.local/bin/chimera

"$C" formations >formations.out 2>formations.err
echo "formations.rc=$?"
grep -c 'speed\|quick-panel' formations.out
sed -n '1,6p' formations.out

"$C" -f quick-panel "hi" >qp.out 2>qp.err
echo "quick-panel.rc=$?"
tail -1 qp.err

"$C" -f speed --stage-models '{"worker_1":"zai-coding-plan/glm-5.2","worker_2":"zai-coding-plan/glm-5.2","aggregator":"zai-coding-plan/glm-5.2"}' "hi" >fulloverride.out 2>fulloverride.err
echo "full-override.rc=$?"
tail -1 fulloverride.err
