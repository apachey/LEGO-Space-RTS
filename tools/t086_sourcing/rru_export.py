"""Import two complete existing donor layouts through the existing real-part exporter.

Material fragments preserve exact native mould surfaces/prints. They are render
patches, not invented LEGO pieces; the accompanying LDR uses original mould IDs.
"""
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from rru_inventory import ROOT, ART, mm, mv
sys.path.insert(0,str(ROOT/'tools/t086_examples'))
from architecture import Construction
sys.path.insert(0,str(ROOT/'tools/t086_production'))
import real_part_export as pipeline

COLOURS={0:'Black',1:'Blue',2:'Green',3:'DarkTurquoise',4:'Red',6:'Brown',7:'LightGray',8:'DarkGray',
         14:'Yellow',15:'White',19:'Tan',25:'Orange',27:'Lime',33:'TransDarkBlue',38:'TransOrange',
         40:'TransBlack',42:'TransNeonGreen',43:'TransLightBlue',46:'TransYellow',47:'TransClear',
         71:'LightBluishGray',72:'DarkBluishGray',383:'ChromeSilver',11:'LightTurquoise',80:'MetallicSilver',83:'PearlBlack'}
C=[[1,0,0],[0,0,1],[0,-1,0]];CI=[[1,0,0],[0,0,-1],[0,1,0]]
CAT=None; BUILDS={}

def build(record):
    sid=record['identity']['stableId']
    selected=next(x for x in json.loads((ART/'Evidence/selected.json').read_text()) if x['canonicalId']==sid)
    folder=ART/'Quarantine/baraklava24/Decoded'/selected['sourceName']
    rows=json.loads((folder/'resolved-world-rows.json').read_text())
    all_points=[]
    for row in rows:
        for patch in CAT['sourceMoulds'][row['mould'][:-4]]:
            v=CAT['moulds'][patch]['vertices']
            all_points.extend([row['positionLdu'][i]+x for i,x in enumerate(mv(row['basis'],v[j:j+3]))]
                              for j in range(0,len(v),3))
    lo=[min(v[i] for v in all_points) for i in range(3)]
    hi=[max(v[i] for v in all_points) for i in range(3)]
    datum=[(lo[0]+hi[0])/2,hi[1],(lo[2]+hi[2])/2]
    a=Construction(record)
    for index,row in enumerate(rows):
        x,y,z=row['positionLdu'];position=[(x-datum[0])/20,(z-datum[2])/20,(datum[1]-y)/20]
        basis=mm(mm(C,row['basis']),CI)
        for patch in CAT['sourceMoulds'][row['mould'][:-4]]:
            native=CAT['moulds'][patch]['sourceColourCode']
            code=row['colourCode'] if native==16 else native
            colour=COLOURS[code]
            a.part(patch,position,colour,basis=basis,role='Glass' if colour.startswith('Trans') else 'Body',
                   tag=f'SourcePart{index:04d}_{row["mould"][:-4]}_colour{code}')
            a.parts[-1].update(nativeSourceMould=row['mould'],sourcePartIndex=index,
                sourceColourCode=row['colourCode'],surfaceColourCode=code,
                sourceRow=row['sourceRow'],sourceHierarchy=row['sourceHierarchy'],
                sourcePositionLdu=row['positionLdu'],sourceBasis=row['basis'],
                sourceRelativeTransformsUnchanged=True)
    height=(hi[1]-lo[1])/20
    a.sockets={'Socket_Selection':[0,0,0],'Socket_Health':[0,0,height+2],
               'Socket_Interaction':[0,(lo[2]-datum[2])/20,1],
               'Socket_AudioGenerator' if sid.endswith('power_station') else 'Socket_AudioProcessing':[0,0,height*.5]}
    a.assembly('Complete_Baraklava_'+selected['sourceName'],
               'Whole existing source construction; all source pieces and submodel placements retained.',
               'Exact resolved source hierarchy; only a shared rigid centring/ground datum. No new architecture.')
    a.mechanicalScenario={'kind':'static-source-donor','idle':'Exact source rest pose.',
                          'work':'No motion authored; no authoritative processing event invented.',
                          'disabled':'Same structural rest pose.'}
    a.notes=['External Baraklava / Simon Eriksson model; source/header/README retained.',
             'PERMISSION_REQUIRED for shippable derivatives. Isolated review only.',
             'Original print geometry and fixed material regions retained from licensed native LDraw surfaces.',
             'No parts recoloured, deleted, resized or rearranged. Native0.32world/stud; common rigid grounding/centring only.',
             'Static geometry proof, not T087 operational motion or production integration.',
             'Legacy experimental sockets/event contracts remain unchanged outside this isolated review. Full source-specific operational socket mapping remains an integration gate.']
    a.instruction_source='BARAKLAVA_RRU_2.4';a.instruction_pages=[]
    a.animation_applicability='STATIC_SOURCE_GEOMETRY_ONLY'
    BUILDS[sid]={'source':selected,'rows':rows,'datumLdu':datum,'sourceBoundsLdu':{'min':lo,'max':hi},
                 'studioPhysicalParts':json.loads((folder/'.info').read_text())['total_parts'],
                 'resolvedMouldInstances':len(rows),'renderMaterialFragments':len(a.parts),
                 'sourceFileSha256':hashlib.sha256((folder/'model.ldr').read_bytes()).hexdigest()}
    return a

def main():
    global CAT
    CAT=json.loads((ART/'mould-catalog-v3.json').read_text())
    args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]).resolve()
    pipeline.ART=ART;pipeline.build=build
    pipeline.RGB.update(LightGray='9ba19d',DarkGray='6d6e5c')
    pipeline.moulds()
    selected=json.loads((ART/'Evidence/selected.json').read_text());wanted={x['canonicalId'] for x in selected}
    records=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']
    results=[]
    for record in records:
        sid=record['identity']['stableId']
        if sid not in wanted:continue
        record=dict(record,_deterministicContactCleanup=True)
        report=pipeline.generate(record,out);data=BUILDS[sid]
        # Native editable-source identifiers, separate from material-region cache IDs.
        import bpy
        assembly=json.loads((out/sid/'assembly.json').read_text())
        for obj in bpy.data.objects:
            if obj.name.startswith('Part_'):
                index=int(obj.name.split('_')[1]);obj['ldraw_mould']=assembly[index]['nativeSourceMould']
                obj['source_part_index']=assembly[index]['sourcePartIndex']
        bpy.ops.wm.save_as_mainfile(filepath=str(out/sid/(sid+'.blend')))
        lines=['0 '+sid+' - complete Baraklava source-derived review candidate',
               '0 Author: Simon Eriksson (Baraklava); rigid import by project',
               '0 Redistribution/derivative shipping permission unresolved; isolated review only.']
        for row in data['rows']:
            pos=[row['positionLdu'][i]-data['datumLdu'][i] for i in range(3)]
            lines.append('1 '+str(row['colourCode'])+' '+' '.join(format(v,'.12g') for v in pos+sum(row['basis'],[]))+' '+row['mould'])
        (out/sid/(sid+'.ldr')).write_text('\n'.join(lines)+'\n')
        report.update(constructionApproach='FAN_DERIVED_CONSTRUCTION',sourceSets=['Original LEGO Rock Raiders game building'],
            sourceClassification='FAN_RECONSTRUCTION_OF_ORIGINAL_LRR_BUILDING',
            targetRegistryDesignVersion=record['designVersion'],
            sourceEvidence=[{'collectionPage':'https://rockraidersunited.com/files/digital_models/ldraw/complete-lrr-model-collection-24-r480/',
                'authorTopic':'https://rockraidersunited.com/topic/8616-complete-lrr-model-collection-in-studioldraw-format/',
                'localModel':str((ART/'Quarantine/baraklava24/Decoded'/data['source']['sourceName']/'model.ldr').relative_to(ROOT)),
                'payloadSha256':data['sourceFileSha256'],
                'evidence':'Actual complete Studio assembly, nested source matrices, author README and2.4 patchnotes.'}],
            sourceAuthor='Simon Eriksson / Baraklava',sourceCollection='RRU2.4',rightsStatus='PERMISSION_REQUIRED',
            shippingUseAuthorized=False,globalIntegrationAuthorized=False,directorAccepted=False,
            candidateStatus='PENDING_SOURCE_DERIVED_GEOMETRY',sourceFidelity=data,
            decorationProvenance='Actual native LDraw printed mould material regions; no invented surface decoration.',
            partsMeaning='Render material fragments; see sourceFidelity for native instance and Studio physical-part counts.',
            originalRelativeTransformsUnchanged=True,importerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            geometrySource='Exact native LDraw moulds from pinned official library and installed Studio; per-file author/licence/hash in Evidence/native-dependencies.json. No external BLEND loaded.',
            exporterAssemblyGeneratorInvoked=False,
            states={s:'Unanimated complete source rest pose; no operational-state presentation claimed.' for s in ['idle','active','working','disabled','damaged','destroyed']},
            mechanismDescription='Static complete donor; operational mechanism separation and event binding deferred.',
            constraints='Source appearance review only. No fuel/crystal consumption, balance or gameplay behavior inferred from the original LRR model.',
            socketCoordinates='Blender +Z-up, positions in studs; GLB uses0.32world/stud. Basic neutral anchors only; operational compatibility deferred.',
            eventBindingsStatus='Canonical target requirements retained as reference; not implemented in this isolated static review.',
            exemplarVersion='baraklava-rru2.4-whole-source-import-v1')
        pipeline.save(out/sid/'candidate.json',report);results.append(report)
    pipeline.save(out/'batch.json',results)

if __name__=='__main__':main()
