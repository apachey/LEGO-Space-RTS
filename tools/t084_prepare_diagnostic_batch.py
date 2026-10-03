#!/usr/bin/env python3
"""Prepare 4970/7646 diagnostic MPDs with shared overlay and bounded cache."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import time

from t084_ldraw_library_qa import Library, closure, graph_fingerprints, sha_bytes, sha_file, atomic_json
from t084_materialize_lsynth import materialize
from t084_verify_diagnostic_batch import sections


def prepare(catalog_path, sources, official, packer, timeout):
    catalog = json.loads(catalog_path.read_text())
    models = {m["set"]:m for m in catalog["models"]}
    output = catalog_path.parent / "converted"
    overlay = Path(catalog["overlay"]["path"])
    library = Library(overlay, False)
    cache_path = output / "diagnostic-stage-cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.is_file() else {}
    results = {}
    for set_id in ("4970","7646"):
        model = models[set_id]
        source = sources / model["source_file"]
        raw = output/f"{set_id}.mpd"
        derived = output/f"{set_id}-diagnostic.mpd"
        packed = output/f"{set_id}-diagnostic.mpd_Packed.mpd"
        family = "60169" if set_id=="4970" else "57539"
        segment_names = ("60169k01.dat","60169k02.dat") if set_id=="4970" else ("57539k01.dat","57539k02.dat")
        segment_roots = {library.resolve(n) for n in segment_names}
        if None in segment_roots:
            raise ValueError(f"missing official flex section {set_id}")
        segment_graph, missing = closure(library,segment_roots,{})
        if missing:
            raise ValueError(f"flex section dependency missing: {missing}")
        segment_fingerprint,_ = graph_fingerprints(segment_graph,{})
        common = [sha_file(raw),sha_file(source),sha_file(Path(__file__)),sha_file(packer),
                  sha_file(Path(__file__).with_name("t084_materialize_lsynth.py")),
                  sha_file(official/"parts"/(family+".dat")),model["overlay_fingerprint"],
                  sorted((key,segment_fingerprint[key]) for key in segment_roots)]
        key = sha_bytes(json.dumps(common,sort_keys=True).encode())
        prior=cache.get(set_id,{})
        hit=(prior.get("key")==key and derived.is_file() and packed.is_file() and
             prior.get("derived_sha256")==sha_file(derived) and prior.get("packed_sha256")==sha_file(packed))
        elapsed=0.0
        if not hit:
            start=time.monotonic()
            materialization=materialize(raw,source,official,derived)
            if len(materialization["flexible_parts"]) != (1 if set_id=="4970" else 3):
                raise ValueError(f"unexpected flexible Part coverage {set_id}")
            cmd=["node",str(packer),f"models/{set_id}-diagnostic.mpd"]
            run=subprocess.run(cmd,cwd=overlay,capture_output=True,text=True,timeout=timeout)
            log=output/f"{set_id}-diagnostic-pack.log"
            log.write_text(f"$ {' '.join(cmd)}\nexit={run.returncode}\n"+run.stdout+run.stderr)
            if run.returncode or re.search(r"(?:missing|error)",run.stdout+run.stderr,re.I):
                raise RuntimeError(f"packer failed or omitted dependency: {log}")
            elapsed=time.monotonic()-start
        raw_derived=derived.read_text()
        if "ls01.dat" in raw_derived:
            raise ValueError(f"unmaterialized LSynth control {set_id}")
        old_sections,new_sections=sections(raw.read_text()),sections(raw_derived)
        if any(body!=new_sections.get(name) for name,body in old_sections.items() if "_flexible_" not in name):
            raise ValueError(f"non-flexible source records changed {set_id}")
        refs=set(re.findall(r"^1 [^\n]+ ([^\s]+\.dat)$",raw_derived,re.I|re.M))
        roots={library.resolve(name) for name in refs}
        if None in roots:
            raise ValueError(f"selected LDraw part unresolved {set_id}")
        graph,missing=closure(library,roots,{})
        embedded={name.lower() for name in sections(packed.read_text())}
        if missing or set(graph)-embedded:
            raise ValueError(f"packed LDraw closure incomplete {set_id}: {missing}, {sorted(set(graph)-embedded)[:4]}")
        cache[set_id]={"key":key,"derived_sha256":sha_file(derived),"packed_sha256":sha_file(packed)}
        results[set_id]={"status":"DIAGNOSTIC_READY","cache_hit":hit,"preparation_s":round(elapsed,3),
            "source_parts":model["source_parts"],"flexible_source_parts":1 if set_id=="4970" else 3,
            "library_closure_files":len(graph),"missing_dependencies":0,"production_geometry_approved":False}
    atomic_json(cache_path,cache)
    atomic_json(catalog_path.parent/"diagnostic-stage.json",{"schema":"t084-diagnostic-stage.v1","sets":results})
    return results


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--catalog",type=Path,required=True)
    ap.add_argument("--sources",type=Path,required=True)
    ap.add_argument("--official",type=Path,required=True)
    ap.add_argument("--packer",type=Path,required=True)
    ap.add_argument("--timeout",type=int,default=45)
    args=ap.parse_args()
    print(json.dumps(prepare(args.catalog,args.sources,args.official,args.packer,args.timeout),ensure_ascii=False))
