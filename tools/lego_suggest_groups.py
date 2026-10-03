#!/usr/bin/env python3
"""Suggest a safe one-file LXF component map; never infer game buildings."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from lego_prepare import read_lxf


def suggest(path):
    source,_=read_lxf(path)
    components=source['connected_candidates']
    owner={pid:i for i,parts in enumerate(components) for pid in parts}
    crossing=[]
    for group in source['authored_groups']:
        refs=sorted({owner[pid] for pid in group['members']})
        if len(refs)>1:crossing.append({'authored_group':group['id'],
                                       'component_refs':['component:'+str(i) for i in refs],
                                       'reason':'authored group spans disconnected Rigid/Joint components; designer decides whether these are one model'})
    groups=[]
    for i,parts in enumerate(components):
        groups.append({'id':f'source-component-{i:02d}','name':f'Цифровий компонент {i:02d}',
                       'component_refs':[f'component:{i}'],'relationship':'unknown',
                       'status':'REVIEW_REQUIRED' if crossing or len(components)>1 else 'SOURCE_COMPONENT_ONLY',
                       'evidence':f'{len(parts)} source Part; one Rigid/Joint connected component. Semantic independence and game role are not inferred.'})
    exceptions=crossing+[{'component_ref':f'component:{i}',
                          'reason':'singleton source Part; accessory or detached module requires review'}
                         for i,parts in enumerate(components) if len(parts)==1]
    return {'title':Path(path).stem+' · source component candidates',
            'intro':'Automatically partitioned by authored LXF Rigid/Joint evidence. Edit review_groups in this SHA-pinned file before semantic use.',
            'source_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            'review_groups':groups,'classification_exceptions':exceptions,
            'production_status':'REVIEW_REQUIRED'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():raise ValueError('existing override is preserved; choose another output path')
    result=suggest(args.source)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'components':len(result['review_groups']),
                      'exceptions':len(result['classification_exceptions']),
                      'output':str(args.output)},ensure_ascii=False))


if __name__=='__main__':main()
