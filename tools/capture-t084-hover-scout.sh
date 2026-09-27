#!/usr/bin/env bash
# Real rendered evidence; intentionally opens short-lived windows.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
source "${SCRIPT_DIR}/lib/common.sh"
ROOT="$(repo_root)"; setup_dotnet_environment
GODOT="$(discover_godot)"; OUT="${ROOT}/Artifacts/Screenshots/T084"; LOG="${ROOT}/Artifacts/Verification/T084"
mkdir -p "${OUT}" "${LOG}"
dotnet build "${ROOT}/GodotClient/LEGO.SpaceRTS.Godot.csproj" --no-restore --disable-build-servers -m:1
capture() {
  local name="$1"; local scene="$2"; shift 2
  if [[ -n "${T084_EXPORTED_BIN:-}" ]]; then
    local mode="--t084-review"
    if [[ "${scene}" == *Game.tscn ]]; then mode="--t084-game"; fi
    "${T084_EXPORTED_BIN}" --disable-crash-handler -- --t084-smoke --automated-smoke-immediate-exit \
      "${mode}" --capture-path "${OUT}/${name}.png" "$@" > "${LOG}/${name}.log" 2>&1
  else
    "${GODOT}" --disable-crash-handler --path "${ROOT}/GodotClient" "${scene}" -- \
      --t084-smoke --automated-smoke-immediate-exit --capture-path "${OUT}/${name}.png" "$@" > "${LOG}/${name}.log" 2>&1
  fi
  [[ -s "${OUT}/${name}.png" ]]
  if grep -qE 'SHADER ERROR|SCRIPT ERROR|ERROR:' "${LOG}/${name}.log"; then cat "${LOG}/${name}.log"; exit 1; fi
  grep -qE 'T084 (REVIEW|GAME): PASS' "${LOG}/${name}.log"
  printf 'PASS: %s\n' "${name}"
}
REVIEW="res://Scenes/T084HoverScoutReview.tscn"
for zoom in 24 44 72; do capture "${zoom}" "${REVIEW}" --t084-zoom "${zoom}"; done
capture alternate "${REVIEW}" --t084-zoom 24 --t084-yaw 36
capture detail "${REVIEW}" --t084-zoom 6
capture pivots "${REVIEW}" --t084-zoom 6 --t084-pivots
capture signal "${REVIEW}" --t084-zoom 6 --t084-signal
capture game "res://Scenes/T084HoverScoutGame.tscn"
capture cohort45 "${REVIEW}" --t084-zoom 24 --t084-45
