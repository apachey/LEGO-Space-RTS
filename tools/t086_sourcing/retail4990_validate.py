"""Independent reconstruction checks. Technical PASS is not finished retail fidelity."""
import collections,json,math,sys
from pathlib import Path
from retail4990_prepare import ROOT,ART,OLD,SID,sha,save,parse
from rru_inventory import mm,mv
import rru_validate
rru_validate.ART=ART
sys.path.insert(0,str(ROOT/'tools/t086_infrastructure'))
from validate import geometry

def near(a,b,tol=1e-5):
    assert len(a)==len(b) and max(abs(x-y) for x,y in zip(a,b))<tol,(a,b)
def point(r,p):return [r['positionLdu'][i]+v for i,v in enumerate(mv(r['basis'],p))]
def main():
    folder=ART/'Build'/SID;report=json.loads((folder/'candidate.json').read_text());glb=folder/(SID+'.glb')
    assert sha(glb)==report['glbSha256'];rows=json.loads((ART/'Quarantine/corrected-world-rows.json').read_text());ledger=json.loads((ART/'Evidence/reconstruction-ledger.json').read_text())
    parts=json.loads((folder/'assembly.json').read_text());cat=json.loads((ART/'mould-catalog-v3.json').read_text());datum=report['sourceFidelity']['datumLdu'];byref=collections.defaultdict(list)
    C=[[1,0,0],[0,0,1],[0,-1,0]];CI=[[1,0,0],[0,0,-1],[0,1,0]]
    for r in rows:
        assert r['mould']!='ls01.dat'
        byref[r.get('sourceRef','replacement')].append(r)
        R=r['basis'];near([sum(R[k][i]**2 for k in range(3)) for i in range(3)],[1,1,1])
    for p in parts:
        r=rows[p['sourcePartIndex']];x,y,z=r['positionLdu'];near(p['position'],[(x-datum[0])/20,(z-datum[2])/20,(datum[1]-y)/20])
        near(sum(p['basis'],[]),sum(mm(mm(C,r['basis']),CI),[]));assert p['nativeSourceMould']==r['mould']
        native=cat['moulds'][p['mould']]['sourceColourCode'];assert p['surfaceColourCode']==(r['colourCode'] if native==16 else native)
    assert len(ledger['flexibleParts'])==5 and len(ledger['printedParts'])==26
    assert sum(r['mould']=='30104k02.dat' for r in rows)==21
    assert sum(r['mould']=='30104k01.dat' for r in rows)==2
    assert sum(r['mould']=='750.dat' for r in rows)==8
    assert not any(r['mould'] in ['60169k01.dat','60169k02.dat','752.dat','3678b.dat','4460b.dat','6143.dat','44237.dat'] for r in rows)
    # Independently verify the8 cap seating datums against the actual host parts.
    seats={'350':[('61',[30,0,0]),('54',[0,0,0])],'351':[('67',[0,0,0]),('61',[-30,0,0])],
           '777':[('409',[-10,0,0]),('428',[10,0,0])],'778':[('416',[-10,0,0]),('428',[-10,0,0])]}
    contacts=[]
    for ref,hosts in seats.items():
        caps=[r for r in byref[ref] if r['mould']=='750.dat']
        for cap,(host,local) in zip(caps,hosts):
            actual=point(cap,[0,7,0]);expected=point(byref[host][0],local);near(actual,expected,.0005)
            contacts.append(dict(kind='hose-cap-seat',sourceRef=ref,hostRef=host,hostLocalDatum=local,residualLdu=math.dist(actual,expected)))
    ends=[r for r in byref['3'] if r['mould']=='30104k01.dat']
    for cap,host in zip(ends,['821','823']):
        actual=point(cap,[0,2,0]);expected=point(byref[host][0],[0,4,6]);near(actual,expected)
        contacts.append(dict(kind='chain-end-on-2432-bar',hostRef=host,residualLdu=math.dist(actual,expected)))
    # Native vertices must clear the outer face of both actual handle plates.
    # This catches a valid rigid ring whose connector is wrongly turned inward.
    def x_extent(r):
        xs=[]
        for patch in cat['sourceMoulds'][r['mould'][:-4]]:
            a=cat['moulds'][patch]['vertices']
            xs.extend(point(r,a[i:i+3])[0] for i in range(0,len(a),3))
        return min(xs),max(xs)
    handle_outer=min(x_extent(byref[host][0])[0] for host in ['821','823'])
    chain_inner=max(x_extent(r)[1] for r in byref['3'] if r['mould']=='30104k02.dat')
    assert chain_inner<handle_outer,('Chain links buried in handle backing plates',chain_inner,handle_outer)
    terrain=next(r for r in rows if r['mould']=='30271.dat');plane=terrain['positionLdu'][1]-120
    for ref in ['134','391','412','544']:
        actual=byref[ref][0]['positionLdu'][1]+24
        # Source tower matrices have sub-millimetre export noise; preserve the
        # original measurement here instead of calling it a physical certificate.
        assert abs(actual-plane)<.0001,(ref,actual,plane)
        contacts.append(dict(kind='native-base-support-plane',sourceRef=ref,residualLdu=abs(actual-plane)))
    assert datum==[60,terrain['positionLdu'][1]+4,-20]
    assert abs(report['boundsBlender']['Close']['min'][2])<1e-7
    assert report['footprintMask']==['11111111']*8
    assert report['productionExit']=={'width':2,'depth':2,'largestFootprint':'Tiny'}
    assert report['sockets']['Socket_CrewExit']==[0,-31.25,0]
    assert not any(report[k] for k in ['directorAccepted','shippingUseAuthorized','normalGameIntegration','globalIntegrationAuthorized','physicalManufacturabilityCertified'])
    dependencies=json.loads((ART/'Evidence/native-dependencies.json').read_text())
    for name,v in dependencies.items():assert sha(v['source'])==v['sha256']==sha(ART/'Quarantine/LDraw'/name)
    receipt=ART/'Evidence/deep-geometry.json'
    if '--reuse-deep' in sys.argv:
        d=json.loads(receipt.read_text());assert d['glbSha256']==sha(glb)
    else:
        counts=geometry(glb,report,deep=True);save(receipt,dict(status='PASS',glbSha256=sha(glb),triangles=counts,meaning='Root, sockets, LODs, winding, normals, duplicate/degenerate triangles; no appearance/physical certificate'))
    for ext in ['.glb','.ldr']:
        assert sha(folder/(SID+ext))==sha(ART/'Repeat'/SID/(SID+ext)),('Repeat mismatch',ext)
    assert sha(folder/'assembly.json')==sha(ART/'Repeat'/SID/'assembly.json')
    save(ART/'Evidence/attachment-datums.json',dict(status='PASS_SELECTED_DATUMS_ONLY',contacts=contacts,chainBodyToHandleBackingClearanceLdu=handle_outer-chain_inner,threadingPhysicalFit='OPEN',wholeAssemblyManufacturabilityCertified=False))
    protection=rru_validate.protected_state()
    result=dict(status='PASS_TECHNICAL_SCOPED',glbSha256=sha(glb),nativeRows=len(rows),materialFragments=len(parts),moulds=len(cat['sourceMoulds']),nativeDependencies=len(dependencies),flexibleSurfacesRecovered=5,nativePrintedInstances=26,selectedAttachmentDatums=len(contacts),repeat='BYTE_IDENTICAL_GLB_LDR_ASSEMBLY',protection=protection,
      fidelityStatus='INCOMPLETE_NOT_FINAL_ACCEPTED_GEOMETRY',blockingNow=['terrain rock print unavailable','7 original Crew decorations unavailable','LDraw71613 includes Needs Work components; electronic/lamp internals not certified','Full chain articulation/threading and all physical connections not certified'],
      blockingLater=['native extended-boom geometry exceeds8x8 footprint','portal1.92world clears canonical Tiny collision diameter1.4world; internal route/event mapping remains unintegrated','source receiving and Crew/state bindings remain unintegrated','commercial rights PERMISSION_REQUIRED'],humanReceiptCreated=False,canonImpact='NONE')
    save(ART/'Evidence/reconstruction-validation.json',result);print(json.dumps(result))
if __name__=='__main__':main()
