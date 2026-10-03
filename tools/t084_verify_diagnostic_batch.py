#!/usr/bin/env python3
"""Check derived MPD coverage and packed dependency closure for 4970/7646."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

from t084_ldraw_library_qa import Library, closure, sha_file


def sections(text):
    result = {}
    name = None
    body = []
    for line in text.splitlines(keepends=True):
        if line.startswith("0 FILE "):
            if name is not None:
                result[name] = "".join(body)
            name = line[7:].strip()
            body = []
        else:
            body.append(line)
    if name is not None:
        result[name] = "".join(body)
    return result


def verify(catalog_path, overlay_path, outputs):
    catalog = json.loads(catalog_path.read_text())
    models = {x["set"]:x for x in catalog["models"]}
    library = Library(overlay_path, False)
    result = {}
    for set_id in ("4970","7646"):
        source = catalog_path.parent / "converted"
        raw = (source/f"{set_id}.mpd").read_text()
        derived_path = source/f"{set_id}-diagnostic.mpd"
        derived = derived_path.read_text()
        packed_path = source/f"{set_id}-diagnostic.mpd_Packed.mpd"
        packed = packed_path.read_text()
        materialization = json.loads((source/f"{set_id}-diagnostic.json").read_text())
        browser = json.loads((outputs/f"{set_id}-diagnostic.json").read_text())
        original_sections, changed_sections = sections(raw), sections(derived)
        nonflex = [name for name in original_sections if "_flexible_" not in name]
        unchanged = all(original_sections[name]==changed_sections.get(name) for name in nonflex)
        source_count = models[set_id]["source_parts"]
        flex_count = len(materialization["flexible_parts"])
        refs = set(re.findall(r"^1 [^\n]+ ([^\s]+\.dat)$",derived,re.I|re.M))
        unresolved = sorted(name for name in refs if not library.resolve(name))
        roots = {library.resolve(name) for name in refs if library.resolve(name)}
        graph,missing = closure(library,roots,{})
        packed_files = {name.lower() for name in sections(packed)}
        absent_packed = sorted(set(graph)-packed_files)
        errors=[]
        if not unchanged:errors.append("nonflex source transforms/colors changed")
        if "ls01.dat" in derived:errors.append("unmaterialized LSynth control remains")
        if unresolved or missing or absent_packed:errors.append("unresolved/unpacked dependency")
        if browser["partParents"]!=source_count or browser["flexSourceParts"]!=flex_count:errors.append("browser source coverage changed")
        if browser["missingResources"]:errors.append("browser Loader missing resources")
        result[set_id] = {"status":"PASS" if not errors else "FAIL", "source_parts":source_count,
            "nonflex_source_parts":source_count-flex_count, "unchanged_nonflex_mpd_sections":unchanged,
            "flex_source_parts":flex_count,"official_section_nodes":browser["flexSectionNodes"],
            "unique_packed_library_files":len(graph),"unresolved_selected_files":unresolved,
            "missing_transitive_dependencies":missing,"missing_packed_sections":absent_packed,
            "raw_mpd_sha256":sha_file(source/f"{set_id}.mpd"),
            "diagnostic_mpd_sha256":sha_file(derived_path),"packed_mpd_sha256":sha_file(packed_path),
            "glb_sha256":sha_file(outputs/f"{set_id}-diagnostic.glb"),
            "errors":errors,"production_geometry_approved":False}
    return {"schema":"t084-diagnostic-batch-verification.v1","sets":result}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--catalog",type=Path,required=True)
    ap.add_argument("--overlay",type=Path,required=True)
    ap.add_argument("--outputs",type=Path,required=True)
    ap.add_argument("--report",type=Path,required=True)
    args=ap.parse_args()
    report=verify(args.catalog,args.overlay,args.outputs)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v["status"] for k,v in report["sets"].items()}))
    sys.exit(0 if all(x["status"]=="PASS" for x in report["sets"].values()) else 1)
