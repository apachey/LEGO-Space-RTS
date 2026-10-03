# T084 direct GLB control (4910 only)

This is an isolated engineering control for the **trusted Stud.io 4910 MPD**,
with an optional `DIAGNOSTIC_ONLY` 7310 path from the existing Lxf2ldr MPD. It
does not change game assets. It preserves each
LDraw placement as a named `Part_NN_id` node below an assembly root and a
`SourceFrame_LDraw_to_Godot` node. The root is identity; the source frame
applies the established 0.016 Godot units per LDU and coordinate conversion.

Stage into an empty private directory:

```sh
python3 tools/t084_direct_glb/stage.py \
  --work-dir /private/tmp/t084-4910-glb-clean \
  --three /path/to/three-0.186.1 \
  --overlay /path/to/validated-ldraw-overlay \
  --reference-mpd /path/to/trusted-studio-4910.mpd \
  --packed-mpd /path/to/packed-trusted-studio-4910.mpd \
  --diagnostic-mpd /path/to/existing-7310-lxf2ldr.mpd \
  --diagnostic-packed-mpd /path/to/existing-packed-7310.mpd
cd /private/tmp/t084-4910-glb-clean
T084_PORT=8768 node server.mjs
```

Visit `http://127.0.0.1:8768/` and click the export button; visit
`/compare.html` for side-by-side re-import and `/structural.html` for the
authoritative part hierarchy and oriented triangle/material audit. Visit
`/7310_diagnostic.html` for the optional diagnostic 7310 export. The server listens only on
`127.0.0.1`; outputs are written to `output/` and `logs/`. The packed MPD must
have been built from that same trusted Stud.io MPD using the previously
validated official `packLDrawModel.mjs` path.

The two GLBs can be copied into an otherwise empty Godot 4.7.1 project at
`assets/4910-HoverScout.glb` and `assets/4910-Station.glb`. Run its import,
then run `godot --headless --disable-crash-handler --path PROJECT --script
/ABSOLUTE/REPO/tools/t084_direct_glb/godot_audit.gd`. Godot may need its normal user-data
directory outside the filesystem sandbox. This audit reads the imported scenes;
it does not open the game project.

The old visual comparator intentionally reports `REVIEW` for a mesh-node count
change inside two station print parts. The stricter `/structural.html` check
compares each oriented triangle and its material under the named part parent;
it passes and detects injected vertex, color, opacity and hierarchy defects.
7310 retains unresolved physical variants and prints, and its GLB is never a
production asset. See `Docs/Development/T084_DIRECT_GLB_RECOVERY.md`.
