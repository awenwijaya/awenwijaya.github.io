#!/usr/bin/env bash
# Rebuild the 3D world from the Python sources: model -> bake light -> export -> compress.
# Usage: npm run world              everything
#        npm run world -- asgard    just one realm
#        npm run world -- wild      mountains, surfaces and twigs shared by all realms
set -euo pipefail
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)}"
ARGS=("$@")
[ ${#ARGS[@]} -eq 0 ] && ARGS=(--samples 160)
"$BLENDER" -b --factory-startup -P blender/build.py -- "${ARGS[@]}" | grep -E '^##|Error|Traceback' || true
node scripts/pack.mjs
