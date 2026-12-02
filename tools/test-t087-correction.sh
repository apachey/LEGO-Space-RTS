#!/usr/bin/env bash
set -euo pipefail
T087_CORRECTION_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
source "${T087_CORRECTION_SCRIPT_DIR}/lib/common.sh"
T087_CORRECTION_ROOT="$(repo_root)"
T087_CORRECTION_GODOT="${1:-$(discover_godot)}"
T087_CORRECTION_KIND=source
if (( $# > 0 )); then T087_CORRECTION_KIND=export; fi
T087_CORRECTION_OUT="${T087_CORRECTION_ROOT}/Artifacts/T087-Correction-2026-10-11"
for T087_CORRECTION_ZOOM in 24 44 72; do
  T087_CORRECTION_LOG="${T087_CORRECTION_OUT}/runtime-${T087_CORRECTION_KIND}-${T087_CORRECTION_ZOOM}.log"
  T087_CORRECTION_ARGS=(--fixed-fps 60 --headless --disable-crash-handler --log-file "${T087_CORRECTION_OUT}/engine-${T087_CORRECTION_KIND}-${T087_CORRECTION_ZOOM}.log" --quit-after 12000)
  if (( $# == 0 )); then T087_CORRECTION_ARGS+=(--path "${T087_CORRECTION_ROOT}/GodotClient"); fi
  "${T087_CORRECTION_GODOT}" "${T087_CORRECTION_ARGS[@]}" -- --automated-smoke-immediate-exit --t087-batch-review --t087-smoke --t087-moving --t087-journal-test --t087-zoom "${T087_CORRECTION_ZOOM}" > "${T087_CORRECTION_LOG}" 2>&1
  if rg -q 'ERROR:|Exception|SHADER ERROR|ISOLATED FAILURE|RUNTIME: FAIL' "${T087_CORRECTION_LOG}" || \
    [[ "$(rg -c 'T087 BATCH CONTRACT: PASS' "${T087_CORRECTION_LOG}")" != 12 ]] || \
    [[ "$(rg -c 'T087 BATCH GAMEPLAY: PASS' "${T087_CORRECTION_LOG}")" != 12 ]] || \
    [[ "$(rg -c 'T087 BATCH RUNTIME: PASS' "${T087_CORRECTION_LOG}")" != 12 ]] || \
    ! rg -q 'T087 JOURNAL: PASS' "${T087_CORRECTION_LOG}" || \
    ! rg -q 'T087 BATCH COMPLETE: ready=12/12 failures=$' "${T087_CORRECTION_LOG}" || \
    rg -q 'CONTRACT: PASS unit=7302|RUNTIME: PASS unit=7302' "${T087_CORRECTION_LOG}"; then cat "${T087_CORRECTION_LOG}";exit 1;fi
  rg 'T087 BATCH COMPLETE:' "${T087_CORRECTION_LOG}"
done
# Preserve the7302 source-axis gate. This separate diagnostic must fail readiness,
# after verifying real mesh bindings at all LODs and keeping every leg static.
T087_CORRECTION_BLOCK="${T087_CORRECTION_OUT}/blocked7302-${T087_CORRECTION_KIND}.log"
set +e
"${T087_CORRECTION_GODOT}" "${T087_CORRECTION_ARGS[@]}" -- --automated-smoke-immediate-exit --t087-batch-review --t087-smoke --t087-unit 7302 > "${T087_CORRECTION_BLOCK}" 2>&1
T087_CORRECTION_STATUS=$?
set -e
if [[ "${T087_CORRECTION_STATUS}" != 2 ]] || ! rg -q 'T0877302 QUARANTINE: PASS' "${T087_CORRECTION_BLOCK}" || ! rg -q 'SOURCE_HINGE_AXIS_CONFLICT' "${T087_CORRECTION_BLOCK}";then cat "${T087_CORRECTION_BLOCK}";exit 1;fi
printf 'PASS: 12 ready models at24/44/72;7302 separately verified BLOCKED (actual exit2); no gate relaxed.\n'
