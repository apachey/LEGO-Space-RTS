using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
public enum MovementLabMode { Baseline, A, B }
public static class MovementLabConfig
{
    // Immutable for a run; the harness records this algorithm/config beside
    // the ordinary replay. No per-agent side state or normal-game reference.
    public static MovementLabMode Mode = Enum.TryParse(Environment.GetEnvironmentVariable("T075_LAB_MODE"), out MovementLabMode value) ? value : MovementLabMode.Baseline;
    public static long InfeasibleSets, ConstraintCandidates, GoalChanges;
    public static void ResetCounters() { InfeasibleSets = ConstraintCandidates = GoalChanges = 0; }
}
public static class LabGeometry
{
    public static readonly int[] Cos = {65536,63303,56756,46341,32768,16962,0,-16962,-32768,-46341,-56756,-63303,-65536,-63303,-56756,-46341,-32768,-16962,0,16962,32768,46341,56756,63303};
    public static readonly int[] Sin = {0,16962,32768,46341,56756,63303,65536,63303,56756,46341,32768,16962,0,-16962,-32768,-46341,-56756,-63303,-65536,-63303,-56756,-46341,-32768,-16962};
    public static FixVec2 Rotate(FixVec2 v, int index) => new FixVec2(
        Fix32.FromRaw((int)(((long)v.X.Raw*Cos[index]-(long)v.Y.Raw*Sin[index])>>16)),
        Fix32.FromRaw((int)(((long)v.X.Raw*Sin[index]+(long)v.Y.Raw*Cos[index])>>16)));
    public static Fix32 Cross(FixVec2 a, FixVec2 b) => Fix32.FromRaw(checked((int)(((long)a.X.Raw*b.Y.Raw-(long)a.Y.Raw*b.X.Raw)>>16)));
    public static FixVec2 Neg(FixVec2 v) => new FixVec2(-v.X,-v.Y);
    public static FixVec2 Perp(FixVec2 v) => new FixVec2(-v.Y,v.X);
    public static Fix32 SegmentDistance(FixVec2 start, FixVec2 end, FixVec2 point)
    {
        FixVec2 d=end-start;Fix32 square=d.LengthSquared();
        Fix32 t=square.Raw>0?Fix32.Clamp(FixVec2.Dot(point-start,d)/square,Fix32.Zero,Fix32.One):Fix32.Zero;
        return FixVec2.Distance(start+d*t,point);
    }
    public static bool TerrainSweep(SimulationWorld world, EntityId id, FixVec2 start, FixVec2 end)
    {
        NavigationAgent nav=world.Entities.Navigation.Get(id);
        if(nav.Layer==MovementLayer.TrueAir)return true;
        int steps=Math.Max(1,(FixVec2.Distance(start,end)*Fix32.FromInt(8)).CeilToInt());
        for(int i=0;i<=steps;i++)
        {
            NavCell cell=MapGrid.BuildToNav(start+(end-start)*Fix32.FromRatio(i,steps));
            if(!world.Pathfinder.IsPassable(cell,nav.Footprint))return false;
        }
        return true;
    }
}
public static class LabArrival
{
    private static readonly Fix32 Margin=Fix32.FromRatio(1,64);
    public static bool IsPointMove(SimulationWorld w,EntityId id)
    {
        if(MovementLabConfig.Mode==MovementLabMode.Baseline||!w.Entities.Transform.Has(id)||!w.Entities.Navigation.TryGet(id,out NavigationAgent n)||!n.HasTarget||
           !w.Entities.Movement.TryGet(id,out Movement m)||m.State==MovementState.Holding)return false;
        if(n.Formation.IsActive&&n.Formation.Columns!=n.Formation.MemberCount)return false;
        if(w.Entities.Targeting.TryGet(id,out Targeting t)&&(t.HasCombatMove||t.CurrentTarget!=EntityId.None))return false;
        if(w.Entities.Worker.TryGet(id,out Worker worker)&&(worker.TaskState==WorkerTaskState.MovingToResource||worker.TaskState==WorkerTaskState.ReturningToReceiver||worker.TaskState==WorkerTaskState.Mining))return false;
        if(w.Entities.Builder.TryGet(id,out Builder builder)&&builder.JobState!=BuilderJobState.Idle)return false;
        if(w.Entities.Transport.TryGet(id,out Transport transport)&&transport.JobState!=TransportJobState.Idle)return false;
        return true;
    }
    private static bool Known(SimulationWorld w,EntityId self,EntityId other)
    {
        if(!w.Entities.Ownership.TryGet(self,out Ownership a)||!w.Entities.Ownership.TryGet(other,out Ownership b))return false;
        return a.PlayerSlot==b.PlayerSlot||EntityVisibility.IsVisible(w,a.PlayerSlot,other);
    }
    public static bool HasNominalClearance(SimulationWorld w,EntityId self,FixVec2 p)
    {
        NavigationAgent nav=w.Entities.Navigation.Get(self);
        if(nav.Layer==MovementLayer.TrueAir)return true;
        foreach(EntityId other in w.Entities.Alive)
        {
            if(other==self||!w.Entities.Transform.TryGet(other,out SimTransform t)||!w.Entities.Navigation.TryGet(other,out NavigationAgent n)||n.Layer==MovementLayer.TrueAir||!Known(w,self,other))continue;
            Fix32 radius=FootprintRules.CollisionRadiusBuild(nav.Footprint)+FootprintRules.CollisionRadiusBuild(n.Footprint);
            if(FixVec2.Distance(p,t.Position).Raw<radius.Raw-3)return false;
        }
        return w.Pathfinder.IsPassable(MapGrid.BuildToNav(p),nav.Footprint);
    }
    public static void Step(SimulationWorld w)
    {
        foreach(EntityId id in w.Entities.Alive)
        {
            if(!IsPointMove(w,id))continue;
            ref NavigationAgent nav=ref w.Entities.Navigation.Get(id);
            FixVec2 start=w.Entities.Transform.Get(id).Position;
            FixVec2 anchor=nav.Formation.IsActive?nav.Formation.Anchor:nav.Target;
            Fix32 selfRadius=FootprintRules.CollisionRadiusBuild(nav.Footprint);
            Fix32 region=(selfRadius+FootprintRules.CollisionRadiusBuild(FootprintClass.Huge))*Fix32.FromInt(2);
            if(FixVec2.Distance(start,anchor)>region)continue;
            List<EntityId> occupied=new List<EntityId>();
            foreach(EntityId other in w.Entities.Alive)
            {
                if(other==id||!w.Entities.Transform.TryGet(other,out SimTransform t)||!w.Entities.Navigation.TryGet(other,out NavigationAgent n)||n.Layer==MovementLayer.TrueAir||n.HasTarget||!Known(w,id,other))continue;
                if(FixVec2.Distance(t.Position,anchor)<=region+selfRadius)occupied.Add(other);
            }
            bool Clear(FixVec2 p)
            {
                if(FixVec2.Distance(p,anchor)>region||!LabGeometry.TerrainSweep(w,id,start,p))return false;
                foreach(EntityId other in occupied)
                {
                    FixVec2 center=w.Entities.Transform.Get(other).Position;
                    Fix32 radius=selfRadius+FootprintRules.CollisionRadiusBuild(w.Entities.Navigation.Get(other).Footprint);
                    Fix32 oldDistance=FixVec2.Distance(start,center);
                    if(FixVec2.Distance(p,center)<radius+Margin)return false;
                    Fix32 permitted=Fix32.Min(oldDistance,radius);
                    if(LabGeometry.SegmentDistance(start,p,center).Raw<permitted.Raw-4)return false;
                }
                return true;
            }
            bool found=false;FixVec2 best=start;int band=int.MaxValue;Fix32 travel=Fix32.MaxValue;
            void Consider(FixVec2 p)
            {
                int b=(FixVec2.Distance(p,anchor).Raw+512)/1024;
                Fix32 length=FixVec2.Distance(start,p);
                if(found&&(b>band||b==band&&length>=travel)||!Clear(p))return;
                found=true;best=p;band=b;travel=length;
            }
            Consider(anchor);Consider(start);
            foreach(EntityId other in occupied)
            {
                FixVec2 center=w.Entities.Transform.Get(other).Position;
                Fix32 radius=selfRadius+FootprintRules.CollisionRadiusBuild(w.Entities.Navigation.Get(other).Footprint)+Margin+Fix32.FromRaw(16);
                FixVec2 direction=(start-center).NormalizeSafe();if(direction.Equals(FixVec2.Zero))direction=FixVec2.FromInts(1,0);
                for(int angle=0;angle<24;angle++)Consider(center+LabGeometry.Rotate(direction,angle)*radius);
            }
            if(!found)continue;
            // Keep a still accessible goal within one distance band. Occupancy
            // changes can invalidate it; progress alone does not churn it.
            if(nav.Formation.IsActive&&Clear(nav.Target)&&FixVec2.Distance(nav.Target,anchor).Raw<=band*1024+1024)best=nav.Target;
            if(nav.Formation.IsActive)
            {
                if(!nav.Target.Equals(best))
                {
                    nav.Target=best;nav.PathDirty=true;nav.RequestAge=Math.Max(20,nav.RequestAge);
                    w.Entities.Movement.Get(id).PathIndex=0;
                    FormationIntent intent=nav.Formation;intent.LastReflowTick=w.Tick.Value;nav.Formation=intent;
                    w.FormationReflowDiagnostics++;MovementLabConfig.GoalChanges++;
                }
            }
            else w.FormationArrivalTargets[id.Value]=best;
        }
    }
}
}
