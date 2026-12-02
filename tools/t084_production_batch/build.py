"""Finite scoped batch rebuild. Incomplete components remain isolated diagnostics.

Uses installed Blender/Node only; no dependency installation or source mutation.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from prepare import ROOT,OUT,authorized,prepare,read,write,sha

MESSAGES={
 'EXTERNAL_CANONICAL_GEOMETRY_REQUIRED_57702':'7648: бракує точної геометрії 57702 — шість деталей конфігурації Crystal Reaper; неповна платформа не показується.',
 'OPERATOR_INSTALLATION_REQUIRED':'Не завершена установка й повна зовнішність оператора.',
 'UNIT_SUBASSEMBLY_REGISTRATION_REQUIRED':'Окремі апарати джерела ще не зібрані в один правильний юніт.',
 'COMBINED_UNIT_TARGET_REQUIRED':'Донор свердла ще не є повною Mining Platform.',
 'COMPOSITE_FACTORY_REGISTRATION_REQUIRED':'Потрібна точна посадка підтверджених цілісних деталей.',
 'VERIFIED_DECORATION_REQUIRED':'Ще немає перевіреного повного набору принтів.',
 'PINNED_CANONICAL_MESH_REQUIRED':'Бракує точної геометрії деяких деталей.',
 'FLEX_PROFILE_AND_PATH_REQUIRED':'Не завершені форма й посадка шлангів.',
 'NEUTRAL_FIGURE_ASSEMBLY_REQUIRED':'Не завершені нейтральна поза й повна зовнішність фігурки.',
 'LDRAW_LOADER_FAILED':'Не пройдена перевірка поверхонь.',
 'GLB_BUILD_FAILED':'Не завершена безпечна збірка геометрії.'}
def command(args,log):
    result=subprocess.run(list(map(str,args)),cwd=ROOT,capture_output=True,text=True,timeout=300)
    log.write_text(result.stdout+result.stderr);return result.returncode

def stage_review(report,import_candidates=False):
    dest=ROOT/'GodotClient/Assets/T084Batch';dest.mkdir(parents=True,exist_ok=True);entries=[]
    params=(ROOT/'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb.import').read_text().split('[params]',1)[1]
    params=params.replace('meshes/force_disable_compression=false','meshes/force_disable_compression=true')
    review_scope=set(report.get('secondReviewSets',[]))
    for e in report['entries']:
        folder=OUT/e['set'];path='';raw_path=''
        complete=(not e['blockingGeometryGates'] and e.get('componentQa',{}).get('status')=='PASS' and e.get('deterministicRebuild')=='PASS')
        ready=complete and (e.get('productionQa')=='PASS' or import_candidates)
        if ready and (not review_scope or e['set'] in review_scope):
            target=ROOT/'GodotClient/Assets/M85'/e['target']/(e['target']+'.glb');target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(folder/'canonical-components.glb',target)
            editable=ROOT/'ArtSource/M85'/e['target']/(e['target']+'.blend');editable.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(folder/'canonical-components.blend',editable)
            path='res://'+str(target.relative_to(ROOT/'GodotClient'))
            raw_target=dest/f'{e["set"]}-complete-unit.glb.bytes';shutil.copy2(target,raw_target);raw_path='res://'+str(raw_target.relative_to(ROOT/'GodotClient'))
            imported='res://.godot/imported/'+target.name+'-'+hashlib.md5(path.encode()).hexdigest()+'.scn'
            target.with_suffix('.glb.import').write_text(f'[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="{imported}"\n\n[deps]\n\nsource_file="{path}"\ndest_files=["{imported}"]\n\n[params]'+params)
            generated=read(folder/'generation-report.json');qa=e['componentQa']
            record={'schemaVersion':1,'stableId':e['target'],'productionStatus':'COMPLETE_GEOMETRY_CANDIDATE_AWAITING_DIRECTOR','sourceSets':[e['set']],
                'sourceBlend':str(editable.relative_to(ROOT)),'runtimeGlb':str(target.relative_to(ROOT)),'glbSha256':sha(target),
                'rootNode':generated['root'],'generator':'tools/blender/generate_t084_batch.py','blenderVersion':'4.4.0',
                'coordinateContract':{'blenderUp':'+Z','blenderForward':'+Y','godotUp':'+Y','godotForward':'-Z','rootOrigin':'selected-unit-ground-bounds-centre','worldUnitsPerBlenderMetre':1},
                'studWorldUnits':.32,'footprintClass':next(a['footprint'] for a in read(ROOT/'Content/Presentation/SuperScout/roster_identity_baseline.json')['assets'] if a['stableId']==e['target']),'gameplayFootprintChanged':False,'collisionAuthority':'Existing SimCore footprint; review has no gameplay collision/navigation authority',
                'selectionBounds':qa['lodBounds']['Close'],'lodBounds':qa['lodBounds'],'lods':generated['lods'],
                'productionAllocation':str((folder/'production-assembly.json').relative_to(ROOT)),
                'frozenManifestChanged':False,'productionGeometryQa':qa,'directorVisualAccepted':False,'globalProductionAuthorized':False}
            write(ROOT/'Content/Presentation/Assets'/(e['target']+'.asset.json'),record)
            (editable.parent/'LDRAW_ATTRIBUTION.md').write_text('Canonical shapes: pinned LDraw2026-08, per-file CC BY licences. Additional LEGO LDD shape roots are separately SHA-locked.\nPrint ink is project-authored from the exact catalog references; photos are reference only and are not exported.\nSee '+str((folder/'input.json').relative_to(ROOT))+' and surfaces.json for dependency/appearance provenance.\n')
        if ready and review_scope and e['set'] not in review_scope:
            target=ROOT/'GodotClient/Assets/M85'/e['target']/(e['target']+'.glb')
            assert sha(target)==e['glbSha256'],'Accepted geometry changed'
            path='res://'+str(target.relative_to(ROOT/'GodotClient'))
            raw_path='res://Assets/T084Batch/'+e['set']+'-complete-unit.glb.bytes'
        message=' '.join(MESSAGES.get(x['gate'],x.get('reason',x['gate'])) for x in e['blockingGeometryGates'])
        unit=e['target'].split('.')[-1].replace('_',' ').title()
        entries.append({'Key':e['key'],'Name':unit+' · '+e['name'],'Glb':path,'RawGlb':raw_path,'GlbSha256':e.get('glbSha256') if ready else '', 'Ready':ready,'ReviewEligible':ready and (not review_scope or e['set'] in review_scope),'Message':message})
    write(dest/'review-ledger.json',entries)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--stage',action='store_true');ap.add_argument('--review-only',action='store_true');ap.add_argument('--sets');ap.add_argument('--import-candidates',action='store_true');ap.add_argument('--build-only',action='store_true');args=ap.parse_args()
    locked=read(OUT/'batch-report.json').get('acceptedLockedSets',[])
    if locked and not args.review_only:
        assert not args.stage,'Broad restaging would overwrite sealed director-accepted registrations'
        assert args.sets,'Correction builds require an explicit scoped set list'
        assert set(args.sets.split(',')).isdisjoint(locked),'Director-accepted models are read-only; use isolated regression copies'
        assert set(args.sets.split(','))<=set(read(OUT/'batch-report.json').get('secondReviewSets',[])),'Outside this director correction scope'
    if args.stage:
        from assembly import prepare_assemblies
        prepare_assemblies()
        from configuration import apply
        apply()
    r=read(OUT/'batch-report.json');assert len(r['entries'])==13
    if args.review_only:stage_review(r,import_candidates=args.import_candidates);return
    for e in r['entries']:
        if args.sets and e['set'] not in args.sets.split(','):continue
        assert authorized(e['key']);folder=OUT/e['set']
        if not read(folder/'input.json').get('productionAssembly',{}).get('completeTarget'):
            print(e['set'],'ISOLATED_INCOMPLETE_TARGET',flush=True);continue
        node=command(['node',ROOT/'tools/t084_production_pilot/geometry.mjs',folder/'input.json',folder/'surfaces.json',ROOT/'Artifacts/T084-Production-Pilot/4910/node_modules/three'],folder/'loader.log')
        e['loader']='PASS' if node==0 else 'FAIL';hashes=[]
        if node==0:
            paint=command([sys.executable,ROOT/read(folder/'input.json').get('appearancePipeline','tools/t084_production_batch/paint.py'),folder],folder/'appearance.log')
            if paint:
                e['glbBuild']='FAIL';e['appearanceBuild']='FAIL';write(OUT/'batch-report.json',r);continue
            for i in range(2):
                result=command(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--python-exit-code','1','--python',ROOT/'tools/blender/generate_t084_batch.py','--',folder],folder/f'rebuild-{i}.log')
                if result:break
                hashes.append(sha(folder/'canonical-components.glb'))
        e['glbBuild']='PASS' if len(hashes)==2 else 'FAIL';e['deterministicRebuild']='PASS' if len(hashes)==2 and hashes[0]==hashes[1] else 'FAIL'
        e['glbSha256']=hashes[-1] if hashes else None
        # Rebuilding invalidates prior geometry/import attestations. A stale
        # PASS for a previous hash must never expose the new asset to review.
        e['componentQa']={'status':'NOT_RUN_AFTER_REBUILD'};e['productionQa']='PENDING_GEOMETRY_QA';e['godotImport']='PENDING_HASH_MATCHED_IMPORT'
        print(e['set'],e['loader'],e['glbBuild'],e['deterministicRebuild'],flush=True)
        write(OUT/'batch-report.json',r)
    if args.build_only:return
    validation=[sys.executable,ROOT/'tools/Validation/validate_t084_production_batch.py']
    if args.sets:validation.extend(['--sets',args.sets])
    result=command(validation,OUT/'component-qa.log')
    # A failed completeness gate still produces the isolated review. Preserve
    # the actual nonzero QA result when returning from this finite build.
    stage_review(read(OUT/'batch-report.json'))
    # This command records all failed models and exits nonzero until the entire
    # production QA passes. Successful partial builds never imply completion.
    if result or any(e.get('productionQa')!='PASS' for e in read(OUT/'batch-report.json')['entries'] if not args.sets or e['set'] in args.sets.split(',')):raise SystemExit(result or 2)
if __name__=='__main__':main()
