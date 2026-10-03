#!/usr/bin/env python3
"""Validate the private Hover Scout T081 Blender audit outputs."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "Artifacts/SourceModelAudit/4910"
REPORT = ARTIFACTS / "4910_Hover_Scout_T081.json"
BLEND = ARTIFACTS / "4910_Hover_Scout_T081.blend"
PREVIEW = ARTIFACTS / "4910_Hover_Scout_T081.png"


def fail(message: str) -> None:
    print(f"HOVER SCOUT BLENDER AUDIT: FAIL {message}", file=sys.stderr)
    raise SystemExit(1)


def all_true(value: object) -> bool:
    if isinstance(value, dict):
        return bool(value) and all(all_true(item) for item in value.values())
    return value is True


def main() -> None:
    for path in (REPORT, BLEND, PREVIEW):
        if not path.is_file() or path.stat().st_size == 0:
            fail(f"missing or empty output: {path.name}")
    if BLEND.read_bytes()[:7] != b"BLENDER":
        fail("corrected source is not a Blender .blend file")
    if PREVIEW.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        fail("visual preview is not a PNG")

    data = json.loads(REPORT.read_text(encoding="utf-8"))
    if data.get("model") != "4910_Hover_Scout":
        fail("report is for a different model")
    if data.get("source_root_placements") != 48:
        fail(f"expected 48 root placements, got {data.get('source_root_placements')}")
    if data.get("source_ldu_per_stud") != 20.0:
        fail("source LDU-to-stud ratio changed")
    if data.get("accepted_world_units_per_stud") != 0.32 or data.get("world_units_per_ldu") != 0.016:
        fail("T081 asset scale changed")
    if data.get("up_axis") != "+Z" or data.get("forward_axis") != "+Y":
        fail("T081 Blender axes changed")
    if data.get("source_forward") != "LDraw -X (scanner end)":
        fail("source forward alignment changed")
    if data.get("root_location") != [0.0, 0.0, 0.0]:
        fail("root location is not zero")
    if data.get("root_rotation_euler") != [0.0, 0.0, 0.0]:
        fail("root rotation is not zero")
    if data.get("root_scale") != [1.0, 1.0, 1.0]:
        fail("root scale is not one")
    dimensions = data.get("dimensions_blender_world_units", {})
    if set(dimensions) != {"X", "Y", "Z"} or not all(float(v) > 0 for v in dimensions.values()):
        fail("model dimensions are incomplete or non-positive")
    if data.get("missing_parts"):
        fail(f"missing LDraw parts: {data['missing_parts']}")
    checks = data.get("checks", {})
    if not all_true(checks):
        fail("one or more Blender import checks did not pass")

    print(
        "HOVER SCOUT BLENDER AUDIT: PASS "
        f"dimensions={dimensions['X']:.3f}x{dimensions['Y']:.3f}x{dimensions['Z']:.3f} "
        f"world_units root_parts={data['source_root_placements']} "
        f"meshes={data['mesh_objects']} faces={data['face_count']}"
    )


if __name__ == "__main__":
    main()
