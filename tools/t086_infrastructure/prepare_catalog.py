"""Bake a bounded real LEGO part palette using existing pinned library/loader."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Artifacts/T086-Infrastructure-2026-10-12'
MOULDS='3001 3002 3003 3004 3005 3008 3009 3010 3020 3021 3022 3023b 3024 3030 3031 3032 3034 3035 3036 3039 3040b 3298 3660a 3700 3701 3702 3703 3894 3648b 4019 3941 4032a 4740 3960 61485 4864b 6091 6141 3062b 3068b 3070b 2412b 4589 4070 3937 3938 3651 3713 32062 3706 2340 50950 61678 30565 30562 6059 2654a 2449 2418a 3957a 6019 4873 4592 4593 32013 32123b 4476 30517 30373 30360 30385 47974 30382 48092 3063 33299a'.split()
def main():
 archive=Path('/Users/pavlosidash/Documents/LEGO-Space-RTS-Source-Models/Preparation/T084-controls/Library-QA-20260929/official/ldraw-complete-2026-08.zip')
 lock=json.loads((ROOT/'tools/t084-ldraw-library-lock.json').read_text())
 assert hashlib.sha256(archive.read_bytes()).hexdigest()==lock['official_archive_sha256']
 expected={}
 with zipfile.ZipFile(archive) as z:
  for n in z.namelist():
   if n.startswith('ldraw/') and not n.endswith('/'):expected[n[6:]]=hashlib.sha256(z.read(n)).hexdigest()
 vendor=ROOT/'Artifacts/T084-Production-Pilot/4910/node_modules/three'
 vendor_hashes={n:hashlib.sha256((vendor/n).read_bytes()).hexdigest() for n in ['package.json','build/three.module.js','build/three.core.js','examples/jsm/loaders/LDrawLoader.js','examples/jsm/materials/LDrawConditionalLineMaterial.js']}
 # Recorded immutable versions from the accepted production helper.
 assert vendor_hashes['examples/jsm/loaders/LDrawLoader.js']=='dbc5877629f24f8a740152cc25b4d2acb1adae698278d4b380338626186451d5'
 cfg={'official':str(ROOT/'ArtSource/M85/InfrastructureParts/LDraw') if (ROOT/'ArtSource/M85/InfrastructureParts/LDraw/LDConfig.ldr').exists() else '/private/tmp/t084-ldraw-official-2026-08/ldraw','archiveSha256':lock['official_archive_sha256'],'moulds':MOULDS,'expected':expected,'vendorHashes':vendor_hashes}
 (OUT/'catalog-input.json').write_text(json.dumps(cfg)+'\n')
 subprocess.run(['node',str(Path(__file__).with_name('catalog.mjs')),str(OUT/'catalog-input.json'),str(OUT/'mould-catalog.json'),str(vendor)],check=True)
if __name__=='__main__':main()
