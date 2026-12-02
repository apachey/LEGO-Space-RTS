#!/usr/bin/env python3
"""BLOCKING_NOW: frozen 393-case ledger, source conservation and scope audit.

Read-only with respect to source models, human answers and manifests. Writes
one private diagnostic report; does not grant production authorization.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import t084_review_workbench as w
import t084_reduce_review_queue as reduce
import t084_resolve_review as resolve


CLOSED = {'REVIEWED_CANDIDATE', 'MACHINE_RESOLVED_CORRESPONDENCE', 'MACHINE_RESOLVED_OWNERSHIP', 'MACHINE_RESOLVED_TARGET_CORRESPONDENCE'}

PILOT_ASSET='GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb'

def verified_pilot_exception(name,digest,enabled):
    """The director authorized exactly4910 geometry on2026-10-05.

    Preserve the previous asset bytes and independently validate the replacement.
    Default reconciliation-only auditing still rejects any changed game asset.
    No wildcard, new baseline hash, blocked-manifest waiver or self-acceptance.
    """
    if not enabled or name!=PILOT_ASSET:return False
    from validate_t084_production_pilot import OUT,run
    assert w.sha(OUT/'before/unit.rock_raiders.hover_scout.glb')==digest
    run() # Exact geometry, scope, unchanged manifests, protected sources, fit.
    assert w.read(OUT/'asset-audit.json')['status']=='PASS'
    return True


def blocking(queue):
    return ({p['id'] for p in queue['part_cases'] if p['current_target_source_parts'] and p['priority'] not in CLOSED}
            | {a['id'] for a in queue['assembly_cases'] if a['priority'] not in CLOSED})


def manifest_part_blockers(queue, included, covered):
    """A proved local subset cannot inherit another set's unallocated members.

    This changes no global case, source ownership, unknown-identity requirement
    or production gate. Every included member of an open case still requires
    validated instruction/whole-allocation coverage; colour/quantity is not proof.
    """
    return [p['id'] for p in queue['part_cases'] if p['priority'] not in CLOSED
            and (included.intersection(p['source_parts']) - covered.get(p['id'], set()))]


def main(source_root, baseline_folder='blocker-resolution', expected_baseline=393, authorized_4910_geometry_pilot=False):
    folder = w.OUT / baseline_folder
    before = w.read(folder / 'before-queue-reduction.json')
    current = w.read(w.OUT / 'queue-reduction.json')
    human_path = w.OUT / 'review-overrides.v1.json'
    assert human_path.read_bytes() == (folder / 'before-review-overrides.v1.json').read_bytes()
    old = w.read(folder / 'before-decisions.json')
    research = resolve.current_evidence()
    assert {p['case_id'] for p in old['part_resolutions']} <= {p['case_id'] for p in research['part_resolutions']}
    for field in ['part_resolutions', 'partial_part_correspondences', 'composite_allocations',
                  'whole_part_correspondences', 'composite_allocation_extensions',
                  'instruction_part_correspondences', 'instruction_correspondence_extensions', 'instruction_page_errata']:
        assert all(previous in research.get(field,[]) for previous in old.get(field,[]))
    for previous in old['assembly_resolutions']:
        new = next(a for a in research['assembly_resolutions'] if a['assembly_id'] == previous['assembly_id'])
        assert all(new[k] == previous[k] for k in ('role', 'target', 'source_parts'))
    initial, remaining = blocking(before), blocking(current)
    assert len(initial) == expected_baseline
    new_blockers = remaining - initial
    closed_ids = initial - remaining
    data, enriched = w.read(w.OUT / 'review-data.json'), w.read(w.ENRICH)
    overrides = w.read(human_path)
    source = {p['source_part']: p for model in enriched['models'].values() for p in model['parts']}
    owners = reduce.effective_part_targets(source, data, overrides, current['auto_assembly_resolutions'], research)
    covered = resolve.whole_target_coverage(research, data, overrides)
    qa = w.read(w.QA)
    for model in qa['models']:
        assert w.sha(source_root / model['source_file']) == model['source_sha256']
    manifests = w.read(w.OUT / 'reviewed-production-manifest-candidates.json')
    assert manifests['production_authorized'] is False and len(manifests['manifests']) == 34
    assert current['summary']['all_source_cases_preserved']
    before_manifests = w.read(folder / 'before-reviewed-production-manifest-candidates.json')
    manifest_reports = {}
    for key, manifest in manifests['manifests'].items():
        records = manifest['included_source_parts'] + manifest['excluded_or_pending_source_parts']
        ids = [p['source_part'] for p in records]
        expected = {p['source_part'] for p in enriched['models'][manifest['set']]['parts']}
        assert len(ids) == len(set(ids)) and set(ids) == expected
        assert manifest['source_file_sha256'] == before_manifests['manifests'][key]['source_file_sha256']
        assert manifest['coverage'] and manifest['production_authorized'] is False
        included = {p['source_part'] for p in manifest['included_source_parts']}
        assert included == {pid for pid in expected if owners[pid] == manifest['target']}
        unknown_identity = [p['source_part'] for p in manifest['included_source_parts'] if not p.get('canonical_identity')]
        assert all(p.get('reason') for p in manifest['excluded_or_pending_source_parts'])
        part_cases = manifest_part_blockers(current, included, covered)
        # Unassigned components in this source set remain potential scope gates.
        # Do not certify an empty contributor or guess ownership to reduce totals.
        assembly_cases = [a['id'] for a in current['assembly_cases'] if a['priority'] not in CLOSED and a['set'] == manifest['set']]
        corrections = [p['source_part'] for p in manifest['included_source_parts'] if p.get('required_appearance_correction')]
        manifest_reports[key] = {'included_source_parts': len(included), 'exact_source_coverage': True,
                                 'part_cases': part_cases, 'assembly_cases': assembly_cases,
                                 'reconciliation_evidence_complete': bool(included) and not part_cases and not assembly_cases and not unknown_identity,
                                 'unknown_identity_source_parts': unknown_identity,
                                 'pending_appearance_corrections': corrections, 'production_authorized': False}
    old_part = {p['case_id'] for p in old['part_resolutions']}
    old_assembly = {a['assembly_id'] for a in old['assembly_resolutions']}
    additions = ([p for p in research['part_resolutions'] if p['case_id'] not in old_part]
                 + [a for a in research['assembly_resolutions'] if a['assembly_id'] not in old_assembly])
    rules = Counter(x['rule'] for x in additions)
    grouped = defaultdict(list)
    for p in current['part_cases']:
        if p['id'] in remaining:
            grouped[(p['source_design_id'], str(p['source_ldraw']), tuple(p['canonical_candidates']))].append(p)
    groups = [{'signature': list(signature), 'case_ids': [p['id'] for p in rows],
               'target_placement_count': sum(len(p['current_target_source_parts']) for p in rows),
               'sets': sorted({s for p in rows for s in p['sets']})} for signature, rows in grouped.items()]
    groups.sort(key=lambda x: -x['target_placement_count'])
    protected = w.read(w.OUT / 'ux-review/before-fingerprints.json')
    checked = 0
    authorized_asset_changes=[]
    for name, digest in protected.items():
        path = w.ROOT / name
        if any(segment in {'bin', 'obj', '.godot'} for segment in path.parts):
            continue
        if name.startswith(('SimCore/', 'Docs/Canon/', 'ArtSource/M85/T083/', 'GodotClient/Assets/')):
            assert path.is_file(),'protected file missing: '+name
            if w.sha(path)!=digest:
                assert verified_pilot_exception(name,digest,authorized_4910_geometry_pilot),'protected file changed: '+name
                authorized_asset_changes.append(name)
            checked += 1
    result = {'schema': 't084-production-blocker-resolution-audit.v1', 'status': 'PASS',
              'baseline_blockers': expected_baseline, 'closed_baseline_cases': len(closed_ids), 'closed_case_ids': sorted(closed_ids),
              'remaining_production_blocking_cases': len(remaining), 'new_blocking_case_ids': sorted(new_blockers),
              'new_all_scope_research_resolutions': len(additions), 'new_closing_rules': dict(rules),
              'new_whole_correspondence_records': len(research.get('whole_part_correspondences', [])) - len(old.get('whole_part_correspondences', [])),
              'new_whole_allocation_count': len(research['composite_allocations']) - len(old['composite_allocations']),
              'new_contributor_extension_count': len(research.get('composite_allocation_extensions', [])) - len(old.get('composite_allocation_extensions', [])),
              'new_instruction_proof_records': sum(len(research.get(f, [])) - len(old.get(f, [])) for f in ['instruction_part_correspondences', 'instruction_correspondence_extensions']),
              'remaining_contingent_cases': current['summary']['deferred_total_cases'] - len(remaining),
              'logical_mold_partial_progress': len(research['logical_mold_progress']),
              'human_overrides_byte_identical': True, 'source_models_unchanged': len(qa['models']),
              'unique_source_parts_preserved': len(source), 'protected_files_unchanged': checked,
              'production_authorized': False, 'no_new_human_queue': not current['part_groups'],
              'director_authorized_geometry_asset_changes':authorized_asset_changes,
              'reconciliation_evidence_complete_manifests': sum(m['reconciliation_evidence_complete'] for m in manifest_reports.values()),
              'production_ready_manifests': 0, 'manifest_reports': manifest_reports,
              'remaining_high_fanout_groups': groups,
              'input_sha256': {'queue': w.sha(w.OUT / 'queue-reduction.json'),
                               'manifests': w.sha(w.OUT / 'reviewed-production-manifest-candidates.json'),
                               'research': w.sha(resolve.DECISIONS), 'human': w.sha(human_path)},
              'scope': 'Reconciliation closure is separate from physical appearance, print orientation, pose and production-promotion gates.'}
    w.write(folder / 'closure-audit.json', result)
    print({k: v for k, v in result.items() if k not in {'manifest_reports', 'remaining_high_fanout_groups', 'closed_case_ids', 'input_sha256'}})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--baseline-folder', default='blocker-resolution')
    parser.add_argument('--expected-baseline', type=int, default=393)
    parser.add_argument('--authorized-4910-geometry-pilot',action='store_true',help='Only the director2026-10-05 scoped4910 asset; archived original and independently validated replacement required')
    args = parser.parse_args()
    main(args.source_root, args.baseline_folder, args.expected_baseline,args.authorized_4910_geometry_pilot)
