#!/usr/bin/env python3
"""Group library revision candidates by evidence and source impact."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import argparse


def triage(catalog):
    groups=defaultdict(list)
    for key,row in catalog["files"].items():
        if not key.startswith("parts/") or key.count("/")!=1 or row["installed"] is None:
            continue
        official=row["official"]
        if official is None:
            kind="no_official_counterpart"
        elif row["geometry_equivalent_to_official"]:
            kind="same_recursive_geometry"
        else:
            delta=row.get("revision_delta",{})
            bounds=delta.get("direct_bounds_max_delta_ldu") or 0
            tris=delta.get("triangle_count",0)
            if row["geometry_status"]=="BLOCKED":
                kind="verified_overlay_repair" if row.get("effective_geometry_status")=="PASS" else "known_blocker"
            elif bounds>0.01 or tris:kind="direct_geometry_candidate"
            else:kind="transitive_or_winding_candidate"
        impact=len(row["used_by_source_parts"])
        if not impact and kind!="known_blocker":continue
        delta=row.get("revision_delta",{})
        risk=(1000 if kind=="known_blocker" else 0)+(250 if kind=="direct_geometry_candidate" else 0)
        risk+=min(200,abs(delta.get("triangle_count",0)))+min(200,delta.get("direct_bounds_max_delta_ldu") or 0)
        if row["installed"]["bfc"]=="UNCERTIFIED":risk+=100
        if "direct_inconsistent_winding_edges" in row["reasons"]:risk+=80
        groups[kind].append({"file":key,"source_placements":impact,
            "sets":sorted({n.split(":")[0] for n in row["used_by_source_parts"]}),
            "risk_score":round(risk+min(500,impact),2),
            "installed_revision":row["installed"]["revision"],
            "official_revision":official["revision"] if official else None,
            "triangle_delta":delta.get("triangle_count"),
            "direct_bounds_max_delta_ldu":delta.get("direct_bounds_max_delta_ldu"),
            "reason":row["reasons"]})
    for rows in groups.values():rows.sort(key=lambda x:(-x["risk_score"],x["file"]))
    summary={key:{"files":len(rows),"source_placements":sum(r["source_placements"] for r in rows)} for key,rows in groups.items()}
    return {"schema":"t084-library-triage.v1","status":"DIAGNOSTIC_ONLY",
        "interpretation":"Revision/hash differences are candidates; no group proves a defective mold.",
        "summary":summary,"groups":dict(groups)}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--catalog",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    result=triage(json.loads(args.catalog.read_text()))
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result["summary"],ensure_ascii=False))
