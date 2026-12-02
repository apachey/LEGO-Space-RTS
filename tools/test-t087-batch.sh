#!/usr/bin/env bash
set -euo pipefail
T087_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
source "${T087_SCRIPT_DIR}/lib/common.sh"
T087_ROOT="$(repo_root)"
T087_GODOT="${1:-$(discover_godot)}"
T087_OUT="${T087_ROOT}/Artifacts/T087-7302-Walk-2026-10-12"
T087_KIND=source
if (( $# > 0 )); then T087_KIND=export; fi
mkdir -p "${T087_OUT}"
for T087_ZOOM in 24 44 72; do
  T087_LOG="${T087_OUT}/runtime-${T087_KIND}-${T087_ZOOM}.log"
  T087_ENGINE_ARGS=(--fixed-fps 60 --headless --disable-crash-handler --log-file "${T087_OUT}/engine-${T087_KIND}-${T087_ZOOM}.log" --quit-after 12000)
  if (( $# == 0 )); then T087_ENGINE_ARGS+=(--path "${T087_ROOT}/GodotClient"); fi
  "${T087_GODOT}" "${T087_ENGINE_ARGS[@]}" -- --automated-smoke-immediate-exit --t087-batch-review --t087-regression-all --t087-smoke --t087-moving --t087-journal-test --t087-zoom "${T087_ZOOM}" > "${T087_LOG}" 2>&1
  if rg -q 'ERROR:|Exception|SHADER ERROR|ISOLATED FAILURE|RUNTIME: FAIL' "${T087_LOG}" || \
    [[ "$(rg -c 'T087 BATCH CONTRACT: PASS' "${T087_LOG}")" != 13 ]] || \
    [[ "$(rg -c 'T087 BATCH RUNTIME: PASS' "${T087_LOG}")" != 13 ]] || \
    [[ "$(rg -c 'T087 BATCH GAMEPLAY: PASS' "${T087_LOG}")" != 13 ]] || \
    ! rg -q 'T087 JOURNAL: PASS' "${T087_LOG}" || \
    ! rg -q 'T087 BATCH COMPLETE: ready=13/13 failures=$' "${T087_LOG}"; then cat "${T087_LOG}"; exit 1; fi
  rg 'T087 BATCH COMPLETE:' "${T087_LOG}"
done

printf 'PASS: 13 ready models at24/44/72;7302 actual mesh/contact/transition checks included.\n'
