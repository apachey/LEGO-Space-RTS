#!/usr/bin/env python3
"""Audit the frozen 128-blocker/51-technical baseline and joiner continuation allocations."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
from audit_t084_blocker_resolution import CLOSED,blocking


def main():
    folder=w.OUT/'joiner-allocation-pass';before=w.read(folder/'before-queue-reduction.json');after=w.read(w.OUT/'queue-reduction.json')
    old=w.read(folder/'before-decisions.json');evidence=r.current_evidence();data=w.read(w.OUT/'review-data.json');human=w.read(w.OUT/'review-overrides.v1.json')
    technical=[p for p in before['part_cases'] if p['priority']=='TECHNICAL_EVIDENCE_BLOCKER' and p['current_target_source_parts']]
    assert len(technical)==51
    coverage=r.whole_target_coverage(evidence,data,human)
    for row in evidence.get('partial_part_correspondences',[]):coverage.setdefault(row['case_id'],set()).update(row['source_parts'])
    current={p['id']:p for p in after['part_cases']};layers=[]
    for row in technical:
        target=set(row['current_target_source_parts']);known=target&coverage.get(row['id'],set());pending=target-known
        closed=current[row['id']]['priority'] in CLOSED
        assert closed == (not pending),row['id']
        layers.append({'case_id':row['id'],'identity_allocation':{'classification':'RESOLVED' if closed else 'BLOCKING_NOW',
            'status':'COMPLETE' if closed else 'PARTIAL_ALLOCATION' if known else 'INSTALLATION_ALLOCATION_UNPROVEN',
            'proven_contributors':sorted(known),'pending_contributors':sorted(pending),
            'missing_evidence':None if closed else 'Instruction installation and inventory allocation for the enumerated pending native contributors'},
            'production_geometry':{'classification':'BLOCKING_LATER','status':'NOT_CERTIFIED','blocks_identity':False},
            'fit_pose':{'classification':'BLOCKING_LATER','status':'OPEN','blocks_identity':False},
            'appearance':{'classification':'BLOCKING_LATER','status':'OPEN','blocks_identity':False},'production_authorized':False})
    tech_closed={x['case_id'] for x in layers if x['identity_allocation']['status']=='COMPLETE'}
    assert tech_closed=={'identity:0460'}
    closed=blocking(before)-blocking(after)
    assert closed==tech_closed|{'identity:0177','identity:0237','identity:0369','identity:0161'} and not blocking(after)-blocking(before)
    assert len(blocking(before))==128 and len(blocking(after))==123
    assert after['summary']['technical_evidence_blocker_cases']==50
    r.validate_shared_integral_allocations(evidence);gates=r.validated_production_gates(evidence)
    assert {g['id'] for g in gates}=={'PRODUCTION_GEOMETRY_MISSING_57702','PRODUCTION_FLEX_POSE_OPEN_7316_78c13','PRODUCTION_GEOMETRY_MISSING_53990'}
    human_path=w.OUT/'review-overrides.v1.json'
    assert human_path.read_bytes()==(folder/'before-review-overrides.v1.json').read_bytes()
    assert w.sha(human_path)=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110'
    assert len(human['assembly_decisions'])==52 and len(human['part_decisions'])==8
    assert sum(bool(x.get('user_comment')) for f in ['assembly_decisions','part_decisions'] for x in human[f].values())==18
    checks={}
    files=w.read(w.OUT/'mixed-panel-pass/library-restoration.json')['verified_files'];assert len(files)==126
    assert all(w.sha(Path(p))==digest for p,digest in files.items());checks['protected_pinned_files']=126
    preservation=w.ROOT/'Artifacts/T084-Checkpoint/2026-10-04-preservation'
    for name in ['private-source-hashes.json','library-qa-json-hashes.json']:
        files=w.read(preservation/name);assert all(w.sha(Path(p))==digest for p,digest in files.items());checks[name]=len(files)
    manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json');previous=w.read(folder/'before-reviewed-production-manifest-candidates.json')
    assert len(manifests['manifests'])==34 and manifests['production_authorized'] is False
    for key,m in manifests['manifests'].items():
        included={p['source_part'] for p in m['included_source_parts']};excluded={p['source_part'] for p in m['excluded_or_pending_source_parts']}
        old_m=previous['manifests'][key]
        assert included=={p['source_part'] for p in old_m['included_source_parts']}
        assert excluded=={p['source_part'] for p in old_m['excluded_or_pending_source_parts']}
        assert not included&excluded and m['coverage'] and m['production_authorized'] is False
        expected=[g for g in gates if g['set']==m['set'] and set(g['source_parts'])&included]
        assert m['production_gates']==expected
        if m['set']=='7316':
            shared=[a for a in m['research_composite_allocations'] if a['scope_status']=='SHARED_INTEGRAL_ALLOCATION']
            assert len(shared)==2 and {p for a in shared for p in a['target_source_parts']}=={'7316:part:464','7316:part:511','7316:part:512','7316:part:513'}
            assert {p for a in shared for p in a['excluded_diagnostic_source_parts']} <= excluded
    commander=w.read(folder/'commander-arm-evidence.json')
    assert len(commander['composite_allocations'])==4
    for sid in ['7645','7646']:
        allocations=[a for a in commander['composite_allocations'] if a['set']==sid]
        assert len(allocations)==2 and sum(a['canonical_quantity'] for a in allocations)==2
        assert len({p for a in allocations for p in a['source_parts']})==4
        assert all(a['whole_inventory_budget']['quantity']==4 and a['reserved_other_slots']==['left-leg','right-leg'] for a in allocations)
        actual=[a for a in r.materialized_allocations(evidence) if a['set']==sid and a['canonical_part']=='62724']
        assert actual==allocations
    joiners=w.read(folder/'7644-joiner-slots-evidence.json')
    assert joiners['inventory_budget']['official_quantity']==6 and len(joiners['prior_engine_slots'])==4
    assert set(joiners['instruction_correspondence_extensions'][0]['assignments'])=={'7644:part:409','7644:part:417'}
    sockets=w.read(folder/'7699-socket-evidence.json')['instruction_correspondence_extensions'][0]['assignments']
    assert len(sockets)==7 and all(a['inventory_proof']['official_quantity']==7 for a in sockets.values())
    for cache in ['commander-arm-evidence.json','7644-joiner-slots-evidence.json','7699-socket-evidence.json']:
        proof=w.read(folder/cache)
        assert proof['production_authorized'] is False
        assert all(w.sha(Path(p))==digest for p,digest in proof['evidence_files'].items())
    negative=w.read(folder/'continuation-negative-investigations.json');assert negative['consecutive_investigations_without_safe_closure']==2
    for row in negative['cases']:
        assert current[row['case_id']]['priority'] not in CLOSED
        assert all(w.sha(Path(p))==digest for p,digest in row['evidence_files'].items())
    closure=w.read(folder/'closure-audit.json');assert closure['status']=='PASS' and closure['reconciliation_evidence_complete_manifests']==9
    result={'schema':'t084-joiner-allocation-audit.v1','status':'PASS','baseline_blockers':128,'closed_case_ids':sorted(closed),
        'remaining_blockers':123,'researchable':73,'technical':50,'human_only':0,'audited_technical_cases':51,
        'technical_identity_closures':sorted(tech_closed),'additional_mesh_only_identity_blocks':0,
        'reconciliation_complete':9,'production_ready':0,'answers':57,'comments':18,'human_bytes_unchanged':True,
        'protected_checks':checks,'all_34_source_partitions_unchanged':True,'production_authorized':False,
        'technical_layers':layers,'production_gates':gates,'negative_investigations':negative,
        'input_sha256':{str(p):w.sha(p) for p in [r.DECISIONS,human_path,w.OUT/'queue-reduction.json',w.OUT/'reviewed-production-manifest-candidates.json',folder/'before-queue-reduction.json']}}
    w.write(folder/'final-integrity.json',result)
    print({k:v for k,v in result.items() if k not in {'technical_layers','production_gates','negative_investigations','input_sha256'}})

if __name__=='__main__':main()
