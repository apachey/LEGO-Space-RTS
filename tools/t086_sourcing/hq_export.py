"""Render-only local4990 MPD diagnostic through the established real-part exporter.
ls01 control nodes stay data, not substituted geometry; no assembly redesign.
"""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from hq_prepare import ROOT,ART,PREVIOUS,SID,MPD,sha,save
import rru_batch_export as native
import bpy

def main():
    assert bpy.app.version[:2]==(4,4)
    args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]).resolve()
    rows=json.loads((ART/'Quarantine/4990-renderable-rows.json').read_text())
    native.CAT=json.loads((ART/'mould-catalog-v3.json').read_text())
    native.SOURCE={'key':'retail4990-local','rowsPath':str((ART/'Quarantine/4990-renderable-rows.json').relative_to(ROOT)),
      'decodedModel':str(MPD.relative_to(ROOT)),'sha256':sha(ART/'Quarantine/4990.lxf'),'bounds':{},'studioPhysicalPartCount':949}
    native.ADAPTATION={};p=native.pipeline;p.ART=ART;p.build=native.build
    for line in (ART/'Quarantine/LDraw/ldconfig.ldr').read_text().splitlines():
        m=re.match(r'0 !COLOUR\s+(\S+)\s+CODE\s+(\d+)\s+VALUE\s+#([0-9A-Fa-f]{6})',line)
        if not m:continue
        name,number,rgb=m.groups();code=int(number)
        if code not in native.COLOURS:
            native.COLOURS[code]=('Trans' if ' ALPHA ' in line else '')+'Native_'+name;p.RGB[native.COLOURS[code]]=rgb.lower()
    native.COLOURS.setdefault(256,'Black');p.moulds()
    r=next(r for r in json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets'] if r['identity']['stableId']==SID)
    r=dict(r,_deterministicContactCleanup=True,_nativeLdrawColourCodes={n:c for c,n in native.COLOURS.items()})
    report=p.generate(r,out);dest=out/SID
    lines=['0 Local4990 full scene diagnostic; no architecture adaptation','0 Source LXF author UNVERIFIED; PERMISSION_REQUIRED','0 WARNING:97 LSynth controls retained separately; five flex surfaces unresolved']
    for row in native.FIDELITY['rows']:
        pos=[row['positionLdu'][i]-native.FIDELITY['datumLdu'][i] for i in range(3)]
        lines.append('1 '+str(row['colourCode'])+' '+' '.join(format(v,'.12g') for v in pos+sum(row['basis'],[]))+' '+row['mould'])
    (dest/(SID+'.ldr')).write_text('\n'.join(lines)+'\n')
    for o in bpy.data.objects:
        if o.name.startswith('Part_'):
            i=int(o.name.split('_')[1]);part=json.loads((dest/'assembly.json').read_text())[i];o['ldraw_mould']=part['nativeSourceMould'];o['source_part_index']=part['sourcePartIndex']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(SID+'.blend')))
    report.update(sourceKey='retail4990-local',sourceFidelity=native.FIDELITY,sourceAuthor='UNVERIFIED_LOCAL_LXF_AUTHOR',
      sourceClassification='FAN_LDD_RECONSTRUCTION_OF_FINAL_RETAIL_SET_1999',candidateStatus='DIAGNOSTIC_SOURCE_FIDELITY_BLOCKED',
      rightsStatus='PERMISSION_REQUIRED',shippingUseAuthorized=False,normalGameIntegration=False,
      directorAccepted=False,globalIntegrationAuthorized=False,newArchitecture=False,originalRelativeTransformsUnchanged=True,
      missingGeometry='Five source flex surfaces:97 LSynth controls are not actual parts. Original payload retained.',
      printsStatus='All MPD native print IDs retained; original LXF print substitutions/omissions remain source gaps, not certified retail decals.',
      physicalManufacturabilityCertified=False,sourceOriginalLxfSha256=sha(ART/'Quarantine/4990.lxf'))
    save(dest/'candidate.json',report)
if __name__=='__main__':main()
