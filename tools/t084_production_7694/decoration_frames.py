"""Physical decoration frames for7694; independent of assembly/world transforms."""
import math

def roof_y(z):
    knots=[(-100,20),(-80,12),(-60,6),(-40,2),(-20,0),(20,0)]
    for (a,y),(b,w) in zip(knots,knots[1:]):
        if a<=z<=b:return y+(w-y)*(z-a)/(b-a)
    return 20 if z<-100 else 0

def uv(region,v):
    x,y,z=v
    if region=='disc':return ((x+30)/60,1-(z+30)/60)
    if region=='bar':return ((x+60)/120,1-(z+10)/20)
    if region=='tube':
        theta=math.atan2((z-40)/40,-y/30)
        return (.5+theta/(math.pi/3),1-(x-8)/40)
    if region=='canopy':
        dz=z-2.325;longitude=math.atan2(x,-dz)
        latitude=math.atan2(y+70,math.hypot(x,dz))
        return (.5+longitude*60/28,(latitude+math.pi/2)/(math.pi/2))
    outward=x if region=='left' else -x
    distance=outward+10 if outward<=10 else 20+math.hypot(outward-10,y-roof_y(z))
    u=distance/(20+20*math.sqrt(2))
    return (1-u if region=='left' else u,1-(z+100)/120)

def eligible(region,v,n):
    x,y,z=v
    if region=='disc':return abs(y-3)<.0001 and n[1]<-.9
    if region=='bar':return abs(y)<.0001 and n[1]<-.9
    if region=='tube':
        # Outer30x40 elliptical tube, never inner wall/bracket faces.
        return y<-24 and n[1]<-.3 and (y/30)**2+((z-40)/40)**2>.9
    if region=='canopy':
        radial=[x,y+70,z-2.325]
        return y<=-70 and z<2.325 and math.sqrt(sum(q*q for q in radial))>58 and sum(a*b for a,b in zip(n,radial))>45
    outward=x if region=='left' else -x
    # Full roof and outer ramp. Never studs, underside or opposite ramp.
    return n[1]<-.05 and y>=-.0001 and -100.001<z<20.001 and outward>=-10.001
