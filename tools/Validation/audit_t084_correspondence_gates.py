#!/usr/bin/env python3
"""Audit all frozen 57 technical cases independently of production mesh gates."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_resolve_review as r
from audit_t084_blocker_resolution import CLOSED


def case_layers(row, proven, current_row):
    target = set(row['current_target_source_parts'])
    known = target & proven
    pending = target - proven
    closed = current_row['priority'] in CLOSED
    if closed != (not pending):
        raise ValueError('technical routing disagrees with exact contributor proof: '+row['id'])
    flex = not isinstance(row['source_ldraw'],str) or 'ls01' in row['source_ldraw']
    return {'case_id':row['id'],'source_design_id':row['source_design_id'],
        'sets':row['sets'],'source_material':row['source_material'],
        'proven_current_target_contributors':sorted(known),'unproven_current_target_contributors':sorted(pending),
        'identity_correspondence':{'classification':'RESOLVED' if closed else 'BLOCKING_NOW',
            'status':'COMPLETE' if closed else 'PARTIAL_ALLOCATION' if known else 'INSTALLATION_ALLOCATION_UNPROVEN',
            'missing_evidence':None if closed else 'End-to-end attachment and physical hose length allocation for '+', '.join(sorted(pending))
                if flex or row['id']=='identity:0046' else 'Instruction installation → verified inventory slot allocation for '+', '.join(sorted(pending)),
            'inventory_source_design_counts':row['inventory']},
        'production_geometry':{'classification':'BLOCKING_LATER',
            'status':'MISSING_CANONICAL_57702' if closed else 'NOT_CERTIFIED_FOR_PROVEN_SUBSET' if known else 'CANONICAL_TARGET_PENDING_IDENTITY',
            'blocks_reconciliation':False},
        'fit_pose':{'classification':'BLOCKING_LATER','status':'OPEN','blocks_reconciliation':False},
        'appearance':{'classification':'BLOCKING_LATER','status':'OPEN','blocks_reconciliation':False},
        'route_before':row['priority'],'route_after':current_row['priority'],
        'production_authorized':False}


def main():
    folder=w.OUT/'correspondence-gates-pass'
    before=w.read(folder/'technical-before.json')
    if len(before)!=57 or len({p['id'] for p in before})!=57:
        raise ValueError('frozen technical baseline must contain exactly 57 cases')
    data=w.read(w.OUT/'review-data.json'); human=w.read(w.OUT/'review-overrides.v1.json')
    evidence=r.current_evidence(); after=w.read(w.OUT/'queue-reduction.json')
    coverage=r.whole_target_coverage(evidence,data,human)
    # Partial proofs are preserved, including known hose/cone/round-brick
    # contributors. A known subset never closes an unallocated remainder.
    for proof in evidence.get('partial_part_correspondences',[]):
        coverage.setdefault(proof['case_id'],set()).update(proof['source_parts'])
    rows={p['id']:p for p in after['part_cases']}
    reports=[case_layers(row,coverage.get(row['id'],set()),rows[row['id']]) for row in before]
    closed=[x['case_id'] for x in reports if x['identity_correspondence']['status']=='COMPLETE']
    if set(closed)!={'identity:0186','identity:0190'}:
        raise ValueError('unreviewed technical closure')
    gates=r.validated_production_gates(evidence)
    manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json')
    affected=[m for m in manifests['manifests'].values() if m['set']=='7645']
    if not affected or any(m.get('production_gates')!=gates for m in affected):
        raise ValueError('later visor gate missing from dependent manifests')
    result={'schema':'t084-correspondence-production-gates-audit.v1','status':'PASS',
        'audited_technical_baseline_cases':57,'technical_identity_cases_closed':closed,
        'additional_geometry_only_cases_reclassified':0,
        'remaining_technical_cases':55,'cases_with_proven_subset_and_unallocated_remainder':
            [x['case_id'] for x in reports if x['identity_correspondence']['status']=='PARTIAL_ALLOCATION'],
        'mesh_only_reconciliation_blocks':0,'production_geometry_gates':gates,
        'production_authorized':False,'cases':reports,
        'input_sha256':{str(p):w.sha(p) for p in [folder/'technical-before.json',r.DECISIONS,
            w.OUT/'review-overrides.v1.json',w.OUT/'queue-reduction.json',w.OUT/'reviewed-production-manifest-candidates.json']}}
    w.write(folder/'technical-gate-audit.json',result)
    print({k:v for k,v in result.items() if k not in {'cases','input_sha256','production_geometry_gates'}})


if __name__=='__main__':
    main()
