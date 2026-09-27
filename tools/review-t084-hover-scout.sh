#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
source "${SCRIPT_DIR}/lib/common.sh"
ROOT="$(repo_root)"; setup_dotnet_environment
GODOT="$(discover_godot)"
MODE="${1:-review}"; shift || true
case "${MODE}" in
  review) SCENE="res://Scenes/T084HoverScoutReview.tscn" ;;
  game) SCENE="res://Scenes/T084HoverScoutGame.tscn" ;;
  *) printf 'Usage: %s [review|game] [Godot user arguments]\n' "$0" >&2; exit 2 ;;
esac
dotnet build "${ROOT}/GodotClient/LEGO.SpaceRTS.Godot.csproj" --no-restore --disable-build-servers -m:1
exec "${GODOT}" --disable-crash-handler --path "${ROOT}/GodotClient" "${SCENE}" -- "$@"
