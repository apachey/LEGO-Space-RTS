#!/usr/bin/env python3
"""Stage the 4910 direct-GLB control without copying private LEGO sources into Git."""

import argparse
from pathlib import Path
import shutil


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--three", type=Path, required=True, help="Three.js 0.186.1 package directory")
    parser.add_argument("--overlay", type=Path, required=True, help="validated LDraw overlay directory")
    parser.add_argument("--reference-mpd", type=Path, required=True, help="trusted Stud.io 4910 MPD")
    parser.add_argument("--packed-mpd", type=Path, required=True, help="packed copy of trusted Stud.io MPD")
    parser.add_argument("--diagnostic-mpd", type=Path, help="optional 7310 Lxf2ldr diagnostic MPD")
    parser.add_argument("--diagnostic-packed-mpd", type=Path, help="optional packed copy of that 7310 MPD")
    args = parser.parse_args()
    if bool(args.diagnostic_mpd) != bool(args.diagnostic_packed_mpd):
        parser.error("provide both --diagnostic-mpd and --diagnostic-packed-mpd")
    source = Path(__file__).resolve().parent
    work = args.work_dir.resolve()
    if work.exists() and any(work.iterdir()):
        parser.error("--work-dir must be empty; existing evidence is never overwritten")
    for candidate in (args.three, args.overlay, args.reference_mpd, args.packed_mpd, args.diagnostic_mpd, args.diagnostic_packed_mpd):
        if candidate is None:
            continue
        if not candidate.exists():
            parser.error(f"missing input: {candidate}")
    if not (args.three / "examples/jsm/exporters/GLTFExporter.js").is_file():
        parser.error("Three.js package lacks official GLTFExporter.js")
    if not (args.three / "examples/jsm/loaders/GLTFLoader.js").is_file():
        parser.error("Three.js package lacks official GLTFLoader.js")
    for dirname in ("models", "vendor", "output", "logs"):
        (work / dirname).mkdir(parents=True, exist_ok=True)
    for filename in ("server.mjs", "export.html", "compare.html", "structural.html", "7310_diagnostic.html"):
        shutil.copy2(source / filename, work / filename)
    for target, path in (
        (work / "vendor/three", args.three),
        (work / "overlay", args.overlay),
        (work / "models/4910-reference.mpd", args.reference_mpd),
        (work / "models/4910-packed.mpd", args.packed_mpd),
    ):
        target.symlink_to(path.resolve(), target_is_directory=path.is_dir())
    if args.diagnostic_mpd:
        (work / "models/7310-diagnostic.mpd").symlink_to(args.diagnostic_mpd.resolve())
        (work / "models/7310-packed.mpd").symlink_to(args.diagnostic_packed_mpd.resolve())
    print(work)


if __name__ == "__main__":
    main()
