"""Optional CPU-only private review render. Run through bounded lego_prepare."""
from pathlib import Path
import sys
import bpy

scene=bpy.data.scenes['Review_Preparation']
bpy.context.window.scene=scene
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12
scene.render.filepath=str(Path(sys.argv[sys.argv.index('--')+1]).resolve())
bpy.ops.render.render(write_still=True)
path=Path(scene.render.filepath)
if not path.is_file() or path.read_bytes()[:8]!=b'\x89PNG\r\n\x1a\n':
    raise RuntimeError('CPU preview PNG missing or invalid')
print('LEGO CPU PREVIEW PASS')
