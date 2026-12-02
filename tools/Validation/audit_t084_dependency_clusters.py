#!/usr/bin/env python3
"""Audit final100-case graph, actual cascade, concrete routing and staged readiness."""
from pathlib import Path
import argparse
import sys
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lego_prepare
import t084_review_workbench as w
import t084_resolve_review as r
import t084_dependency_cluster_pass as g
import t084_dependency_cluster_evidence as p
from audit_t084_blocker_resolution import blocking


def main(source_root):
    before=w.read(g.F/'before-queue-reduction.json');queue=w.read(w.OUT/'queue-reduction.json')
    original=blocking(before);remaining=blocking(queue);closed=original-remaining
    classification=w.read(g.CLASSIFICATION);g.validate_classification(classification,original)
    graph=w.read(g.F/'dependency-graph.json');report=w.read(g.F/'cluster-audit.json');ready=w.read(g.F/'manifest-readiness.json')
    assert graph['production_authorized'] is False and set(graph['case_nodes'])==original
    assert {a for a,b in graph['edges']}==original and len(graph['edges'])==100
    assert g.components(graph['edges'])==graph['connected_components']
    assert len(graph['connected_components'])==report['dependency_clusters']==33
    assert closed==set(report['closed_cases_with_later_requirements']) and len(closed)==7 and len(remaining)==93
    assert not remaining-original
    states=Counter()
    for row in queue['part_cases']+queue['assembly_cases']:
        cid=row['id']
        if cid not in original: continue
        assert row['reconciliation_evidence_state']==classification['cases'][cid]['state']
        if cid in remaining:
            assert row['priority']==classification['cases'][cid]['state']
            assert row['priority']!='PRODUCTION_GATE_ONLY'
            states[row['priority']]+=1
    assert {s:states[s] for s in sorted(g.STATES)}==report['remaining_by_state']
    assert queue['summary']['all_source_cases_preserved'] and queue['summary']['technical_research_required_cases']==0
    human=w.OUT/'review-overrides.v1.json'
    assert human.read_bytes()==(g.F/'before-review-overrides.v1.json').read_bytes()
    assert w.sha(human)=='c06065f764a8bb127412d9a468e99cd1fb698758aaca14bac633bb7a0335c110'
    assert sum(bool(x.get('user_comment','').strip()) for field in ['assembly_decisions','part_decisions'] for x in w.read(human)[field].values())==18
    restored=w.read(w.OUT/'mixed-panel-pass/library-restoration.json')['verified_files']
    assert len(restored)==126
    for name,digest in restored.items():assert w.sha(Path(name))==digest
    for model in w.read(w.QA)['models']:
        path=source_root/model['source_file'];assert w.sha(path)==model['source_sha256']
        actual=lego_prepare.read_lxf(path)[0]
        assert actual==w.read(w.OUT/'remaining-closure-pass'/(model['set']+'-native.json'))
    proof=p.validate_allocations(p.current(p.FILE))
    native={s:w.read(w.OUT/'remaining-closure-pass'/(s+'-native.json')) for s in ['7316','7312','7649']}
    p.racks(native['7316']);p.canopy(native['7312']);p.commander(native['7649'])
    evidence=r.current_evidence();r.whole_target_coverage(evidence,w.read(w.OUT/'review-data.json'),w.read(human))
    audit=w.read(g.F/'closure-audit.json');manifests=w.read(w.OUT/'reviewed-production-manifest-candidates.json')
    assert len(ready['manifests'])==len(manifests['manifests'])==34
    assert manifests['production_authorized'] is False and audit['status']=='PASS'
    for key,stage in ready['manifests'].items():
        complete=audit['manifest_reports'][key]['reconciliation_evidence_complete']
        assert stage['ready_for_production_geometry_work']==complete and stage['production_authorized'] is False
        if complete:assert stage['reconciliation_stage']=='RECONCILIATION_COMPLETE'
        else:assert not stage['readiness_classification']=='READY_FOR_PRODUCTION_GEOMETRY_WORK'
    assert sum(x['ready_for_production_geometry_work'] for x in ready['manifests'].values())==14
    result={**report,'protected126_hashes':'PASS','human57_answers_18_comments':'PASS','source41_models':'PASS',
            'exact_source_coverage12853_and_provenance':'PASS','manifest_readiness34':'PASS',
            'input_sha256':{str(path):w.sha(path) for path in [g.CLASSIFICATION,g.F/'dependency-graph.json',g.F/'full-set-allocation-ledgers.json',g.F/'manifest-readiness.json',g.F/'closure-audit.json',p.FILE,w.OUT/'queue-reduction.json']}}
    w.write(g.F/'final-dependency-audit.json',result);print({k:v for k,v in result.items() if k not in ['input_sha256','policy','closed_cases_with_later_requirements']})


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-root',type=Path,required=True);main(ap.parse_args().source_root)
