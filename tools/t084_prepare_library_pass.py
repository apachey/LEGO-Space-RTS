#!/usr/bin/env python3
"""Fail-closed, cached diagnostic MPD staging for all audited LXF sources."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

from t084_ldraw_library_qa import Library, atomic_json, closure, graph_fingerprints, sha_bytes, sha_file
from t084_materialize_lsynth import materialize
from t084_verify_diagnostic_batch import sections


FLEX_DEPS = {
    "57539": ("57539k01.dat", "57539k02.dat"),
    "60169": ("60169k01.dat", "60169k02.dat"),
    "55668": (),
    "76270": (),
}
PROFILE_FILES = {
    "57539": ("57539.dat",), "60169": ("60169.dat",),
    "55668": ("76260.dat", "77.dat", "u9053.dat"),
    "76270": ("76270.dat", "77.dat", "u9053.dat"),
}


def run(catalog_path: Path, flex_path: Path, sources: Path, official: Path,
        packer: Path, three: Path, timeout: int, selected: set[str] | None = None) -> dict:
    catalog = json.loads(catalog_path.read_text())
    audit = json.loads(flex_path.read_text())
    if len(catalog["models"]) != 41 or audit["counts"]["source_flexible_parts"] != 56:
        raise ValueError("41-model library and 56-Part flex audit are required")
    converted = catalog_path.parent / "converted"
    overlay = Path(catalog["overlay"]["path"])
    library = Library(overlay, False)
    flex_by_set = defaultdict(list)
    for part in audit["parts"]:
        flex_by_set[part["source_part"].split(":", 1)[0]].append(part)
    placements = defaultdict(list)
    for name, part in catalog["placements"].items():
        placements[name.split(":", 1)[0]].append((name, part))
    cache_path = converted / "library-pass-cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.is_file() else {}
    manifest_path = catalog_path.parent / "library-pass.json"
    report = {"schema": "t084-library-diagnostic-pass.v1", "status": "DIAGNOSTIC_ONLY",
              "sets": {}, "production_geometry_approved": False}
    for model in sorted(catalog["models"], key=lambda m: m["set"]):
        sid = model["set"]
        if selected is not None and sid not in selected:
            continue
        start = time.monotonic()
        entry = {"status": "BLOCKED", "source_parts": model["source_parts"],
                 "source_components": model["source_components"],
                 "flex_source_parts": len(flex_by_set[sid]), "production_geometry_approved": False}
        try:
            if len(placements[sid]) != model["source_parts"] or model["converted_parts"] != model["source_parts"]:
                raise ValueError("source/converter Part coverage mismatch")
            blocked_flex = [p["source_part"] for p in flex_by_set[sid] if p["status"] == "BLOCKED"]
            blocked_mapping = [name for name, p in placements[sid]
                               if p["effective_mapping_status"] == "BLOCKED"
                               and name not in {f["source_part"] for f in flex_by_set[sid]}]
            blocker_reasons = []
            if blocked_flex:
                blocker_reasons.append("unsupported flexible family: " + ", ".join(blocked_flex))
            if blocked_mapping:
                blocker_reasons.append("unresolved source mapping: " + ", ".join(blocked_mapping))
            if blocker_reasons:
                raise ValueError("; ".join(blocker_reasons))
            designs = sorted({p["design_id"] for p in flex_by_set[sid]})
            if any(d not in FLEX_DEPS for d in designs):
                raise ValueError("unsupported flexible designID")
            extra_names = {name for d in designs for name in FLEX_DEPS[d]}
            extra_roots = {library.resolve(name) for name in extra_names}
            if None in extra_roots:
                raise ValueError("missing flex section root")
            extra_graph, extra_missing = closure(library, extra_roots, {})
            if extra_missing:
                raise ValueError("missing flex section dependency: " + repr(extra_missing))
            fingerprints, _ = graph_fingerprints(extra_graph, {})
            raw = converted / f"{sid}.mpd"
            source = sources / model["source_file"]
            derived = converted / f"{sid}-library-diagnostic.mpd"
            packed = converted / f"{sid}-library-diagnostic.mpd_Packed.mpd"
            generators = ([sha_file(Path(__file__).with_name("t084_materialize_lsynth.py"))]
                          if designs else [])
            if any(d in ("55668", "76270") for d in designs):
                generators.append(sha_file(Path(__file__).with_name("lego_flex_geometry.py")))
            # Palette changes affect only models that actually use the changed
            # numeric colour. Other models retain their existing cache key.
            colour_rows = {match.group(1) for match in re.finditer(r"^[1-5] (\d+) ", raw.read_text(), re.M)}
            config_lines = (overlay / "LDConfig.ldr").read_text().splitlines()
            diagnostic_codes = {entry["code"] for entry in catalog["overlay"].get("diagnostic_colours", [])}
            palette_key = sorted(line for line in config_lines if line.startswith("0 !COLOUR ")
                                 and re.search(r"\bCODE\s+(" + "|".join(map(re.escape, colour_rows & diagnostic_codes)) + r")\s", line)) if colour_rows & diagnostic_codes else []
            key_inputs = [sha_file(raw), sha_file(source), model["overlay_fingerprint"],
                generators, sha_file(packer),
                sorted((key, fingerprints[key]) for key in extra_roots),
                sorted((name, sha_file(official / "parts" / name))
                       for d in designs for name in PROFILE_FILES[d])]
            if palette_key:
                key_inputs.append(palette_key)
            key = sha_bytes(json.dumps(key_inputs, sort_keys=True).encode())
            prior = cache.get(sid, {})
            hit = (prior.get("key") == key and derived.is_file() and packed.is_file()
                   and prior.get("derived_sha256") == sha_file(derived)
                   and prior.get("packed_sha256") == sha_file(packed))
            if not hit:
                if designs:
                    materialize(raw, source, official, derived)
                else:
                    shutil.copyfile(raw, derived)
                command = ["node", str(packer), f"models/{derived.name}"]
                completed = subprocess.run(command, cwd=overlay, capture_output=True,
                                           text=True, timeout=timeout)
                log = converted / f"{sid}-library-pack.log"
                log.write_text(f"$ {' '.join(command)}\nexit={completed.returncode}\n"
                               + completed.stdout + completed.stderr)
                if completed.returncode or not packed.is_file():
                    raise RuntimeError(f"packer failed: {log}")
            text = derived.read_text()
            if "ls01.dat" in text:
                raise ValueError("unmaterialized LSynth constraint")
            old_parts, new_parts = sections(raw.read_text()), sections(text)
            if any(body != new_parts.get(name) for name, body in old_parts.items()
                   if "_flexible_" not in name):
                raise ValueError("nonflex submodel changed")
            refs = set(re.findall(r"^1 [^\n]+ ([^\s]+\.dat)$", text, re.I | re.M))
            roots = {library.resolve(name) for name in refs}
            if None in roots:
                raise ValueError("selected LDraw reference missing")
            graph, missing = closure(library, roots, {})
            embedded = {name.lower() for name in sections(packed.read_text())}
            if missing or set(graph) - embedded:
                raise ValueError("packed transitive dependency missing")
            cache[sid] = {"key": key, "derived_sha256": sha_file(derived),
                          "packed_sha256": sha_file(packed)}
            entry.update({"status": "TECHNICAL_DIAGNOSTIC_READY", "cache_hit": hit,
                          "derived_mpd": str(derived), "packed_mpd": str(packed),
                          "packed_sha256": cache[sid]["packed_sha256"],
                          "library_closure_files": len(graph), "missing_resources": 0,
                          "mapping_review_parts": sum(p["effective_mapping_status"] == "REVIEW_REQUIRED"
                                                      for _, p in placements[sid])})
        except Exception as exc:
            entry["reason"] = str(exc)
        entry["machine_seconds"] = round(time.monotonic() - start, 3)
        report["sets"][sid] = entry
        atomic_json(cache_path, cache)
        atomic_json(manifest_path, report)
    viewer = catalog_path.parent / "library-viewer"
    viewer.mkdir(exist_ok=True)
    (viewer / "output").mkdir(exist_ok=True)
    atomic_json(viewer / "manifest.json", report)
    for name in ("library_pass.html", "server_library.mjs"):
        shutil.copyfile(Path(__file__).parent / "t084_direct_glb" / name, viewer / name)
    links = {"models": converted, "overlay": overlay, "vendor/three": three}
    for name, target in links.items():
        link = viewer / name
        link.parent.mkdir(exist_ok=True)
        target = target.resolve()
        if link.is_symlink() and link.resolve() != target:
            link.unlink()
        if not link.is_symlink():
            if link.exists():
                raise ValueError(f"viewer path already occupied: {link}")
            link.symlink_to(target, target_is_directory=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--flex-audit", type=Path, required=True)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--official", type=Path, required=True)
    parser.add_argument("--packer", type=Path, required=True)
    parser.add_argument("--three", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--sets", nargs="*")
    args = parser.parse_args()
    result = run(args.catalog, args.flex_audit, args.sources, args.official,
                 args.packer, args.three, args.timeout, set(args.sets) if args.sets else None)
    print(json.dumps({"ready": sum(v["status"] == "TECHNICAL_DIAGNOSTIC_READY"
                                    for v in result["sets"].values()),
                      "blocked": {k: v.get("reason") for k, v in result["sets"].items()
                                  if v["status"] == "BLOCKED"}}, ensure_ascii=False))
