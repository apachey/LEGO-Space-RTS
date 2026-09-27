#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
source "${SCRIPT_DIR}/lib/common.sh"
ROOT="$(repo_root)"; BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
STABLE="unit.rock_raiders.hover_scout"
"${BLENDER}" --background --python "${ROOT}/tools/blender/generate_t084_hover_scout.py" -- \
  "${ROOT}/GodotClient/Assets/M85/${STABLE}/${STABLE}.glb" "${ROOT}/ArtSource/M85/${STABLE}/${STABLE}.blend"
python3 "${ROOT}/tools/Validation/validate_t084_hover_scout.py"
