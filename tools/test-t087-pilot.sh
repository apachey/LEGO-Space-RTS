#!/usr/bin/env bash
set -euo pipefail
T087_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
source "${T087_SCRIPT_DIR}/lib/common.sh"
T087_ROOT="$(repo_root)"
T087_GODOT="${1:-$(discover_godot)}"
T087_OUT="${T087_ROOT}/Artifacts/T087-4910-Pilot"
mkdir -p "${T087_OUT}"
for T087_ZOOM in 24 44 72; do
  T087_ARGS=(--automated-smoke-immediate-exit --t087-review --t087-smoke --t087-zoom "${T087_ZOOM}")
  if [[ "${T087_ZOOM}" != 72 ]]; then T087_ARGS+=(--t087-moving); fi
  if [[ "${T087_ZOOM}" == 44 ]]; then T087_ARGS+=(--t087-lamps-on); fi
  T087_LOG="${T087_OUT}/runtime-${T087_ZOOM}.log"
  T087_ENGINE_ARGS=(--headless --disable-crash-handler --log-file "${T087_OUT}/engine-${T087_ZOOM}.log" --quit-after 1000)
  if (( $# == 0 )); then T087_ENGINE_ARGS+=(--path "${T087_ROOT}/GodotClient"); fi
  "${T087_GODOT}" "${T087_ENGINE_ARGS[@]}" -- \
    "${T087_ARGS[@]}" > "${T087_LOG}" 2>&1
  if rg -q 'ERROR:|Exception|SHADER ERROR' "${T087_LOG}" || \
    ! rg -q 'T087 CONTRACT: PASS' "${T087_LOG}" || ! rg -q 'T087 RUNTIME: PASS' "${T087_LOG}"; then
    cat "${T087_LOG}"; exit 1
  fi
  rg 'T087 (CONTRACT|RUNTIME): PASS' "${T087_LOG}"
done
