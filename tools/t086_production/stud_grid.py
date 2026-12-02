"""Bounded native rectangular clutch-lattice diagnostic, not a joint solver.

Phases come from native mould stud/socket rows. Only ordinary upright custom
parts on this batch's common half-integer base grid are checked. Exact donor
modules and articulated/nonrectangular interfaces retain their separate proof.
"""
import math

PHASE={k:(.5,.5) for k in ['3001','3003','3020','3022','3031','3032','3034','3035','3036',
    '3068b','3941','4032a','4151b','3865','3811','30134','58827','6143','3403','3404','48092']}
PHASE.update({k:(.5,0) for k in ['3004','3008','3009','6111','3703','4162','6636','2431',
    '2412b','3069b','2362b','3937','3938','3039','30585a']})
PHASE.update({k:(0,0) for k in ['3005','4286','30385']})


def inspect(rows):
    checked=0;failures=[]
    for i,p in enumerate(rows):
        if p['constructionEvidence']['kind']=='INSTRUCTION_EXACT_ASSEMBLY' or p['mould'] not in PHASE:continue
        if 'basis' in p:
            r=p['basis']
            if abs(r[2][2]-1)>.0001 or abs(r[2][0])+abs(r[2][1])>.0001:continue
        else:
            if any(abs(v)>.00001 for v in p['rotation'][:2]):continue
            angle=math.radians(p['rotation'][2]);r=[[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]]
        u=PHASE[p['mould']];xy=[p['position'][k]+sum(r[k][j]*u[j] for j in range(2)) for k in range(2)]
        checked+=1
        if any(abs((v-.5)-round(v-.5))>.0001 for v in xy):
            failures.append(dict(index=i,mould=p['mould'],semantic=p['semantic'],position=p['position'],clutchLatticePoint=xy))
    return dict(checkedOrdinaryUprightParts=checked,failures=failures,
        scope='Common half-integer native stud lattice; donor modules, articulated panels and axle/bearing bores require separate native-interface evidence.')
