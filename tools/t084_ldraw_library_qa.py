#!/usr/bin/env python3
"""Inventory 41 private LXF models and audit their transitive LDraw library files.

The converter and rendering implementation are existing T084 tools. This
script checks source provenance, dependency closure and conservative file-level
geometry signals. It never certifies a physical LEGO mold from a file name.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import time

from lego_prepare import read_lxf

ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "tools/lego_lxf2ldr_bridge.cjs"
LOCK_DEFAULT = ROOT / "tools/t084-ldraw-library-lock.json"
VIEWER_SOURCE = ROOT / "tools/t084_ldraw_qa_viewer"
STATUSES = ("PASS", "REVIEW_REQUIRED", "BLOCKED")


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def atomic_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)


def normalize(name: str) -> str:
    value = name.replace("\\", "/").strip().lower()
    if value.startswith("./"):
        value = value[2:]
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"unsafe LDraw reference: {name!r}")
    return str(path)


class Library:
    """The Studio search order, or one extracted official complete.zip tree."""

    def __init__(self, root: Path, studio: bool):
        self.root = root
        self.studio = studio
        self.files: dict[str, Path] = {}
        self.tier: dict[str, str] = {}
        tiers = [("Official", root)]
        if studio:
            tiers.append(("UnOfficial", root / "UnOfficial"))
        for label, base in tiers:
            for kind in ("parts", "p"):
                folder = base / kind
                if not folder.is_dir():
                    raise FileNotFoundError(folder)
                for path in folder.rglob("*"):
                    if path.is_file() and path.suffix.lower() in (".dat", ".png"):
                        rel = normalize(str(path.relative_to(base)))
                        if rel not in self.files:
                            self.files[rel] = path
                            self.tier[rel] = label

    def resolve(self, name: str, parent: str | None = None) -> str | None:
        ref = normalize(name)
        options: list[str] = []
        if ref.startswith(("parts/", "p/")):
            options.append(ref)
        elif ref.startswith("s/"):
            options.extend(("parts/" + ref, "p/" + ref))
        elif ref.startswith(("48/", "8/", "4/")):
            options.extend(("p/" + ref, "parts/" + ref))
        else:
            if parent:
                options.append(str(PurePosixPath(parent).parent / ref))
            options.extend(("parts/" + ref, "p/" + ref))
        return next((key for key in options if key in self.files), None)


def parse_file(data: bytes) -> dict:
    text = data.decode("utf-8-sig", errors="replace")
    lines = text.splitlines()
    first = lines[0][2:].strip() if lines and lines[0].startswith("0 ") else ""
    refs: list[str] = []
    texture_refs: list[str] = []
    warnings: list[str] = []
    geometry_lines: list[str] = []
    triangles: list[tuple[tuple[float, float, float], ...]] = []
    bfc = "UNCERTIFIED"
    revision = None
    for line_no, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line:
            continue
        if line == "0":
            continue
        if line.startswith("0 "):
            up = line.upper()
            if "BFC CERTIFY CCW" in up:
                bfc = "CCW"
            elif "BFC CERTIFY CW" in up:
                bfc = "CW"
            elif "BFC NOCERTIFY" in up:
                bfc = "UNCERTIFIED"
            if up.startswith(("0 BFC ", "0 !TEXMAP ", "0 !: ")):
                geometry_lines.append(" ".join(line.split()))
            m = re.search(r"!LDRAW_ORG\s+\S+(?:\s+UPDATE\s+(\S+))?", line)
            if m and m.group(1):
                revision = m.group(1)
            if "!TEXMAP" in up:
                bits = line.split()
                if bits and bits[-1].lower().endswith(".png"):
                    texture_refs.append(bits[-1])
            continue
        bits = line.split()
        if not bits or bits[0] not in ("1", "2", "3", "4", "5"):
            warnings.append(f"line {line_no}: invalid record")
            continue
        typ = bits[0]
        geometry_lines.append(" ".join(bits))
        if typ == "1":
            if len(bits) != 15:
                warnings.append(f"line {line_no}: invalid type-1 arity")
            else:
                try:
                    if not all(math.isfinite(float(x)) for x in bits[2:14]):
                        raise ValueError("nonfinite")
                    refs.append(normalize(bits[14]))
                except ValueError:
                    warnings.append(f"line {line_no}: invalid type-1 transform/ref")
            continue
        expected = {"2": 8, "3": 11, "4": 14, "5": 14}[typ]
        if len(bits) != expected:
            warnings.append(f"line {line_no}: invalid type-{typ} arity")
            continue
        try:
            coords = [float(x) for x in bits[2:]]
            if not all(math.isfinite(x) for x in coords):
                raise ValueError("nonfinite")
        except ValueError:
            warnings.append(f"line {line_no}: invalid coordinates")
            continue
        if typ in ("3", "4"):
            vertices = [tuple(coords[i:i + 3]) for i in range(0, len(coords), 3)]
            triangles.append(tuple(vertices[:3]))
            if typ == "4":
                triangles.append((vertices[0], vertices[2], vertices[3]))
    seen: dict[tuple, int] = {}
    edges: dict[tuple, list[int]] = defaultdict(list)
    duplicate = opposite = degenerate = 0
    points: list[tuple[float, float, float]] = []
    for tri in triangles:
        points.extend(tri)
        a, b, c = tri
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        cross = (ab[1] * ac[2] - ab[2] * ac[1], ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0])
        if sum(v * v for v in cross) < 1e-12:
            degenerate += 1
        key = tuple(sorted(tuple(round(v, 6) for v in p) for p in tri))
        rounded = [tuple(round(v, 6) for v in p) for p in tri]
        for start, end in ((rounded[0], rounded[1]), (rounded[1], rounded[2]), (rounded[2], rounded[0])):
            if start != end:
                edges[tuple(sorted((start, end)))].append(1 if start < end else -1)
        parity = int(tuple(round(v, 6) for v in a) > tuple(round(v, 6) for v in b)) + int(tuple(round(v, 6) for v in a) > tuple(round(v, 6) for v in c)) + int(tuple(round(v, 6) for v in b) > tuple(round(v, 6) for v in c))
        if key in seen:
            duplicate += 1
            if seen[key] != parity % 2:
                opposite += 1
        else:
            seen[key] = parity % 2
    bounds = ([min(p[i] for p in points) for i in range(3)] + [max(p[i] for p in points) for i in range(3)]) if points else None
    inconsistent_edges = sum(len(directions) == 2 and directions[0] == directions[1] for directions in edges.values())
    nonmanifold_edges = sum(len(directions) > 2 for directions in edges.values())
    return {"description": first, "revision": revision, "bfc": bfc, "references": refs,
            "textures": texture_refs, "direct_triangles": len(triangles), "direct_degenerate": degenerate,
            "direct_duplicate": duplicate, "direct_opposite_winding_overlap": opposite,
            "direct_inconsistent_winding_edges": inconsistent_edges,
            "direct_nonmanifold_edges": nonmanifold_edges,
            "direct_bounds": bounds, "geometry_sha256": sha_bytes("\n".join(geometry_lines).encode()),
            "parse_warnings": warnings[:40]}


def get_parsed(lib: Library, key: str, cache: dict) -> dict:
    path = lib.files[key]
    data = path.read_bytes()
    digest = sha_bytes(data)
    cached = cache.get(digest)
    if cached is None:
        cached = parse_file(data)
        cache[digest] = cached
    return {**cached, "sha256": digest, "library_tier": lib.tier[key]}


def closure(lib: Library, roots: set[str], cache: dict) -> tuple[dict, dict]:
    result: dict[str, dict] = {}
    missing: dict[str, list[str]] = defaultdict(list)
    pending = list(roots)
    while pending:
        key = pending.pop()
        if key in result:
            continue
        row = get_parsed(lib, key, cache)
        deps = []
        for ref in row["references"]:
            found = lib.resolve(ref, key)
            if found:
                deps.append(found)
                if found not in result:
                    pending.append(found)
            else:
                missing[ref].append(key)
        for ref in row["textures"]:
            found = lib.resolve(ref, key)
            if found:
                deps.append(found)
                if found not in result:
                    pending.append(found)
            else:
                missing[ref].append(key)
        row["dependencies"] = sorted(set(deps))
        result[key] = row
    return result, {k: sorted(set(v)) for k, v in sorted(missing.items())}


def graph_fingerprints(rows: dict[str, dict], absent: dict, geometry: bool = False) -> tuple[dict[str, str], list[list[str]]]:
    computed: dict[str, str] = {}
    cycles: list[list[str]] = []

    def visit(key: str, stack: tuple[str, ...]) -> str:
        if key in computed:
            return computed[key]
        if key in stack:
            cycles.append(list(stack[stack.index(key):] + (key,)))
            return "CYCLE:" + key
        row = rows[key]
        children = [(child, visit(child, stack + (key,))) for child in row["dependencies"] if child in rows]
        lost = [(ref, owners) for ref, owners in absent.items() if key in owners]
        payload = json.dumps([row["geometry_sha256"] if geometry else row["sha256"], children, lost], separators=(",", ":"))
        computed[key] = sha_bytes(payload.encode())
        return computed[key]

    for key in sorted(rows):
        visit(key, ())
    return computed, cycles


def propagate_statuses(rows: dict[str, dict], direct: dict[str, str]) -> dict[str, str]:
    """A missing or suspect child must reach every parent that uses it."""
    rank = {"PASS": 0, "REVIEW_REQUIRED": 1, "BLOCKED": 2}
    computed: dict[str, str] = {}

    def visit(key: str, stack: frozenset[str]) -> str:
        if key in computed:
            return computed[key]
        if key in stack:
            return "BLOCKED"
        values = [direct[key]]
        values.extend(visit(child, stack | {key}) for child in rows[key]["dependencies"] if child in rows)
        computed[key] = max(values, key=rank.__getitem__)
        return computed[key]

    for key in rows:
        visit(key, frozenset())
    return computed


def convert_models(source_root: Path, records: list[dict], converter: Path, output: Path, timeout: int) -> tuple[list[dict], dict]:
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js unavailable")
    folder = output / "converted"
    folder.mkdir(parents=True, exist_ok=True)
    models = []
    counts = Counter()
    for record in records:
        set_id = str(record["set"])
        path = source_root / record["local_file"]
        item = {"set": set_id, "name": record.get("name"), "theme": record.get("theme"),
                "source_file": record["local_file"], "source_sha256": sha_file(path)}
        try:
            source, _ = read_lxf(path)
            item["source_parts"] = len(source["parts"])
            item["source_design_ids"] = sorted({p["design_id"] for p in source["parts"]})
            item["source_components"] = [len(c) for c in source["connected_candidates"]]
            mpd = folder / f"{set_id}.mpd"
            provenance = folder / f"{set_id}-provenance.json"
            log = folder / f"{set_id}.log"
            stamp = folder / f"{set_id}-cache.json"
            key = sha_bytes(json.dumps([item["source_sha256"], sha_file(BRIDGE),
                                         *[sha_file(converter / name) for name in
                                           ("lxf2ldr.js", "ldraw.xml.p", "decors_lxf2ldr.jsonp", "flex_lxf2ldr.jsonp", "jszip.js")]],
                                        separators=(",", ":")).encode())
            prior = json.loads(stamp.read_text()) if stamp.exists() else {}
            hit = prior.get("key") == key and mpd.is_file() and provenance.is_file() and prior.get("mpd_sha256") == sha_file(mpd) and prior.get("provenance_sha256") == sha_file(provenance)
            if not hit:
                start = time.monotonic()
                cmd = [node, str(BRIDGE), str(converter), str(path), str(mpd), str(provenance)]
                try:
                    run = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout)
                except subprocess.TimeoutExpired as exc:
                    log.write_text(f"$ {' '.join(cmd)}\nTIMEOUT after {timeout}s\n{exc.stdout or b''}\n{exc.stderr or b''}\n")
                    raise RuntimeError(f"Lxf2ldr timeout after {timeout}s; see {log}") from exc
                elapsed = time.monotonic() - start
                log.write_text(f"$ {' '.join(cmd)}\nexit={run.returncode} elapsed_s={elapsed:.3f}\n{run.stdout}\n{run.stderr}\n")
                if run.returncode:
                    raise RuntimeError(f"Lxf2ldr exit {run.returncode}; see {log}")
                atomic_json(stamp, {"key": key, "mpd_sha256": sha_file(mpd), "provenance_sha256": sha_file(provenance)})
            else:
                elapsed = 0.0
            prov = json.loads(provenance.read_text())
            source_refs = {p["id"].removeprefix("part:") for p in source["parts"]}
            refs = [str(p["ref"]) for p in prov]
            if len(prov) != len(source_refs) or set(refs) != source_refs or len(set(refs)) != len(refs):
                raise ValueError("source/provenance coverage or uniqueness mismatch")
            if any(not p["rows"] for p in prov):
                raise ValueError("LXF part produced zero LDraw placements")
            expanded = sum(len(p["rows"]) > 1 for p in prov)
            item.update({"conversion_status": "REVIEW_REQUIRED" if expanded else "PASS", "conversion_cache_hit": hit,
                         "conversion_s": round(elapsed, 3), "mpd_sha256": sha_file(mpd),
                         "provenance_file": str(provenance), "converted_parts": len(prov),
                         "expanded_flexible_source_parts": expanded,
                         "ldraw_placements": sum(len(p["rows"]) for p in prov)})
            counts["cache_hit" if hit else "converted"] += 1
            if expanded:
                counts["flexible_review_models"] += 1
        except Exception as exc:
            item.update({"conversion_status": "BLOCKED", "error": str(exc)})
            counts["blocked"] += 1
        models.append(item)
    return models, dict(counts)


def read_mapping(path: Path) -> dict[str, list[str]]:
    index: dict[str, set[str]] = defaultdict(set)
    for row in json.loads(path.read_text()):
        if row.get("type") != "transformation":
            continue
        design = row.get("ldd", {}).get("designId")
        file = row.get("ldraw", {}).get("filename")
        if design is not None and file:
            index[str(design)].add(normalize(file))
    return {key: sorted(value) for key, value in index.items()}


def source_map(models: list[dict], source_root: Path, mapping: dict, lib: Library) -> tuple[dict, dict[str, list[str]]]:
    placements: dict[str, dict] = {}
    used: dict[str, list[str]] = defaultdict(list)
    for model in models:
        lxf, _ = read_lxf(source_root / model["source_file"])
        parts = {p["id"].removeprefix("part:"): p for p in lxf["parts"]}
        if model["conversion_status"] == "BLOCKED":
            for ref, source in parts.items():
                candidates = mapping.get(source["design_id"], [])
                roots = sorted({key for name in candidates if (key := lib.resolve(name))})
                name = f"{model['set']}:part:{ref}"
                placements[name] = {"source_design_id": source["design_id"],
                                    "source_decoration": source["decoration_raw"],
                                    "chosen_ldraw": None, "resolved_file": None,
                                    "candidate_files": roots, "mapping_candidates": candidates,
                                    "technical_mapping_status": "REVIEW_REQUIRED",
                                    "physical_mold_certified": False,
                                    "reasons": ["conversion_blocked_candidate_files_only"]}
                for key in roots:
                    used[key].append(name + ":candidate")
            continue
        for traced in json.loads(Path(model["provenance_file"]).read_text()):
            ref = str(traced["ref"])
            source = parts[ref]
            chosen_files = [normalize(row.split(maxsplit=14)[-1]) for row in traced["rows"]]
            resolved_files = [lib.resolve(chosen) for chosen in chosen_files]
            chosen = chosen_files[0] if len(chosen_files) == 1 else None
            resolved = resolved_files[0] if len(resolved_files) == 1 else None
            candidates = mapping.get(source["design_id"], [])
            decorated = source["decoration_raw"] not in (None, "", "0")
            basename = PurePosixPath(chosen).stem if chosen else ""
            print_lost = decorated and "p" not in basename
            exact = chosen == source["design_id"].lower() + ".dat" if chosen else False
            status = "BLOCKED" if any(key is None for key in resolved_files) else ("REVIEW_REQUIRED" if
                     len(candidates) != 1 or chosen not in candidates or print_lost or not exact else "PASS")
            name = f"{model['set']}:part:{ref}"
            placements[name] = {"source_design_id": source["design_id"],
                                "source_decoration": source["decoration_raw"],
                                "chosen_ldraw": chosen if chosen else chosen_files,
                                "resolved_file": resolved, "resolved_files": resolved_files,
                                "mapping_candidates": candidates,
                                "technical_mapping_status": status,
                                "physical_mold_certified": False,
                                "reasons": (["missing_library_part"] if any(key is None for key in resolved_files) else []) +
                                (["flexible_part_expands_to_many_ldraw_placements"] if not chosen else []) +
                                (["ambiguous_or_absent_mapping"] if len(candidates) != 1 else []) +
                                (["converter_choice_not_in_mapping"] if candidates and chosen and chosen not in candidates else []) +
                                (["source_print_lost"] if print_lost and chosen else []) +
                                (["design_id_vs_filename_variant_requires_mold_check"] if not exact and chosen else [])}
            for key in set(resolved_files):
                if key:
                    used[key].append(name)
    return placements, dict(used)


def status_for_file(key: str, row: dict, official: dict | None, lost: dict,
                    approved: set[str], geometry_equivalent: bool = False) -> tuple[str, list[str]]:
    why = []
    if key in approved and (official is None or row["sha256"] != official["sha256"]):
        return "BLOCKED", ["known_defective_or_missing_installed_revision_replaced_by_verified_overlay"]
    if row["parse_warnings"]:
        why.append("malformed_ldraw_records")
    if any(key in owners for owners in lost.values()):
        why.append("missing_dependency")
    if why:
        return "BLOCKED", why
    if row["library_tier"] == "UnOfficial":
        why.append("studio_unofficial_file")
    if official is None:
        why.append("not_in_current_official_library")
    elif row["sha256"] != official["sha256"] and not geometry_equivalent:
        why.append("differs_from_current_official_revision")
    if row["bfc"] == "UNCERTIFIED" and row["direct_triangles"]:
        why.append("bfc_uncertified")
    if row["direct_degenerate"]:
        why.append("direct_degenerate_triangles")
    if row["direct_duplicate"]:
        why.append("direct_duplicate_triangles")
    if row["direct_inconsistent_winding_edges"]:
        why.append("direct_inconsistent_winding_edges")
    if row["direct_nonmanifold_edges"]:
        why.append("direct_nonmanifold_edges")
    return ("REVIEW_REQUIRED" if why else "PASS"), why


def overlay(studio: Library, official: Library, lock: dict, output: Path) -> dict:
    root = output / "overlay"
    root.mkdir(parents=True, exist_ok=True)
    previous_path = root / ".t084-overlay-manifest.json"
    previous = json.loads(previous_path.read_text()) if previous_path.is_file() else {"files": []}
    approved = {normalize(entry["file"]) for entry in lock["verified_overrides"]}
    diagnostic_roots = set()
    diagnostic_files = set()
    diagnostic_revision_differences = set()
    diagnostic_variant_subparts = set()
    for entry in lock.get("diagnostic_official_roots", []):
        key = normalize(entry["file"])
        if key in studio.files or key not in official.files or sha_file(official.files[key]) != entry["sha256"]:
            raise ValueError(f"diagnostic root is not missing from Studio or not pinned: {key}")
        rows, missing = closure(official, {key}, {})
        if missing:
            raise ValueError(f"official diagnostic root has missing dependencies: {key}: {missing}")
        diagnostic_roots.add(key)
        # Stage absent files only. Replacing shared primitives would invalidate
        # unrelated models and is not justified by the selected root alone.
        # A root-specific subpart belongs to that selected physical variant;
        # pin its official revision if Studio carries a different one.
        diagnostic_files.update(file for file in rows if file not in studio.files)
        variant_prefix = "parts/s/" + PurePosixPath(key).stem + "s"
        for file, revision in rows.items():
            if file.startswith(variant_prefix) and file in studio.files and sha_file(studio.files[file]) != revision["sha256"]:
                diagnostic_files.add(file)
                diagnostic_variant_subparts.add(file)
        diagnostic_revision_differences.update(file for file in rows if file in studio.files and
            sha_file(studio.files[file]) != rows[file]["sha256"])
    if diagnostic_files & approved:
        raise ValueError("diagnostic official closure overlaps verified overrides")
    staged = approved | diagnostic_files
    for key in previous["files"]:
        if key not in staged and key not in studio.files:
            (root / key).unlink(missing_ok=True)
    for key, path in studio.files.items():
        if key in staged:
            continue
        target = root / key
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() and target.resolve() == path.resolve():
            continue
        if target.is_symlink() or target.is_file():
            target.unlink()
        target.symlink_to(path)
    config = root / "LDConfig.ldr"
    installed_config = (studio.root / "LDConfig.ldr").read_text()
    official_config_path = official.root / "LDConfig.ldr"
    official_config = official_config_path.read_text()
    colour_applied = []
    for entry in lock.get("diagnostic_missing_colours", []):
        code = entry["code"]
        if sha_file(official_config_path) != entry["official_config_sha256"]:
            raise ValueError("pinned official LDConfig changed")
        marker = re.compile(r"^0 !COLOUR \S+\s+CODE " + re.escape(code) + r"\s+.*$", re.M)
        official_lines = marker.findall(official_config)
        if len(official_lines) != 1 or marker.search(installed_config):
            raise ValueError(f"diagnostic colour {code} is not uniquely missing")
        installed_config += "\n" + official_lines[0] + "\n"
        colour_applied.append({"code": code, "name": entry["name"],
                               "source": lock["official_source"],
                               "official_config_sha256": entry["official_config_sha256"],
                               "line_sha256": sha_bytes(official_lines[0].encode()),
                               "reason": entry["reason"]})
    if config.is_symlink() or config.is_file():
        config.unlink()
    config.write_text(installed_config)
    applied = []
    for entry in lock["verified_overrides"]:
        key = normalize(entry["file"])
        path = official.files.get(key)
        if path is None or sha_file(path) != entry["sha256"]:
            raise ValueError(f"pinned official file absent or hash mismatch: {key}")
        target = root / key
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() or target.is_file():
            target.unlink()
        shutil.copy2(path, target)
        applied.append({"file": key, "sha256": entry["sha256"], "revision": entry["revision"],
                        "source": lock["official_source"], "reason": entry["reason"], "evidence": entry["evidence"]})
    diagnostic_applied = []
    for key in sorted(diagnostic_files):
        row = get_parsed(official, key, {})
        target = root / key
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink() or target.is_file():
            target.unlink()
        shutil.copy2(official.files[key], target)
        diagnostic_applied.append({"file": key, "sha256": row["sha256"], "revision": row["revision"],
                                   "source": lock["official_source"], "geometry_only": True})
    atomic_json(previous_path, {"schema": "t084-overlay-manifest.v1", "files": sorted(staged)})
    return {"path": str(root), "applied": applied, "diagnostic_colours": colour_applied,
            "diagnostic_roots": sorted(diagnostic_roots),
            "diagnostic_applied": diagnostic_applied,
            "diagnostic_variant_subparts": sorted(diagnostic_variant_subparts),
            "official_vs_installed_dependency_revisions": sorted(diagnostic_revision_differences),
            "physical_mold_certified": False}


def stage_viewer(studio: Library, used_files: dict, official: Library, three: Path, output: Path,
                 suspects: list[str]) -> dict:
    if not (three / "build/three.module.js").is_file() or not (three / "examples/jsm/loaders/LDrawLoader.js").is_file():
        raise FileNotFoundError("existing Three.js LDrawLoader distribution unavailable")
    viewer = output / "viewer"
    viewer.mkdir(parents=True, exist_ok=True)
    legacy = output / "studio-used"
    for key in used_files:
        dest = legacy / key
        if not dest.exists() and not dest.is_symlink():
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.symlink_to(studio.files[key])
    config = legacy / "LDConfig.ldr"
    if not config.exists():
        config.symlink_to(studio.root / "LDConfig.ldr")
    for name, path in (("old", legacy), ("official", official.root),
                       ("overlay", output / "overlay"), ("vendor/three", three)):
        dest = viewer / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.is_symlink() and dest.resolve() != path.resolve():
            dest.unlink()
        if not dest.exists():
            dest.symlink_to(path)
    for name in ("index.html", "queue.html", "server.mjs"):
        shutil.copy2(VIEWER_SOURCE / name, viewer / name)
    atomic_json(viewer / "suspects.json", {"parts": suspects,
                "urls": [f"http://127.0.0.1:8791/?part={PurePosixPath(k).name}" for k in suspects],
                "note": "The official Loader page automatically captures front, oblique and back when each URL is opened."})
    return {"path": str(viewer), "suspects": suspects}


def audit(opts: argparse.Namespace) -> dict:
    started = time.monotonic()
    lock = json.loads(opts.lock.read_text())
    if lock["schema"] != "t084-ldraw-library-lock.v1":
        raise ValueError("lock schema mismatch")
    if sha_file(opts.official_zip) != lock["official_archive_sha256"]:
        raise ValueError("official complete.zip hash does not match pinned release")
    manifest_path = next(iter(opts.sources.glob("*Manifest*results*.json")))
    manifest = json.loads(manifest_path.read_text())
    records = [r for r in manifest["set_registry"] if r.get("local_file")]
    if len(records) != 41:
        raise ValueError(f"expected exactly 41 manifest models, found {len(records)}")
    out = opts.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    parse_cache_path = out / "parse-cache.json"
    cache_record = json.loads(parse_cache_path.read_text()) if parse_cache_path.exists() else {}
    parsed = cache_record.get("parsed", {}) if cache_record.get("parser_version") == 4 else {}
    prior_parsed_count = len(parsed)
    old = Library(opts.studio, studio=True)
    current = Library(opts.official, studio=False)
    mapping = read_mapping(opts.mapping)
    models, convert_counts = convert_models(opts.sources, records, opts.converter, out, opts.timeout)
    placements, used = source_map(models, opts.sources, mapping, old)
    missing_selected: dict[str, dict] = {}
    for name, row in placements.items():
        selected = row["chosen_ldraw"] if isinstance(row["chosen_ldraw"], list) else [row["chosen_ldraw"]]
        resolved = row.get("resolved_files", [row["resolved_file"]])
        for part, key in zip(selected, resolved):
            if part and not key:
                entry = missing_selected.setdefault(part, {"source_parts": [], "official_same_file": current.resolve(part)})
                if name not in entry["source_parts"]:
                    entry["source_parts"].append(name)
    old_files, old_missing = closure(old, set(used), parsed)
    current_roots = {key for key in used if key in current.files}
    current_files, current_missing = closure(current, current_roots, parsed)
    old_fingerprints, old_cycles = graph_fingerprints(old_files, old_missing)
    current_fingerprints, current_cycles = graph_fingerprints(current_files, current_missing)
    old_geometry, _ = graph_fingerprints(old_files, old_missing, geometry=True)
    current_geometry, _ = graph_fingerprints(current_files, current_missing, geometry=True)
    if old_cycles or current_cycles:
        raise ValueError(f"library dependency cycle: installed={old_cycles[:2]}, official={current_cycles[:2]}")
    approved = {normalize(x["file"]) for x in lock["verified_overrides"]}
    catalog = {}
    for key, row in sorted(old_files.items()):
        newer = current_files.get(key)
        same_geometry = newer is not None and old_geometry[key] == current_geometry.get(key)
        status, reasons = status_for_file(key, row, newer, old_missing, approved, same_geometry)
        catalog[key] = {"geometry_status": status, "reasons": reasons,
                        "installed": row, "official": ({"sha256": newer["sha256"], "revision": newer["revision"],
                                                         "bfc": newer["bfc"], "direct_triangles": newer["direct_triangles"],
                                                         "direct_bounds": newer["direct_bounds"]} if newer else None),
                        "installed_closure_sha256": old_fingerprints[key],
                        "official_closure_sha256": current_fingerprints.get(key),
                        "installed_geometry_closure_sha256": old_geometry[key],
                        "official_geometry_closure_sha256": current_geometry.get(key),
                        "geometry_equivalent_to_official": same_geometry,
                        "used_by_source_parts": used.get(key, []),
                        "file_path": str(old.files[key])}
        if newer and row["sha256"] != newer["sha256"]:
            old_bounds, new_bounds = row["direct_bounds"], newer["direct_bounds"]
            catalog[key]["revision_delta"] = {"triangle_count": newer["direct_triangles"] - row["direct_triangles"],
                                                "bounds_old_new": [old_bounds, new_bounds],
                                                "direct_bounds_max_delta_ldu": max(abs(a - b) for a, b in zip(old_bounds, new_bounds)) if old_bounds and new_bounds else None,
                                                "bfc_old_new": [row["bfc"], newer["bfc"]],
                                                "official_description": newer["description"]}
    installed_transitive = propagate_statuses(old_files, {key: row["geometry_status"] for key, row in catalog.items()})
    for key, row in catalog.items():
        row["transitive_geometry_status"] = installed_transitive[key]
    for name, row in placements.items():
        keys = [key for key in row.get("resolved_files", [row["resolved_file"]]) if key]
        statuses = [catalog[key]["transitive_geometry_status"] for key in keys]
        row["library_geometry_status"] = ("BLOCKED" if "BLOCKED" in statuses else
                                          "REVIEW_REQUIRED" if "REVIEW_REQUIRED" in statuses or not statuses else "PASS")
        row["dependency_fingerprints"] = {key: old_fingerprints[key] for key in keys}
        if len(keys) == 1 and keys[0] in approved:
            row["effective_overlay_geometry_status"] = "PASS"
            row["effective_dependency_fingerprint"] = current_fingerprints.get(keys[0])
        else:
            row["effective_overlay_geometry_status"] = row["library_geometry_status"]
            row["effective_dependency_fingerprint"] = old_fingerprints.get(keys[0]) if len(keys) == 1 else None
    pin = overlay(old, current, lock, out)
    pinned_hashes = {normalize(x["file"]): x["sha256"] for x in lock["verified_overrides"]}
    effective = Library(Path(pin["path"]), studio=False)
    effective_roots = set(used) | set(pin["diagnostic_roots"])
    effective_files, effective_missing = closure(effective, effective_roots, parsed)
    effective_fingerprints, effective_cycles = graph_fingerprints(effective_files, effective_missing)
    if effective_cycles:
        raise ValueError(f"overlay dependency cycle: {effective_cycles[:2]}")
    for key, row in catalog.items():
        row["effective_closure_sha256"] = effective_fingerprints.get(key)
        row["overlay_invalidates_prior_result"] = old_fingerprints.get(key) != effective_fingerprints.get(key)
        if row["overlay_invalidates_prior_result"] and key not in approved:
            row["effective_geometry_status"] = "REVIEW_REQUIRED"
            row["effective_reasons"] = ["dependency_changed_requires_revalidation"]
        elif key in approved:
            row["effective_geometry_status"] = "PASS" if key in effective_files and effective_files[key]["sha256"] == pinned_hashes[key] else "BLOCKED"
            row["effective_reasons"] = ["verified_official_override"]
        else:
            row["effective_geometry_status"] = row["geometry_status"]
            row["effective_reasons"] = row["reasons"]
    for key in pin["diagnostic_roots"]:
        if key not in effective_files:
            raise ValueError(f"staged diagnostic root absent: {key}")
    diagnostic_keys = {item["file"] for item in pin["diagnostic_applied"] if item["file"] in effective_files}
    for key in diagnostic_keys - set(catalog):
        row = effective_files[key]
        catalog[key] = {"geometry_status": "BLOCKED", "reasons": ["absent_from_installed_library"],
                        "transitive_geometry_status": "BLOCKED", "installed": None,
                        "official": {"sha256": row["sha256"], "revision": row["revision"],
                        "bfc": row["bfc"], "direct_triangles": row["direct_triangles"],
                        "direct_bounds": row["direct_bounds"]},
                        "installed_closure_sha256": None, "official_closure_sha256": None,
                        "geometry_equivalent_to_official": None,
                        "used_by_source_parts": [], "file_path": str(effective.files[key]),
                        "effective_closure_sha256": effective_fingerprints[key],
                        "overlay_invalidates_prior_result": True,
                        "effective_geometry_status": "REVIEW_REQUIRED",
                        "effective_reasons": ["official_diagnostic_import_requires_mold_review"]}
    for key in diagnostic_keys & set(catalog):
        if key not in approved:
            catalog[key]["effective_geometry_status"] = "REVIEW_REQUIRED"
            catalog[key]["effective_reasons"] = ["official_diagnostic_dependency_revision"]
    effective_direct = {key: row["effective_geometry_status"] for key, row in catalog.items()}
    for key, row in effective_files.items():
        if row["parse_warnings"] or any(key in owners for owners in effective_missing.values()):
            effective_direct[key] = "BLOCKED"
    effective_transitive = propagate_statuses(effective_files, {
        key: effective_direct.get(key, "PASS" if key in approved else "REVIEW_REQUIRED") for key in effective_files})
    for key, row in catalog.items():
        row["effective_transitive_geometry_status"] = effective_transitive.get(key, "BLOCKED")
    for row in placements.values():
        selected = row["chosen_ldraw"] if isinstance(row["chosen_ldraw"], list) else [row["chosen_ldraw"]]
        row["effective_resolved_files"] = [effective.resolve(name) if name else None for name in selected]
        keys = [key for key in row["effective_resolved_files"] if key]
        effective_statuses = [catalog[key]["effective_transitive_geometry_status"] for key in keys]
        missing_effective = any(key is None for key in row["effective_resolved_files"])
        row["effective_overlay_geometry_status"] = ("BLOCKED" if missing_effective or "BLOCKED" in effective_statuses else
                                                    "REVIEW_REQUIRED" if "REVIEW_REQUIRED" in effective_statuses or not effective_statuses else "PASS")
        row["effective_dependency_fingerprints"] = {key: effective_fingerprints[key] for key in keys}
        row["effective_mapping_status"] = ("BLOCKED" if missing_effective else
            "REVIEW_REQUIRED" if row["technical_mapping_status"] != "PASS" or any(key in diagnostic_keys for key in keys)
            else "PASS")
    recovery = {}
    for name, entry in sorted(missing_selected.items()):
        key = effective.resolve(name)
        official_key = current.resolve(name)
        official_closure, official_lost = closure(current, {official_key}, parsed) if official_key else ({}, {})
        revision_mismatches = sorted(file for file, revision in official_closure.items()
            if file in old.files and sha_file(old.files[file]) != revision["sha256"])
        if name == "ls01.dat":
            kind, reason = "lsynth_control_not_geometry", "Lxf2ldr flex constraints require evidenced section materialization"
        elif key in pin["diagnostic_roots"]:
            kind, reason = "official_diagnostic_import", "official file and complete effective dependency closure; physical mold unapproved"
        else:
            kind, reason = "unresolved_selected_name", "no same-name official LDraw file or validated physical alternative"
        recovery[name] = {"source_parts": len(entry["source_parts"]), "kind": kind,
                          "effective_file": key, "status": "REVIEW_REQUIRED" if kind == "official_diagnostic_import" else "BLOCKED",
                          "reason": reason,
                          "source_design_ids": sorted({placements[p]["source_design_id"] for p in entry["source_parts"]}),
                          "studio_mapping_candidates": sorted({candidate for p in entry["source_parts"]
                                                                for candidate in placements[p]["mapping_candidates"]}),
                          "physical_mold_certified": False,
                          "official_description": official_closure[official_key]["description"] if official_key else None,
                          "official_revision": official_closure[official_key]["revision"] if official_key else None,
                          "official_bfc": official_closure[official_key]["bfc"] if official_key else None,
                          "official_closure_files": len(official_closure),
                          "official_missing_dependencies": official_lost,
                          "installed_dependency_revision_mismatches": revision_mismatches,
                          "official_sha256": current_files[key]["sha256"] if key in current_files else
                                             sha_file(current.files[key]) if key in current.files else None}
    by_set: dict[str, list[tuple[str, dict]]] = defaultdict(list)
    for name, row in placements.items():
        by_set[name.split(":", 1)[0]].append((name, row))
    for model in models:
        rows = sorted(by_set.get(model["set"], []))
        model["library_fingerprint"] = sha_bytes(json.dumps(
            [(name, row["dependency_fingerprints"]) for name, row in rows], sort_keys=True).encode())
        model["overlay_fingerprint"] = sha_bytes(json.dumps(
            [(name, row["effective_dependency_fingerprints"]) for name, row in rows], sort_keys=True).encode())
        model["requires_revalidation_after_overlay"] = model["library_fingerprint"] != model["overlay_fingerprint"]
        model["technical_mapping_status"] = ("BLOCKED" if any(row["technical_mapping_status"] == "BLOCKED" for _, row in rows) else
                                              "REVIEW_REQUIRED" if any(row["technical_mapping_status"] == "REVIEW_REQUIRED" for _, row in rows) else "PASS")
    candidates = [(key, row) for key, row in catalog.items()
                  if key.startswith("parts/") and key.count("/") == 1 and row["used_by_source_parts"]
                  and row["official"] and (row["geometry_status"] == "BLOCKED" or not row["geometry_equivalent_to_official"])]
    def suspect_score(pair):
        key, row = pair
        delta = row.get("revision_delta", {})
        return (10000 if key == "parts/30324.dat" else 0) + (1000 if row["geometry_status"] == "BLOCKED" else 0) + \
               min(500, len(row["used_by_source_parts"])) + min(300, abs(delta.get("triangle_count", 0))) + \
               min(300, delta.get("direct_bounds_max_delta_ldu") or 0)
    ranked = sorted(candidates, key=lambda pair: (-suspect_score(pair), pair[0]))
    suspects = [key for key, _ in ranked[:8]]
    visual_queue = [{"file": key, "score": suspect_score((key, row)),
                     "selected_for_automatic_capture": key in suspects,
                     "geometry_status": row["geometry_status"]} for key, row in ranked]
    viewer = stage_viewer(old, old_files, current, opts.three, out, suspects)
    atomic_json(parse_cache_path, {"parser_version": 4, "parsed": parsed})
    counts = {"geometry_statuses": dict(Counter(catalog[key]["geometry_status"] for key in old_files)),
              "transitive_geometry_statuses": dict(Counter(catalog[key]["transitive_geometry_status"] for key in old_files)),
              "effective_transitive_geometry_statuses": dict(Counter(x["effective_transitive_geometry_status"] for x in catalog.values())),
              "mapping_statuses": dict(Counter(x["technical_mapping_status"] for x in placements.values())),
              "effective_mapping_statuses": dict(Counter(x["effective_mapping_status"] for x in placements.values())),
              "unique_root_parts": len(used), "transitive_files": len(old_files),
              "subparts": sum(x.startswith("parts/s/") for x in old_files),
              "primitives": sum(x.startswith("p/") for x in old_files),
              "file_hash_differences": sum(x["official"] is not None and x["installed"] is not None and x["installed"]["sha256"] != x["official"]["sha256"] for x in catalog.values()),
              "geometry_closure_differences": sum(catalog[key]["official"] is not None and not catalog[key]["geometry_equivalent_to_official"] for key in old_files),
              "missing_installed_dependencies": len(old_missing),
              "missing_selected_ldraw_names": len(missing_selected),
              "missing_official_dependencies": len(current_missing),
              "verified_override_files": len(pin["applied"]),
              "diagnostic_official_roots": len(pin["diagnostic_roots"]),
              "diagnostic_official_files": len(pin["diagnostic_applied"]),
              "missing_names_recovered_diagnostically": sum(x["kind"] == "official_diagnostic_import" for x in recovery.values()),
              "source_placements_recovered_diagnostically": sum(x["source_parts"] for x in recovery.values() if x["kind"] == "official_diagnostic_import"),
              "verified_repair_roots": sum(x in used for x in approved),
              "roots_invalidated_by_overlay": sum(key in used and row["overlay_invalidates_prior_result"] for key, row in catalog.items()),
              "overlay_missing_dependencies": len(effective_missing),
              "models_invalidated_by_overlay": sum(x["requires_revalidation_after_overlay"] for x in models),
              "parse_cache_entries_reused": prior_parsed_count,
              "parse_cache_entries_added": len(parsed) - prior_parsed_count,
              "conversion": convert_counts,
              "source_placements": len(placements)}
    # Each part/primitive is parsed once per digest. Repeated use across sets
    # points at the same catalog row and dependency fingerprint.
    result = {"schema": "t084-ldraw-library-audit.v1", "status": "DIAGNOSTIC_ONLY",
              "status_semantics": {"geometry_PASS": "file syntax/dependencies and compared geometry records pass this static gate, or an evidence-pinned override passed its control; not a physical LEGO mold approval",
                                   "mapping_PASS": "one exact designID filename with one Studio mapping candidate and no declared lost print; source mold identity is not certified",
                                   "REVIEW_REQUIRED": "geometry revision, print/mold ambiguity, BFC risk or model structure needs stronger evidence",
                                   "BLOCKED": "missing selected file or dependency, malformed geometry, or known defective installed revision"},
              "official_source": lock["official_source"], "official_release": lock["official_release"],
              "official_archive_sha256": lock["official_archive_sha256"],
              "manifest_sha256": sha_file(manifest_path), "counts": counts,
              "models": models, "placements": placements, "files": catalog,
              "missing_installed": old_missing, "missing_official": current_missing,
              "missing_selected_ldraw": missing_selected,
              "missing_name_recovery": recovery,
              "missing_overlay": effective_missing,
              "overlay": pin, "duration_s": round(time.monotonic() - started, 3),
              "viewer": viewer,
              "visual_review_queue": visual_queue,
              "production_geometry_approved": False}
    atomic_json(out / "catalog.json", result)
    atomic_json(out / "summary.json", {"schema": "t084-ldraw-library-summary.v1",
                "status": result["status"], "official_release": result["official_release"],
                "counts": counts, "missing_selected_ldraw": missing_selected,
                "missing_name_recovery": recovery,
                "installed_missing_dependencies": old_missing,
                "overlay_missing_dependencies": effective_missing,
                "visual_review_ranked_files": len(visual_queue),
                "visual_review_automatic_queue": suspects,
                "duration_s": result["duration_s"],
                "production_geometry_approved": False})
    print(json.dumps({"status": result["status"], "counts": counts, "duration_s": result["duration_s"]}, ensure_ascii=False))
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sources", type=Path, required=True)
    ap.add_argument("--converter", type=Path, required=True)
    ap.add_argument("--studio", type=Path, default=Path("/Applications/Studio 2.0/ldraw"))
    ap.add_argument("--official", type=Path, required=True, help="extracted complete.zip/ldraw")
    ap.add_argument("--official-zip", type=Path, required=True)
    ap.add_argument("--mapping", type=Path, default=Path("/Applications/Studio 2.0/data/ldraw_lxfml_mapping.json"))
    ap.add_argument("--three", type=Path, required=True, help="existing Three.js 0.186.1 distribution")
    ap.add_argument("--lock", type=Path, default=LOCK_DEFAULT)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--timeout", type=int, default=90)
    opts = ap.parse_args()
    audit(opts)


if __name__ == "__main__":
    main()
