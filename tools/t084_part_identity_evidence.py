#!/usr/bin/env python3
"""Bounded inventory/installation identity proofs; no appearance certification."""
from pathlib import Path
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_reconcile_source import load_catalog, inventory_for

FOLDER = w.OUT / 'part-identity-pass'
FILE = FOLDER / 'heads-evidence.json'
PRINT_FILE = FOLDER / 'colour-print-evidence.json'
JOINER_FILE = FOLDER / 'joiner-evidence.json'
PIN_FILE = FOLDER / 'engine-pin-evidence.json'
SPLIT_FILE = FOLDER / 'split-round-panel-evidence.json'
TILE_FILE = FOLDER / 'unique-tile-evidence.json'


def current(path=FILE):
    if not path.exists():
        return None
    result = w.read(path)
    if result['production_authorized'] is not False:
        raise ValueError('identity research cannot authorize production')
    for name, digest in result['input_sha256'].items() | result['evidence_files'].items():
        if w.sha(Path(name)) != digest:
            raise ValueError('identity reference changed: ' + name)
    return result


def unique_budget(sid, design, canonical, colour, ids, recon, inv, alternate_design=None):
    """Reject mixtures, surplus source copies and competing physical variants."""
    family = (design,alternate_design) if alternate_design else (design,)
    physical = [p['source_part'] for p in recon['models'][sid]['parts']
                if p['source_design_id'] in family]
    options = [p for p in inv if p['part_num'].startswith(family)]
    if set(physical) != set(ids) or len(physical) != len(ids):
        raise ValueError('whole physical family is not uniquely allocated')
    if len(options) != 1 or (options[0]['part_num'], options[0]['color_id'], options[0]['quantity']) != (canonical, colour, len(ids)):
        raise ValueError('mixed or unequal official family budget')
    return {'set': sid, 'canonical_part': canonical, 'canonical_color_id': colour,
            'official_quantity': len(ids), 'source_parts': ids}


def build(source_root, prints=False, joiners=False, official=None, tile=False):
    path = TILE_FILE if tile else JOINER_FILE if joiners else PRINT_FILE if prints else FILE
    if path.exists():
        return current(path)
    recon = w.read(w.RECON); qa = w.read(w.QA)
    data = w.read(w.OUT / 'review-data.json'); old = r.current_evidence()
    human = w.read(w.OUT / 'review-overrides.v1.json')
    cat = load_catalog(w.CSV, list(recon['models']))
    if tile:
        configs=[('7300','3069',[16],'3069bpr0046','8','7300 leaflet page1 mainstep6 inset substep1: elliptical display tile caps the hinged operator control block; one physical 1x2 tile and one official printed tile in the whole set',w.ROOT/'ArtSource/M85/T083/DoubleHoverV1/lego_7300_official_instruction_page_1.jpg')]
    elif joiners:
        configs = [
            ('7691','62462',[418,530,584,586],'75535','0','official booklet p48 main23 and p56 secondary core step12: two pairs of black 2L pin joiners couple long pins to lime curved horns',w.ROOT/'ArtSource/M85/T083/AlienMothershipV1/References/7691-official-instructions.pdf'),
            ('7644','75535',[382,385,391,396,409,417],'62462','15','book2 p41 main61 substeps1–3 repeated twice: four white 2L pin joiners between blue long pins and short black pins on two white engine housings; the other two source contributors remain unproved',w.OUT/'whole-substitution-pass/references/7644-book2.pdf')]
    elif prints:
        configs = [
            ('7313', '3298', [96,126], '3298pr0050', '379', '7313 official booklet p20 foot sub-build step4, p21 step7 repeated twice: sloped printed panels on paired feet', w.OUT/'ownership-instruction-pass/references/7313.pdf'),
            ('7300', '3960', [9], '3960pr9974', '7', '7300 leaflet page1 step5: printed round dish installed on the rear round platform', w.ROOT/'ArtSource/M85/T083/DoubleHoverV1/lego_7300_official_instruction_page_1.jpg'),
            ('7314', '3960', [45], '3960pr9974', '7', '7314 official booklet p27 tank module step6: printed dish caps the rear cylinder between two signal rods', w.ROOT/'ArtSource/M85/T083/ReconMechRPV1/References/lego_7314_official_instructions.pdf')]
    else:
        refs = w.ROOT/'Docs/Development/M85UnitDesign/Batch01RockRaiders/References'
        configs = [
            ('4910','3626',[8],'3626bpr0104','14','leaflet page1 figure inset: head on blue torso, helmet/visor above',refs/'4910-page01.png'),
            ('4920','3626',[41],'3626bpr0312','14','leaflet page1 figure inset: head on red torso, black cap above',refs/'4920-page01.png'),
            ('4940','3626',[195],'3626bpr9956','14','official booklet page2 figure construction: head on operator torso under brown helmet',w.OUT/'cockpit-frame-pass/references/4940.pdf'),
            ('4950','3626',[12],'3626bpr9956','14','official booklet page2 figure construction: head on operator torso under brown helmet',w.OUT/'cockpit-frame-pass/references/4950.pdf'),
            ('4970','3626',[245],'3626bpr9956','14','official booklet page2 figure construction: head on operator torso under brown helmet',w.OUT/'cockpit-frame-pass/references/4970.pdf'),
            ('1277','3626',[8],'3626bpr0345','14','leaflet page1 figure inset: head on orange torso under brown helmet/goggles',refs/'1277-page01.png'),
            ('7310','3626',[37],'3626bpr0322','14','official leaflet page1 assistant figure inset: head between torso and blue helmet',FOLDER/'references/7310.pdf')]
    previous = {p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(field,[]) for p in row['source_parts']}
    previous |= {p for field in ['instruction_part_correspondences','instruction_correspondence_extensions'] for row in old.get(field,[]) for p in row['assignments']}
    consumed = {p for a in r.materialized_allocations(old) for p in a['source_parts']}
    assignments = {}; rules = {}; files = {}
    def pin(p): files[str(p)] = w.sha(p)
    if joiners:
        if '62462' not in cat[6]['A'].get('75535',set()):
            raise ValueError('pinned alternate relationship missing')
        for name in ['75535.dat','62462.dat']:
            p=official/'parts'/name; text=p.read_text(); pin(p)
            if 'Technic Pin Joiner Round' not in text or 'peghole.dat' not in text or '20 0 0' not in text or ' 10 ' not in text:
                raise ValueError('2L round body and pin mating geometry changed')
    for sid,design,numbers,canonical,colour,steps,reference in configs:
        ids = [f'{sid}:part:{i}' for i in numbers]
        budget = unique_budget(sid,design,canonical,colour,ids,recon,inventory_for(sid,*cat[:4])[0],canonical if joiners else None)
        if (prints or tile) and canonical not in cat[6]['P'].get(design,set()) | cat[6]['P'].get(canonical.split('pr')[0],set()):
            raise ValueError('official print-of physical family relationship missing')
        if set(ids) & consumed:
            raise ValueError('already consumed physical inventory slot')
        model = next(m for m in qa['models'] if m['set'] == sid)
        source = source_root/model['source_file']
        if w.sha(source) != model['source_sha256']:
            raise ValueError('source changed')
        pin(source); pin(reference)
        native = {p['id']:p for p in lego_prepare.read_lxf(source)[0]['parts']}
        signature = [{'source_part':pid, 'design':native[pid.split(':',1)[1]]['design_id'],
                      'materials':native[pid.split(':',1)[1]]['materials_raw'],
                      'decoration':native[pid.split(':',1)[1]]['decoration_raw'],
                      'matrix':native[pid.split(':',1)[1]]['matrix']} for pid in ids]
        rule = 'UNIQUE_INSTALLED_' + canonical.upper()
        rules.setdefault(rule,[]).append({'set':sid,'inventory_proof':budget,'instruction_context':steps,'native_signature':signature})
        selected = set(ids)
        if joiners and sid=='7644':
            selected = {f'7644:part:{i}' for i in [382,385,391,396]}
        for pid in selected-previous:
            assignments[pid] = {'canonical_part':canonical,'canonical_color_id':colour,
                'inventory_proof':budget,'relationship':('HISTORICAL_MODERN_LOGICAL_PIN_JOINER' if joiners else 'DECORATION_PRINT_CORRECTION'),
                'instruction_context':steps,
                'connection_context': 'Unique complete physical family and unique official inventory variant; source remains in its established instruction construction/accepted owner. '+('Same 2L/40LDU round envelope of radius10LDU and two pin holes in pinned LDraw; newer central slot affects mold surface, not this pin/horn or engine connection. This is a round pin joiner, not an axle joiner or friction-pin alias.' if joiners else 'Head sits between torso and helmet; no other head in the source or expanded figure inventory.' if design=='3626' else 'Same physical base element; native mounting and transforms retained. Printed decoration and digital colour are not used as identity authority.'),
                'required_appearance_correction':'Use official '+canonical+' in official colour '+colour+'. '+('Retain exact slot/groove surface and fitting as later geometry gates; logical round joiner correspondence is accepted, not final geometry.' if joiners else 'Replace blank/wrong digital decoration or colour. Print orientation, exact mold surface, geometry and fit remain later production gates; no final appearance approval.')}
    for name,digest in recon['input_sha256'].items():
        p = w.CSV/(name+'.csv.gz')
        if w.sha(p) != digest: raise ValueError('catalog changed')
        pin(p)
    for p in (FOLDER/'references').glob('*.png'):
        pin(p)
    progress=[]
    for row in data['part_cases']:
        selected={p:a for p,a in assignments.items() if p in row['source_parts']}
        if selected:
            if row['id'] in human['part_decisions']: raise ValueError('immutable human decision')
            progress.append({'id':('IDENTITY_TILE:' if tile else 'IDENTITY_JOINER:' if joiners else 'IDENTITY_PRINT:' if prints else 'IDENTITY_HEAD:')+row['id'],
                             'case_id':row['id'],'rule':'UNIQUE_OFFICIAL_PHYSICAL_FAMILY_INSTALLATION','assignments':selected})
    if {p for row in progress for p in row['assignments']} != set(assignments):
        raise ValueError('new assignment has no research case')
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,
            'composite_allocations':[], 'instruction_correspondence_extensions':progress,
            'reusable_rules':rules,'closure_scope':'Identity correspondence only; actual appearance and geometry remain later gates.',
            'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.ENRICH,w.QA,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},'evidence_files':files}
    w.write(path,result);return result


def build_engine_pins(official):
    """Finish an existing functional substitute budget using the engine step."""
    if PIN_FILE.exists(): return current(PIN_FILE)
    old=r.current_evidence(); recon=w.read(w.RECON)
    cat=load_catalog(w.CSV,list(recon['models']))
    budget=[f'7644:part:{i}' for i in [380,384,393,397,419,421,422,426]]
    physical=[p['source_part'] for p in recon['models']['7644']['parts'] if p['source_design_id']=='32556' and p['source_material']=='23']
    inv=inventory_for('7644',*cat[:4])[0]
    if set(physical)!=set(budget) or sum(p['quantity'] for p in inv if (p['part_num'],p['color_id'])==('6558','1'))!=8:
        raise ValueError('exact Blue long-pin budget changed')
    known={p:a for row in old.get('instruction_correspondence_extensions',[]) + old.get('instruction_part_correspondences',[]) for p,a in row['assignments'].items()}
    if any(known[p]['canonical_part']!='6558' for p in budget[4:]) or any(p in known for p in budget[:4]):
        raise ValueError('preserve previous functional pin assignments')
    proof={'set':'7644','canonical_part':'6558','canonical_color_id':'1','official_quantity':8,'source_parts':budget}
    assignments={p:{'canonical_part':'6558','canonical_color_id':'1','inventory_proof':proof,
        'relationship':'SINGLE_PART_DIGITAL_SUBSTITUTE_FUNCTIONAL_CORRECTION',
        'instruction_context':'7644 book2 p41 main61 substeps1–3 (2x): two Blue long friction pins per white engine housing, then White 2L joiners and short Black pins',
        'connection_context':'Source pins380/384 mate the first housing61069 pair379/381, pins393/397 mate the second pair394/392. White joiners382/385/391/396 continue the same pin axes. These are fixed engine attachments, not freely turning pivots.',
        'required_appearance_correction':'Use official Blue 6558 friction pins instead of digital non-friction 32556; final replacement geometry and fit remain later gates.'} for p in budget[:4]}
    row=next(a for a in w.read(w.OUT/'review-data.json')['part_cases'] if a['id']=='identity:0103')
    if not set(assignments)<=set(row['source_parts']) or row['id'] in w.read(w.OUT/'review-overrides.v1.json')['part_decisions']:
        raise ValueError('case or accepted human decision changed')
    files=[w.OUT/'whole-substitution-pass/references/7644-book2.pdf',FOLDER/'references/7644-p41.png',official/'parts/6558.dat',official/'parts/32556b.dat',JOINER_FILE]
    if 'with Friction' not in (official/'parts/6558.dat').read_text() or 'without Friction' not in (official/'parts/32556b.dat').read_text():
        raise ValueError('functional pin identities changed')
    e={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':[],
       'instruction_correspondence_extensions':[{'id':'IDENTITY_ENGINE_PIN:identity:0103','case_id':'identity:0103','rule':'OFFICIAL_FIXED_ENGINE_LONG_FRICTION_PIN','assignments':assignments}],
       'reusable_rules':{'OFFICIAL_FIXED_ENGINE_LONG_FRICTION_PIN':[{'set':'7644','source_parts':list(assignments),'inventory_proof':proof}]},
       'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.QA,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},
       'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(PIN_FILE,e);return e


def build_split_panels():
    """Distinguish identical digital discs by two official installation roles."""
    if SPLIT_FILE.exists(): return current(SPLIT_FILE)
    recon=w.read(w.RECON);old=r.current_evidence();cat=load_catalog(w.CSV,list(recon['models']))
    inv=inventory_for('7313',*cat[:4])[0]
    physical=[p for p in recon['models']['7313']['parts'] if p['source_design_id']=='4150']
    if {p['source_part'] for p in physical}!={'7313:part:107','7313:part:121','7313:part:173'}:
        raise ValueError('complete three-disc source family changed')
    options=[p for p in inv if p['part_num'].startswith('4150')]
    if {(p['part_num'],p['color_id'],p['quantity']) for p in options}!={('4150pr0023','7',2),('4150pr0042','8',1)}:
        raise ValueError('split official print/colour budget changed')
    prior={p for row in old.get('instruction_correspondence_extensions',[]) + old.get('instruction_part_correspondences',[]) for p in row['assignments']}
    prior|={p for field in ['part_resolutions','partial_part_correspondences','whole_part_correspondences'] for row in old.get(field,[]) for p in row['source_parts']}
    if prior & {p['source_part'] for p in physical} or any(set(a['source_parts']) & {p['source_part'] for p in physical} for a in r.materialized_allocations(old)):
        raise ValueError('split panels cannot overwrite established assignments')
    configs=[([107,121],'4150pr0023','7','p19 lower-body mainstep9 inset5 repeated twice: round printed vents cap paired lateral 30364 hinge housings; main10 installs them on torso sides',[110,111,112,113,124,135,136]),
             ([173],'4150pr0042','8','p8 mainstep18: single tracking display on the top of 30536 cockpit cover',[174])]
    assignments={};rules={}
    for numbers,canonical,colour,step,context in configs:
        if canonical not in cat[6]['P'].get('4150',set()):raise ValueError('print/base relationship missing')
        ids=[f'7313:part:{i}' for i in numbers]
        proof={'set':'7313','canonical_part':canonical,'canonical_color_id':colour,'official_quantity':len(ids),'source_parts':ids}
        rule='INSTALLATION_'+canonical.upper()
        rules[rule]=[{'set':'7313','source_parts':ids,'source_context_parts':[f'7313:part:{i}' for i in context],
                      'instruction_context':step,'inventory_proof':proof,
                      'native_context':[p for p in recon['models']['7313']['parts'] if p['source_part'] in ids+[f'7313:part:{i}' for i in context]]}]
        for pid in ids:
            assignments[pid]={'canonical_part':canonical,'canonical_color_id':colour,'inventory_proof':proof,
                'relationship':'DECORATION_PRINT_AND_COLOUR_CORRECTION','instruction_context':step,
                'connection_context':'Paired lower hinge housings versus single cockpit-cover attachment; official installation role, complete 2+1 inventory budget and preserved source attachment context distinguish identical digital discs. Source colour/heuristic canonical candidate is not authority.',
                'required_appearance_correction':'Use official '+canonical+' in colour '+colour+'; source transparent-green blank discs are digital appearance proxies. Actual print orientation and final fit remain later geometry gates.'}
    progress=[];human=w.read(w.OUT/'review-overrides.v1.json')
    for row in w.read(w.OUT/'review-data.json')['part_cases']:
        selected={p:a for p,a in assignments.items() if p in row['source_parts']}
        if selected:
            if row['id'] in human['part_decisions']:raise ValueError('immutable human correspondence')
            progress.append({'id':'IDENTITY_SPLIT_PANEL:'+row['id'],'case_id':row['id'],'rule':'OFFICIAL_INSTALLATION_SPLIT_ROUND_PANEL','assignments':selected})
    paths=[w.OUT/'ownership-instruction-pass/references/7313.pdf',w.OUT/'ownership-instruction-pass/references/7313-full-p8.png',FOLDER/'references/7313-p19.png',PRINT_FILE]
    e={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':[],
       'instruction_correspondence_extensions':progress,'reusable_rules':rules,
       'input_sha256':{str(p):w.sha(p) for p in [w.RECON,w.QA,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},
       'evidence_files':{str(p):w.sha(p) for p in paths}}
    w.write(SPLIT_FILE,e);return e


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source-root',type=Path,required=True)
    ap.add_argument('--prints',action='store_true')
    ap.add_argument('--joiners',action='store_true')
    ap.add_argument('--official',type=Path)
    ap.add_argument('--engine-pins',action='store_true')
    ap.add_argument('--split-panels',action='store_true')
    ap.add_argument('--tile',action='store_true')
    args=ap.parse_args(); result=build_split_panels() if args.split_panels else build_engine_pins(args.official) if args.engine_pins else build(args.source_root,args.prints,args.joiners,args.official,args.tile)
    print({'rules':len(result['reusable_rules']),'case_contributions':len(result['instruction_correspondence_extensions'])})
