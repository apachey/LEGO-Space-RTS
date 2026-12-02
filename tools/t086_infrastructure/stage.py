"""Stage isolated candidates and one GDScript Godot review, never game bindings."""
from pathlib import Path
import json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Infrastructure-2026-10-12';PROJECT=ROOT/'GodotClient/InfrastructureReview'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 entries=[]
 journal=ART/'director-review.jsonl'
 if journal.exists():
  accepted=[json.loads(line) for line in journal.read_text().splitlines() if line and json.loads(line).get('decision')=='ACCEPT']
  assert not accepted,'Director-accepted infrastructure is frozen; do not broad-restage accepted versions.'
 registry=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())
 for design in registry['assets']:
  sid=design['identity']['stableId'];folder=ART/'Build'/sid;r=json.loads((folder/'candidate.json').read_text())
  assert r['stableId']==sid and r['glbSha256']==sha(folder/(sid+'.glb'))
  for source,dest in [(folder/(sid+'.blend'),ROOT/'ArtSource/M85'/sid/(sid+'.blend')),(folder/(sid+'.ldr'),ROOT/'ArtSource/M85'/sid/(sid+'.ldr')),(folder/'assembly.json',ROOT/'ArtSource/M85'/sid/'assembly.json'),(folder/(sid+'.glb'),ROOT/'GodotClient/Assets/M85'/sid/(sid+'.glb'))]:
   dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
  ref=r['visualReferences'][0];dest=PROJECT/'References'/(sid+'.png');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/ref['file'],dest)
  target=PROJECT/'Models'/(sid+'.glb');target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(folder/(sid+'.glb'),target)
  alternate=None
  air_folder=ART/'Build'/(sid+'.air')
  if air_folder.exists():
   alternate=json.loads((air_folder/'candidate.json').read_text())
   air_target=PROJECT/'Models'/(sid+'.air.glb');shutil.copy2(air_folder/(sid+'.air.glb'),air_target)
   source_folder=ROOT/'ArtSource/M85'/sid/'AirConfiguration';source_folder.mkdir(parents=True,exist_ok=True)
   for suffix in ('.blend','.ldr'):shutil.copy2(air_folder/(sid+'.air'+suffix),source_folder/(sid+'.air'+suffix))
   air_glb=ROOT/'GodotClient/Assets/M85'/sid/(sid+'.air.glb');shutil.copy2(air_target,air_glb)
   alternate.update(glb='res://Models/'+sid+'.air.glb')
  official_set='4990' if r['faction']=='RockRaiders' else '7317' if r['faction']=='Martians' else '7315' if sid.endswith(('solar_energy_array','field_systems_garage')) else '7690' if r['faction']=='Astronauts' else '7691'
  official_source=ART/(official_set+'-official-cover.png')
  if official_set=='7691':official_source=ROOT/'ArtSource/M85/T083/AlienMothershipV1/References/7691-lego-official-product.jpg'
  official_target=PROJECT/'References'/('official-'+official_set+official_source.suffix);shutil.copy2(official_source,official_target)
  render_files={name:sha(PROJECT/name) for name in ('review.gd','M7Post.gdshader','project.godot')}
  asset_version=hashlib.sha256(json.dumps({'ground':r['glbSha256'],'air':alternate['glbSha256'] if alternate else None,'mechanisms':r['mechanisms'],'reviewRuntime':sha(PROJECT/'review.gd'),'renderFiles':render_files,'designVersion':r['designVersion']},sort_keys=True).encode()).hexdigest()
  entry={**r,'glb':'res://Models/'+sid+'.glb','reference':'res://References/'+sid+'.png','referenceLabel':'Референс T082 · '+ref['status']+' · не офіційне фото та не нова 3D-модель','primarySource':r['sourceEvidence'][0]['instructionPdfs'][0]['url'] if r['sourceEvidence'] else '', 'ready':False,'reviewStatus':'BUILT_AWAITING_RENDER_QA','version':asset_version,'alternate':alternate,'officialReference':'res://References/'+official_target.name,'officialReferenceSet':official_set,'officialReferenceRotateClockwise':official_set=='7690','officialReferenceLabel':'Офіційний LEGO '+official_set+' · донор конструктивних мотивів, не точна копія всього набору'}
  entry['reviewRuntimeSha256']=sha(PROJECT/'review.gd')
  entry['renderFilesSha256']=render_files
  air_reference=ref.get('alternate')
  if air_reference:
   air_dest=PROJECT/'References'/(sid+'-air.png');shutil.copy2(ROOT/air_reference['file'],air_dest)
   entry['airReference']='res://References/'+air_dest.name;entry['airReferenceSha256']=air_reference['sha256']
  entries.append(entry)
  sidecar={**r,'assetVersion':asset_version,'alternateConfiguration':alternate,'sourceBlend':'ArtSource/M85/'+sid+'/'+sid+'.blend','runtimeGlb':'GodotClient/Assets/M85/'+sid+'/'+sid+'.glb','productionStatus':'ISOLATED_CANDIDATE_PENDING_RENDER_AND_DIRECTOR','directorVisualAccepted':False,'reviewProject':'GodotClient/InfrastructureReview','globalProductionAuthorized':False}
  dest=ROOT/'Content/Presentation/Assets'/(sid+'.asset.json');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(sidecar,ensure_ascii=False,indent=2)+'\n')
  (ROOT/'ArtSource/M85'/sid/'LDRAW_ATTRIBUTION.md').write_text('Independent project-authored LEGO assembly using pinned LDraw2026-08 moulds (CC BY4.0).\nCanonical mould closure/authors/licence headers are recorded in Artifacts/T086-Infrastructure-2026-10-12/catalog-input.json and mould-catalog.json. No donor unit meshes, blocked assets or source LXF were imported.\nConstruction category: '+r['constructionApproach']+'; inspiration sets: '+','.join(r['sourceSets'])+'.\nNo claim of exact official set reconstruction. Shape fit/clutch tolerances require physical verification; Godot visual acceptance is pending.\n')
 (PROJECT/'manifest.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
 for folder,prefix in [(PROJECT/'Models','res://Models/'),(ROOT/'GodotClient/Assets/M85','res://Assets/M85/')]:
  paths=list(folder.glob('*.glb')) if folder.name=='Models' else [folder/e['stableId']/(e['stableId']+suffix+'.glb') for e in entries for suffix in ('','.air') if (folder/e['stableId']/(e['stableId']+suffix+'.glb')).exists()]
  for glb in paths:
   resource=prefix+str(glb.relative_to(folder));imported='res://.godot/imported/'+glb.name+'-'+hashlib.md5(resource.encode()).hexdigest()+'.scn'
   settings='[remap]\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="'+imported+'"\n\n[deps]\nsource_file="'+resource+'"\ndest_files=["'+imported+'"]\n\n[params]\nnodes/root_scale=1.0\nnodes/apply_root_scale=true\nmeshes/generate_lods=false\nmeshes/ensure_tangents=true\nmeshes/create_shadow_meshes=true\nmeshes/force_disable_compression=true\nanimation/import=true\nanimation/fps=30\nanimation/remove_immutable_tracks=true\nimport_script/path=""\n'
   glb.with_suffix('.glb.import').write_text(settings)
 print('STAGED',len(entries),'isolated candidates, acceptance disabled until renderer QA')
if __name__=='__main__':main()
