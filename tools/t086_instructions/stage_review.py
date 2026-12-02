"""Stage only the frozen successful baseline; never surface incomplete pilots as candidates."""
from pathlib import Path
import json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];OLD=ROOT/'GodotClient/InfrastructureReview/Examples';NEW=OLD.parent/'InstructionReview';ART=ROOT/'Artifacts/T086-Instruction-Based-2026-10-13'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def main():
 NEW.mkdir(exist_ok=True);(NEW/'Models').mkdir(exist_ok=True);(NEW/'References').mkdir(exist_ok=True)
 frozen=json.loads((ART/'eagle-preservation.json').read_text())
 e=next(x for x in json.loads((OLD/'manifest.json').read_text()) if x['stableId']==frozen['stableId'])
 assert sha(OLD/'review.gd')==frozen['reviewRuntimeSha256']
 assert sha(OLD/e['glb'][6:])==frozen['glbSha256']
 for name in ['project.godot','M7Post.gdshader','review.tscn']:shutil.copyfile(OLD/name,NEW/name)
 shutil.copyfile(OLD/'review.gd',NEW/'baseline_review.gd')
 for p in (OLD/'References').iterdir():
  if p.is_file():shutil.copyfile(p,NEW/'References'/p.name)
 model=OLD/e['glb'][6:];shutil.copyfile(model,NEW/e['glb'][6:]);shutil.copyfile(model.with_suffix('.glb.import'),(NEW/e['glb'][6:]).with_suffix('.glb.import'))
 # Asset version and every actual rendering/animation behaviour remain the original baseline.
 # New review UI has its own hash, and receipts identify geometry/presentation AND aspect.
 e.update(ready=True,reviewStatus='DIRECTOR_CHAT_VISUAL_SUCCESS_PRESERVED',qualityNote='Зовнішній вигляд успішний за рішенням директора. Геометрію й подання збережено. Формального ACCEPT ще немає.',reviewFilesSha256={n:sha(NEW/n) for n in ['baseline_review.gd','review.gd','project.godot','M7Post.gdshader','review.tscn']})
 e['preservedAssetVersion']=frozen['assetVersion'];assert e['version']==frozen['assetVersion']
 e['instructionSourceUrl']='https://www.lego.com/en-us/service/building-instructions/7690'
 e['instructionPdfUrls']=[p['url'] for p in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/instruction-sources.json').read_text())['sources'].values() if p['setNumber']=='7690']
 e['reviewVersion']=hashlib.sha256(json.dumps(e['reviewFilesSha256'],sort_keys=True).encode()).hexdigest()
 save(NEW/'manifest.json',[e]);save(NEW/'blocked-pilots.json',[{'stableId':a['canonicalObjectId'],'nameUa':a['nameUa'],'reason':a['specificLimitation'],'ready':False,'acceptAllowed':False} for a in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/instruction-sources.json').read_text())['assets'] if a['scope']=='FAILED_PILOT_SOURCE_BLOCKED'])
 print('STAGED: one frozen baseline; two blocked pilots excluded; no geometry export')
if __name__=='__main__':main()
