"""Retail reconstruction through the existing native-material pipeline."""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from retail4990_prepare import ROOT,ART,OLD,SID,sha,save
import rru_batch_export as native
import bpy

def build(record):
    a=native.build(record);rows=native.FIDELITY['rows'];previous=native.FIDELITY['datumLdu'];datum=[60,previous[1],-20]
    # Footprint origin belongs to the terrain stud grid, not the extended boom's
    # bounding-box centre. One rigid translation; native proportions stay intact.
    delta=[(previous[0]-datum[0])/20,(previous[2]-datum[2])/20,(datum[1]-previous[1])/20]
    for p in a.parts:p['position']=[v+delta[i] for i,v in enumerate(p['position'])]
    native.FIDELITY['previousBoundingBoxDatumLdu']=previous;native.FIDELITY['datumLdu']=datum
    native.FIDELITY['registration']='Terrain48x32 stud-grid centre; native underside grounded. No scale/pose distortion.'
    def local(p):return [(p[0]-datum[0])/20,(p[2]-datum[2])/20,(datum[1]-p[1])/20]
    # Native mechanical datums, retained unanimated for later authority work.
    for name,p,axis in [('CraneTurntable',[-260,-434.79177,140],'Z'),('CraneBoomAxle',[-320,-457.29179,140],'Y'),('LaserTurntable',[380,-514.79175,140],'Z'),('OperatorCarriage',[60,-426.79177,-20],'Y')]:
        a.pivot(name,local(p),axis,'STATIC_ONLY_NO_EVENT_BINDING')
    for p in a.parts:p['sourceRef']=rows[p['sourcePartIndex']].get('sourceRef','official-replacement')
    a.sockets['Socket_Selection']=[0,0,0]
    a.sockets['Socket_Health']=[0,0,a.sockets['Socket_Health'][2]]
    a.sockets['Socket_Interaction']=[0,(native.FIDELITY['adaptedRotatedBoundsLdu']['min'][2]-datum[2])/20,1]
    a.sockets['Socket_CrewExit']=[0,-31.25,0]
    a.sockets['Socket_SourceReceiving'] = local([-260,-242.79177,-180])
    a.notes=['Retail4990 architecture chosen by director; no Beta architecture.',
      'All geometry is native LEGO moulds/sections; no arbitrary tubes or stretched parts.',
      'Open decoration/connection/footprint issues are in reconstruction-ledger; no full fidelity claim.',
      'Private quarantined review only; rights remain PERMISSION_REQUIRED.']
    a.mechanicalScenario=dict(kind='static-retail-reconstruction',idle='Frozen native construction.',work='No motion or game implementation.',disabled='Static.')
    return a

def main():
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve();native.CAT=json.loads((ART/'mould-catalog-v3.json').read_text())
    native.SOURCE=dict(key='retail4990-reconstructed',rowsPath=str((ART/'Quarantine/corrected-world-rows.json').relative_to(ROOT)),decodedModel=str((ART/'Quarantine/4990.mpd').relative_to(ROOT)),sha256=sha(ART/'Quarantine/4990.lxf'),bounds={},studioPhysicalPartCount=949)
    native.ADAPTATION={};p=native.pipeline;p.ART=ART;p.build=build
    for line in (ART/'Quarantine/LDraw/ldconfig.ldr').read_text().splitlines():
        m=re.match(r'0 !COLOUR\s+(\S+)\s+CODE\s+(\d+)\s+VALUE\s+#([0-9A-Fa-f]{6})',line)
        if m:
            name,number,rgb=m.groups();code=int(number)
            if code not in native.COLOURS:native.COLOURS[code]=('Trans' if ' ALPHA ' in line else '')+'Native_'+name;p.RGB[native.COLOURS[code]]=rgb.lower()
    native.COLOURS.setdefault(256,'Black');p.moulds()
    r=next(r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets'] if r['identity']['stableId']==SID)
    r=dict(r,_deterministicContactCleanup=True,_nativeLdrawColourCodes={n:c for c,n in native.COLOURS.items()})
    report=p.generate(r,out);dest=out/SID;lines=['0 Retail4990 reconstruction; architecture confirmed, appearance NOT accepted','0 Source LXF author UNVERIFIED; PERMISSION_REQUIRED']
    for row in native.FIDELITY['rows']:
        pos=[row['positionLdu'][i]-native.FIDELITY['datumLdu'][i] for i in range(3)]
        lines.append('1 '+str(row['colourCode'])+' '+' '.join(format(v,'.12g') for v in pos+sum(row['basis'],[]))+' '+row['mould'])
    (dest/(SID+'.ldr')).write_text('\n'.join(lines)+'\n')
    ledger=json.loads((ART/'Evidence/reconstruction-ledger.json').read_text())
    report.update(sourceKey='retail4990-reconstructed',sourceFidelity=native.FIDELITY,sourceAuthor='UNVERIFIED_LOCAL_LXF_AUTHOR',sourceClassification='DIRECTOR_SELECTED_RETAIL4990_RECONSTRUCTION',
      candidateStatus='RECONSTRUCTION_IN_PROGRESS_NOT_FULL_FIDELITY',rightsStatus='PERMISSION_REQUIRED',shippingUseAuthorized=False,normalGameIntegration=False,directorAccepted=False,globalIntegrationAuthorized=False,
      newArchitecture=False,originalRelativeTransformsUnchanged=False,physicalManufacturabilityCertified=False,sourceOriginalLxfSha256=sha(ART/'Quarantine/4990.lxf'),
      reconstructionLedgerSha256=sha(ART/'Evidence/reconstruction-ledger.json'),printsStatus='Native printed moulds restored where verified; unavailable terrain rock pattern remains explicit.',
      decorationProvenance='Licensed native printed mould material regions, not project-authored artwork.',flexibleSurfaceCount=5,exporterAssemblyGeneratorInvoked=False)
    save(dest/'candidate.json',report)
    if out.name!='Repeat':save(ART/'sources.json',[dict(key='retail4990-reconstructed',nameUa='4990 · реконструкція retail',folder=str(dest),report=report)])
if __name__=='__main__':main()
