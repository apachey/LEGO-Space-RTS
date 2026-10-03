#!/usr/bin/env python3
"""Stage selected LXF conversions against the pinned diagnostic LDraw overlay.

An MPD packer may exit zero while omitting unresolved references. Therefore a
pack success never overrides the library catalog's dependency/mapping gate.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import time


def run(catalog_path: Path, packer: Path, sets: list[str], timeout: int) -> dict:
    catalog = json.loads(catalog_path.read_text())
    if catalog["schema"] != "t084-ldraw-library-audit.v1":
        raise ValueError("run library QA before model staging")
    root = catalog_path.parent
    overlay = Path(catalog["overlay"]["path"])
    models_link = overlay / "models"
    if not models_link.exists():
        models_link.symlink_to(root / "converted", target_is_directory=True)
    results = {}
    for set_id in sets:
        model = next((m for m in catalog["models"] if m["set"] == set_id), None)
        if model is None:
            raise ValueError(f"set {set_id} absent from audited manifest")
        placements = [(name, row) for name, row in catalog["placements"].items() if name.startswith(set_id + ":")]
        if len(placements) != model["source_parts"]:
            raise ValueError(f"set {set_id} source part coverage changed")
        unresolved = Counter()
        affected = []
        for name, row in placements:
            files = row["chosen_ldraw"] if isinstance(row["chosen_ldraw"], list) else [row["chosen_ldraw"]]
            resolved = row.get("resolved_files", [row["resolved_file"]])
            lost = sorted({file for file, key in zip(files, resolved) if file and not key})
            if lost:
                affected.append({"source_part": name, "missing": lost})
                unresolved.update(lost)
        start = time.monotonic()
        cmd = ["node", str(packer), f"models/{set_id}.mpd"]
        try:
            result = subprocess.run(cmd, cwd=overlay, text=True, capture_output=True, timeout=timeout)
            exit_code = result.returncode
            message = result.stdout + result.stderr
        except subprocess.TimeoutExpired as exc:
            exit_code = "TIMEOUT"
            message = (exc.stdout or b"").decode(errors="replace") + (exc.stderr or b"").decode(errors="replace")
        elapsed = round(time.monotonic() - start, 3)
        log = root / "converted" / f"{set_id}-pack.log"
        log.write_text(f"$ {' '.join(cmd)}\nexit={exit_code} elapsed_s={elapsed}\n{message}")
        packed = root / "converted" / f"{set_id}.mpd_Packed.mpd"
        status = "BLOCKED" if unresolved or exit_code != 0 or not packed.is_file() else "REVIEW_REQUIRED"
        results[set_id] = {"status": status, "source_parts": model["source_parts"],
                           "source_components": model["source_components"],
                           "source_to_converter_coverage": model["converted_parts"] == model["source_parts"],
                           "expanded_flexible_source_parts": model["expanded_flexible_source_parts"],
                           "unique_unresolved_ldraw_names": dict(sorted(unresolved.items())),
                           "affected_source_parts": affected,
                           "packer_exit": exit_code, "packer_s": elapsed,
                           "packed_file": str(packed) if packed.is_file() else None,
                           "packed_file_safe_to_render": status != "BLOCKED",
                           "log": str(log), "production_geometry_approved": False}
    report = {"schema": "t084-ldraw-diagnostic-models.v1", "results": results}
    path = root / "diagnostic-models.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--packer", type=Path, required=True)
    parser.add_argument("--sets", nargs="+", required=True)
    parser.add_argument("--timeout", type=int, default=45)
    args = parser.parse_args()
    report = run(args.catalog, args.packer, args.sets, args.timeout)
    print(json.dumps({key: {"status": row["status"], "missing_names": len(row["unique_unresolved_ldraw_names"]),
                            "source_parts": row["source_parts"]} for key, row in report["results"].items()}))


if __name__ == "__main__":
    main()
