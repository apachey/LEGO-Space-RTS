"""Stage only a QA-passing7694 candidate; keep historical batch/acceptance untouched."""
from pathlib import Path
import sys,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/Validation'))
from validate_t084_7694 import OUT,KEY,read,sha

def main():
    qa=read(OUT/'geometry-qa.json');assert qa['status']=='PASS' and qa['completeness']=='PASS'
    digest=sha(OUT/'canonical-components.glb');assert sha(OUT/'independent-rebuild/canonical-components.glb')==digest,'Independent rebuild differs'
    unit=KEY.split(':',1)[1];target=ROOT/'GodotClient/Assets/M85'/unit/(unit+'.glb');target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(OUT/'canonical-components.glb',target)
    editable=ROOT/'ArtSource/M85'/unit/(unit+'.blend');editable.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(OUT/'canonical-components.blend',editable)
    (editable.parent/'LDRAW_ATTRIBUTION.md').write_text('Canonical shapes: pinned official LDraw2026-08, original per-file licences retained.58947: installed Studio LEGO LDD shape2013-08-14, separately SHA-locked, CCAL2.0.\nHead/torso and six59620/4506052 sticker inks: exact inventory/catalog references, project-authored rectification; no lit photographs in runtime.\nCurrent exact frontal appearance sources: https://img.bricklink.com/ItemImage/PL/3626pb0246.png ; https://img.brickscout.com/e1/1a/25/7f/27/03/4d/ee/8c/a6/be/e8/53/fb/68/bd/750x750.png ; https://lego.brickinstructions.com/instructions/07000/7694/024.jpg ; See Artifacts/T084-7694-Decoration-Correction/references/quality-source-recovery.json for retrieval/hashes and validation against the frozen inventory references. original LEGO artwork attribution retained, no LDraw licence claim for decoration images.\nSee Artifacts/T084-Production-7694/input.json, sticker-reference.json, head-reference.json and surfaces.json for full hashed dependency and source allocation ledger.\n')
    path='res://'+str(target.relative_to(ROOT/'GodotClient'));dest=ROOT/'GodotClient/Assets/T084Batch';raw=dest/'7694-complete-unit.glb.bytes';shutil.copy2(target,raw)
    params=(ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb.import').read_text().split('[params]',1)[1].replace('meshes/force_disable_compression=false','meshes/force_disable_compression=true')
    imported='res://.godot/imported/'+target.name+'-'+hashlib.md5(path.encode()).hexdigest()+'.scn'
    target.with_suffix('.glb.import').write_text(f'[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="{imported}"\n\n[deps]\n\nsource_file="{path}"\ndest_files=["{imported}"]\n\n[params]'+params)
    def write(p,data):p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    generation=read(OUT/'generation-report.json')
    record=dict(schemaVersion=1,stableId=unit,productionStatus='COMPLETE_GEOMETRY_CANDIDATE_AWAITING_DIRECTOR',sourceSets=['7694'],variant='Survey / Field Survey Package',sourceBlend=str(editable.relative_to(ROOT)),runtimeGlb=str(target.relative_to(ROOT)),glbSha256=digest,rootNode=generation['root'],generator='tools/blender/generate_t084_7694.py',blenderVersion='4.4.0',studWorldUnits=.32,selectionBounds=qa['lodBounds']['Close'],lodBounds=qa['lodBounds'],lods=generation['lods'],productionAllocation=str((OUT/'production-assembly.json').relative_to(ROOT)),frozenManifestChanged=False,directorVisualAccepted=False,globalProductionAuthorized=False,gameplayFootprintChanged=False,footprintClass=next(a['footprint'] for a in read(ROOT/'Content/Presentation/SuperScout/roster_identity_baseline.json')['assets'] if a['stableId']==unit),productionGeometryQa=qa,coordinateContract=dict(godotUp='+Y',godotForward='-Z',rootOrigin='whole-unit-ground-bounds-centre'),collisionAuthority='Existing SimCore footprint unchanged; visual review has no collision/navigation authority')
    write(ROOT/'Content/Presentation/Assets'/(unit+'.asset.json'),record)
    write(dest/'review-7694.json',[dict(Key=KEY,Name='T3 Trike · 7694 MT-31 Trike (Survey)',Glb=path,RawGlb='res://Assets/T084Batch/'+raw.name,GlbSha256=digest,Ready=True,ReviewEligible=True,Message='')])
    write(OUT/'deterministic-rebuild.json',dict(status='PASS',glbSha256=digest,independentGlbSha256=sha(OUT/'independent-rebuild/canonical-components.glb'),processes=2,loaderPasses=2,acceptedAssetsRegenerated=0))
    print('7694 only staged',digest)
if __name__=='__main__':main()
