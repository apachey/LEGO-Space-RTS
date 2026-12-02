"""Finite production pose registration for the accepted7311 folded support.

No animation/gameplay controller; immutable source rigid memberships are donors.
"""
import math
from pathlib import Path
from prepare import ROOT,OUT,read,write,sha
from world_rows import frame,row,mv,mm,add

def apply():
    folder=OUT/'7311';s=read(folder/'input.json');world=read(folder/'world-rows.json')
    # Exact source joint1/8 common axle, verified30387 hinge pair. Joint9 is
    # the76385 foot hinge. Positions converted LDD -> LDraw, source unchanged.
    upper=[29.99907936145,18.00043834244,10.04663558081]
    foot=[30.015076225,108.47199289,-32.555171894]
    axis=[.9999998807907104,.0000368750334,.0004538726062]
    length=math.sqrt(sum(x*x for x in axis));axis=[x/length for x in axis]
    angle=-math.pi/4;c=math.cos(angle);sn=math.sin(angle);x,y,z=axis
    cross=[[0,-z,y],[z,0,-x],[-y,x,0]]
    rotation=[[c*(i==j)+(1-c)*axis[i]*axis[j]+sn*cross[i][j] for j in range(3)] for i in range(3)]
    moved_foot=add(upper,mv(rotation,[foot[i]-upper[i] for i in range(3)]))
    leg={str(i) for i in range(36,43)};foot_refs={str(i) for i in range(60,69)}
    for p in s['parts']:
        ref=p['sourcePart'].split(':')[-1]
        if ref not in leg|foot_refs:continue
        original=world[ref][0]['row'];t,r=frame(original)
        if ref in leg:position=add(upper,mv(rotation,[t[i]-upper[i] for i in range(3)]));r=mm(rotation,r)
        else:position=add(moved_foot,[t[i]-foot[i] for i in range(3)])
        p['row']=row(p['row'].split()[1],position,r,p['file'])
    s['productionAssembly']['configuration']={'kind':'accepted medium-height folded support','legSourceRefs':sorted(leg,key=int),'footSourceRefs':sorted(foot_refs,key=int),'upperHingeAxisLdraw':axis,'upperHingeLdraw':upper,'footHingeBeforeLdraw':foot,'footHingeAfterLdraw':moved_foot,'authoredFoldDeltaDegrees':-45,'footCounterRotationDegrees':45,'authority':'Accepted T0837311 Production Design Target: one support folded near lower body; source joint1/8 and9 memberships, pinned30387/76385 connector axes. Angle is authored production resting pose, not a new identity/animation/gameplay decision.','sourceAndReconciliationUnchanged':True}
    s['inputHashes'][str(Path(__file__))]=sha(Path(__file__))
    write(folder/'input.json',s);write(folder/'production-assembly.json',s['productionAssembly'])
if __name__=='__main__':apply()
