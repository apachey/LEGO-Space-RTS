"""Whole-source native-part import; no architectural generator or invented parts.

Run in installed Blender4.4: --python this.py -- OUT inspection|selected
Inspection alternatives remain diagnostics, never qualified canonical assets.
"""
import hashlib
import json
import math
import re
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from rru_batch_prepare import ROOT, ART, save, sha
from rru_inventory import mm, mv
sys.path.insert(0,str(ROOT/'tools/t086_examples'))
from architecture import Construction
sys.path.insert(0,str(ROOT/'tools/t086_production'))
import real_part_export as pipeline
from rru_export import COLOURS

C=[[1,0,0],[0,0,1],[0,-1,0]];CI=[[1,0,0],[0,0,-1],[0,1,0]]
CAT=None;SOURCE=None;FIDELITY=None;ADAPTATION={}

def build(record):
    global FIDELITY
    rows=json.loads((ROOT/SOURCE['rowsPath']).read_text());registered=json.loads(json.dumps(rows))
    reg=ADAPTATION.get('registration')
    if reg:
        for i in reg['upperModuleIndices']:
            registered[i]['positionLdu']=[v+reg['upperOffsetLdu'][j] for j,v in enumerate(rows[i]['positionLdu'])]
        for i in reg['stanchionIndices']:registered[i]['positionLdu'][1]=reg['stanchionSourceY']
    angle=math.radians(ADAPTATION.get('wholeYawDegrees',0));co=math.cos(angle);si=math.sin(angle)
    common=[[co,0,-si],[0,1,0],[si,0,co]]
    transformed=[dict(r,positionLdu=mv(common,r['positionLdu']),basis=mm(common,r['basis'])) for r in registered]
    lo=[math.inf]*3;hi=[-math.inf]*3
    for row in transformed:
        for patch in CAT['sourceMoulds'][row['mould'][:-4]]:
            v=CAT['moulds'][patch]['vertices']
            for j in range(0,len(v),3):
                point=[row['positionLdu'][i]+x for i,x in enumerate(mv(row['basis'],v[j:j+3]))]
                lo=[min(lo[i],point[i]) for i in range(3)];hi=[max(hi[i],point[i]) for i in range(3)]
    datum=[(lo[0]+hi[0])/2,hi[1],(lo[2]+hi[2])/2]
    a=Construction(record)
    for index,row in enumerate(transformed):
        x,y,z=row['positionLdu'];position=[(x-datum[0])/20,(z-datum[2])/20,(datum[1]-y)/20]
        basis=mm(mm(C,row['basis']),CI)
        for patch in CAT['sourceMoulds'][row['mould'][:-4]]:
            native=CAT['moulds'][patch]['sourceColourCode'];code=row['colourCode'] if native==16 else native
            colour=COLOURS[code]
            a.part(patch,position,colour,basis=basis,role='Glass' if colour.startswith('Trans') else 'Body',
                   tag=f'SourcePart{index:04d}_{row["mould"][:-4]}_colour{code}')
            a.parts[-1].update(nativeSourceMould=row['mould'],sourcePartIndex=index,
                sourceColourCode=row['colourCode'],surfaceColourCode=code,
                sourceRow=row['sourceRow'],sourceHierarchy=row['sourceHierarchy'],
                sourcePositionLdu=rows[index]['positionLdu'],sourceBasis=rows[index]['basis'],
                registeredPositionLdu=registered[index]['positionLdu'],sourceRelativeTransformsUnchanged=not bool(reg))
    height=(hi[1]-lo[1])/20
    a.sockets={'Socket_Selection':[0,0,0],'Socket_Health':[0,0,height+2],
               'Socket_Interaction':[0,(lo[2]-datum[2])/20,1]}
    a.assembly('Complete_Source_'+SOURCE['key'].replace('-','_'),
               'Complete source facility; printed moulds, internal module placements and flexible paths.',
               'Source MPD hierarchy retained per part and immutable source; only documented native interface registration and common rigid datum/orientation.')
    a.mechanicalScenario={'kind':'static-source-assembly','idle':'Exact source pose.',
                          'work':'No operational animation invented or accepted.','disabled':'Unanimated source geometry.'}
    a.notes=['Whole existing source, no new architecture. PERMISSION_REQUIRED; isolated review only.',
             'No original piece recoloured, resized, added or deleted. Any module registration is explicitly listed in sourceFidelity.adaptation.',
             'Full operational socket/state/motion mapping remains separately reviewable; target metadata is not implementation.']
    FIDELITY={'rows':rows,'registeredRows':registered,'transformedRows':transformed,
              'commonRigidRotationLdraw':common,'datumLdu':datum,'adaptedRotatedBoundsLdu':{'min':lo,'max':hi},
              'sourceBoundsLdu':SOURCE['bounds'],'adaptation':ADAPTATION,
              'studioPhysicalParts':SOURCE['studioPhysicalPartCount'],'resolvedMouldInstances':len(rows),
              'renderMaterialFragments':len(a.parts),'sourceFileSha256':sha(ROOT/SOURCE['decodedModel']),
              'sourceIoSha256':SOURCE['sha256'],'sourceKey':SOURCE['key'],'sourceHierarchyFile':SOURCE['decodedModel']}
    return a

def main():
    global CAT,SOURCE,ADAPTATION
    import bpy
    assert bpy.app.version[:2]==(4,4)
    args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]).resolve();mode=args[1]
    assert mode in ['inspection','selected']
    sources=json.loads((ART/'inspection-sources.json').read_text())
    if mode=='inspection':
        keys={'hq-beta','hq-full','mast-baraklava','mast-thomkok1','mast-thomkok2','vault-baraklava','vault-thomkok'}
    else:keys={r['key'] for r in json.loads((ART/'selected.json').read_text())}
    bounds={r['key']:r for r in json.loads((ART/'Evidence/source-bounds.json').read_text())}
    registry={r['identity']['stableId']:r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']}
    CAT=json.loads((ART/'mould-catalog-v3.json').read_text());pipeline.ART=ART;pipeline.build=build
    # Read missing native palette entries from the exact pinned LDConfig. No
    # edits to the prior importer's palette or its successful geometry.
    for line in (ART/'Quarantine/LDraw/ldconfig.ldr').read_text().splitlines():
        m=re.match(r'0 !COLOUR\s+(\S+)\s+CODE\s+(\d+)\s+VALUE\s+#([0-9A-Fa-f]{6})',line)
        if not m:continue
        name,number,rgb=m.groups();code=int(number)
        if code not in COLOURS:
            COLOURS[code]=('Trans' if ' ALPHA ' in line else '')+'Native_'+name
            pipeline.RGB[COLOURS[code]]=rgb.lower()
    COLOURS.setdefault(256,'Black')
    pipeline.moulds();reports=[]
    for source in sources:
        if source['key'] not in keys:continue
        ADAPTATION={} if mode=='inspection' else next(r for r in json.loads((ART/'selected.json').read_text()) if r['key']==source['key'])
        SOURCE=dict(source,bounds=bounds[source['key']]);record=dict(registry[source['canonicalId']],_deterministicContactCleanup=True,
            _nativeLdrawColourCodes={name:code for code,name in COLOURS.items()})
        target=out/source['key'] if mode=='inspection' else out
        report=pipeline.generate(record,target);sid=source['canonicalId'];dest=target/sid
        assembly=json.loads((dest/'assembly.json').read_text())
        for obj in bpy.data.objects:
            if obj.name.startswith('Part_'):
                i=int(obj.name.split('_')[1]);obj['ldraw_mould']=assembly[i]['nativeSourceMould']
                obj['source_part_index']=assembly[i]['sourcePartIndex']
                obj['source_hierarchy']=json.dumps(assembly[i]['sourceHierarchy'])
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/(sid+'.blend')))
        author='Brian Roney' if 'brian' in source['collection'] else 'Thom Kok / Thomkok23' if source['collection']=='thomkok100' else 'Simon Eriksson / Baraklava'
        lines=['0 '+sid+' - complete existing source / '+source['key'],'0 Author: '+author,
               '0 PERMISSION_REQUIRED; isolated experiment; no shipping authorization.']
        for row in FIDELITY['transformedRows']:
            pos=[row['positionLdu'][i]-FIDELITY['datumLdu'][i] for i in range(3)]
            lines.append('1 '+str(row['colourCode'])+' '+' '.join(format(v,'.12g') for v in pos+sum(row['basis'],[]))+' '+row['mould'])
        (dest/(sid+'.ldr')).write_text('\n'.join(lines)+'\n')
        report.update(sourceAuthor=author,sourceCollection=source['collection'],sourceName=source['sourceName'],sourceKey=source['key'],
            candidateStatus='INSPECTION_ONLY_NOT_SELECTED' if mode=='inspection' else 'PENDING_SOURCE_DERIVED_GEOMETRY',
            rightsStatus='PERMISSION_REQUIRED',shippingUseAuthorized=False,directorAccepted=False,globalIntegrationAuthorized=False,
            sourceFidelity=FIDELITY,originalRelativeTransformsUnchanged=not bool(ADAPTATION.get('registration')),
            sourceModuleInternalTransformsPreserved=True,adaptationUa=ADAPTATION.get('adaptationUa','Точна джерельна збірка; лише спільний центр/земля.'),
            sourceClassification='COMPLETE_EXISTING_FAN_ASSEMBLY',constructionApproach='FAN_DERIVED_CONSTRUCTION',
            sourceSets=['Original LRR /4990 worksite reconstruction' if 'hq-' in source['key'] else 'Original LRR building reconstruction'],
            sourceEvidence=[{'originalArchive':source['archive'],'archiveEntry':source['entry'],'ioSha256':source['sha256'],
                'decodedSource':source['decodedModel'],'modelSha256':source['payloadSha256'],'allSourceAuthorHeaders':source['authorHeaders']}],
            decorationProvenance='Actual native printed-mould material regions, not generated surface artwork.',
            partsMeaning='Render material fragments; sourceFidelity distinguishes physical/native counts.',
            states={s:'Static source geometry. No operational animation or authoritative event binding claimed.' for s in ['idle','working','disabled','damaged','destroyed']},
            mechanismDescription='Original source mechanical geometry preserved at rest; no motion authored.',
            constraints='Target gameplay remains unchanged. Source functionality/scale is assessed separately; no new game behavior implied.',
            geometrySource='Hash-locked native LDraw/installed Studio moulds; per-file rights in Evidence/native-dependencies.json.',
            eventBindingsStatus='Existing canonical target reference only; no game integration in isolated review.',
            socketCoordinates='Blender +Z-up studs, GLB0.32world/stud. Neutral anchors only.',
            exemplarVersion='rru-whole-source-batch-v1',exporterAssemblyGeneratorInvoked=False,importerSha256=sha(__file__))
        save(dest/'candidate.json',report);reports.append(report)
    save(out/'batch.json',reports)

if __name__=='__main__':main()
