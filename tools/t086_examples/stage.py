"""Only three versioned exemplars; no normal-game asset or old review mutation."""
from pathlib import Path
import json,hashlib,shutil,sys
from architecture import IDS
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13';PROJECT=ROOT/'GodotClient/InfrastructureReview/Examples'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 build=ART/(sys.argv[1] if len(sys.argv)>1 else 'BuildArchitectureV1');entries=[]
 old={r['stableId']:r for r in json.loads((PROJECT.parent/'manifest.json').read_text())}
 for sid in IDS:
  folder=build/sid;r=json.loads((folder/'candidate.json').read_text());dest=PROJECT/'Models'/(sid+'.glb');dest.parent.mkdir(exist_ok=True);shutil.copy2(folder/(sid+'.glb'),dest)
  source=ROOT/'ArtSource/M85'/sid/'Examples'/build.name;source.mkdir(parents=True,exist_ok=True)
  for suffix in ['.blend','.ldr']:shutil.copy2(folder/(sid+suffix),source/(sid+suffix))
  for n in ['assembly.json','candidate.json']:shutil.copy2(folder/n,source/n)
  refs=PROJECT/'References';refs.mkdir(exist_ok=True);prev=old[sid]
  for field in ['reference','officialReference']:
   f=PROJECT.parent/prev[field][6:];shutil.copy2(f,refs/f.name)
  files={n:sha(PROJECT/n) for n in ['review.gd','project.godot','M7Post.gdshader']}
  refhash={str(f.relative_to(PROJECT)):sha(f) for f in refs.iterdir() if f.is_file()};files.update(refhash)
  version=hashlib.sha256(json.dumps(dict(glb=r['glbSha256'],mechanisms=r['mechanisms'],scenario=r['mechanicalScenario'],renderFiles=files,design=r['designVersion']),sort_keys=True).encode()).hexdigest()
  r.update(glb='res://Models/'+sid+'.glb',reference=prev['reference'],officialReference=prev['officialReference'],officialReferenceRotateClockwise=prev.get('officialReferenceRotateClockwise',False),officialReferenceSet=prev['officialReferenceSet'],officialReferenceLabel=prev['officialReferenceLabel'],primarySource=prev['primarySource'],ready=False,reviewStatus='INTERNAL_VISUAL_QA',reviewRuntimeSha256=files['review.gd'],renderFilesSha256=files,version=version,alternate=None)
  if sid.endswith('mb01_eagle_command_base'):
   r['officialReference']='res://References/official-7690-instruction-details.png';r['officialReferenceRotateClockwise']=False;r['officialReferenceLabel']='Офіційна інструкція LEGO7690, сторінки49/73: transfer-станція й А-подібна опора. Адаптація, точна копія не підтверджена.'
  if sid.endswith('resonance_core'):r['officialReference']=r['reference'];r['officialReferenceLabel']='Візуальна ціль T082 · оригінальна ETX-архітектура; офіційного набору цієї будівлі немає.'
  r['qualityNote']={'building.ast.mb01_eagle_command_base':'Незавершено: нормалі далекого LOD; пропорції та підключення труб ще потребують перевірки.','building.rock_raiders.ore_processing_plant':'Незавершено: щока не прикріплена до правильних осей несучих деталей; вихід руди не з’єднаний із камерою.','building.ali.resonance_core':'Незавершено: кільце основи не відповідає цілі, шарнір latch і видимий шлях Commit ще не підтверджені.'}[sid]
  quality_file=ART/'v3-visual-readiness.json'
  if build.name=='BuildArchitectureV3' and quality_file.exists():
   q=json.loads(quality_file.read_text())[sid];assert q['glbSha256']==r['glbSha256']
   r.update(ready=q['completeCandidate'],reviewStatus=q['status'],qualityNote=q['noteUa'],candidateStatus=q['status'])
  else:r['reviewStatus']='INCOMPLETE_ARCHITECTURE_REVIEW_REQUIRED'
  entries.append(r)
  resource=r['glb'];imported='res://.godot/imported/'+dest.name+'-'+hashlib.md5(resource.encode()).hexdigest()+'.scn'
  dest.with_suffix('.glb.import').write_text('[remap]\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="'+imported+'"\n\n[deps]\nsource_file="'+resource+'"\ndest_files=["'+imported+'"]\n\n[params]\nnodes/root_scale=1.0\nnodes/apply_root_scale=true\nmeshes/generate_lods=false\nmeshes/force_disable_compression=true\n')
 (PROJECT/'manifest.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n');print('ISOLATED THREE',build.name)
if __name__=='__main__':main()
