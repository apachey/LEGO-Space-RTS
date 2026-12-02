"""Version-bound architectural audit; source authenticity alone never grants readiness.

Requirements describe visible evidence for existing T082/T085 roles. They add no
gameplay, occupancy simulation, resource, command, or invented Martian biology.
"""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ART=ROOT/'Artifacts/T086-Functional-Architecture-2026-10-14'
FACETS=['assemblyValidity','architecturalCompleteness','functionalCredibility','referenceFidelity']
# Minimum physical evidence, not recipes or permission to invent the missing parts.
REQUIREMENTS={
'rock_raiders.hq':['Connected command/operations workface and recognizable tower/crane worksite','Crew occupation/release area, accessible resource receiver and clear Crew exit'],
'rock_raiders.ore_processing_plant':['Receiving hopper, supported processing machinery and connected output path','Vehicle unloading pocket; material path from input through processor to output'],
'rock_raiders.power_station':['Complete planted generator with supported energy machinery and service face','Identifiable energy-producing assembly, cooling/connection fittings; no invented fuel'],
'rock_raiders.vehicle_service_bay':['Open maintenance floor, bridge/gantry and purposeful service equipment','Ingress, working volume and unobstructed egress for Hover Scout, Rapid Rider and Medium Loader Dozer'],
'rock_raiders.engineering_workshop':['Whole heavy assembly yard, supported lift and module/tool storage','Huge-unit accommodation and full heavy production exit, including Tunnel Transport'],
'rock_raiders.crystal_vault':['Protected crystal chamber inside segmented reinforced frame','Actual storage volume, crystal seating and guarded transfer access'],
'rock_raiders.crusher_barrier':['Planted transverse barrier and supported contact blade','Credible ground contact/displacement tool and load path; no detached vehicle bucket'],
'rock_raiders.cutter_mast':['Planted narrow tower with elevated aiming/tool head','Supported anti-air head, plausible aim clearance and separate work lamp'],
'ast.mb01_eagle_command_base':['Accepted open command gantry, transfer station and ground bay','Protected connection-v2 command/transfer worksite, separate Crew and Mono Jet exit'],
'ast.field_systems_garage':['Whole low open production portal, side racks and work floor','Accommodation and exit for Rover, T3-Trike and Solar Explorer; no wing-only donor'],
'ast.mission_vehicle_bay':['Whole paired assembly rails and rear supported lift','Usable Mission chassis assembly volume and unobstructed Huge front exit'],
'ast.flight_operations_pad':['Complete wide landing/assembly deck with grounded supports','Usable aircraft accommodation, lift/service access and clear aircraft release'],
'ast.service_refit_hub':['Open service ring with documented Field/Mission docking/tool modules','Accessible servicing volume, ingress and actual module/tool attachment interfaces'],
'ast.solar_energy_array':['Connected low field of identifiable solar collectors and support rails','Stationary solar collection area and controller; spacecraft wings alone are insufficient'],
'ast.frontier_extraction_station':['Whole receiving station, transfer mast and sealed-container rack','Open material intake and continuous receiver-to-storage connection; launchers are not hoppers'],
'ast.modular_sentinel_defense':['Planted common stabilizer mount and distinct interchangeable defense heads','Actual supported ground/air tool apertures and aiming clearance; sensor dish alone is insufficient'],
'ali.etx_command_core':['Whole planted shell cradle, operational landmark and forward opening','Servitor occupation/release bay, receiving interface and distinct command workface'],
'ali.resonance_core':['Whole crystal chamber, supported retention clamps and separate charge rings','Readable existing crystal seats and credible commit/withdraw access; no aircraft collar alone'],
'ali.etx_fabricator':['Complete paired low shell facility around open assembly channel','Servitor/Skimmer/Jet working volume, feed interface and clear production release'],
'ali.reconfiguration_dock':['Complete supported opposed shell towers and suspended cradle','Advanced-unit accommodation, module handling and Huge straight exit'],
'ali.power_coupler':['Whole planted opposed arcs around conductor and supported connection base','Identifiable energy coupling assembly; no crystal-charge substitution or detached ship wings'],
'ali.etx_defense_node':['One planted mount and complete distinct Ground/Air heads','Supported tool apertures and mechanical exchange interface; no parked attack craft'],
'mar.aero_tube_hangar':['Whole unequal open towers, central Tube ramp and supported receivers','Worker occupation/release area, Aero Skiff assembly deck and physically open network ports'],
'mar.settlement_station':['Whole raised platform, dominant junction and connected local working/occupation area','Believable sheltered or occupied settlement volume with access, resource receive, Worker bay/exit and real Tube ports; no invented biology or housing economy'],
'mar.mechanical_workshop':['Whole walker-scale floor, supported unequal tools/crane and side racks','Working volume and Huge exit for all six canonical ground vehicles; arm-only donor insufficient'],
'mar.pressure_generator':['Whole planted three-tier pressure unit, native casing and real inlet','Connected functional pump/bellows/inlet assembly; arbitrary crank or rotating drum forbidden'],
'mar.routing_laboratory':['Whole eccentric working platform and supported routing demonstration drum','Accessible research workface and demonstrator connections; does not become an extra Station'],
'mar.excavation_plant':['Whole planted claw/hopper/output-berth facility','Continuous resource intake/processing/output path; no parked Searcher or detached claw'],
'mar.deflector_arm':['Planted load-bearing shoulder, articulated arm and broad paddle','Coherent ground pushing tool and recovery clearance; gripping claw is not the approved paddle'],
'mar.aero_guard_tower':['Whole planted open mast and upper tracking/tool equipment','Elevated anti-air function, supported aim path and separate lower Tube detail'],
'mar.aero_tube_link':['Whole supported transparent route with real open collars at both ends','Continuous traversable interior along existing authored route; 1x1 mask is not route length'],
}
SOURCE_GAPS={
'rock_raiders.hq':'The source supplies complete handling/operations modules, but the selected adaptation omits the specified receiving chute and Crew working/release facilities.',
'rock_raiders.ore_processing_plant':'Separate42055 conveyor, hopper and sorter do not supply a complete compatible compact receiving/processing line; old jaw linkage is physically blocked.',
'rock_raiders.power_station':'4990 console/tower and8964 transmission do not constitute the required stationary generator/cooling enclosure.',
'rock_raiders.vehicle_service_bay':'4990 cargo gantry supplies columns/rails/operator carriage, not a documented Medium-width vehicle maintenance bay, ramp or service tools.',
'rock_raiders.engineering_workshop':'Gantry, winch and drill are separate modules; a documented Huge-yard support/bridge arrangement and tool interfaces are missing.',
'rock_raiders.crystal_vault':'8964 cage is an incomplete prior reconstruction;4970 cargo body is a vehicle module, not the complete reinforced crystal chamber/transfer hatch. No verified complete8964 digital assembly is present.',
'rock_raiders.crusher_barrier':'4950 articulated bucket supplies a valid handling tool, but not the complete planted barrier/blade support arrangement.',
'rock_raiders.cutter_mast':'4990 tower and4910 fittings lack a documented supported anti-air tool/U-head and complete grounded mast.',
'ast.mb01_eagle_command_base':'Protected exact accepted version; no new gap asserted.',
'ast.field_systems_garage':'7690 A-frame and7315 pods/outriggers lack a documented whole garage sized for the Field roster and connected racks.',
'ast.mission_vehicle_bay':'Support frame and vehicle cargo decks do not supply a documented whole paired-rail Huge production facility/lift.',
'ast.flight_operations_pad':'Rack, dish and spacecraft wing structures do not form an instructed aircraft-supporting deck/release facility.',
'ast.service_refit_hub':'7315 spacecraft compartment and7690 transfer carrier lack whole service-ring/docking/tool interfaces.',
'ast.solar_energy_array':'7315 has spacecraft wings, not the specified stationary six-panel field with hinge rails/controller/supports.',
'ast.frontier_extraction_station':'7691 offers a weapon-launching station and hose/canister motifs. Its local CAD uses a pulley-chain hose and brick-built canister proxy; documented material hopper and verified genuine sealed-container/interface are missing.',
'ast.modular_sentinel_defense':'Source sensor bracket and ship weapons lack the complete common stabilizer/base and interchangeable defense heads.',
'ali.etx_command_core':'Carrier collars and transforming limbs lack whole planted command/worker/receiving facility.',
'ali.resonance_core':'Collar/landing limbs and blocked cage do not provide six source-supported crystal seats, retaining geometry and correct latch spacing.',
'ali.etx_fabricator':'Carrier/hull modules lack whole planted production channel, feed interfaces and compatible paired arms.',
'ali.reconfiguration_dock':'Transforming ship shells do not provide a documented grounded two-tower cradle and Huge service/production clearance.',
'ali.power_coupler':'Opposed spacecraft wings and small attack hull do not prove an independent complete stationary energy-coupling facility.',
'ali.etx_defense_node':'Small attack hull and cannon fittings do not provide planted common mount and complete Ground/Air exchange heads.',
'mar.aero_tube_hangar':'7317 main frame exists, but digital receiver/sled/tube proxy assemblies prevent certifying the whole open traversable facility.',
'mar.settlement_station':'The documented platform is a useful module. Compatible occupied settlement space, access, lower junction and complete resource/Worker interfaces are absent.',
'mar.mechanical_workshop':'7317 frame and7316 claw do not provide complete walker-scale floor, two source-supported tool interfaces and Huge exit.',
'mar.pressure_generator':'No new independent pump factory-registration/soft-interface witness; shortcut repeats the old components.',
'mar.routing_laboratory':'Platform/loop modules lack complete indexed demonstrator, occupied research workface and connected drum/gate.',
'mar.excavation_plant':'Searcher claw/frame and conveyor alternatives lack whole planted hopper-to-output process and compatible interfaces.',
'mar.deflector_arm':'7316 documented gripping claw is not the T085 broad pushing paddle; planted shoulder/paddle mounting method still lacks instruction evidence.',
'mar.aero_guard_tower':'Mech torso and control platform lack complete planted high mast and documented supported anti-air tool/aiming geometry.',
'mar.aero_tube_link':'7317 proves physical Tube connections, but local CAD pulley chains and brick-built end proxies do not preserve the real hollow Tube/collar geometry. A complete verified endpoint/path assembly is missing; canonical1x1 is only definition mask.',
}

def ready_for_geometry(entry,gate):
    """Fail closed for missing/stale audit, including an authentic but unsuitable donor."""
    if not gate or gate.get('assetVersion')!=entry['version'] or gate.get('glbSha256')!=entry.get('glbSha256',''):return False
    if gate.get('classification')=='DIRECTOR_ACCEPTED':
        return (entry['stableId']=='building.ast.mb01_eagle_command_base'
                and entry['version']=='cf0a1ada511fe81c104461f8b7caf57f3c053f509cfadbd9edfcf76306f2ff64'
                and entry['glbSha256']=='4475b9d2d2a9843277e6ba8ff696d22bb7ab360838cf2846950ce7af26b17f15')
    return entry.get('hasGeometry',False) and gate.get('classification')=='COMPLETE_BUILDING' and all(gate.get(k)=='PASS' for k in FACETS)

def main():
    records=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']
    sources=json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/instruction-sources.json').read_text())['assets']
    bysource={x['canonicalObjectId']:x for x in sources}
    # Audit the frozen pre-task manifest: reproducible even after review status changes.
    entries=json.loads((ART/'Before/GodotClient/InfrastructureReview/ProductionBatch/manifest.json').read_text())
    byentry={x['stableId']:x for x in entries};audit=[]
    for r in records:
        sid=r['identity']['stableId'];e=byentry[sid];s=bysource[sid]
        a=dict(stableId=sid,nameUa=r['proposal']['nameUa'],canonicalRole=s['canonicalRole'],
               assetVersion=e['version'],glbSha256=e.get('glbSha256',''),
               recognizableFeatures=REQUIREMENTS[sid[9:]][0],necessarySpaceOrMachinery=REQUIREMENTS[sid[9:]][1],
               sourceProvides=[dict(sourceKey=i['sourceKey'],pdfPages=i['pdfPages'],module=i['module']) for i in s['selectedInstructions']],
               missing=s['specificLimitation'],classification='SOURCE_BLOCKED' if s['constructionReadiness']=='PARTIAL_INSTRUCTIONS_AVAILABLE' else 'NOT_RECONSTRUCTED',
               gateClass='BLOCKING_NOW',directorAccepted=False,
               provenance='T082 packet + T085 registry proposal/contentBuilding; targeted existing-source audit, not a canon amendment')
        a['sourceConstructionGap']=SOURCE_GAPS[sid[9:]]
        a.update({k:'NOT_VERIFIED' for k in FACETS})
        if sid.endswith('mb01_eagle_command_base'):
            a.update(classification='DIRECTOR_ACCEPTED',directorAccepted=True,missing='None reopened: preserve the exact accepted geometry and approval scope.')
            a.update({k:'ACCEPTED_BASELINE' for k in FACETS})
        elif sid.endswith('settlement_station'):
            a.update(classification='PARTIAL_ASSEMBLY',assemblyValidity='VALID_MODULE',architecturalCompleteness='FAIL',functionalCredibility='FAIL',referenceFidelity='FAIL',
                     missing='27-part7317 p41-44 control/dish platform only. No habitable/occupation module with justified access, dominant lower junction, local receiver, Worker working bay or complete Tube ports. No compatible reproducible habitat construction found in the bounded7317/7316/7315/7313/7314 corpus and fan-instruction search. Human7315 spacecraft pods cannot be silently reassigned to Martian settlement architecture.',
                     reasonUa='Часткова збірка: верхня платформа7317. Немає життєвого/робочого об’єму з доступом, нижнього вузла, приймача та Worker bay. Директор не прийняв будівлю.')
        elif sid.endswith('pressure_generator'):
            a.update(classification='SOURCE_BLOCKED',assemblyValidity='NOT_VERIFIED',architecturalCompleteness='PARTIAL',functionalCredibility='PARTIAL',referenceFidelity='PARTIAL',
                     missing='Complete30587c01 shortcut repeats the same four identity-matrix factory parts; it adds no new soft-bellows/inlet witness.145 contact pairs and Needs Work mould registration remain unclassified. Prior bounded attempts preserved; no third speculative offset/rebuild.',
                     reasonUa='SOURCE BLOCKED: потрібен незалежний точний свідок посадки сильфона та приймача. Повторення тих самих деталей не усуває проблему.')
        elif sid.endswith('vehicle_service_bay'):
            a.update(classification='PARTIAL_ASSEMBLY',assemblyValidity='VALID_MODULE',architecturalCompleteness='PASS',functionalCredibility='FAIL',referenceFidelity='PARTIAL',
                     missing='Authentic complete4990 cargo gantry, not yet a complete vehicle service facility. Native inner support gap8studs=2.56world versus4world Small/6world Medium footprint. Rapid Rider mesh3.796wide cannot enter this gap. Ground-to-floor step1.2stud=.384world has no documented vehicle ramp. Rail operator carriage has no documented maintenance tool/connection. Existing clear external spawn boundary did not test interior ingress.',
                     reasonUa='PENDING · конструктивна проблема: портал2,56 завширшки, Rapid Rider3,80; Medium footprint6. Є поріг0,384 без пандуса. Візок4990 не має сервісного інструмента.')
        elif sid.endswith('rock_raiders.hq'):
            a.update(classification='PARTIAL_ASSEMBLY',assemblyValidity='VALID_MODULE',architecturalCompleteness='PASS',functionalCredibility='PARTIAL',referenceFidelity='PARTIAL',
                     missing='Connected instructed4990 worksite with towers and crane is coherent architecture. Its operations equipment is recognizable, but T085 specified Crew work/release and front-left receiving chute are not reconstructed. Crane is supported handling equipment, not evidence by itself of command/receiving function. Flat shared foundation does not supply those missing facilities.',
                     reasonUa='PENDING · цілісний робочий майданчик4990, але приймальний жолоб і Crew робоча/випускна зона не побудовані. Кран сам по собі не доводить повноту штабу.')
        elif sid.endswith('aero_tube_link') and (ART/'Build'/sid/'candidate.json').exists():
            folder=ART/'Build'/sid;c=json.loads((folder/'candidate.json').read_text())
            source_sha=hashlib.sha256((folder/'assembly.json').read_bytes()).hexdigest()
            a['assetVersion']=hashlib.sha256(json.dumps(dict(glb=c['glbSha256'],source=source_sha,design=c['designVersion']),sort_keys=True).encode()).hexdigest()
            a['glbSha256']=c['glbSha256'];a['classification']='PARTIAL_ASSEMBLY'
            a['reasonUa']='Новий цілий straight-link кандидат7317: справжня порожниста23221 та дві опорні станції. Внутрішня перевірка; ACCEPT поки недоступний.'
            a.update(classification='SOURCE_BLOCKED',assemblyValidity='VALID_MODULE',architecturalCompleteness='PASS',functionalCredibility='FAIL',referenceFidelity='PASS',
                missing='Complete native LEGO connection is structurally coherent, but its roughly.96world outer width cannot accommodate accepted7302 Worker Robot (4.105world wide,2.311world high) or demonstrate its required transit. No documented compatible wider hollow route/ports or instructed robot transit configuration exists in this bounded source. Do not scale real moulds, shrink the accepted robot or change Tube eligibility.',
                sourceConstructionGap='Native23221 and real30585a resolve CAD hose/cuff proxies for a straight connection, but fail the canonical passenger accommodation gate. Need source-supported appropriately sized hollow transport construction/ports.',
                reasonUa='SOURCE BLOCKED · повна LEGO-лінія7317, але не готовий ігровий Link: труба приблизно0,96 завширшки, прийнятий Worker Robot4,11×2,31. Транзит не вміщається. ACCEPT недоступний.')
            q=ART/'link-visual-qa.json'
            if q.exists():
                qa=json.loads(q.read_text())
                if qa.get('glbSha256')==a['glbSha256'] and qa.get('assetVersion')==a['assetVersion'] and qa.get('allFourFacetsPassed'):
                    a.update({k:'PASS' for k in FACETS})
                    a.update(classification='COMPLETE_BUILDING',missing='No missing geometry in this complete straight-link variant. Bent/arbitrary legal route readout and Station integration remain BLOCKING_LATER before gameplay integration.',
                        sourceConstructionGap='Resolved for a whole straight connection: native23221, real30585a and p66 instructed terminals. The old pulley/cuff proxies are not imported.',
                        reasonUa='COMPLETE BUILDING · повний прямий Aero Tube Link7317. Порожниста труба, два відкриті з’єднувачі та посаджені опори перевірені. Очікує огляду; директором не прийнято.')
            e=dict(e,version=a['assetVersion'],glbSha256=a['glbSha256'],hasGeometry=True)
        a['geometryAcceptEnabled']=ready_for_geometry(e,a)
        a['currentCandidate']=('EXACT_ACCEPTED_GEOMETRY' if a['directorAccepted'] else 'ACTUAL_DIAGNOSTIC_GEOMETRY' if e['hasGeometry'] else 'NO_INSTRUCTION_BASED_GEOMETRY; legacy experiments excluded')
        audit.append(a)
    assert len(audit)==31 and set(REQUIREMENTS)==set(SOURCE_GAPS)=={x['stableId'][9:] for x in audit}
    payload=dict(schema='t086.functional-architecture.v1',facets=FACETS,policy='All four facets must PASS for a new COMPLETE BUILDING. A VALID MODULE is not a completed canonical building. Exact accepted Eagle remains protected.',
                 assets=audit,newCompleteBuildings=sum(x['classification']=='COMPLETE_BUILDING' for x in audit),directorAcceptedInfrastructure=1,
                 unsupportedClaims=['No new housing gameplay, alien biology or rooms requirement added to canon','No legacy geometry repair or full31-object geometric PASS claimed'])
    ART.mkdir(exist_ok=True);(ART/'functional-audit.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    print('AUDITED',len(audit),'canonical roles; accepted1; new complete',payload['newCompleteBuildings'],'; genuine geometry candidates remain diagnostic where a facet fails')

if __name__=='__main__':main()
