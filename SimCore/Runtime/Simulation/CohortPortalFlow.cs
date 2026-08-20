using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
internal readonly struct CohortPortalPlanKey : IEquatable<CohortPortalPlanKey>
{
    private readonly int _anchorX,_anchorY,_headingX,_headingY,_memberCount,_columns,_topologyVersion;
    private readonly FootprintClass _footprint;

    public CohortPortalPlanKey(FormationIntent intent,int topologyVersion)
    {
        _anchorX=intent.Anchor.X.Raw;_anchorY=intent.Anchor.Y.Raw;_headingX=intent.Heading.X.Raw;_headingY=intent.Heading.Y.Raw;
        _memberCount=intent.MemberCount;_columns=intent.Columns;_footprint=intent.SpacingFootprint;_topologyVersion=topologyVersion;
    }

    public bool Equals(CohortPortalPlanKey other)=>_anchorX==other._anchorX&&_anchorY==other._anchorY&&
        _headingX==other._headingX&&_headingY==other._headingY&&_memberCount==other._memberCount&&_columns==other._columns&&
        _footprint==other._footprint&&_topologyVersion==other._topologyVersion;
    public override bool Equals(object? obj)=>obj is CohortPortalPlanKey other&&Equals(other);
    public override int GetHashCode()
    {
        unchecked
        {
            int hash=_anchorX;hash=hash*397^_anchorY;hash=hash*397^_headingX;hash=hash*397^_headingY;
            hash=hash*397^_memberCount;hash=hash*397^_columns;hash=hash*397^(int)_footprint;return hash*397^_topologyVersion;
        }
    }
}

public readonly struct CohortPortalPlan
{
    public readonly FixVec2 Entry;
    public readonly FixVec2 Exit;
    public readonly FixVec2 Forward;
    public readonly Fix32 ActivationProgress;
    public readonly Fix32 ExitProgress;
    public readonly int LaneCapacity;
    public readonly int AdmissionLimit;
    public bool IsActive=>LaneCapacity>0&&AdmissionLimit>0;

    public CohortPortalPlan(FixVec2 entry,FixVec2 exit,FixVec2 forward,Fix32 activationProgress,Fix32 exitProgress,int laneCapacity,int admissionLimit)
    {
        Entry=entry;Exit=exit;Forward=forward;ActivationProgress=activationProgress;ExitProgress=exitProgress;
        LaneCapacity=laneCapacity;AdmissionLimit=admissionLimit;
    }
}

/// <summary>
/// Finds the first static bottleneck on the cohort's shared largest-footprint route.
/// The result is derived from formation intent and map topology and is safe to rebuild
/// after snapshot restore; it is not a serialized traffic schedule.
/// </summary>
public static class CohortPortalPlanner
{
    private const int MaximumCrossSectionScanNavCells=64;
    private const int PortalRanksInFlight=6;

    public static bool TryBuildPlan(SimulationWorld world,FormationIntent intent,out CohortPortalPlan plan)
    {
        if(world==null)throw new ArgumentNullException(nameof(world));
        if(!intent.IsActive||intent.Columns<=1||intent.Heading.Equals(FixVec2.Zero)){plan=default;return false;}
        CohortPortalPlanKey key=new(intent,world.Map.TopologyVersion);
        if(world.CohortPortalPlans.TryGetValue(key,out plan))return plan.IsActive;

        FixVec2 start=intent.Anchor-intent.Heading;
        start=FormationPlanner.ResolvePassableSlot(world,start,intent.SpacingFootprint);
        FixVec2 goal=FormationPlanner.ResolvePassableSlot(world,intent.Anchor,intent.SpacingFootprint);
        RouteCorridor corridor=new();
        world.Pathfinder.FindCorridor(MapGrid.BuildToNav(start),MapGrid.BuildToNav(goal),intent.SpacingFootprint,corridor);
        if(corridor.Cells.Count<2)
        {
            world.CohortPortalPlans.Add(key,default);plan=default;return false;
        }

        List<NavCell> samples=new(corridor.Cells.Count*16);
        for(int segment=0;segment<corridor.Cells.Count-1;segment++)
            AppendLine(samples,corridor.Cells[segment],corridor.Cells[segment+1],segment!=0);
        int endpointMargin=Math.Max(4,FootprintRules.ClearanceNavCells(intent.SpacingFootprint)*2);
        int runStart=-1,runEnd=-1,minimumCapacity=intent.Columns;
        for(int i=endpointMargin;i<samples.Count-endpointMargin;i++)
        {
            NavCell previous=samples[i-1],next=samples[i+1];
            int capacity=MeasureLaneCapacity(world,samples[i],next.X-previous.X,next.Y-previous.Y,intent.SpacingFootprint,intent.Columns);
            if(capacity<intent.Columns)
            {
                if(runStart<0)runStart=i;
                runEnd=i;if(capacity<minimumCapacity)minimumCapacity=capacity;
            }
            else if(runStart>=0)break;
        }
        if(runStart<0||runEnd<runStart||minimumCapacity>=intent.Columns)
        {
            world.CohortPortalPlans.Add(key,default);plan=default;return false;
        }

        FixVec2 forward=intent.Heading.NormalizeSafe();
        FixVec2 entry=MapGrid.NavCellCenterToBuild(samples[runStart]);
        FixVec2 exit=MapGrid.NavCellCenterToBuild(samples[runEnd]);
        if(FixVec2.Dot(exit-entry,forward).Raw<0){FixVec2 swap=entry;entry=exit;exit=swap;}
        Fix32 spacing=FormationPlanner.GetSlotSpacing(intent.SpacingFootprint);
        Fix32 portalBuffer=spacing*Fix32.FromInt(2);
        Fix32 entryProgress=FixVec2.Dot(entry,forward);
        Fix32 exitProgress=FixVec2.Dot(exit,forward)+portalBuffer;
        int admissionLimit=Math.Min(intent.MemberCount,Math.Max(1,minimumCapacity*PortalRanksInFlight));
        if(intent.MemberCount<=admissionLimit)
        {
            world.CohortPortalPlans.Add(key,default);plan=default;return false;
        }
        plan=new CohortPortalPlan(entry,exit,forward,entryProgress-portalBuffer-spacing*Fix32.FromInt(2),exitProgress,minimumCapacity,admissionLimit);
        world.CohortPortalPlans.Add(key,plan);return true;
    }

    private static int MeasureLaneCapacity(SimulationWorld world,NavCell center,int directionX,int directionY,FootprintClass footprint,int maximumColumns)
    {
        bool horizontal=Math.Abs(directionX)>=Math.Abs(directionY);
        int negative=0,positive=0;
        for(int offset=1;offset<=MaximumCrossSectionScanNavCells;offset++)
        {
            NavCell candidate=horizontal?new NavCell(center.X,checked((short)(center.Y-offset))):new NavCell(checked((short)(center.X-offset)),center.Y);
            if(!world.Pathfinder.IsPassable(candidate,footprint))break;negative++;
        }
        for(int offset=1;offset<=MaximumCrossSectionScanNavCells;offset++)
        {
            NavCell candidate=horizontal?new NavCell(center.X,checked((short)(center.Y+offset))):new NavCell(checked((short)(center.X+offset)),center.Y);
            if(!world.Pathfinder.IsPassable(candidate,footprint))break;positive++;
        }
        long centerSpanRaw=(long)(negative+positive)*Fix32.Half.Raw;
        int spacingRaw=FormationPlanner.GetSlotSpacing(footprint).Raw;
        int capacity=1+(int)(centerSpanRaw/spacingRaw);
        return Math.Max(1,Math.Min(maximumColumns,capacity));
    }

    private static void AppendLine(List<NavCell> output,NavCell start,NavCell goal,bool skipFirst)
    {
        int x=start.X,y=start.Y,dx=Math.Abs(goal.X-x),sx=x<goal.X?1:-1;
        int dy=-Math.Abs(goal.Y-y),sy=y<goal.Y?1:-1,err=dx+dy;
        bool first=true;
        while(true)
        {
            if(!(skipFirst&&first))output.Add(new NavCell(checked((short)x),checked((short)y)));
            first=false;if(x==goal.X&&y==goal.Y)break;
            int e2=err<<1;if(e2>=dy){err+=dy;x+=sx;}if(e2<=dx){err+=dx;y+=sy;}
        }
    }
}

/// <summary>
/// Bounded command-cohort admission at a detected static bottleneck. It does not
/// reserve future cells or arbitrate between unrelated cohorts.
/// </summary>
public sealed class CohortPortalFlowSystem : ISimSystem
{
    private readonly List<EntityId> _members=new(128);
    private readonly List<EntityId> _controlled=new(128);
    private readonly PortalProgressComparer _comparer=new();

    public void Step(SimulationWorld world)
    {
        world.PortalFlowHolds.Clear();
        IReadOnlyList<EntityId> alive=world.Entities.Alive;
        for(int aliveIndex=0;aliveIndex<alive.Count;aliveIndex++)
        {
            EntityId seed=alive[aliveIndex];
            if(!TryGetActiveCohort(world,seed,out Ownership seedOwner,out NavigationAgent seedNav)||
                HasEarlierCohortMember(world,alive,aliveIndex,seedOwner.PlayerSlot,seedNav.Formation.CohortId))continue;
            ProcessCohort(world,alive,seedOwner.PlayerSlot,seedNav.Formation);
        }
    }

    private void ProcessCohort(SimulationWorld world,IReadOnlyList<EntityId> alive,byte playerSlot,FormationIntent intent)
    {
        if(!CohortPortalPlanner.TryBuildPlan(world,intent,out CohortPortalPlan plan))return;
        _members.Clear();_controlled.Clear();Fix32 frontProgress=Fix32.MinValue;
        for(int i=0;i<alive.Count;i++)
        {
            EntityId id=alive[i];
            if(!TryGetActiveCohort(world,id,out Ownership owner,out NavigationAgent nav)||owner.PlayerSlot!=playerSlot||
                nav.Formation.CohortId!=intent.CohortId||!world.Entities.Transform.TryGet(id,out SimTransform transform))continue;
            _members.Add(id);
            Fix32 progress=FixVec2.Dot(transform.Position,plan.Forward);
            if(progress<=plan.ExitProgress)
            {
                _controlled.Add(id);if(progress>frontProgress)frontProgress=progress;
            }
        }
        if(_members.Count<=plan.AdmissionLimit||_controlled.Count<=plan.AdmissionLimit||frontProgress<plan.ActivationProgress)return;
        _comparer.World=world;_comparer.Forward=plan.Forward;_controlled.Sort(_comparer);
        for(int i=plan.AdmissionLimit;i<_controlled.Count;i++)world.PortalFlowHolds.Add(_controlled[i].Value);
    }

    private static bool TryGetActiveCohort(SimulationWorld world,EntityId id,out Ownership owner,out NavigationAgent nav)
    {
        if(world.Entities.Ownership.TryGet(id,out owner)&&world.Entities.Navigation.TryGet(id,out nav)&&nav.HasTarget&&nav.Formation.IsActive&&
            nav.Layer!=MovementLayer.TrueAir&&world.Entities.Transform.Has(id))return true;
        owner=default;nav=default;return false;
    }

    private static bool HasEarlierCohortMember(SimulationWorld world,IReadOnlyList<EntityId> alive,int beforeIndex,byte playerSlot,uint cohortId)
    {
        for(int i=0;i<beforeIndex;i++)
        {
            EntityId id=alive[i];
            if(TryGetActiveCohort(world,id,out Ownership owner,out NavigationAgent nav)&&owner.PlayerSlot==playerSlot&&nav.Formation.CohortId==cohortId)return true;
        }
        return false;
    }

    private sealed class PortalProgressComparer : IComparer<EntityId>
    {
        public SimulationWorld? World;
        public FixVec2 Forward;
        public int Compare(EntityId a,EntityId b)
        {
            SimulationWorld world=World??throw new InvalidOperationException("Portal progress comparer is not bound.");
            Fix32 aProgress=FixVec2.Dot(world.Entities.Transform.Get(a).Position,Forward);
            Fix32 bProgress=FixVec2.Dot(world.Entities.Transform.Get(b).Position,Forward);
            int c=bProgress.Raw.CompareTo(aProgress.Raw);if(c!=0)return c;
            NavigationAgent aNav=world.Entities.Navigation.Get(a),bNav=world.Entities.Navigation.Get(b);
            c=FootprintRules.MovementPriority(bNav.Footprint).CompareTo(FootprintRules.MovementPriority(aNav.Footprint));
            return c!=0?c:a.Value.CompareTo(b.Value);
        }
    }
}
}
