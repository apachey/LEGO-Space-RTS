#!/usr/bin/env python3
"""Bounded catalog correspondence waves; no ownership or geometry inference."""
from pathlib import Path
from collections import Counter
import argparse
import xml.etree.ElementTree as ET
import t084_review_workbench as w
import t084_resolve_review as r
from t084_reconcile_source import load_catalog,inventory_for
from t084_cockpit_evidence import merge_records
FOLDER=w.OUT/'autonomous-closure-pass'
FILE=FOLDER/'catalog-family-evidence.json'
PATTERN_FILE=FOLDER/'pattern-family-evidence.json'
CLOSED={'REVIEWED_CANDIDATE','MACHINE_RESOLVED_CORRESPONDENCE','MACHINE_RESOLVED_OWNERSHIP','MACHINE_RESOLVED_TARGET_CORRESPONDENCE'}

def palette_proof(row,recon,qa,inventories,official,existing):
    if row['category']=='PRINT_AMBIGUITY' or not isinstance(row['source_ldraw'],str):return None
    file=official/'parts'/row['source_ldraw']
    if not file.is_file() or '!LDRAW_ORG Part UPDATE' not in file.read_text():return None
    ids=r.catalog_ids(row['source_ldraw'],official);proofs=[]
    for sid in row['sets']:
        options={p['part_num'] for p in inventories[sid] if p['part_num'] in ids}
        if len(options)!=1:return None
        can=next(iter(options))
        mapped=[p for p in recon['models'][sid]['parts'] if can in r.catalog_ids(qa['placements'].get(p['source_part'],{}).get('chosen_ldraw'),official)]
        palette=Counter()
        for p in inventories[sid]:
            if p['part_num']==can:palette[p['color_id']]+=p['quantity']
        if '9999' in palette or not mapped or len(mapped)!=sum(palette.values()):return None
        if any(set((p.get('source_decoration') or '0').split(','))!={'0'} or qa['placements'][p['source_part']].get('effective_mapping_status')=='BLOCKED' for p in mapped):return None
        if not {p for p in row['source_parts'] if p.startswith(sid+':')}<={p['source_part'] for p in mapped}:return None
        # A previous substitute consumes inventory slots too; ordinary root
        # counts alone must not spend them a second time.
        if any(p.get('canonical_identity')==can and p['source_part'].startswith(sid+':') and can not in r.catalog_ids(qa['placements'].get(p['source_part'],{}).get('chosen_ldraw'),official) for p in existing):return None
        proofs.append({'set':sid,'canonical_part':can,'official_quantity':len(mapped),'all_source_quantity':len(mapped),'official_palette_quantities':dict(palette),'all_mapped_source_parts':[p['source_part'] for p in mapped]})
    byset={p['set']:p['canonical_part'] for p in proofs}
    return {'case_id':row['id'],'source_parts':row['source_parts'],'canonical_part':next(iter(byset.values())) if len(set(byset.values()))==1 else None,'canonical_part_by_set':byset,
            'rule':'EXPLICIT_CATALOG_FULL_FAMILY_QUANTITY_COLOUR_GATE','choice':'OFFICIAL_IDENTITY_COLOUR_ASSIGNMENT_GATE_OPEN','inventory_proof':proofs,
            'canonical_colour_assignment_status':'UNRESOLVED_APPEARANCE_GATE_NO_COLOUR_GUESSED',
            'required_appearance_correction':{'status':'NOT_APPLIED_TO_GEOMETRY','colour_assignment':'Use official per-set palette; identify actual placement colours from instructions at appearance gate; no arbitrary palette assignment','official_palettes':{p['set']:p['official_palette_quantities'] for p in proofs}},
            'geometry_file':str(file),'geometry_file_sha256':w.sha(file),
            'evidence':['official selected geometry explicitly names the inventory catalog element','all source roots selecting that identity counted against full set quantity; no decoration/missing geometry/external substitute allocation','colour/decor changes independent of physical shape remain explicit later appearance gates; inventory mismatch not called an LXF error']}

def physical_pattern_proof(row,sid,recon,qa,inventories,relations,pattern_files):
    candidates=set(row['canonical_candidates']) & {p['part_num'] for p in inventories[sid]}
    if len(candidates)!=1:return None
    can=next(iter(candidates));parents=relations['P'].get(can,set())
    if len(parents)!=1 or len(pattern_files.get(can,[]))!=1:return None
    parent=next(iter(parents));family=relations['P'].get(parent,set())|{parent}
    official=[p for p in inventories[sid] if p['part_num'] in family]
    if {p['part_num'] for p in official}!={can} or len({p['color_id'] for p in official})!=1:return None
    colour=official[0]['color_id']
    if colour=='9999':return None
    def physical(p):
        name=qa['placements'][p['source_part']]['chosen_ldraw']
        return isinstance(name,str) and (name==parent+'.dat' or name.startswith(parent+'p'))
    mapped=[p for p in recon['models'][sid]['parts'] if physical(p)]
    members=[p for p in row['source_parts'] if p.startswith(sid+':')]
    if not mapped or len(mapped)!=sum(p['quantity'] for p in official) or not set(members)<={p['source_part'] for p in mapped}:return None
    if any(qa['placements'][p['source_part']].get('effective_mapping_status')=='BLOCKED' for p in mapped):return None
    file=pattern_files[can][0]
    return {'set':sid,'canonical_part':can,'canonical_color_id':colour,'official_quantity':len(mapped),'all_source_quantity':len(mapped),'source_parts':members,'all_physical_family_parts':[p['source_part'] for p in mapped],'geometry_file':str(file),'geometry_file_sha256':w.sha(file)}


def build(source_root,official):
    q=w.read(FOLDER/'before-queue-reduction.json');data=w.read(w.OUT/'review-data.json');recon=w.read(w.RECON);qa=w.read(w.QA);old=w.read(FOLDER/'before-decisions.json')
    catalog=load_catalog(w.CSV,list(recon['models']));inv={s:inventory_for(s,*catalog[:4])[0] for s in recon['models']}
    colors=r.official_colour_bridge(official/'LDConfig.ldr',catalog[5]);mapfile=w.OUT/'automated-resolution/ldd-ldraw-mapping.xml';mapping={}
    for e in ET.parse(mapfile).getroot().findall('Brick'):mapping.setdefault(e.get('lego'),set()).add(e.get('ldraw'))
    snapshots=w.read(FOLDER/'before-reviewed-production-manifest-candidates.json')['manifests'];existing={p['source_part']:p for m in snapshots.values() for p in m['included_source_parts']+m['excluded_or_pending_source_parts']}.values()
    blocked=[x for x in q['part_cases'] if x['current_target_source_parts'] and x['priority'] not in CLOSED]
    resolutions=[];progress=[];diagnostics=[];evidence={str(mapfile):w.sha(mapfile),str(official/'LDConfig.ldr'):w.sha(official/'LDConfig.ldr')}
    for name,digest in recon['input_sha256'].items():
        path=w.CSV/(name+'.csv.gz')
        if w.sha(path)!=digest:raise ValueError('changed pinned inventory')
        evidence[str(path)]=digest
    oldids={x['case_id'] for x in old['part_resolutions']}|{x['case_id'] for x in old.get('partial_part_correspondences',[])}|set(w.read(w.OUT/'review-overrides.v1.json')['part_decisions'])
    for row in blocked:
        if row['id'] in oldids:continue
        original=next(x for x in data['part_cases'] if x['id']==row['id']);record=palette_proof(original,recon,qa,inv,official,existing)
        if record:resolutions.append(record|{'family':row['source_design_id']})
        else:
            matches=[]
            for sid in original['sets']:
                sub=original|{'sets':[sid],'source_parts':[p for p in original['source_parts'] if p.startswith(sid+':')]}
                x=r.official_colour_correspondence(sub,recon,qa,inv,colors,mapping,official) or r.printed_catalog_correspondence(sub,recon,qa,inv,colors,official)
                if x:matches.append(x)
            if matches:
                parts=[p for x in matches for p in x['source_parts']];proofs=[]
                for x in matches:
                    for proof in x['inventory_proof']:
                        if 'colour_quantities' in proof:proof=proof|{'official_quantity':sum(proof['colour_quantities'].values()),'all_source_quantity':sum(proof['colour_quantities'].values())}
                        proofs.append(proof)
                record={'case_id':row['id'],'family':row['source_design_id'],'source_parts':parts,'canonical_part_by_set':{x['source_parts'][0].split(':')[0]:x['canonical_part'] for x in matches},
                        'canonical_part':matches[0]['canonical_part'],'rule':'EXACT_CATALOG_SUBFAMILY_INVENTORY','choice':'OFFICIAL_INVENTORY_CORRESPONDENCE','inventory_proof':proofs,
                        'canonical_color_by_set':{sid:colour for x in matches for sid,colour in x.get('canonical_color_by_set',{}).items()},
                        'required_appearance_correction':'Preserve official identity; validate source pose, mold/print orientation and physical fitting later. Unmatched source members remain blocking.',
                        'evidence_kind':'EXACT_CATALOG_INVENTORY_SUBSET','evidence':[e for x in matches for e in x['evidence']]}
                if set(parts)==set(original['source_parts']):resolutions.append(record)
                else:progress.append(record|{'remaining_source_parts':[p for p in original['source_parts'] if p not in parts],'closure_status':'PARTIAL_CORRESPONDENCE_CASE_STAYS_BLOCKING'})
                for x in matches:evidence[x['geometry_file']]=x['geometry_file_sha256']
            diagnostics.append({'case_id':row['id'],'family':row['source_design_id'],'status':'NO_FULL_CASE_PROOF','category':row['category'],'source_parts':row['source_parts'],'next_step':'Full source/official quantity, colour or physical identity differs; requires installation evidence, not an alias.'})
        if record and record.get('geometry_file'):evidence[record['geometry_file']]=record['geometry_file_sha256']
    import re
    wanted={can for row in blocked if row['category']=='PRINT_AMBIGUITY' for can in row['canonical_candidates']}
    patterns={}
    for file in (official/'parts').glob('*.dat'):
        text=file.read_text(errors='replace')
        if '!LDRAW_ORG Part UPDATE' not in text:continue
        for can in set(re.findall(r'Rebrickable\s+([A-Za-z0-9]+)',text)) & wanted:patterns.setdefault(can,[]).append(file)
    newids={p['case_id'] for p in resolutions+progress}|oldids
    for row in blocked:
        if row['category']!='PRINT_AMBIGUITY' or row['id'] in newids:continue
        proofs=[p for sid in row['sets'] if (p:=physical_pattern_proof(row,sid,recon,qa,inv,catalog[6],patterns))]
        if not proofs:continue
        members=[pid for p in proofs for pid in p['source_parts']]
        byset={p['set']:p['canonical_part'] for p in proofs}
        record={'case_id':row['id'],'family':row['source_design_id'],'source_parts':members,'canonical_part':next(iter(byset.values())) if len(set(byset.values()))==1 else None,
                'canonical_part_by_set':byset,'canonical_color_by_set':{p['set']:p['canonical_color_id'] for p in proofs},
                'rule':'UNIQUE_FULL_PHYSICAL_FAMILY_PATTERN_REQUIRED_CORRECTION','choice':'OFFICIAL_PATTERN_CORRECTION_REQUIRED','inventory_proof':proofs,
                'evidence_kind':'EXACT_CATALOG_INVENTORY_SUBSET','required_appearance_correction':{'status':'NOT_APPLIED_TO_GEOMETRY','pattern_files':{p['set']:Path(p['geometry_file']).name for p in proofs},'orientation_gate':'OPEN','source_print_policy':'Blank or wrong source print is not accepted; apply actual official pattern later'},
                'evidence':['one official print and colour for the entire physical parent family; no competing blank or other print in inventory','all blank/decorated source physical-family members counted, exact official aggregate quantity','real official catalog-labelled pattern exists; identity correction is separate from print rendering/orientation approval']}
        for proof in proofs:evidence[proof['geometry_file']]=proof['geometry_file_sha256']
        if set(members)==set(row['source_parts']):resolutions.append(record)
        else:progress.append(record|{'remaining_source_parts':[p for p in row['source_parts'] if p not in members],'closure_status':'PARTIAL_CORRESPONDENCE_CASE_STAYS_BLOCKING'})
    for model in qa['models']:
        path=source_root/model['source_file']
        if w.sha(path)!=model['source_sha256']:raise ValueError('source snapshot changed')
        evidence[str(path)]=w.sha(path)
    result={'schema':'t084-family-evidence.v1','production_authorized':False,'part_resolutions':resolutions,'partial_part_correspondences':progress,'composite_allocations':[],
            'diagnostics':diagnostics,'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json',FOLDER/'before-reviewed-production-manifest-candidates.json']},'evidence_files':evidence}
    output=PATTERN_FILE if FILE.exists() else FILE
    if output.exists() and w.read(output)!=result:raise ValueError('preserve cached evidence; use a new versioned artifact for changed research')
    w.write(output,result);print({'full_cases':len(resolutions),'partial_cases':len(progress),'full_families':sorted({x['family'] for x in resolutions})})

def current(path=FILE):
    if not path.exists():return None
    data=w.read(path)
    if data['production_authorized'] is not False:raise ValueError('invalid authorization')
    for path,digest in data['input_sha256'].items()|data['evidence_files'].items():
        if w.sha(Path(path))!=digest:raise ValueError('stale catalog evidence '+path)
    return data

def extend(family,path=FILE,pattern_only=False):
    cache=current(path);research=r.current_evidence()
    for field in ['part_resolutions','partial_part_correspondences']:
        additions=[p for p in cache[field] if p['family']==family and (not pattern_only or p['rule']=='UNIQUE_FULL_PHYSICAL_FAMILY_PATTERN_REQUIRED_CORRECTION')]
        research[field]=merge_records(research.get(field,[]),additions,'case_id')
    research['evidence_files'].update(cache['input_sha256']);research['evidence_files'].update(cache['evidence_files']);research['evidence_files'][str(path)]=w.sha(path)
    w.write(r.DECISIONS,research)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True);a=ap.parse_args();build(a.source_root,a.official)
