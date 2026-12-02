using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
/// <summary>Isolated ORCA-informed feasibility experiment. Fixed point only.
/// ORCA cutoff-circle/cone geometry: RVO2 Agent.cc, Apache-2.0, UNC contributors.
/// Independent bounded feasible-set enumeration; not RVO2's float LP implementation.
/// Infeasibility is reported and original final collision safety still runs.</summary>
public static class LabVelocityConstraints
{
    private readonly struct Plane
    {
        public readonly FixVec2 Normal;public readonly Fix32 Offset;
        public Plane(FixVec2 n,FixVec2 p){Normal=n;Offset=FixVec2.Dot(n,p);}
    }
    private static readonly Fix32 Epsilon=Fix32.FromRaw(16);
    public static void Step(SimulationWorld w)
    {
        Dictionary<uint,FixVec2> requested=new Dictionary<uint,FixVec2>(w.PendingVelocity);
        Dictionary<uint,FixVec2> resolved=new Dictionary<uint,FixVec2>();
        foreach(EntityId id in w.Entities.Alive)
        {
            if(!w.Entities.Transform.TryGet(id,out SimTransform self)||!w.Entities.Navigation.TryGet(id,out NavigationAgent nav)||
                !w.Entities.Movement.TryGet(id,out Movement motion)||nav.Layer==MovementLayer.TrueAir)continue;
            FixVec2 desired=requested.TryGetValue(id.Value,out FixVec2 step)?step/SimClock.TickSeconds:FixVec2.Zero;
            List<EntityId> neighbors=new List<EntityId>();
            w.Spatial.Query(self.Position,8,neighbors);
            neighbors.RemoveAll(other=>other==id||!w.Entities.Transform.Has(other)||!w.Entities.Movement.Has(other)||!w.Entities.Navigation.TryGet(other,out NavigationAgent n)||n.Layer==MovementLayer.TrueAir||FixVec2.Distance(self.Position,w.Entities.Transform.Get(other).Position)>Fix32.FromInt(8));
            neighbors.Sort((a,b)=>{int c=FixVec2.DistanceSquared(self.Position,w.Entities.Transform.Get(a).Position).CompareTo(FixVec2.DistanceSquared(self.Position,w.Entities.Transform.Get(b).Position));return c!=0?c:a.Value.CompareTo(b.Value);});
            if(neighbors.Count>24)neighbors.RemoveRange(24,neighbors.Count-24);
            List<Plane> planes=new List<Plane>(24);FixVec2 preference=desired;
            foreach(EntityId other in neighbors)
            {
                NavigationAgent on=w.Entities.Navigation.Get(other);Movement om=w.Entities.Movement.Get(other);
                FixVec2 p=w.Entities.Transform.Get(other).Position-self.Position;
                FixVec2 otherDesired=requested.TryGetValue(other.Value,out FixVec2 od)?od/SimClock.TickSeconds:FixVec2.Zero;
                bool friendly=w.Entities.Ownership.Get(id).PlayerSlot==w.Entities.Ownership.Get(other).PlayerSlot;
                Fix32 nominal=FootprintRules.CollisionRadiusBuild(nav.Footprint)+FootprintRules.CollisionRadiusBuild(on.Footprint);
                if(!friendly&&!EntityVisibility.IsVisible(w,w.Entities.Ownership.Get(id).PlayerSlot,other)&&p.Length()>nominal+motion.MaxSpeed*SimClock.TickSeconds)continue;
                int priority=friendly?FootprintRules.MovementPriority(nav.Footprint).CompareTo(FootprintRules.MovementPriority(on.Footprint)):0;
                Fix32 share;
                if(priority!=0)share=priority>0?Fix32.Zero:Fix32.One;
                else if(desired.Equals(FixVec2.Zero)!=otherDesired.Equals(FixVec2.Zero))share=desired.Equals(FixVec2.Zero)?Fix32.Zero:Fix32.One;
                else if(desired.Equals(FixVec2.Zero))share=id.Value<other.Value?Fix32.Zero:Fix32.One;
                else share=Fix32.Half;
                // Exact symmetry gets a deterministic right-hand preference,
                // bounded to 1/16 speed and only for opposed approaching movers.
                if(!desired.Equals(FixVec2.Zero)&&!otherDesired.Equals(FixVec2.Zero)&&FixVec2.Dot(desired,otherDesired)<Fix32.Zero&&FixVec2.Dot(p,desired-otherDesired)>Fix32.Zero&&p.Length()<nominal+desired.Length()+otherDesired.Length())
                    preference+=LabGeometry.Perp(p.NormalizeSafe())*(desired.Length()*Fix32.FromRatio(1,16));
                FixVec2 relative=motion.CurrentVelocity-om.CurrentVelocity;
                Fix32 distanceSquared=p.LengthSquared(),radiusSquared=nominal*nominal;
                FixVec2 direction,correction;
                if(distanceSquared>radiusSquared)
                {
                    // 1 second / 20 fixed ticks; reciprocal cutoff geometry.
                    FixVec2 cutoff=relative-p;
                    Fix32 cutoffSquared=cutoff.LengthSquared(),dot=FixVec2.Dot(cutoff,p);
                    if(dot<Fix32.Zero&&dot*dot>radiusSquared*cutoffSquared)
                    {
                        Fix32 length=cutoff.Length();FixVec2 normal=length>Epsilon?cutoff/length:LabGeometry.Neg(p.NormalizeSafe());
                        direction=new FixVec2(normal.Y,-normal.X);correction=normal*(nominal-length);
                    }
                    else
                    {
                        Fix32 leg=Fix32.Sqrt(distanceSquared-radiusSquared);
                        if(LabGeometry.Cross(p,cutoff)>Fix32.Zero)
                            direction=new FixVec2(p.X*leg-p.Y*nominal,p.X*nominal+p.Y*leg)/distanceSquared;
                        else direction=LabGeometry.Neg(new FixVec2(p.X*leg+p.Y*nominal,-p.X*nominal+p.Y*leg)/distanceSquared);
                        correction=direction*FixVec2.Dot(relative,direction)-relative;
                    }
                }
                else
                {
                    FixVec2 cutoff=relative-p/SimClock.TickSeconds;Fix32 length=cutoff.Length();
                    FixVec2 normal=length>Epsilon?cutoff/length:((id.Value<other.Value)?FixVec2.FromInts(-1,0):FixVec2.FromInts(1,0));
                    direction=new FixVec2(normal.Y,-normal.X);correction=normal*(nominal/SimClock.TickSeconds-length);
                }
                if(share.Raw>0)planes.Add(new Plane(LabGeometry.Perp(direction),motion.CurrentVelocity+correction*share));
            }
            Fix32 maxSpeed=Fix32.Min(motion.MaxSpeed,motion.CurrentSpeed+motion.Acceleration*SimClock.TickSeconds);
            if(desired.Equals(FixVec2.Zero)&&planes.Count==0){resolved[id.Value]=FixVec2.Zero;continue;}
            FixVec2 best=FixVec2.Zero;bool feasible=false;long bestViolation=long.MaxValue,bestCost=long.MaxValue;
            void Consider(FixVec2 v)
            {
                MovementLabConfig.ConstraintCandidates++;
                if(Fix32.Abs(v.X)>maxSpeed||Fix32.Abs(v.Y)>maxSpeed||v.Length()>maxSpeed+Epsilon)return;
                FixVec2 executable=MovementKinematics.ExecutableStep(motion,v*SimClock.TickSeconds);
                NavCell cell=MapGrid.BuildToNav(self.Position+executable);
                if(!LabGeometry.TerrainSweep(w,id,self.Position,self.Position+executable)||w.Corridors.TryGetValue(id.Value,out RouteCorridor path)&&!path.Contains(cell,motion.PathIndex))return;
                FixVec2 actual=executable/SimClock.TickSeconds;
                long violation=0;
                foreach(Plane plane in planes){int gap=(plane.Offset-FixVec2.Dot(plane.Normal,actual)).Raw-Epsilon.Raw;if(gap>0)violation+=(long)gap*gap;}
                long dx=(long)actual.X.Raw-preference.X.Raw,dy=(long)actual.Y.Raw-preference.Y.Raw;long cost=dx*dx+dy*dy;
                if(violation<bestViolation||violation==bestViolation&&cost<bestCost)
                {bestViolation=violation;bestCost=cost;best=actual;feasible=violation==0;}
            }
            FixVec2 preferred=preference.Length()>maxSpeed?preference.NormalizeSafe()*maxSpeed:preference;
            Consider(preferred);Consider(FixVec2.Zero);
            for(int i=0;i<planes.Count;i++)
            {
                Plane a=planes[i];Fix32 squared=a.Normal.LengthSquared();if(squared<=Epsilon)continue;
                Consider(preferred+a.Normal*((a.Offset-FixVec2.Dot(a.Normal,preferred))/squared));
                FixVec2 center=a.Normal*(a.Offset/squared);Fix32 remaining=maxSpeed*maxSpeed-center.LengthSquared();
                if(remaining>=Fix32.Zero)
                {FixVec2 tangent=LabGeometry.Perp(a.Normal).NormalizeSafe()*Fix32.Sqrt(remaining);Consider(center+tangent);Consider(center-tangent);}
                for(int j=0;j<i;j++)
                {
                    Plane b=planes[j];Fix32 det=LabGeometry.Cross(a.Normal,b.Normal);if(Fix32.Abs(det)<Fix32.FromRatio(1,1024))continue;
                    long xr=((long)(a.Offset*b.Normal.Y-a.Normal.Y*b.Offset).Raw<<16)/det.Raw;
                    long yr=((long)(a.Normal.X*b.Offset-a.Offset*b.Normal.X).Raw<<16)/det.Raw;
                    if(Math.Abs(xr)>maxSpeed.Raw||Math.Abs(yr)>maxSpeed.Raw)continue;
                    Consider(new FixVec2(Fix32.FromRaw((int)xr),Fix32.FromRaw((int)yr)));
                }
            }
            // Bounded static/corridor fallback probes when the ideal convex
            // velocity set is cut by terrain. Infeasible output is never certified.
            for(int angle=0;angle<24;angle++)Consider(LabGeometry.Rotate(preferred,angle));
            if(!feasible)MovementLabConfig.InfeasibleSets++;
            resolved[id.Value]=best*SimClock.TickSeconds;
        }
        foreach(EntityId id in w.Entities.Alive)
        {
            if(!resolved.TryGetValue(id.Value,out FixVec2 selected))continue;
            w.PendingVelocity[id.Value]=selected;
            w.MovementTrace?.Invoke(new MovementDecisionSample("resolved",id,EntityId.None,-1,selected,0));
        }
    }
}
}
