#!/usr/bin/env python3
"""Stage the two T084 LXF controls for official Three.js LDrawLoader.

Uses the existing Lxf2ldr distribution and the official Three.js packer. The
Studio LDraw library is linked read-only, Official first and UnOfficial as a
filename-preserving fallback. No part substitution or production approval is
performed here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

from lego_prepare import read_lxf

HERE = Path(__file__).resolve().parent
VIEWER = HERE / "t084_diagnostic_viewer"


def digest(paths: list[Path]) -> str:
    sha = hashlib.sha256()
    for path in paths:
        sha.update(path.name.encode())
        sha.update(path.read_bytes())
    return sha.hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def link_library(root: Path, output: Path) -> dict:
    counts = {}
    for kind in ("parts", "p"):
        counts[kind] = {}
        for tier, source in (("official", root / kind), ("unofficial", root / "UnOfficial" / kind)):
            if not source.is_dir():
                raise FileNotFoundError(source)
            added = 0
            for part in source.rglob("*"):
                if not part.is_file():
                    continue
                target = output / kind / part.relative_to(source)
                if target.exists() or target.is_symlink():
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.symlink_to(part)
                added += 1
            counts[kind][tier] = added
    config = output / "LDConfig.ldr"
    if not config.exists():
        config.symlink_to(root / "LDConfig.ldr")
    return counts


def run(args: list[str], cwd: Path, log: Path, timeout: int = 120) -> float:
    start = time.monotonic()
    result = subprocess.run(args, cwd=cwd, text=True, capture_output=True, timeout=timeout)
    elapsed = time.monotonic() - start
    log.write_text(f"$ {shlex_join(args)}\nexit={result.returncode} elapsed_s={elapsed:.3f}\n"
                   f"--- stdout ---\n{result.stdout}\n--- stderr ---\n{result.stderr}\n")
    if result.returncode:
        raise RuntimeError(f"command failed ({result.returncode}); see {log}")
    return elapsed


def shlex_join(args: list[str]) -> str:
    import shlex
    return shlex.join(args)


def validate_provenance(source: Path, provenance: Path, expected: int) -> dict:
    lxf, _ = read_lxf(source)
    rows = json.loads(provenance.read_text())
    refs = [str(row["ref"]) for row in rows]
    original = {part["id"].removeprefix("part:") for part in lxf["parts"]}
    if len(lxf["parts"]) != expected or len(rows) != expected or set(refs) != original or len(set(refs)) != expected:
        raise ValueError(f"source/provenance coverage failed for {source}")
    if any(len(row["rows"]) != 1 for row in rows):
        raise ValueError(f"expected one LDraw placement per LXF part: {source}")
    return {"source_parts": expected, "source_groups": [len(group) for group in lxf["connected_candidates"]],
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}


def prepare(opts: argparse.Namespace) -> dict:
    out = opts.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    (out / "models").mkdir(exist_ok=True)
    (out / "logs").mkdir(exist_ok=True)
    (out / "captures").mkdir(exist_ok=True)
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js unavailable")
    if not (opts.three / "build" / "three.module.js").is_file():
        raise FileNotFoundError("installed Three.js module unavailable")
    if not (opts.three / "examples/jsm/loaders/LDrawLoader.js").is_file():
        raise FileNotFoundError("installed official LDrawLoader unavailable")
    for name in ("lxf2ldr.js", "ldraw.xml.p", "decors_lxf2ldr.jsonp", "flex_lxf2ldr.jsonp", "jszip.js"):
        if not (opts.converter / name).is_file():
            raise FileNotFoundError(opts.converter / name)
    for source in (opts.lxf4910, opts.lxf7310, opts.reference, opts.packer):
        if not source.is_file():
            raise FileNotFoundError(source)
    key = digest([opts.lxf4910, opts.lxf7310, opts.reference, opts.packer,
                  *[opts.converter / n for n in ("lxf2ldr.js", "ldraw.xml.p", "decors_lxf2ldr.jsonp", "flex_lxf2ldr.jsonp", "jszip.js")],
                  opts.ldraw / "LDConfig.ldr", opts.three / "examples/jsm/loaders/LDrawLoader.js"])
    report_path = out / "pipeline.json"
    prior = json.loads(report_path.read_text()) if report_path.exists() else {}
    library_root = str(opts.ldraw.resolve())
    if prior.get("library_root") not in (None, library_root):
        raise ValueError("LDraw library path changed; use a fresh output folder to avoid stale symlinks")
    required = [out / "models" / n for n in ("4910-reference.mpd", "4910-converted.mpd", "7310-diagnostic.mpd",
                                                    "4910-packed.mpd", "4910-converted-packed.mpd", "7310-packed.mpd")]
    cached = (prior.get("cache_key") == key and prior.get("library_root") == library_root and
              (out / "overlay" / "parts").is_dir() and (out / "overlay" / "p").is_dir() and
              all(file.is_file() and file.stat().st_size > 0 and
                  prior.get("artifacts", {}).get(file.name) == file_hash(file) for file in required))
    start = time.monotonic()
    counts = {"status": "reused"} if cached else link_library(opts.ldraw, out / "overlay")
    vendor = out / "vendor" / "three"
    vendor.parent.mkdir(exist_ok=True)
    if not vendor.exists():
        vendor.symlink_to(opts.three)
    for name in ("index.html", "server.mjs"):
        shutil.copy2(VIEWER / name, out / name)
    models = out / "models"
    overlay_models = out / "overlay" / "models"
    if not overlay_models.exists():
        overlay_models.symlink_to(models, target_is_directory=True)
    timings = {"overlay_and_staging_s": round(time.monotonic() - start, 3)}
    if not cached:
        ref = opts.reference.read_bytes().removeprefix(b"\xef\xbb\xbf")
        (models / "4910-reference.mpd").write_bytes(ref)
        for set_id, source, expected in (("4910", opts.lxf4910, 48), ("7310", opts.lxf7310, 39)):
            output = models / ("4910-converted.mpd" if set_id == "4910" else "7310-diagnostic.mpd")
            provenance = models / f"{set_id}-provenance.json"
            timings[f"convert_{set_id}_s"] = round(run(
                [node, str(HERE / "lego_lxf2ldr_bridge.cjs"), str(opts.converter), str(source), str(output), str(provenance)],
                out, out / "logs" / f"convert-{set_id}.log", 45), 3)
            validate_provenance(source, provenance, expected)
        for source_name, target_name in (("4910-reference.mpd", "4910-packed.mpd"),
                                         ("4910-converted.mpd", "4910-converted-packed.mpd"),
                                         ("7310-diagnostic.mpd", "7310-packed.mpd")):
            timings[f"pack_{source_name}_s"] = round(run(
                [node, str(opts.packer), "models/" + source_name], out / "overlay",
                out / "logs" / f"pack-{source_name}.log"), 3)
            packed = models / f"{source_name}_Packed.mpd"
            if not packed.is_file() or not packed.stat().st_size:
                raise RuntimeError(f"official packer produced no file: {packed}")
            shutil.copy2(packed, models / target_name)
    controls = {
        "4910": validate_provenance(opts.lxf4910, models / "4910-provenance.json", 48),
        "7310": validate_provenance(opts.lxf7310, models / "7310-provenance.json", 39),
    }
    if sorted(controls["4910"]["source_groups"]) != [19, 29] or controls["7310"]["source_groups"] != [39]:
        raise ValueError("source assembly controls changed")
    result = {"status": "DIAGNOSTIC_READY", "production_geometry_approved": False,
              "cache_hit": cached, "cache_key": key, "library_root": library_root,
              "controls": controls, "overlay_new_links": counts,
              "artifacts": {file.name: file_hash(file) for file in required},
              "timings": timings, "total_wall_s": round(time.monotonic() - start, 3),
              "viewer": str(out / "index.html"), "logs": str(out / "logs")}
    report_path.write_text(json.dumps(result, indent=2) + "\n")
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lxf4910", required=True, type=Path)
    ap.add_argument("--lxf7310", required=True, type=Path)
    ap.add_argument("--reference", required=True, type=Path, help="trusted 4910 Stud.io MPD")
    ap.add_argument("--converter", required=True, type=Path, help="unpacked official Lxf2ldr directory")
    ap.add_argument("--packer", required=True, type=Path, help="official packLDrawModel.mjs")
    ap.add_argument("--ldraw", required=True, type=Path, help="Studio LDraw library root")
    ap.add_argument("--three", required=True, type=Path, help="installed Three.js module directory")
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    try:
        print(json.dumps(prepare(args), indent=2))
    except Exception as error:
        print(f"T084 preparation failed: {error}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
