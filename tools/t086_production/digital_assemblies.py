"""Source-first infrastructure imports through the existing T084 MPD world resolver.

No footprint-driven layout and no source proxy geometry. A recipe selects a whole
instructed facility and retains its part-to-part transforms. Datums are the actual
bottom plane of its instructed foundation, not an error-hiding global correction.
"""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Source-First-Wave-2026-10-14'
sys.path.insert(0,str(ROOT/'tools/t086_examples'))
from architecture import Construction,mm
C=[[1,0,0],[0,0,1],[0,-1,0]];CI=[[1,0,0],[0,0,-1],[0,1,0]]
COLORS={0:'Black',1:'Blue',2:'Green',3:'DarkTurquoise',4:'Red',6:'Brown',7:'LightGray',8:'DarkGray',14:'Yellow',15:'White',19:'Tan',25:'Orange',27:'Lime',33:'TransDarkBlue',38:'TransOrange',40:'TransBlack',42:'TransNeonGreen',43:'TransLightBlue',46:'TransYellow',47:'TransClear',57:'TransOrange',71:'LightBluishGray',72:'DarkBluishGray',135:'PearlSandBlue',153:'SandRed',373:'SandPurple'}
IDS=['building.rock_raiders.vehicle_service_bay','building.rock_raiders.hq']
LIB=Path('/private/tmp/t084-ldraw-official-2026-08/ldraw/parts')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def source(key):
    rows=json.loads((ART/'Sources'/(key+'-world-rows.json')).read_text())
    provenance={x['ref']:x for x in json.loads((ROOT/'Artifacts/T084-Library-QA/converted'/(key+'-provenance.json')).read_text())}
    return rows,provenance

def import_module(a,key,refs,datum,pages,name,translate=(0,0,0),colour_overrides=None):
    rows,provenance=source(key)
    for ref in refs:
        ref=str(ref);p=provenance[ref]
        for segment,item in enumerate(rows[ref]):
            t=item['row'].split();mould=t[-1][:-4]
            # Exact IDs/variants or a verified identity-matrix alias in the pinned
            # official library. Unverified converter remaps fail this import.
            if p['designID']=='43802' and mould=='4201':
                mould='43802' # exact reinforced underside present in the pinned archive
            direct=re.fullmatch(re.escape(p['designID'])+r'(?:[a-z].*|k\d.*|c\d.*)?',mould)
            alias=LIB/(p['designID']+'.dat')
            alias_rows=[s.split() for s in alias.read_text().splitlines() if s.startswith('1 ')] if alias.exists() else []
            verified_alias=(len(alias_rows)==1 and alias_rows[0][-1]==mould+'.dat' and list(map(float,alias_rows[0][2:14]))==[0,0,0,1,0,0,0,1,0,0,0,1])
            assert direct or verified_alias,('SOURCE_PROXY_OR_IDENTITY_MISMATCH',key,ref,p['designID'],mould)
            assert (LIB/(mould+'.dat')).exists(),('CANONICAL_GEOMETRY_MISSING',mould)
            code=int(t[1]);colour=(colour_overrides or {}).get(code,COLORS[code])
            xyz=list(map(float,t[2:5]))
            position=[(xyz[0]-datum[0])/20+translate[0],(xyz[2]-datum[2])/20+translate[1],(datum[1]-xyz[1])/20+translate[2]]
            rotation=[list(map(float,t[5+i*3:8+i*3])) for i in range(3)]
            basis=mm(mm(C,rotation),CI)
            # LDD float noise around exact quarter-turns; do not snap real joint angles.
            basis=[[round(v) if abs(v-round(v))<1e-6 else v for v in row] for row in basis]
            position=[round(v,5) for v in position]
            a.part(mould,position,colour,basis=basis,role='Glass' if colour.startswith('Trans') else 'Body',tag=f'{key}_{name}_ref{ref}_segment{segment}')
            a.parts[-1]['instruction']={'sourceKey':key,'pdfPages':pages,'module':name,'sourcePartRef':ref,'sourceDesignId':p['designID'],'sourceRow':item['row'],'parentHierarchy':item['parents'],'segment':segment,'nativeShapeUnscaled':True, 'convertedMould':t[-1][:-4], 'identityResolution':'EXACT_SOURCE_SHAPE_RECOVERED' if mould!=t[-1][:-4] else 'OFFICIAL_IDENTITY_ALIAS' if not direct else 'SAME_SOURCE_ID_OR_CANONICAL_VARIANT'}
    a.assembly(name,'Complete instructed module; all genuine parts retain native relative assembly transforms.',f'LEGO {key} instructions pages {pages}; source-specific foundation datum {datum}, rigid translation {translate}. No body scaling or source proxy clusters.')


def fixture(a):
    a.sockets.update(Socket_Selection=[0,0,0],Socket_Health=[0,0,28])
    mask=a.record['contentBuilding']['footprintMask'];ex=a.record['contentBuilding'].get('productionExit')
    if ex:
        w=len(mask[0]);h=len(mask);x=((w-ex['width'])//2+ex['width']/2-w/2)*2/.32
        a.sockets['Socket_ProductionExit']=[x,h/.32,0]
    a.mechanicalScenario={'kind':'static-instruction-reconstruction','idle':'Documented facility at rest.','work':'Rail carriage and crane are parked: existing building snapshot has no authoritative service-job/carriage payload. No cosmetic motion is substituted.','disabled':'All load-bearing geometry remains fixed.'}
    a.animation_applicability='NOT_APPLICABLE_TO_CURRENT_STATIC_CANDIDATE'
    a.instruction_source='4990';a.instruction_pages=list(range(19,35))
    a.notes.extend(['Original LXF is a secondary placement witness, not an official LEGO file. Construction authority is official4990 instructions. Native mould geometry is independently licensed LDraw; source substitutions are rejected before export.',
    'No figures, rock monster, vehicles, substituted terrain or copied accepted/blocked unit meshes. Prints absent in the placement source are disclosed; no invented project-authored decoration.',
    'Existing canonical footprint/exit and gameplay remain unchanged. A documented mechanical assembly can remain parked; animation is not accepted or fabricated.'])


def bay(a):
    # p19-34: the complete freestanding service/rail gantry, its real sliding
    # carriage, roof rails, four foot assemblies, foundation and service controls.
    # Native30072 foundation topY=-170.71671; bottomY=top+24LDU.
    refs=[r for r in range(19,135) if r not in [97,103,129,133]]+[135,136,137,138,139,144,145,147,148,149,150,155,156]+list(range(352,356))
    import_module(a,'4990',refs,(60,-146.71671,-20),list(range(19,35)),'complete_service_gantry')
    fixture(a)
    a.notes.append('The optional ore-bucket strings/containers and CAD substituted surrounding terrain are omitted. The complete stationary gantry, native reinforced foundation, four supported columns, twin rails and connected sliding operator carriage remain. Source30072 foundation body bottom is datumY=-146.71671; no whole-building offset hides the optional low-ground terrain.')


def hq(a):
    # Three whole source modules, retaining their original mutually compatible
    # levels. Separate tower feet are real ground assemblies, not terrain proxies.
    bay(a)
    import_module(a,'4990',list(range(600,620))+list(range(789,823)),(60,-146.79177,-20),list(range(8,20)),'complete_crane_tower',translate=(6,6,0))
    # Native command/lookout tower. Minifigure and small handheld tool omitted;
    # original source tower base is native4201, at the same foundation level.
    import_module(a,'4990',list(range(358,392))+list(range(696,737)),(60,-146.79177,-20),list(range(8,15)),'complete_command_tower')
    a.instruction_pages=list(range(8,35))
    for p in a.parts:
        p['position'][0]+=3.75
        p['position'][2]+=.2 # seated on the documented flat baseplate's body top
    a.part('3811',(8.75,6,.2),'DarkGray',tag='4990_flat_common_foundation')
    a.parts[-1]['instruction']={'sourceKey':'4990','pdfPages':[35,36,37,39], 'module':'common_ground_foundation', 'sourcePartRef':'160', 'sourceDesignId':'3811', 'sourceRow':source('4990')[0]['160'][0]['row'], 'parentHierarchy':['4990.lxf'], 'nativeShapeUnscaled':True, 'adaptation':'Native flat32x32 baseplate replaces CAD brick-built terrain, connecting the three complete facilities; matched source stud grids, no invented relief geometry.'}
    a.assembly('common_ground_foundation','Shared physically clutched baseplate and coherent worksite.', 'LEGO4990 p35-39 shared-foundation method, actual3811 flat alternative in the supplied digital scene. Foundation bottom0, body top.2, whole source facilities seated at.2 with native undersides receiving studs. Source-specific tower ground planes are -146.79177, gantry -146.71671.')
    # Preserve the genuine source turntable pivot and bind its real upper geometry
    # at all LODs. It remains parked until an authoritative job state is exposed.
    top=next(p for p in a.parts if p['instruction']['sourcePartRef']=='602' and p['instruction']['module']=='complete_crane_tower')
    pivot=a.pivot('Pivot_CraneTurntable',top['position'],'Z','Documented manual turntable; no existing building-job readout, parked.')
    for p in a.parts:
        if p['instruction']['module']=='complete_crane_tower' and (p['instruction']['sourcePartRef']=='602' or 603<=int(p['instruction']['sourcePartRef'])<=608 or 789<=int(p['instruction']['sourcePartRef'])<=822):p['parent']=pivot
    a.notes.append('Compact HQ arrangement: crane facility moved6 studs right and6 rear, entire site centred3.75 studs right. All three facilities retain rigid source-module transforms and individual ground foundations; no scaled rigid pieces or Y-offset correction. Crane is unloaded and parked; source rock-monster chain is deliberately omitted as unrelated loose scenery.')


def build(record):
    a=Construction(record)
    {'building.rock_raiders.vehicle_service_bay':bay,'building.rock_raiders.hq':hq}[a.id](a)
    return a


def prepare_catalog():
    # Reuse the same hash-locked, offline T084 loader and installed mould archive.
    # Extend an isolated palette; the126 protected mould files remain untouched.
    cfg=json.loads((ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13/catalog-input-v3.json').read_text())
    records=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']
    modules={}
    for r in records:
        if r['identity']['stableId'] not in IDS:continue
        a=build(r);modules[a.id]=a.parts
    names=sorted({p['mould'] for parts in modules.values() for p in parts})
    cfg['moulds']=names
    (ART/'catalog-input.json').write_text(json.dumps(cfg)+'\n')
    (ART/'imported-assemblies.json').write_text(json.dumps(modules,indent=2)+'\n')
    print('SOURCE FIRST',[(k,len(v)) for k,v in modules.items()],len(names),'genuine mould roots')

if __name__=='__main__':prepare_catalog()
