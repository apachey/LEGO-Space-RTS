#!/usr/bin/env python3
"""Exclude three uninstalled templates after complete installed-slot proofs.

No additional physical identity or fitted shape is assigned to a template.
Both source physical families and all already installed inventory slots are
checked, not just a count difference or proximity to an accepted assembly.
"""
from pathlib import Path
import argparse
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
from t084_part_identity_evidence import current
from t084_reconcile_source import load_catalog,inventory_for

FOLDER=w.OUT/'remaining-closure-pass';FILE=FOLDER/'surplus-templates-evidence.json'


def validate_detached(native,design,ids):
    actual={p['id'] for p in native['parts'] if p['design_id']==design}
    if design=='71923' and actual!={'part:514','part:515'}:
        raise ValueError('complete loose hose family changed')
    if design=='30593' and actual!={'part:0','part:4','part:296'}:
        raise ValueError('complete source sled family changed')
    for pid in ids:
        p=next(p for p in native['parts'] if p['id']==pid)
        rigid=[g for g in native['rigids'] if pid in g['members']]
        joints=[j for j in native['mechanical_candidates'] if pid in j['members']]
        if len(p['bones'])!=1 or len(rigid)!=1 or rigid[0]['members']!=[pid] or joints:
            raise ValueError('uninstalled singleton template context changed')


def validate_installed(evidence,inventories):
    hoses=[a for a in r.materialized_allocations(evidence) if a['set']=='7316' and a['canonical_part']=='78c13']
    if {a['id'] for a in hoses}!={'7316:installed13L:0','7316:installed13L:1'} or any(a['canonical_quantity']!=1 or a['source_quantity']!=19 or a['scope_status']!='SHARED_INTEGRAL_ALLOCATION' for a in hoses):
        raise ValueError('both complete hose allocations required')
    if [i for i in inventories['7316'] if i['part_num'].startswith('78c')]!=[{'part_num':'78c13','color_id':'135','quantity':2,'figure':None}]:
        raise ValueError('official hose inventory has an unproved competing slot')
    sleds={p:a for f in ['instruction_part_correspondences','instruction_correspondence_extensions'] for x in evidence.get(f,[]) for p,a in x['assignments'].items() if p.startswith('7692:') and a['canonical_part']=='58843'}
    if set(sleds)!={'7692:part:4','7692:part:296'} or any(a.get('inventory_proof',{}).get('official_quantity')!=2 or not a.get('connection_context') or not a.get('instruction_context') for a in sleds.values()):
        raise ValueError('both loaded tube-carrier sleds require exact prior slot proofs')
    if [i for i in inventories['7692'] if i['part_num'] in {'58843','30593'}]!=[{'part_num':'58843','color_id':'15','quantity':2,'figure':None}]:
        raise ValueError('official sled inventory has a competing physical slot')
    return hoses,sleds


def build(source_root):
    if FILE.exists():return current(FILE)
    old=r.current_evidence();qa=w.read(w.QA);human=w.read(w.OUT/'review-overrides.v1.json');en=w.read(w.ENRICH)
    cat=load_catalog(w.CSV,['7316','7692']);invs={s:inventory_for(s,*cat[:4])[0] for s in ['7316','7692']};hoses,sleds=validate_installed(old,invs)
    configs=[('7316','71923',[(2,514),(3,515)]),('7692','30593',[(0,0)])];records=[];files=[]
    for sid,design,groups in configs:
        m=next(m for m in qa['models'] if m['set']==sid);path=source_root/m['source_file']
        if w.sha(path)!=m['source_sha256']:raise ValueError('protected source changed')
        n=lego_prepare.read_lxf(path)[0];validate_detached(n,design,[f'part:{p}' for _,p in groups]);files.append(path)
        for group,num in groups:
            aid=f'{sid}:source-assembly:{group}';pid=f'{sid}:part:{num}'
            if aid in human['assembly_decisions']:raise ValueError('human scope immutable')
            if [p['source_part'] for p in en['models'][sid]['parts'] if p['semantic_assembly']==aid]!=[pid]:raise ValueError('exact template membership changed')
            step=('7316 printedp50/main16: both13L docking-bay hoses already bound to two complete19-Part installed source runs by exact endpoint joints90/95 and91/92. The two separate undeformed14L71923 samples have no joint/attachment and no remaining physical inventory slot; no14L→13L alias or fitted path is inferred.' if sid=='7316' else
                  '7692 p4 payload and pp64–67/main20–21: both official58843 slots already allocated to parts4/296 in the mirrored tube carriers with recorded installation frames. Sourcepart0 is the third old30593, a separate undeformed singleton with no carrier/figure joint; it cannot spend either installed slot again.')
            records.append({'assembly_id':aid,'source_parts':[pid],'role':'SOURCE_ARTIFACT','target':None,'rule':'FULL_INSTALLED_FAMILY_WITH_UNINSTALLED_SURPLUS_TEMPLATE','exclusion_reason':step,'instruction_context':step,
                'connection_context':{'native':next(p for p in n['parts'] if p['id']==f'part:{num}'),'joint_count':0,'whole_source_family':[p['id'] for p in n['parts'] if p['design_id']==design],
                'installed_allocation_ids':[a['id'] for a in hoses] if sid=='7316' else list(sleds)},
                'evidence':[step,'Exact prior endpoint/carrier proofs, complete physical inventory, complete source family, isolated uninstalled native template; source Parts preserved outside production allocation.']})
    files += [w.OUT/'partial-hose-pass/7316-allocation-evidence.json',w.OUT/'ownership-instruction-pass/capture-payload-evidence.json',w.OUT/'ribbed-hose-pass/references/7316-step50.png',w.OUT/'ribbed-hose-pass/references/7316.pdf',w.OUT/'ribbed-hose-pass/references/7692.pdf']
    files += [w.CSV/(name+'.csv.gz') for name in w.read(w.RECON)['input_sha256']]
    result={'schema':'t084-part-identity-evidence.v1','production_authorized':False,'composite_allocations':[],'assembly_resolutions':records,'input_sha256':{str(p):w.sha(p) for p in [w.QA,w.RECON,w.ENRICH,w.OUT/'review-data.json',w.OUT/'review-overrides.v1.json',FOLDER/'before-decisions.json']},'evidence_files':{str(p):w.sha(p) for p in files}}
    w.write(FILE,result);return result


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);build(ap.parse_args().source_root)
