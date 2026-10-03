#!/usr/bin/env python3
"""Apply only evidence-backed, source-hash-bound T084 control MPD corrections.

Outputs remain diagnostic. The trusted Stud.io control and converter inputs are
never edited. General mapping rules are deliberately not inferred from one set.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lego_geometry_diagnostic import mpd_root_rows  # noqa: E402
from t084_source_geometry_audit import flattened, matrix_delta, row_matrix  # noqa: E402


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def correct(source4910, source7310, ref4910, rec, output):
    audit = json.loads((Path(__file__).resolve().parents[2] / "Artifacts/T084-Pipeline-Recovery/source-geometry-audit.json").read_text())
    original = {}
    for number, path in (("4910", source4910), ("7310", source7310)):
        if sha(path) != audit["controls"][number]["source_sha256"]:
            raise ValueError(f"{number}: source changed since audit")
        original[number] = (rec / number / f"{number}-lxf2ldr.mpd")
    if sha(ref4910) != audit["references"]["4910_studio_mpd_sha256"]:
        raise ValueError("4910 reference changed since audit")
    reference_rows, _ = mpd_root_rows(ref4910)
    baseline = flattened(original["4910"])
    traced = {p["ref"]: p for p in json.loads((rec / "4910/provenance.json").read_text())}
    edits = []
    text4910 = original["4910"].read_text()
    for ref in ("1", "3", "4", "32"):
        row = traced[ref]["rows"][0]
        words = row.split(maxsplit=14)
        reference = reference_rows[int(ref)]
        if words[1] != reference[1] or words[-1].lower() != reference[-1].lower():
            raise ValueError(f"4910 part:{ref}: correction identity mismatch")
        if ref in ("1", "3", "4"):
            # All three are children of technical assembly_0, whose verified
            # parent transform is a pure (50,-72,10) LDU translation.
            world = baseline[" ".join(words)]
            if len(world) != 1:
                raise ValueError(f"4910 part:{ref}: non-unique placement")
            local = row_matrix(words)
            offset = [world[0][i][3] - local[i][3] for i in range(3)]
            if max(abs(offset[i] - (50., -72., 10.)[i]) for i in range(3)) > .0001:
                raise ValueError(f"4910 part:{ref}: unexpected technical parent transform")
            corrected = reference.copy()
            for i in range(3):
                corrected[2 + i] = str(float(corrected[2 + i]) - offset[i])
        else:
            # Same printed .dat, same world origin; reference has the verified
            # 180-degree orientation. Scope this correction to 4910 part:32.
            world = baseline[" ".join(words)]
            if len(world) != 1 or matrix_delta(world[0], row_matrix(reference))["origin_delta_ldu"] > .001:
                raise ValueError("4910 part:32 origin mismatch")
            corrected = reference.copy()
        corrected[0], corrected[1], corrected[-1] = words[0], words[1], words[-1]
        replacement = " ".join(corrected)
        if text4910.count(row) != 1:
            raise ValueError(f"4910 part:{ref}: original row not unique")
        text4910 = text4910.replace(row, replacement, 1)
        edits.append({"set": "4910", "part": f"part:{ref}", "old": row, "new": replacement,
                      "evidence": "trusted Stud.io reference; 3818/3820 local placement additionally repeated in 7647" if ref != "32" else
                      "identical printed LDraw file, 180-degree color-region difference vs trusted Stud.io reference"})

    text7310 = original["7310"].read_text()
    source_parts = {p["ref"]: p for p in json.loads((rec / "7310/provenance.json").read_text())}
    for ref, previous, replacement, evidence in (
        ("15", "3957b.dat", "3957a.dat", "BrickLink 7310 sealed-set inventory specifies rounded-top antenna; LDraw 3957a is rounded, 3957b is flat"),
        ("27", "3942b.dat", "3942c.dat", "BrickLink 7310 sealed-set inventory specifies black 3942c open stud; LDraw 3942b has axlehole teeth"),
    ):
        old = source_parts[ref]["rows"][0]
        if old.split()[-1].lower() != previous or text7310.count(old) != 1:
            raise ValueError(f"7310 part:{ref} original mapping unexpected")
        new = old.removesuffix(previous) + replacement
        text7310 = text7310.replace(old, new, 1)
        edits.append({"set": "7310", "part": f"part:{ref}", "old": old, "new": new, "evidence": evidence})

    output.mkdir(parents=True, exist_ok=True)
    target4910, target7310 = output / "4910-lxf2ldr-corrected-diagnostic.mpd", output / "7310-lxf2ldr-corrected-diagnostic.mpd"
    target4910.write_text(text4910)
    target7310.write_text(text7310)
    # Structural regression: exactly the named leaves changed; all other
    # source rows, colours, groups, and canonical Stud.io input stay intact.
    regression = {}
    for number, target in (("4910", target4910), ("7310", target7310)):
        before, after = flattened(original[number]), flattened(target)
        expected = 48 if number == "4910" else 39
        if sum(map(len, before.values())) != expected or sum(map(len, after.values())) != expected:
            raise ValueError(f"{number}: placement count regression")
        prior_colors = sorted((r.split()[1] for r in before for _ in before[r]))
        next_colors = sorted((r.split()[1] for r in after for _ in after[r]))
        if prior_colors != next_colors:
            raise ValueError(f"{number}: LDraw palette regression")
        unchanged = 0
        changed_refs = {e["part"] for e in edits if e["set"] == number}
        for item in json.loads((rec / number / "provenance.json").read_text()):
            ref = "part:" + item["ref"]
            if ref in changed_refs:
                continue
            key = " ".join(item["rows"][0].split(maxsplit=14))
            if len(before.get(key, [])) != 1 or len(after.get(key, [])) != 1:
                raise ValueError(f"{number} {ref}: unchanged placement lost")
            delta = matrix_delta(before[key][0], after[key][0])
            if delta["origin_delta_ldu"] > .00001 or delta["rotation_max_matrix_delta"] > .000001:
                raise ValueError(f"{number} {ref}: unchanged world transform regressed")
            unchanged += 1
        regression[number] = {"unchanged_world_placements_identical": unchanged,
                              "changed_placements": len(changed_refs), "placement_count": expected,
                              "palette_identical": True}
        if number == "4910":
            for edit in (e for e in edits if e["set"] == number):
                ref = edit["part"].split(":")[1]
                matrix = after[" ".join(edit["new"].split(maxsplit=14))][0]
                delta = matrix_delta(matrix, row_matrix(reference_rows[int(ref)]))
                if delta["origin_delta_ldu"] > .001 or delta["rotation_max_matrix_delta"] > .00001:
                    raise ValueError(f"4910 part:{ref}: correction did not match reference: {delta}")
    report = {"status": "DIAGNOSTIC_ONLY", "trusted_reference_untouched_sha256": sha(ref4910),
              "inputs": {number: sha(path) for number, path in original.items()},
              "outputs": {"4910": sha(target4910), "7310": sha(target7310)},
              "edits": edits, "regression": regression, "production_geometry_approved": False}
    (output / "corrections.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("source4910", "source7310", "ref4910", "recovery", "output"):
        ap.add_argument("--" + name, type=Path, required=True)
    a = ap.parse_args()
    result = correct(a.source4910, a.source7310, a.ref4910, a.recovery, a.output)
    print(json.dumps({"edits": len(result["edits"]), "status": result["status"]}))


if __name__ == "__main__":
    main()
