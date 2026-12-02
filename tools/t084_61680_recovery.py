#!/usr/bin/env python3
"""Bounded, attributable 61680 data recovery; never installs or registers geometry."""
import concurrent.futures
import datetime
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Artifacts/T084-61680-Focused-Pass-2026-10-06'
URLS = [
    ('ldraw-official.dat', 'https://library.ldraw.org/library/official/parts/61680.dat'),
    ('ldraw-unofficial.dat', 'https://library.ldraw.org/library/unofficial/parts/61680.dat'),
    ('ldraw-search-id.html', 'https://library.ldraw.org/parts/list?tableSearch=61680'),
    ('ldraw-search-description.html', 'https://library.ldraw.org/parts/list?tableSearch=Projectile%20Arrow'),
    ('bricklink-catalog.html', 'https://www.bricklink.com/v2/catalog/catalogitem.page?P=61680'),
    ('bricklink-large.png', 'https://img.bricklink.com/ItemImage/PL/61680.png'),
    ('bricklink-colour.jpg', 'https://img.bricklink.com/ItemImage/PN/86/61680.png'),
    ('ldd-current-tree.json', 'https://api.github.com/repos/stephan3321/LDD-Newly-Added-Parts/git/trees/development?recursive=1'),
]

def get(entry):
    name, url = entry
    record = {'url': url, 'retrievedUtc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            response = urllib.request.urlopen(req, timeout=30)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            data = response.read(12_000_001)
            if len(data) > 12_000_000:
                raise ValueError('bounded response limit exceeded')
            target = OUT / 'external' / name
            target.write_bytes(data)
            record.update(status=response.status, resolvedUrl=response.url,
                          file=str(target.relative_to(ROOT)), bytes=len(data),
                          sha256=hashlib.sha256(data).hexdigest(),
                          contentType=response.headers.get('Content-Type'))
    except Exception as error:
        record['error'] = str(error)
    return record

def main():
    (OUT / 'external').mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        records = list(executor.map(get, URLS))
    (OUT / 'external-requests.json').write_text(json.dumps(records, indent=2) + '\n')
    for record in records:
        print(record['url'], record.get('status'), record.get('bytes'), record.get('error', ''))

if __name__ == '__main__':
    main()
