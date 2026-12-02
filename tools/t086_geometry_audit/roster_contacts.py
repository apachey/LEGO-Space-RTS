"""Read-only static triangle audit of all canonical experimental candidates.

No regeneration. Surface contacts are diagnostic, not automatic illegal verdicts.
The two rejected pilots retain their previously established mechanical blockers.
"""
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from contacts import scan
from repair_eagle import ROOT, ART, SID
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    canonical=json.loads((ROOT/'Content/PrototypeEntities.json').read_text())['buildingDefinitions']
    assert len(canonical)==31
    catalogue=json.loads((ROOT/'Artifacts/T086-Infrastructure-2026-10-12/mould-catalog.json').read_text())['moulds']
    catalogue.update(json.loads((ART/'mould-catalog-v3.json').read_text())['moulds'])
    dest=ART/'RosterContactDiagnostics';dest.mkdir(exist_ok=True)
    summary=[]
    for e in canonical:
        sid=e['stableId']
        source=ROOT/'ArtSource/M85'/sid/'assembly.json'
        state='OLD_UNAPPROVED_EXPERIMENT_NOT_IN_REVIEW'
        if sid==SID:
            source=ART/'Build'/sid/'assembly.json';state='CURRENT_BOUNDED_CONNECTION_REPAIR'
        elif sid in ('building.rock_raiders.ore_processing_plant','building.ali.resonance_core'):
            source=ROOT/'Artifacts/T086-Methodology-Rework-2026-10-13/BuildArchitectureV3'/sid/'assembly.json';state='REJECTED_PILOT_SOURCE_AND_PHYSICAL_CONNECTION_BLOCKED'
        prior=sha(source);rows=json.loads(source.read_text());result=scan(rows,catalogue)
        assert sha(source)==prior
        placed=[json.dumps({k:v for k,v in p.items() if k in ('mould','position','rotation','basis','datum','parent')},sort_keys=True) for p in rows]
        below=[p['index'] for p in result['partBounds'] if p['low'][2]<-.001]
        deep=[p for p in result['pairs'] if min(p['overlapStuds'])>.4]
        (dest/(sid+'.json')).write_text(json.dumps(result,indent=2)+'\n')
        entry=dict(stableId=sid,candidateState=state,source=str(source.relative_to(ROOT)),sourceSha256=prior,parts=len(rows),duplicatePlacedParts=len(placed)-len(set(placed)),belowGroundPartIndices=below,surfaceContactPairs=result['surfacePairs'],deepContactCandidates=len(deep),verdict='DIAGNOSTIC_NOT_LEGO_LEGALITY_CERTIFICATION')
        summary.append(entry);print(sid,len(rows),result['surfacePairs'],len(below),flush=True)
    (ART/'roster-contact-summary.json').write_text(json.dumps(dict(canonicalCoverage='31/31',entries=summary,allSourceAssembliesUnchanged=True,geometryRebuiltElsewhere=0,meaning='Static triangle intersections and containment bounds. Stud/clutch, axle/pin, flex folds and mechanically incompatible contacts require source-based classification. Counts never constitute visual PASS.'),indent=2)+'\n')
if __name__=='__main__':main()
