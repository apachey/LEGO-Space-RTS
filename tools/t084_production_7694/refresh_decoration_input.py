"""Refresh only decoration implementation hashes; never reconstruct the vehicle."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T084-Production-7694'
def main():
 original=json.loads((ROOT/'Artifacts/T084-7694-Decoration-Correction/before-input.json').read_text())
 current=json.loads((OUT/'input.json').read_text())
 assert current['parts']==original['parts'] and current['productionAssembly']==original['productionAssembly'],'Physical assembly changed'
 for name in ['paint.py','decals.py','decoration_frames.py']:
  p=Path(__file__).with_name(name).resolve();current['inputHashes'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
 (OUT/'input.json').write_text(json.dumps(current,indent=2)+'\n')
 print('7694 appearance hashes refreshed; physical assembly unchanged')
if __name__=='__main__':main()
