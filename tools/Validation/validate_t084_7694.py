"""7694 authority adapter retaining every established batch geometry assertion.

Does not authorize old blocked manifests or change frozen reconciliation inputs.
"""
from pathlib import Path
import sys,json,math,hashlib
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/Validation'))
import validate_t084_production_batch as baseline
from world_rows import frame,mv,add
OUT=ROOT/'Artifacts/T084-Production-7694'
KEY='7694:unit.astronauts.t3_trike'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def authorized(key):
    a=read(OUT/'authorization.json');r=read(a['readiness'])['manifests'][key]
    return key==KEY==a['key'] and a['geometryWorkAuthorized'] and not a['globalProductionAuthorized'] and not a['blockedManifestsAuthorized'] and sha(a['readiness'])==a['readinessSha256'] and r['reconciliation_stage']=='RECONCILIATION_COMPLETE' and r['ready_for_production_geometry_work']
# Mechanical assertions remain independent of the generator's stored residuals.
def mechanical(source):
    parts={p['sourcePart'].split(':')[-1]:p for p in source['parts']}
    for ref,axle,wheel,cid,colour,axis in [('39','32','40','2723','0',[0,1,0]),('61','54','64','3736','15',[0,0,1]),('62','46','63','3736','15',[0,0,1])]:
        p=parts[ref];assert p['canonicalIdentity']==cid and p['file']==cid+'.dat' and p['row'].split()[1]==colour
        pp,pr=frame(p['row']);wp,wr=frame(parts[wheel]['row']);ap,ar=frame(parts[axle]['row'])
        wa=mv(wr,[0,0,1]);ra=mv(pr,axis);aa=mv(ar,[1,0,0]);delta=[pp[i]-wp[i] for i in range(3)]
        signed=sum(delta[i]*wa[i] for i in range(3));radial=math.sqrt(sum((delta[i]-signed*wa[i])**2 for i in range(3)))
        assert radial<.0001 and abs(signed-(20 if cid=='2723' else 10))<.0001,('Wrong station datum/seating',ref)
        assert abs(sum(wa[i]*ra[i] for i in range(3)))>.99999 and abs(sum(wa[i]*aa[i] for i in range(3)))>.99999,('Wrong rotor plane',ref)
        d=[pp[i]-ap[i] for i in range(3)];ax=sum(d[i]*aa[i] for i in range(3));assert math.sqrt(sum((d[i]-ax*aa[i])**2 for i in range(3)))<.002
    assert sum(p['file']=='2723.dat' for p in parts.values())==1 and sum(p['file']=='3736.dat' for p in parts.values())==2
    assert all(p['file'] not in ['87751.dat','72504.dat'] for p in parts.values()),'Proxy shell retained'
    hoses=[p for p in parts.values() if p['file']=='71952.dat'];assert len(hoses)==2
    for hose,axle in zip(hoses,['50','44']):
        hp,hr=frame(hose['row']);ap,ar=frame(parts[axle]['row']);assert math.dist(hp,ap)<.002
        assert abs(sum(mv(hr,[1,0,0])[i]*mv(ar,[1,0,0])[i] for i in range(3)))>.99999
    crew=next(a for a in source['productionAssembly']['allocations'] if a.get('kind')=='production-only seated operator')
    seat,sr=frame(parts['80']['row']);lp,lr=frame(parts['78']['row']);hip,hipr=frame(parts['79']['row'])
    assert math.dist(lp,add(seat,mv(sr,[0,-9,18])))<1e-6
    assert math.dist(lp,add(hip,mv(hipr,[0,12,0])))<1e-6
    assert parts['77']['row'].split()[2:14]==parts['78']['row'].split()[2:14]
    tip,tr=frame(parts['89']['row']);knob=add(tip,mv(tr,[0,-34,0]))
    for sign,ref in [(-1,'94'),(1,'92')]:
        hp,hr=frame(parts[ref]['row']);actual=add(hp,mv(hr,[0,-.8229,-9.8948]));target=add(knob,mv(sr,[sign*3,0,0]));assert math.dist(actual,target)<.02,'Hands fail physical knob seating'
    _,headr=frame(parts['96']['row']);assert mv(headr,[0,0,-1])[2]<-.8,'Operator faces away from -Z vehicle forward'
    return dict(rotorDatumSeating='PASS',independentStations='PASS',wholeSleeves='PASS',operatorSeatingControls='PASS',sourceReplacementDuplication='PASS',forward='-Z',up='+Y')
def validate():
    source=read(OUT/'input.json');mechanics=mechanical(source)
    # Execute the unchanged batch validator body with the new immutable overlay
    # manifest and this scope's generator trace. No assertion is removed.
    text=(ROOT/'tools/Validation/validate_t084_production_batch.py').read_text()
    start=text.index('def validate_component(');end=text.index('\ndef main():',start)
    body=text[start:end].replace("Artifacts/T084-Reconciliation/workbench/reviewed-production-manifest-candidates.json","Artifacts/T084-Technical-Flex-Pass-2026-10-06/reconciliation-snapshot/reviewed-production-manifest-candidates.json").replace('tools/blender/generate_t084_batch.py','tools/blender/generate_t084_7694.py')
    context=dict(vars(baseline));context.update(authorized=authorized)
    exec(compile(body,str(__file__),'exec'),context)
    qa=context['validate_component'](OUT);qa.update(mechanics)
    surfaces=read(OUT/'surfaces.json');printed={p['sourcePart'].split(':')[-1] for p in surfaces['parts'] if p.get('productionPrintTrace')}
    assert printed=={'2','16','17','18','39','76','90','96'},'Required six sheet stickers plus head/torso print missing'
    qa['exactStickerInstallation']='PASS'
    close=qa['lodBounds']['Close'];assert close['max'][1]>close['min'][1] and .5<close['max'][1]-close['min'][1]<8
    assert all(abs(v)<15 for corner in close.values() for v in corner),'Unbounded/loose unit geometry'
    qa['boundsScale']='PASS';(OUT/'geometry-qa.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2));return qa
if __name__=='__main__':validate()
