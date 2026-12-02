"""Whole source-supported straight Aero Tube connection, through the proven exporter.

The real native23221 replaces its digital pulley approximation. This is an
isolated straight-route geometry fixture, never a new route solver or gameplay
integration. Rigid parts and the complete native hose remain unscaled.
"""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14'
sys.path.insert(0,str(ROOT/'tools/t086_examples'))
from architecture import Construction
IDS=['building.mar.aero_tube_link']

def part(a,mould,pos,colour,page,step,tag,rotation=0,role='Body'):
    a.part(mould,pos,colour,rot=(0,0,rotation),role=role,tag=tag)
    a.parts[-1]['instruction']=dict(sourceKey='7317',pdfPages=[page],step=step,
        module='complete_native_hose' if mould=='23221' else 'documented_ground_terminal',
        sourceDesignId=mould,nativeShapeUnscaled=True,sourceKind='OFFICIAL_INSTRUCTION_AND_LICENSED_CANONICAL_PART',
        placementWitness='7317 p66 terminal stud grid and p68-70 port-to-port installation; LDraw native tube/collar datums; T084_TRACK_AERO_FAMILY_RESOLUTION documented23221/30585a correspondence')

def build(record):
    a=Construction(record)
    # Native23221 end planes at0/-648LDU:32.4studs, proper180deg rotation.
    # Short30585a front/rear shoulder at-1.5/+.3stud (not30585b's-2.5).
    # End ring extends.15stud beyond the tube datum. Datum+.15 seats its rim
    # at the native+.3 rear shoulder, with1.65stud of source tube in the cuff.
    part(a,'23221',(0,-16.2,4.8),'TransBlack',68,'physical port-to-port tube','Whole23221',180,'Glass')
    for side in [-1,1]:
        y=side*16.05;rotation=180 if side<0 else 0
        seat=y-side*.5
        part(a,'3020',(0,seat,.4),'Tan',66,1,'GroundPlate'+str(side))
        part(a,'3001',(0,seat,1.6),'LightGray',66,1,'LowerBrick'+str(side))
        part(a,'3001',(0,seat,2.8),'LightGray',66,1,'UpperBrick'+str(side))
        part(a,'30585a',(0,y,6.4),'SandPurple',66,2,'NativeShortJoiner'+str(side),rotation)
        part(a,'3020',(0,seat,6.8),'Tan',66,3,'NativeJoinerCap'+str(side))
    a.assembly('whole_straight_route','Continuous real hollow hose with two planted, accessible terminals.',
        '7317 p66 documented terminals; p68-70 complete Tube connectivity. Ground0, plate top.4, brick tops1.6/2.8, joiner floor2.8/top6.4, bore4.8. Native23221 and short30585a stay separate real moulds. No capped/filled pipe, pulley proxies or source inventory rewrite.')
    a.sockets.update(Socket_Selection=[0,0,0],Socket_Health=[0,0,7],
        Socket_LinkStart=[0,-16.55,4.8],Socket_LinkEnd=[0,16.55,4.8],
        Socket_TubePath=[0,0,4.8],Socket_DamageVfx=[0,0,4.8],Socket_AudioPressure=[0,0,4.8])
    a.instruction_source='7317';a.instruction_pages=[66,68,69,70]
    a.animation_applicability='NOT_APPLICABLE_TO_STATIC_ROUTE_GEOMETRY'
    a.mechanicalScenario=dict(kind='static-instruction-reconstruction',idle='Whole continuous connection at rest.',
        work='Fixed hose/collars/supports. Passenger movement requires the existing authoritative TubeTransfer readout, outside this isolated geometry batch. No moving decorative hose, fake traffic or pump.',disabled='All physical geometry stays fixed.')
    a.notes.extend(['Complete straight-link geometry candidate, not a housing building or a loose Tube end.',
        'Source-specific disclosure: revised real30585a replaces the original multipart short cuff, backed by frozen T084 inventory/signature correspondence. Does not interchange30585a/b or alter protected source allocation.',
        'TransBlack is LDraw40 dark transparent smoke (source7317 inventory Trans-Brown), not the digital model solid-gray material27.',
        'Native fixture spans33.1studs between external port datums. The canonical1x1 definition mask is not link length. This fixture is reviewed outside gameplay; arbitrary/bent route readout and Station attachment remain BLOCKING_LATER before integration.',
        'No lamp: transparent hose is not a physical light. No invented collar hinge/drive or decorative animation.'])
    return a

def prepare():
    cfg=json.loads((ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14/catalog-input.json').read_text())
    cfg['moulds']=['23221','3020','3001','30585a']
    (ART/'catalog-input.json').write_text(json.dumps(cfg)+'\n')
    print('Native full23221 + documented two7317 ground terminals; four genuine mould roots')

if __name__=='__main__':prepare()
