"""Run the verified 4910 split-import workflow from Blender's Text Editor."""
from pathlib import Path
import bpy

if not bpy.data.filepath:
    raise RuntimeError("Open a Hover Scout .blend before running this Text Editor script")
root = Path(bpy.data.filepath).resolve().parents[3]
script = root / "tools/blender/import_4910_split.py"
exec(compile(script.read_text(encoding="utf-8"), str(script), "exec"))
