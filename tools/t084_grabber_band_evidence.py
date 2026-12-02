#!/usr/bin/env python3
"""Allocate the unique detached7314 band to its one proven factory claw."""
from pathlib import Path
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_grabber_pair_evidence as grabber
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog,inventory_for

FILE=grabber.FOLDER/'7314-claw-band-evidence.json'


def validate_slot(native,inv,parts_meta,pair):
    bands=[p for p in native['parts'] if p['design_id']=='85543']
    if len(bands)!=1 or (bands[0]['id'],bands[0]['materials_raw'])!=('part:205','24'):
        raise ValueError('unique Yellow source15mm band changed')
    budget=[p for p in inv if any(s in parts_meta.get(p['part_num'],{}).get('name','') for s in ['Rubber Band','Rubber Belt'])]
    if len(budget)!=1 or (budget[0]['part_num'],budget[0]['color_id'],budget[0]['quantity'])!=('23229','14',1):
        raise ValueError('unique official claw band budget changed')
    if (pair['id']!='7314:30542:pair0' or pair['canonical_part']!='30542' or pair['canonical_quantity']!=2
        or pair['scope_status']!='OWNED_BY_TARGET' or pair['production_target']!='unit.martians.recon_mech_rp'):
        raise ValueError('the unique instruction claw owner must be proven first')
    return bands[0],budget


def build(source_root,official):
    if FILE.exists():return current(FILE)
    qa=w.read(w.QA);m=next(m for m in qa['models'] if m['set']=='7314');source=source_root/m['source_file']
    if w.sha(source)!=m['source_sha256']:raise ValueError('protected source changed')
    human=w.read(w.OUT/'review-overrides.v1.json');aid='7314:source-assembly:3';cid='identity:0587'
    if aid in human['assembly_decisions'] or cid in human['part_decisions']:raise ValueError('human review immutable')
    cat=load_catalog(w.CSV,['7314']);pair=next(a for a in current(grabber.FILE)['composite_allocations'] if a['set']=='7314')
    native=lego_prepare.read_lxf(source)[0];band,budget=validate_slot(native,inventory_for('7314',*cat[:4])[0],cat[4],pair)
    if (official/'parts/23229.dat').exists():raise ValueError('canonical mesh availability needs an explicit new gate classification')
    data=w.read(w.OUT/'review-data.json');row=next(p for p in data['part_cases'] if p['id']==cid)
    if row['source_parts']!=['7314:part:205']:raise ValueError('exact singleton band case changed')
    parts=[p['source_part'] for p in w.read(w.ENRICH)['models']['7314']['parts'] if p['semantic_assembly']==aid]
    if parts!=row['source_parts']:raise ValueError('detached group changed')
    step='Official7314 p9/main12/sub2 wraps the one Yellow15mm band around the assembled two-half Black30542 claw before sub3 fits it into the Red30396 receiver. Inventory has exactly one23229 band and source has exactly one85543 of the same nominal15mm diameter. The sole proven claw belongs to Recon-Mech RP; detached digital band pose provides no fitted path evidence.'
    correction='BLOCKING_LATER: replace round-profile85543 digital proxy with the official square-profile23229 band; verify exact square section, fitted tension/path, claw articulation and Yellow appearance. No physical equivalence or production fit is asserted.'
    allocation={'id':'7314:claw-band:23229','set':'7314','family':'23229','rule':'UNIQUE_INSTALLED_FACTORY_CLAW_BAND','source_parts':parts,'source_quantity':1,'canonical_part':'23229','canonical_color_id':'14','canonical_quantity':1,'official_quantity':1,'scope_status':'OWNED_BY_TARGET','production_target':pair['production_target'],'instruction_context':step,'connection_context':str({'native':band,'claw_allocation':pair['id'],'nominal_diameter_mm':15,'profile_difference':'round source / square official'}),'relationship':'CONFIRMED_DIGITAL_BAND_PROXY','production_authorized':False}
    owner={'assembly_id':aid,'source_parts':parts,'role':'EQUIPMENT_INCLUDED_WITH_UNIT','target':pair['production_target'],'attachment_owner':'7314:source-assembly:0','rule':'UNIQUE_INSTRUCTION_FACTORY_CLAW_BAND','instruction_context':step,'ownership_chain':{'official_slot':'p9/main12/sub2','claw_pair':pair['id'],'source_group':parts,'final_owner':pair['production_target']},'evidence':[step,correction]}
    assignment={'allocation_id':allocation['id'],'canonical_part':'23229','canonical_color_id':'14','relationship':allocation['relationship'],'instruction_context':step,'connection_context':allocation['connection_context'],'required_appearance_correction':correction}
    gate={'id':'PRODUCTION_GEOMETRY_MISSING_23229_7314','set':'7314','canonical_part':'23229','source_parts':parts,'classification':'BLOCKING_LATER','status':'OPEN','canonical_mesh_available':False,'fit_pose':'OPEN','appearance':'OPEN','required_evidence':correction,'production_authorized':False}
    files=[source,grabber.FILE,grabber.FOLDER/'before-queue-reduction.json',w.ROOT/'ArtSource/M85/T083/ReconMechRPV1/source_evidence_manifest.json',w.ROOT/'ArtSource/M85/T083/ReconMechRPV1/References/lego_7314_official_instructions.pdf',w.OUT/'ownership-instruction-pass/references/7314/p-09.png']
    files += [w.CSV/(name+'.csv.gz') for name in w.read(w.RECON)['input_sha256']]
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':[allocation],'assembly_resolutions':[owner],'instruction_correspondence_extensions':[{'id':'7314_CLAW_BAND:'+cid,'case_id':cid,'rule':'UNIQUE_INSTRUCTION_FACTORY_CLAW_BAND','assignments':{'7314:part:205':assignment}}],'production_gates':[gate],'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json']},'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--official',type=Path,required=True);a=ap.parse_args();build(a.source_root,a.official)
