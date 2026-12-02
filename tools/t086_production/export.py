"""Use the proven real-part exporter with page-mapped constructions only."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import assemblies as construction
import real_part_export as pipeline


def main():
    args = sys.argv[sys.argv.index('--')+1:]
    if '--designer' in args:
        import designer_assemblies
        construction = designer_assemblies
    elif '--modular' in args:
        import modular_assemblies
        construction = modular_assemblies
    elif '--functional' in args:
        import functional_assemblies
        construction = functional_assemblies
    elif '--digital' in args:
        import digital_assemblies
        construction = digital_assemblies
    else:
        construction = globals()['construction']
    output = Path(args[0]).resolve()
    wanted = set(args[1].split(',')) if len(args)>1 else set(construction.IDS)
    pipeline.ART = construction.ART
    pipeline.build = construction.build
    # Source colours local to these candidates; accepted material code is intact.
    pipeline.RGB.update(LightGray='9ba19d', DarkGray='6d6e5c',
                        SandPurple='845e84', PearlSandBlue='70819a')
    pipeline.moulds()
    records = json.loads((ROOT/'Docs/Development/M85InfrastructureDesign/registry.json').read_text())['assets']
    built = []
    for record in records:
        sid = record['identity']['stableId']
        if sid not in wanted:
            continue
        if '--designer' in args or ('--modular' in args and sid=='building.mar.settlement_station'):
            # Same existing HQ cleanup: paired interior indexed triangles must
            # not leave Mesh.validate choosing an arbitrary opposite normal.
            record=dict(record,_deterministicContactCleanup=True)
        candidate = pipeline.generate(record, output)
        assembly = construction.build(record)
        candidate.update(constructionApproach='ADAPTED_LEGO_CONSTRUCTION',
                         constructionSourceSet=assembly.instruction_source,
                         constructionPdfPages=assembly.instruction_pages,
                         candidateStatus='INTERNAL_SOURCE_AND_RENDER_QA',
                         mechanismDescription=assembly.mechanicalScenario['work'],
                         animationApplicability=assembly.animation_applicability,
                         generatorSha256=pipeline.sha(__file__),
                         realPartExporterSha256=pipeline.sha(pipeline.__file__),
                         deterministicContactCleanup=record.get('_deterministicContactCleanup',False),
                         assembliesSha256=pipeline.sha(construction.__file__),
                         geometrySource='Pinned licensed LDraw moulds; explicit official instruction/module and digital source part map. No old procedural geometry or unit assets imported.')
        pipeline.save(output/sid/'candidate.json', candidate)
        built.append(candidate)
    pipeline.save(output/'batch.json', built)


if __name__ == '__main__':
    main()
