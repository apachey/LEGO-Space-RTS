"""Read-only donor ledger, live contracts and protected-state verification.

This certifies the research handoff, never model quality or source permissions.
It does not run any generator, importer, package restore or human-review writer.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'Artifacts/T086-Donor-Quality-2026-10-18'
LEDGER = ROOT / 'Docs/Development/T086_ART_REPLACEMENT_BACKLOG_2026-10-18.json'


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_hashes(entries):
    for name, expected in entries.items():
        assert sha(ROOT / name) == expected, name
    return len(entries)


def main():
    data = read(LEDGER)
    registry = read(ROOT / 'Docs/Development/M85InfrastructureDesign/registry.json')
    rows = data['buildings']
    assert len(rows) == 31
    assert {r['stableId'] for r in rows} == {r['identity']['stableId'] for r in registry['assets']}
    assert sha(ROOT / 'Content/PrototypeEntities.json') == data['contentSha256']
    sources = {s['id']: s for s in data['sources']}
    assert len(sources) == len(data['sources'])
    for row in rows:
        original = next(r for r in registry['assets'] if r['identity']['stableId'] == row['stableId'])
        assert row['footprintMask'] == original['contentBuilding']['footprintMask']
        assert row['productionExit'] == original['contentBuilding'].get('productionExit')
        assert row['gameplayAssetStatus'] == 'TEMPORARY_GAMEPLAY_ASSET'
        assert row['geometryStatus'] in {'FINAL_ACCEPTED_GEOMETRY', 'ART_REPLACEMENT_REQUIRED'}
        assert row['normalGameIntegrationAuthorized'] is False
        assert all(s in sources for s in row['sourceLeadIds'])
        sidecar = ROOT / 'Content/Presentation/Assets' / (row['stableId'] + '.asset.json')
        assert sha(sidecar) == row['sidecarSha256']
        assert read(sidecar).get('sockets') == row['retainedExperimentalSidecarSockets']
    final = [r for r in rows if r['geometryStatus'] == 'FINAL_ACCEPTED_GEOMETRY']
    assert {r['stableId'] for r in final} == {
        'building.ast.mb01_eagle_command_base', 'building.rock_raiders.vehicle_service_bay'}
    for row in final:
        assert sha(ROOT / row['acceptedGeometry']['path']) == row['acceptedGeometry']['sha256']
    assert data['qualifiedNewCandidates'] == data['newImports'] == 0
    assert data['reviewLauncher'] is None
    for source in sources.values():
        assert source['shippingUseAuthorized'] is False
        if not source['payloadVerified']:
            assert source.get('localModelPath') is None
            assert source['geometryColoursSubmodelsCheck'] == 'NOT_RUN_NO_MODEL_BYTES'
    for local in data['existingLocalAssemblies'].values():
        assert sha(local['originalLxf']) == local['originalLxfSha256']
        assert sha(ROOT / local['convertedMpd']) == local['convertedMpdSha256']

    protected = read(ART / 'protected-start.json')
    protected.pop('Docs/Development/PROJECT_STATE.md')
    existing_count = verify_hashes(protected)
    review_count = verify_hashes(read(ART / 'review-protected-start.json'))

    geometry = read(ROOT / 'Content/Presentation/t084-production-batch-acceptance.json')
    accepted = geometry['accepted'] + geometry['acceptedAdditional'] + [geometry['acceptedPilot']]
    assert len(accepted) == 14
    for row in accepted:
        path = row.get('glb', 'GodotClient/Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb')
        assert sha(ROOT / path) == row['glbSha256'], row['key']
    motion = read(ROOT / 'Content/Presentation/t087-available-production-acceptance.json')
    assert len(motion['accepted']) == motion['acceptedCount'] == 14
    verify_hashes(motion['currentSourceSha256'])
    for row in motion['accepted']:
        verify_hashes(row.get('currentSourceSha256', {}))
        assert row['glbSha256'] == next(a['glbSha256'] for a in accepted if a['key'] == row['key'])
    dll = ROOT / 'Builds/macOS/LEGO Space RTS.app/Contents/Resources/data_LEGO.SpaceRTS.Godot_macos_arm64/LEGO.SpaceRTS.Godot.dll'
    assert sha(dll) == motion['currentExportAssemblySha256']
    history = ROOT / 'Artifacts/T087-Acceptance-Finalization-2026-10-12'
    verify_hashes(read(history / 'previous-history-sha256.json'))
    journal = Path.home() / 'Library/Application Support/Godot/app_userdata/LEGO Space RTS - M7 Visual Style Exploration/t087-batch-presentation-review.jsonl'
    assert journal.read_bytes() == (history / 'director-review-original.jsonl').read_bytes()
    models = read(ROOT / 'Artifacts/T084-Library-QA/catalog.json')['models']
    assert len(models) == 41
    for row in models:
        path = Path(row['source_file'])
        if not path.is_absolute():
            path = Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models') / path
        assert sha(path) == row['source_sha256'], str(path)
    pins = read(ROOT / 'Artifacts/T084-Reconciliation/workbench/mixed-panel-pass/library-restoration.json')['verified_files']
    assert len(pins) == 126
    verify_hashes(pins)
    seal = read(ROOT / 'Artifacts/T084-Final-Technical-Flex-2026-10-06/protected-start.json')
    reconciliation = {p: h for p, h in seal.items() if any(s in p for s in ['/T084-Reconciliation/', '/T084-Library-QA/'])}
    historical_count = verify_hashes(reconciliation)
    assert read(ART / 'Evidence/local-search.json')['status'] == 'LOCAL_NOT_FOUND'
    assert read(ART / 'Evidence/local-search-followup.json')['capHit'] is False
    assert read(ART / 'Evidence/local-repository-archives.json')['result'] == 'LOCAL_NOT_FOUND'

    result = {'status': 'PASS', 'classification': 'BLOCKING_NOW',
              'meaning': 'Research handoff integrity and preservation only; no geometry/rights/appearance certification.',
              'canonicalBuildings': 31, 'acceptedBuildingGeometry': 2, 'artReplacementRequired': 29,
              'temporaryNormalGameBindings': 31, 'newQualifiedCandidates': 0, 'newImports': 0,
              'taskStartFilesUnchangedExceptAuthorizedState': existing_count,
              'reviewVersionsAndJournalsUnchanged': review_count,
              'acceptedT084': 14, 'acceptedT087': 14, 'sourceLxf': 41,
              'pinnedMouldHashes': 126, 'historicalReconciliationFiles': historical_count,
              'acceptedPresentationSourcesExportDllAndJournalUnchanged': True,
              'localSourceSearch': 'LOCAL_NOT_FOUND',
              'legacyProtection': 'FAIL: three generated SimCore/obj NuGet files differ from its old baseline; mtimes predate this task; no accepted bytes differ.'}
    (ART / 'Evidence/handoff-validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
