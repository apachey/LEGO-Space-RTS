#!/usr/bin/env bash
set -euo pipefail
T087_OUTPUT_DIR="${1:?Usage: write-t087-launcher.sh OUTPUT_DIR}"
mkdir -p "${T087_OUTPUT_DIR}"
cat > "${T087_OUTPUT_DIR}/Review T087 Hover Scout.command" <<'LAUNCH'
#!/bin/bash
set -euo pipefail
T087_BUILD_DIR="$(cd "$(dirname "$0")" && pwd -P)"
exec open -n -a "${T087_BUILD_DIR}/LEGO Space RTS.app" --args --log-file "${T087_BUILD_DIR}/T087-review.log" -- --t087-review
LAUNCH
chmod +x "${T087_OUTPUT_DIR}/Review T087 Hover Scout.command"
