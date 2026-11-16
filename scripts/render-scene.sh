#!/usr/bin/env bash
# Uso: scripts/render-scene.sh <cena.py> <saida.png> [argumentos da cena...]
set -euo pipefail
scene="$1"; shift
MCM_ROOT="$(pwd)" "${MCM_BLENDER:-blender}" -b --factory-startup -P "scripts/blender/scenes/${scene}.py" -- "$@" 2>&1 | grep -E "RENDER_OK|Error|Traceback|line [0-9]+|Fra:1 .*Sample 1/|Time:" | tail -20
