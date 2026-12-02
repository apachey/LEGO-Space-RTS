"""Read real pinned hole primitives, never infer joint spacing from outer bounds."""
from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parents[2];ART=ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13';LIB=Path('/private/tmp/t084-ldraw-official-2026-08/ldraw/parts')
def main():
 rows={}
 for mould in ['3702','3894','32524','32316','3937','3938']:
  native=[]
  for line in (LIB/(mould+'.dat')).read_text().splitlines():
   t=line.split()
   if len(t)==15 and t[0]=='1' and t[-1] in ['peghole.dat','beamhole.dat']:
    x,y,z=map(float,t[2:5]);native.append([x/20,z/20,-y/20])
  rows[mould]={'sourceFile':str(LIB/(mould+'.dat')),'nativeSourceHoleOpenings':native}
  if mould in ['3702','3894']:
   rows[mould]['measuredEndHoleSpanStuds']=max(v[0] for v in native)-min(v[0] for v in native)
   rows[mould]['measuredHoleHeightStuds']=sum(v[2] for v in native)/len(native)
 # Hole axes for flat beams are LDrawY/sourceZ; the authored EulerX rotation never turns them into sourceX.
 problems=[dict(id='building.rock_raiders.ore_processing_plant',blocking=True,component='Actual6StudJawCarrier and Rigid4StudCentreDistanceRod',fact='32524/32316 hole axes are native sourceZ. Authored EulerX keeps them in YZ; shafts are sourceX.',holeAxisDotShaft=0.0,required='Proper source basis: native longY follows jaw/rod, native thicknessZ maps onto shaftX.'),dict(id='building.ali.resonance_core',blocking=True,component='PairedContainmentBone',fact='3702 has7holes spanning6studs;3894 has5holes spanning4studs. Authored axle-centre distances are7and5studs. Native hole height is-.5, authored datum uses-.6.',lowerRealSpan=rows['3702']['measuredEndHoleSpanStuds'],lowerAuthoredSpan=7,upperRealSpan=rows['3894']['measuredEndHoleSpanStuds'],upperAuthoredSpan=5,required='Place axles at real hole centres/height, shorten or independently redesign the restraints before another geometry iteration.')]
 result=dict(status='FAIL_PHYSICAL_CONNECTIONS',sourceNativeEvidence=rows,blockingObjects=problems,analyticalClosureDoesNotCertifyPhysicalAttachment=True)
 (ART/'v3-connector-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],'2objects blocked')
if __name__=='__main__':main();raise SystemExit(1) # Physical attachment is a blocking failed gate
