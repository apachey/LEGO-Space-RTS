"""Stage a new hash-scoped repair; never overwrite the successful old GLB."""
import hashlib, json, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Eagle-Connection-Audit-2026-10-13'
PROJECT=ROOT/'GodotClient/InfrastructureReview/InstructionReview'
SID='building.ast.mb01_eagle_command_base'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    old=json.loads((ART/'Before/GodotClient/InfrastructureReview/InstructionReview/manifest.json').read_text())[0]
    folder=ART/'Build'/SID
    e=json.loads((folder/'candidate.json').read_text())
    name=SID+'.connection-v2.glb'
    dest=PROJECT/'Models'/name
    shutil.copyfile(folder/(SID+'.glb'),dest)
    resource='res://Models/'+name
    imported='res://.godot/imported/'+name+'-'+hashlib.md5(resource.encode()).hexdigest()+'.scn'
    dest.with_suffix('.glb.import').write_text('[remap]\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\npath="'+imported+'"\n\n[deps]\nsource_file="'+resource+'"\ndest_files=["'+imported+'"]\n\n[params]\nnodes/root_scale=1.0\nnodes/apply_root_scale=true\nmeshes/generate_lods=false\nmeshes/force_disable_compression=true\n')
    for k in ['reference','officialReference','officialReferenceRotateClockwise','officialReferenceSet','officialReferenceLabel','primarySource','reviewRuntimeSha256','renderFilesSha256','instructionSourceUrl','instructionPdfUrls']:
        e[k]=old[k]
    e.update(glb=resource, ready=False, reviewStatus='CONNECTION_REPAIR_INTERNAL_QA',
             qualityNote='Виправлення повідомлених перетинів. Попередню успішну Base збережено окремо; ця версія потребує власного візуального рішення.',
             preservedAssetVersion=old['version'], predecessorGlbSha256=old['glbSha256'], alternate=None)
    e['reviewFilesSha256']={n:sha(PROJECT/n) for n in ['baseline_review.gd','review.gd','project.godot','M7Post.gdshader','review.tscn']}
    e['version']=hashlib.sha256(json.dumps(dict(glb=e['glbSha256'],mechanisms=e['mechanisms'],scenario=e['mechanicalScenario'],repair=e['connectionRepair'],design=e['designVersion']),sort_keys=True).encode()).hexdigest()
    e['reviewVersion']=hashlib.sha256(json.dumps(e['reviewFilesSha256'],sort_keys=True).encode()).hexdigest()
    # Bind the editable source to its exact version, independent of a later
    # scratch Build/Rebuild. Never discard earlier variants or review receipts.
    archived=ART/'Versions'/e['version'];archived.mkdir(parents=True,exist_ok=True)
    for n in [SID+'.blend',SID+'.glb',SID+'.ldr','assembly.json','candidate.json','project-surface-ink.json','LDRAW_ATTRIBUTION.md']:
        if (folder/n).exists():shutil.copyfile(folder/n,archived/n)
    e['sourceBlend']=str(archived/(SID+'.blend'))
    # Readiness comes from executed bounded geometry/import and visual-QA
    # evidence, never from merely writing the generator or an ACCEPT receipt.
    proof=ART/'connection-validation.json'
    visual=ART/'visual-self-review.json'
    if proof.exists() and visual.exists():
        qa=json.loads(proof.read_text());v=json.loads(visual.read_text())
        if qa.get('status')=='PASS_BOUNDED_REPAIR_GATES' and qa.get('glbSha256')==e['glbSha256'] and qa.get('assetVersion')==e['version'] and qa.get('reviewVersion')==e['reviewVersion'] and v.get('glbSha256')==e['glbSha256'] and v.get('completeReviewCandidate') is True:
            e.update(ready=True,reviewStatus='COMPLETE_CONNECTION_REPAIR_CANDIDATE_NOT_DIRECTOR_ACCEPTED')
    (PROJECT/'manifest.json').write_text(json.dumps([e],ensure_ascii=False,indent=2)+'\n')
    print('Staged repaired Eagle; successful predecessor model remains byte-identical:',e['version'])
if __name__=='__main__':main()
