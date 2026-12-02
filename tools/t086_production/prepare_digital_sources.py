"""Repeatable read-only input preparation for source-first infrastructure.

Reuses frozen T084 conversion/provenance and world-parent resolution. It verifies
coverage against the actual original LXF, never edits that LXF or reconciliation,
and snapshots the licensed canonical closure for offline rebuilds.
"""
import collections,hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14'
PRIVATE=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models')
sys.path.insert(0,str(ROOT/'tools'));from lego_prepare import read_lxf
sys.path.insert(0,str(ROOT/'tools/t084_production_batch'));from world_rows import world_rows
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main(keys):
 records={};dest=ART/'Sources';dest.mkdir(exist_ok=True)
 for key in keys:
  candidates=list(PRIVATE.glob('*/*/'+key+'.lxf'));assert len(candidates)==1,(key,'Original LXF missing/ambiguous')
  lxf=candidates[0];native,_thumbnail=read_lxf(lxf)
  converted=ROOT/'Artifacts/T084-Library-QA/converted';mpd=converted/(key+'.mpd');provenance=converted/(key+'-provenance.json')
  parts=json.loads(provenance.read_text());source_parts={p['id']:p for p in native['parts']}
  assert {str(p['ref']) for p in parts}=={k.split(':')[-1] for k in source_parts},'Source coverage changed'
  for p in parts:assert p['designID']==source_parts['part:'+p['ref']]['design_id'],('Source identity changed',key,p['ref'])
  lookup=collections.defaultdict(collections.deque)
  for p in parts:
   for row in p['rows']:lookup[row.strip()].append(p['ref'])
  lines=[]
  for line in mpd.read_text().splitlines():
   if lookup[line.strip()]:lines.append('0 !T084_SOURCE_REF '+lookup[line.strip()].popleft())
   lines.append(line)
  resolved=world_rows('\n'.join(lines));assert set(resolved)=={str(p['ref']) for p in parts}
  output=dest/(key+'-world-rows.json');text=json.dumps(resolved)+'\n'
  # Stable data; don't overwrite a changed source silently after construction.
  if output.exists():assert json.loads(output.read_text())==resolved,'Prepared source differs; review a new version'
  else:output.write_text(text)
  shutil.copyfile(provenance,dest/(key+'-provenance.json'))
  records[key]={'originalLxf':str(lxf),'originalLxfSha256':sha(lxf),'originalPartCount':len(source_parts),
   'convertedMpd':str(mpd.relative_to(ROOT)),'convertedMpdSha256':sha(mpd),'provenance':str(provenance.relative_to(ROOT)),'provenanceSha256':sha(provenance),
   'resolvedWorldRows':str(output.relative_to(ROOT)),'resolvedRowsSha256':sha(output),'officialModelClaim':False,
   'rights':'User-supplied private digital placement witness, verified against official instructions. Original CAD author/reuse licence not inferred; original LXF not redistributed or published. Runtime moulds retain their independent LDraw licences.'}
 # Persist exactly the used pinned geometry closure and explicit alias witness.
 catalog=json.loads((ART/'mould-catalog-v3.json').read_text());cfg=json.loads((ART/'catalog-input.json').read_text())
 library=Path(cfg['official']);closure=dest/'LDraw';hashes={}
 for name in sorted(set(catalog['dependencies'])|{'parts/30499.dat'}):
  source=Path(cfg.get('sourceOverrides',{}).get(name,library/name));target=closure/name;target.parent.mkdir(parents=True,exist_ok=True)
  assert sha(source)==cfg['expected'][name],('Pinned source changed',name)
  if target.exists():assert sha(target)==sha(source)
  else:shutil.copyfile(source,target)
  if name!='LDConfig.ldr':assert '!LICENSE' in source.read_text(),'Unattributed mould '+name
  hashes[name]=sha(target)
 records['canonicalClosure']={'path':str(closure.relative_to(ROOT)),'filesSha256':hashes,'archiveSha256':cfg['archiveSha256'],
  'original126MouldHashesModified':False,'newDependencyInstalled':False}
 (dest/'construction-inputs.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
 cfg['official']=str(closure);cfg['sourceOverrides']={}
 (ART/'offline-catalog-input.json').write_text(json.dumps(cfg)+'\n')
 print('PREPARED',list(keys),'full original-source coverage;',len(hashes),'licensed files snapshotted; frozen originals unchanged')
if __name__=='__main__':main(sys.argv[1:] or ['4990','7317','7315','7690'])
