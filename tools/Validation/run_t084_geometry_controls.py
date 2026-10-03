#!/usr/bin/env python3
"""Run only the four approved T084 controls, with hash cache and bounded Blender."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

TOOLS=Path(__file__).resolve().parents[1]
ROOT=Path.home()/'Documents/LEGO-Space-RTS-Source-Models'
CONTROL=ROOT/'Preparation/T084-controls'
CASES=[
 ('4910-minifig',ROOT/'Rock_Raiders/4910 - Hover Scout/4910.lxf',
  CONTROL/'4910/blender-preparation/4910.mpd',CONTROL/'4910/geometry-fix/minifig',
  ['--part-range','0:11','--reverse-views'],CONTROL/'4910/geometry-diagnosis/front.png',
  CONTROL/'4910/geometry-diagnosis/side.png','Stud.io MPD · контрольний рендер'),
 ('7647-astronaut',ROOT/'Mars_Mission/7647 - MX-41 Switch Fighter/7647.lxf',
  CONTROL/'7647/geometry-diagnosis/7647-studio.mpd',CONTROL/'7647/geometry-fix/astronaut',
  ['--part-range','59:70'],CONTROL/'7647/geometry-diagnosis/astronaut/studio-front.png',
  CONTROL/'7647/geometry-diagnosis/astronaut/studio-right.png','Stud.io'),
 ('7317-large',CONTROL/'7317/geometry-diagnosis/7317-large-module-control.lxf',
  CONTROL/'7317/geometry-diagnosis/7317-large-module-studio.mpd',CONTROL/'7317/geometry-fix/large-module',
  ['--part-range','0:690'],CONTROL/'7317/geometry-diagnosis/large-module/studio-front.png',
  CONTROL/'7317/geometry-diagnosis/large-module/studio-side.png','Stud.io'),
 ('7317-flex',CONTROL/'7317/geometry-diagnosis/7317-flex-control.lxf',
  CONTROL/'7317/geometry-diagnosis/7317-flex-studio.mpd',CONTROL/'7317/geometry-fix/flex',
  ['--flex-only'],CONTROL/'7317/geometry-diagnosis/flex-studio/studio-front.png',
  CONTROL/'7317/geometry-diagnosis/flex-studio/studio-side.png','Stud.io · втратний експорт гнучких деталей'),
]


def fingerprint(paths):
    digest=hashlib.sha256()
    for path in paths:
        digest.update(str(path).encode());digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--case',choices=[x[0] for x in CASES],help='Run one control only')
    args=ap.parse_args()
    codes=[TOOLS/'lego_control_render.py',TOOLS/'lego_geometry_diagnostic.py',
           TOOLS/'lego_flex_geometry.py',TOOLS/'lego-geometry-corrections.json',
           TOOLS/'lego-variant-evidence.json',
           TOOLS/'blender/render_studio_mpd_control.py']
    for name,source,mpd,out,selection,front,side,kind in CASES:
        if args.case and name!=args.case:continue
        inputs=[source,mpd,front,side,*codes]
        key=fingerprint(inputs)
        manifest=out/'control-cache.json'
        if manifest.exists() and (out/'comparison.html').exists() and json.loads(manifest.read_text()).get('fingerprint')==key:
            print(json.dumps({'case':name,'status':'CACHE_HIT','output':str(out/'comparison.html')},ensure_ascii=False),flush=True)
            continue
        out.mkdir(parents=True,exist_ok=True)
        command=[sys.executable,str(TOOLS/'lego_control_render.py'),str(source),'--studio-mpd',str(mpd),
                 '--output',str(out),*selection,'--studio-front',str(front),'--studio-side',str(side),
                 '--reference-kind',kind,'--timeout','90']
        start=time.monotonic()
        result=subprocess.run(command,text=True,capture_output=True,timeout=130)
        seconds=round(time.monotonic()-start,3)
        if result.returncode:
            (out/'control-run.json').write_text(json.dumps({'status':'FAIL','seconds':seconds,'stderr':result.stderr[-3000:]},indent=2)+'\n')
            raise RuntimeError(f'{name} failed after {seconds}s: {result.stderr[-1000:]}')
        payload=json.loads(result.stdout.strip().splitlines()[-1]);payload['case']=name;payload['wall_seconds']=seconds
        manifest.write_text(json.dumps({'fingerprint':key,'case':name,'seconds':seconds,'result':payload},indent=2,ensure_ascii=False)+'\n')
        print(json.dumps(payload,ensure_ascii=False),flush=True)


if __name__=='__main__':
    try:main()
    except subprocess.TimeoutExpired as exc:print(f'T084_CONTROL_TIMEOUT: {exc}',file=sys.stderr);sys.exit(1)
    except Exception as exc:print(f'T084_CONTROL_FAIL: {exc}',file=sys.stderr);sys.exit(1)
