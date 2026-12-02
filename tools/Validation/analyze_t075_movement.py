"""Counts physical symptoms from the actual client's authoritative trace."""
import argparse
import collections
import json
from pathlib import Path

def main():
    parser=argparse.ArgumentParser();parser.add_argument('directory',type=Path);args=parser.parse_args()
    groups=collections.defaultdict(list);cancels=collections.Counter()
    for line in (args.directory/'movement.jsonl').read_text().splitlines():
        row=json.loads(line)
        if 'pos' in row:groups[(row['stage'],row['id'])].append(row)
        if row.get('decision')=='safety-cancel':cancels[(row['stage'],row['id'])]+=1
    output=[]
    for (stage,entity),rows in sorted(groups.items()):
        last=(0,0);reversals=stopped=longest=run=peak=0
        for row in rows:
            v=tuple(row['velocity'][axis] for axis in ('x','y'))
            reverse=v[0]*last[0]+v[1]*last[1]<0
            reversals+=reverse;run=run+1 if reverse else 0;longest=max(longest,run)
            stopped+=bool(row['HasTarget'] and v==(0,0));last=v;peak=max(peak,row['StuckTicks'])
        output.append(dict(stage=stage,entity=entity,samples=len(rows),reversals=reversals,
            longestConsecutiveReversals=longest,zeroVelocityWithTargetTicks=stopped,
            peakStuckTicks=peak,safetyCancels=cancels[(stage,entity)],hasTargetAtEnd=rows[-1]['HasTarget']))
    (args.directory/'metrics.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output))
if __name__=='__main__': main()
