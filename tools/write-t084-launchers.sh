#!/usr/bin/env bash
set -euo pipefail
OUTPUT_DIR="${1:?Usage: write-t084-launchers.sh OUTPUT_DIR}"
mkdir -p "$OUTPUT_DIR"
for MODE in review game; do
  if [[ "$MODE" == review ]]; then TITLE='Review'; else TITLE='Play'; fi
  LAUNCHER="$OUTPUT_DIR/$TITLE Hover Scout.command"
  cat > "$LAUNCHER" <<'LAUNCH'
#!/bin/bash
set -euo pipefail
T084_BUILD_DIR="$(cd "$(dirname "$0")" && pwd -P)"
LAUNCH
  printf 'exec open -n -a "${T084_BUILD_DIR}/LEGO Space RTS.app" --args --log-file "${T084_BUILD_DIR}/T084-%s.log" -- --t084-%s\n' "$MODE" "$MODE" >> "$LAUNCHER"
  chmod +x "$LAUNCHER"
done
cat > "$OUTPUT_DIR/Review T084 Batch.command" <<'LAUNCH'
#!/bin/bash
set -euo pipefail
T084_BUILD_DIR="$(cd "$(dirname "$0")" && pwd -P)"
exec open -n -a "${T084_BUILD_DIR}/LEGO Space RTS.app" --args --log-file "${T084_BUILD_DIR}/T084-batch-review.log" -- --t084-batch-review
LAUNCH
chmod +x "$OUTPUT_DIR/Review T084 Batch.command"
