#!/usr/bin/env python3
"""Import diagnostic GLBs in a disposable Godot project and audit each model."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess

from t084_ldraw_library_qa import atomic_json, sha_file


def run(manifest_path: Path, browser_output: Path, project: Path, godot: Path,
        output: Path, timeout: int) -> dict:
    manifest = json.loads(manifest_path.read_text())
    project.mkdir(parents=True, exist_ok=True)
    (project / "assets").mkdir(exist_ok=True)
    (project / "reports").mkdir(exist_ok=True)
    (project / "project.godot").write_text('config_version=5\n[application]\nconfig/name="T084 Isolated Library Import"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.mobile="gl_compatibility"\n')
    shutil.copyfile(Path(__file__).parent / "t084_direct_glb" / "godot_library_audit.gd",
                    project / "audit.gd")
    shutil.copyfile(manifest_path, project / "manifest.json")
    ready = [sid for sid, row in manifest["sets"].items()
             if row["status"] == "TECHNICAL_DIAGNOSTIC_READY"]
    transfer = {"copied": 0, "reused": 0}
    for sid in ready:
        for suffix, folder in (("-diagnostic.glb", "assets"), ("-report.json", "reports")):
            source = browser_output / (sid + suffix)
            target = project / folder / source.name
            if not source.is_file():
                raise FileNotFoundError(source)
            if target.is_file() and sha_file(source) == sha_file(target):
                transfer["reused"] += 1
            else:
                shutil.copyfile(source, target)
                transfer["copied"] += 1
    output.parent.mkdir(parents=True, exist_ok=True)
    import_cmd = [str(godot), "--headless", "--disable-crash-handler", "--editor",
                  "--import", "--rendering-method", "gl_compatibility", "--path", str(project)]
    imp = subprocess.run(import_cmd, capture_output=True, text=True, timeout=timeout)
    (output.parent / "godot-library-import.log").write_text(
        "$ " + " ".join(import_cmd) + f"\nexit={imp.returncode}\n" + imp.stdout + imp.stderr)
    audit_cmd = [str(godot), "--headless", "--disable-crash-handler",
                 "--rendering-method", "gl_compatibility", "--path", str(project),
                 "--script", "res://audit.gd"]
    audit = subprocess.run(audit_cmd, capture_output=True, text=True, timeout=timeout)
    (output.parent / "godot-library-audit.log").write_text(
        "$ " + " ".join(audit_cmd) + f"\nexit={audit.returncode}\n" + audit.stdout + audit.stderr)
    marker = "T084_LIBRARY_GODOT_AUDIT:"
    rows = next((json.loads(line.removeprefix(marker)) for line in audit.stdout.splitlines()
                 if line.startswith(marker)), {})
    result = {"schema": "t084-godot-library-audit.v1", "status": "DIAGNOSTIC_ONLY",
              "import_exit": imp.returncode, "audit_exit": audit.returncode,
              "staged": transfer, "sets": rows, "production_geometry_approved": False}
    atomic_json(output, result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--browser-output", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=360)
    args = parser.parse_args()
    result = run(args.manifest, args.browser_output, args.project, args.godot,
                 args.output, args.timeout)
    print(json.dumps({"import_exit": result["import_exit"],
                      "audit_exit": result["audit_exit"],
                      "passes": sum(v["status"] == "PASS" for v in result["sets"].values()),
                      "failures": {s: v["errors"] for s, v in result["sets"].items()
                                   if v["status"] != "PASS"}}, ensure_ascii=False))
