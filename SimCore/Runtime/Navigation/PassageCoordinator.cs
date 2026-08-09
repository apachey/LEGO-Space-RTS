using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
public enum PassageMotionState : byte { None=0, Waiting=1, Entering=2, Clearing=3, Moving=4, Recovery=5 }

public readonly struct PassageDiagnostic
{
    public readonly int PassageId;
    public readonly sbyte OwnerDirection;
    public readonly int Occupancy;
    public readonly int WaitingNegative;
    public readonly int WaitingPositive;
    public readonly int Priority;
    public readonly bool EntryPermitted;
    public readonly bool LocalReservationPermitted;
    public readonly PassageMotionState State;
    public readonly int StateTicks;
    public PassageDiagnostic(int passageId,sbyte ownerDirection,int occupancy,int waitingNegative,int waitingPositive,int priority,
        bool entryPermitted,bool localReservationPermitted,PassageMotionState state,int stateTicks)
    {
        PassageId=passageId;OwnerDirection=ownerDirection;Occupancy=occupancy;WaitingNegative=waitingNegative;WaitingPositive=waitingPositive;
        Priority=priority;EntryPermitted=entryPermitted;LocalReservationPermitted=localReservationPermitted;State=state;StateTicks=stateTicks;
    }
}

internal sealed class PassageCoordinator
{
    private const int MaxPassageWidthNav=40;
    private const int ApproachDistanceNav=40;
    private const int MaxBatchEntrants=8;
    private const int MaxConcurrentEntrants=1;
    private const int StarvationTicks=200;
    private int _topologyVersion=-1;
    private readonly int[] _zoneByCell=new int[MapGrid.NavWidth*MapGrid.NavHeight];
    private readonly byte[] _axisByCell=new byte[MapGrid.NavWidth*MapGrid.NavHeight];
    private readonly bool[] _candidate=new bool[MapGrid.NavWidth*MapGrid.NavHeight];
    private readonly List<PassageZone> _zones=new List<PassageZone>(32);
    private readonly List<PassageIntent> _intents=new List<PassageIntent>(128);
    private readonly Queue<int> _flood=new Queue<int>(512);
    private readonly Dictionary<uint,int> _lastSignature=new Dictionary<uint,int>();
    private readonly Dictionary<uint,int> _stateSince=new Dictionary<uint,int>();

    public void Step(SimulationWorld world)
    {
        if(_topologyVersion!=world.Map.TopologyVersion)Rebuild(world.Map);
        world.PassagePermission.Clear();world.PassageApproachDistance.Clear();world.PassageDiagnostics.Clear();_intents.Clear();
        IReadOnlyList<EntityId> alive=world.Entities.Alive;
        for(int i=0;i<alive.Count;i++)
        {
            EntityId id=alive[i];
            if(!world.Entities.Navigation.TryGet(id,out NavigationAgent nav)||!nav.HasTarget||nav.Layer==MovementLayer.TrueAir||!world.Paths.TryGetValue(id.Value,out NavPath path))
            { ResetPassageState(world,id);continue; }
            if(TryFindIntent(world,id,path,out PassageIntent intent))_intents.Add(intent);else ResetPassageState(world,id);
        }

        for(int z=0;z<_zones.Count;z++)CoordinateZone(world,_zones[z]);
        UpdateStateDurations(world);
    }

    public bool IsConflictCell(NavCell cell)=>_zoneByCell[cell.Y*MapGrid.NavWidth+cell.X]!=0;

    private void CoordinateZone(SimulationWorld world,PassageZone zone)
    {
        int occupancy=0,waitingNegative=0,waitingPositive=0;sbyte occupantDirection=0;bool mixed=false;
        PassageIntent? bestCommitted=null;
        for(int i=0;i<_intents.Count;i++)
        {
            PassageIntent intent=_intents[i];if(intent.ZoneId!=zone.Id)continue;
            if(intent.Inside)
            {
                occupancy++;if(occupantDirection==0)occupantDirection=intent.Direction;else if(occupantDirection!=intent.Direction)mixed=true;
            }
            else
            {
                if(intent.Direction<0)waitingNegative++;else waitingPositive++;
                MovementState state=world.Entities.Movement.Get(intent.Entity).State;
                if((state==MovementState.PassageEntering||state==MovementState.PassageCommittedWaiting)&&(bestCommitted==null||Better(world,intent,bestCommitted.Value)))bestCommitted=intent;
            }
        }

        sbyte ownerDirection=0;
        if(occupancy>0&&!mixed)ownerDirection=occupantDirection;
        else if(occupancy==0&&bestCommitted.HasValue)ownerDirection=bestCommitted.Value.Direction;

        // Every physical occupant clears safely. A prior committed batch persists until its
        // members enter and leave; no new opposite traffic is admitted during that interval.
        if(occupancy>0)
        {
            for(int i=0;i<_intents.Count;i++)
            {
                PassageIntent intent=_intents[i];if(intent.ZoneId!=zone.Id)continue;
                if(intent.Inside)SetPassageState(world,intent,MovementState.PassageClearing,true);
                else
                {
                    MovementState prior=world.Entities.Movement.Get(intent.Entity).State;bool committed=prior==MovementState.PassageEntering||prior==MovementState.PassageCommittedWaiting;
                    bool entering=committed&&!mixed&&intent.Direction==ownerDirection&&EntryRank(world,intent,ownerDirection,true)<MaxConcurrentEntrants;
                    SetPassageState(world,intent,entering?MovementState.PassageEntering:committed?MovementState.PassageCommittedWaiting:MovementState.PassageWaiting,entering);
                }
            }
        }
        else if(bestCommitted.HasValue)
        {
            for(int i=0;i<_intents.Count;i++)
            {
                PassageIntent intent=_intents[i];if(intent.ZoneId!=zone.Id)continue;
                MovementState prior=world.Entities.Movement.Get(intent.Entity).State;bool committed=intent.Direction==ownerDirection&&(prior==MovementState.PassageEntering||prior==MovementState.PassageCommittedWaiting);
                bool entering=committed&&EntryRank(world,intent,ownerDirection,true)<MaxConcurrentEntrants;
                SetPassageState(world,intent,entering?MovementState.PassageEntering:committed?MovementState.PassageCommittedWaiting:MovementState.PassageWaiting,entering);
            }
        }
        else
        {
            PassageIntent? winner=null;
            for(int i=0;i<_intents.Count;i++)
            {
                PassageIntent intent=_intents[i];if(intent.ZoneId!=zone.Id)continue;
                if(winner==null||Better(world,intent,winner.Value))winner=intent;
            }
            if(winner.HasValue)ownerDirection=winner.Value.Direction;
            for(int i=0;i<_intents.Count;i++)
            {
                PassageIntent intent=_intents[i];if(intent.ZoneId!=zone.Id)continue;
                bool member=intent.Direction==ownerDirection&&BatchRank(world,intent,ownerDirection)<MaxBatchEntrants;
                bool permit=member&&EntryRank(world,intent,ownerDirection,false)<MaxConcurrentEntrants;
                SetPassageState(world,intent,permit?MovementState.PassageEntering:member?MovementState.PassageCommittedWaiting:MovementState.PassageWaiting,permit);
            }
        }

        for(int i=0;i<_intents.Count;i++)
        {
            PassageIntent intent=_intents[i];if(intent.ZoneId!=zone.Id)continue;
            Movement movement=world.Entities.Movement.Get(intent.Entity);bool entry=world.PassagePermission[intent.Entity.Value];
            PassageMotionState state=movement.State switch
            {
                MovementState.PassageWaiting=>PassageMotionState.Waiting,MovementState.PassageEntering=>PassageMotionState.Entering,
                MovementState.PassageClearing=>PassageMotionState.Clearing,MovementState.PassageCommittedWaiting=>PassageMotionState.Waiting,
                MovementState.StuckRecovery=>PassageMotionState.Recovery,_=>PassageMotionState.Moving
            };
            int signature=Signature(zone.Id,state);int since=_stateSince.TryGetValue(intent.Entity.Value,out int start)&&_lastSignature.TryGetValue(intent.Entity.Value,out int prior)&&prior==signature?start:world.Tick.Value;
            world.PassageDiagnostics[intent.Entity.Value]=new PassageDiagnostic(zone.Id,ownerDirection,occupancy,waitingNegative,waitingPositive,
                FootprintRules.ReservationPriority(world.Entities.Navigation.Get(intent.Entity).Footprint),entry,world.HasReservationPermit(intent.Entity),state,world.Tick.Value-since+1);
        }
    }

    private static bool Better(SimulationWorld world,PassageIntent candidate,PassageIntent current)
    {
        Movement a=world.Entities.Movement.Get(candidate.Entity),b=world.Entities.Movement.Get(current.Entity);
        bool aStarved=a.StuckTicks>=StarvationTicks,bStarved=b.StuckTicks>=StarvationTicks;
        if(aStarved!=bStarved)return aStarved;
        if(aStarved&&a.StuckTicks!=b.StuckTicks)return a.StuckTicks>b.StuckTicks;
        int priority=FootprintRules.ReservationPriority(world.Entities.Navigation.Get(candidate.Entity).Footprint).CompareTo(FootprintRules.ReservationPriority(world.Entities.Navigation.Get(current.Entity).Footprint));
        if(priority!=0)return priority>0;
        if(a.StuckTicks!=b.StuckTicks)return a.StuckTicks>b.StuckTicks;
        return candidate.Entity.Value<current.Entity.Value;
    }

    private int BatchRank(SimulationWorld world,PassageIntent intent,sbyte direction)
    {
        int rank=0;for(int i=0;i<_intents.Count;i++){PassageIntent other=_intents[i];if(other.ZoneId==intent.ZoneId&&other.Direction==direction&&other.Entity!=intent.Entity&&Better(world,other,intent))rank++;}return rank;
    }

    private int EntryRank(SimulationWorld world,PassageIntent intent,sbyte direction,bool committedOnly)
    {
        int rank=0;
        for(int i=0;i<_intents.Count;i++)
        {
            PassageIntent other=_intents[i];if(other.ZoneId!=intent.ZoneId||other.Direction!=direction||other.Entity==intent.Entity)continue;
            MovementState state=world.Entities.Movement.Get(other.Entity).State;
            if(committedOnly&&state!=MovementState.PassageEntering&&state!=MovementState.PassageCommittedWaiting)continue;
            if(!committedOnly&&BatchRank(world,other,direction)>=MaxBatchEntrants)continue;
            if(HigherEntryPriority(world,other,intent))rank++;
        }
        return rank;
    }

    private static bool HigherEntryPriority(SimulationWorld world,PassageIntent candidate,PassageIntent current)
    {
        bool candidateEntering=world.Entities.Movement.Get(candidate.Entity).State==MovementState.PassageEntering;
        bool currentEntering=world.Entities.Movement.Get(current.Entity).State==MovementState.PassageEntering;
        if(candidateEntering!=currentEntering)return candidateEntering;
        int candidatePriority=FootprintRules.ReservationPriority(world.Entities.Navigation.Get(candidate.Entity).Footprint);
        int currentPriority=FootprintRules.ReservationPriority(world.Entities.Navigation.Get(current.Entity).Footprint);
        if(candidatePriority!=currentPriority)return candidatePriority>currentPriority;
        int candidateWait=world.Entities.Movement.Get(candidate.Entity).StuckTicks,currentWait=world.Entities.Movement.Get(current.Entity).StuckTicks;
        if(candidateWait!=currentWait)return candidateWait>currentWait;
        return candidate.Entity.Value<current.Entity.Value;
    }

    private static void SetPassageState(SimulationWorld world,PassageIntent intent,MovementState state,bool permitted)
    {
        ref Movement movement=ref world.Entities.Movement.Get(intent.Entity);
        if(state==MovementState.PassageEntering&&movement.State!=MovementState.PassageEntering)
        {
            movement.StuckTicks=0;movement.LastPosition=world.Entities.Transform.Get(intent.Entity).Position;
        }
        movement.State=state;world.PassagePermission[intent.Entity.Value]=permitted;world.PassageApproachDistance[intent.Entity.Value]=intent.Distance;
    }

    private void ResetPassageState(SimulationWorld world,EntityId id)
    {
        if(!world.Entities.Movement.Has(id))return;ref Movement movement=ref world.Entities.Movement.Get(id);
        if(movement.State==MovementState.PassageWaiting||movement.State==MovementState.PassageEntering||movement.State==MovementState.PassageClearing||movement.State==MovementState.PassageCommittedWaiting)
        {movement.State=movement.StuckTicks>=20?MovementState.StuckRecovery:MovementState.Moving;movement.StuckTicks=0;movement.LastPosition=world.Entities.Transform.Get(id).Position;}
    }

    private void UpdateStateDurations(SimulationWorld world)
    {
        for(int i=0;i<_intents.Count;i++)
        {
            EntityId id=_intents[i].Entity;if(!world.PassageDiagnostics.TryGetValue(id.Value,out PassageDiagnostic diagnostic))continue;
            int signature=Signature(diagnostic.PassageId,diagnostic.State);
            if(!_lastSignature.TryGetValue(id.Value,out int prior)||prior!=signature){_lastSignature[id.Value]=signature;_stateSince[id.Value]=world.Tick.Value;}
        }
    }

    private static int Signature(int passageId,PassageMotionState state)=>passageId*8+(int)state;

    private bool TryFindIntent(SimulationWorld world,EntityId id,NavPath path,out PassageIntent intent)
    {
        Movement movement=world.Entities.Movement.Get(id);NavigationAgent nav=world.Entities.Navigation.Get(id);NavCell current=MapGrid.BuildToNav(world.Entities.Transform.Get(id).Position);
        int currentZone=_zoneByCell[current.Y*MapGrid.NavWidth+current.X];
        if(currentZone>0)
        {
            PassageZone zone=_zones[currentZone-1];sbyte direction=Direction(zone,current,MapGrid.BuildToNav(nav.Target));
            intent=new PassageIntent(id,currentZone,direction,true,0);return true;
        }
        NavCell from=current;int distance=0;
        for(int p=movement.PathIndex;p<=path.Cells.Count;p++)
        {
            NavCell to=p<path.Cells.Count?path.Cells[p]:MapGrid.BuildToNav(nav.Target);
            if(TryTraceFirstZone(from,to,ref distance,out int zoneId,out NavCell entry))
            {
                if(distance>ApproachDistanceNav)break;PassageZone zone=_zones[zoneId-1];
                intent=new PassageIntent(id,zoneId,Direction(zone,from,to),false,distance);return true;
            }
            from=to;if(distance>ApproachDistanceNav)break;
        }
        intent=default;return false;
    }

    private bool TryTraceFirstZone(NavCell from,NavCell to,ref int distance,out int zoneId,out NavCell entry)
    {
        int x=from.X,y=from.Y,dx=Math.Abs(to.X-x),sx=x<to.X?1:-1,dy=-Math.Abs(to.Y-y),sy=y<to.Y?1:-1,err=dx+dy;
        while(x!=to.X||y!=to.Y)
        {
            int e2=err<<1;if(e2>=dy){err+=dy;x+=sx;}if(e2<=dx){err+=dx;y+=sy;}distance++;
            zoneId=_zoneByCell[y*MapGrid.NavWidth+x];if(zoneId>0){entry=new NavCell((short)x,(short)y);return true;}
            if(distance>ApproachDistanceNav)break;
        }
        zoneId=0;entry=default;return false;
    }

    private static sbyte Direction(PassageZone zone,NavCell from,NavCell to)
    {
        int delta=zone.Axis==1?to.X-from.X:to.Y-from.Y;return(sbyte)(delta<0?-1:1);
    }

    private void Rebuild(MapGrid map)
    {
        Array.Clear(_zoneByCell,0,_zoneByCell.Length);Array.Clear(_axisByCell,0,_axisByCell.Length);Array.Clear(_candidate,0,_candidate.Length);_zones.Clear();
        for(int y=1;y<MapGrid.NavHeight-1;y++)for(int x=1;x<MapGrid.NavWidth-1;x++)
        {
            if(IsBlocked(map,x,y))continue;bool vertical=TryBoundedSpan(map,x,y,0,1,out int verticalWidth);bool horizontal=TryBoundedSpan(map,x,y,1,0,out int horizontalWidth);
            byte axis=0;if(vertical&&(!horizontal||verticalWidth<horizontalWidth))axis=1;else if(horizontal&&(!vertical||horizontalWidth<verticalWidth))axis=2;
            if(axis!=0){int index=y*MapGrid.NavWidth+x;_candidate[index]=true;_axisByCell[index]=axis;}
        }
        int nextId=1;
        for(int index=0;index<_candidate.Length;index++)
        {
            if(!_candidate[index]||_zoneByCell[index]!=0)continue;byte axis=_axisByCell[index];PassageZone zone=new PassageZone(nextId,axis);_flood.Enqueue(index);_zoneByCell[index]=nextId;
            while(_flood.Count>0)
            {
                int cell=_flood.Dequeue(),x=cell%MapGrid.NavWidth,y=cell/MapGrid.NavWidth;zone.Include(x,y);
                AddFlood(x+1,y,axis,nextId);AddFlood(x-1,y,axis,nextId);AddFlood(x,y+1,axis,nextId);AddFlood(x,y-1,axis,nextId);
            }
            _zones.Add(zone);nextId++;
        }
        _topologyVersion=map.TopologyVersion;
    }

    private void AddFlood(int x,int y,byte axis,int id)
    {
        if((uint)x>=MapGrid.NavWidth||(uint)y>=MapGrid.NavHeight)return;int index=y*MapGrid.NavWidth+x;
        if(!_candidate[index]||_axisByCell[index]!=axis||_zoneByCell[index]!=0)return;_zoneByCell[index]=id;_flood.Enqueue(index);
    }

    private static bool TryBoundedSpan(MapGrid map,int x,int y,int dx,int dy,out int width)
    {
        int negative=0,positive=0;bool blockedNegative=false,blockedPositive=false;
        for(int step=0;step<=MaxPassageWidthNav;step++){int nx=x-dx*step,ny=y-dy*step;if(nx<0||ny<0||nx>=MapGrid.NavWidth||ny>=MapGrid.NavHeight||IsBlocked(map,nx,ny)){blockedNegative=true;break;}negative++;}
        for(int step=1;step<=MaxPassageWidthNav;step++){int nx=x+dx*step,ny=y+dy*step;if(nx<0||ny<0||nx>=MapGrid.NavWidth||ny>=MapGrid.NavHeight||IsBlocked(map,nx,ny)){blockedPositive=true;break;}positive++;}
        width=negative+positive;return blockedNegative&&blockedPositive&&width<=MaxPassageWidthNav;
    }

    private static bool IsBlocked(MapGrid map,int x,int y)=>(map.GetFlags(x,y)&MapCellFlags.Impassable)!=0;

    private sealed class PassageZone
    {
        public readonly int Id;public readonly byte Axis;public int MinX=MapGrid.NavWidth,MinY=MapGrid.NavHeight,MaxX,MaxY;
        public PassageZone(int id,byte axis){Id=id;Axis=axis;}public void Include(int x,int y){MinX=Math.Min(MinX,x);MinY=Math.Min(MinY,y);MaxX=Math.Max(MaxX,x);MaxY=Math.Max(MaxY,y);}
    }

    private readonly struct PassageIntent
    {
        public readonly EntityId Entity;public readonly int ZoneId;public readonly sbyte Direction;public readonly bool Inside;public readonly int Distance;
        public PassageIntent(EntityId entity,int zoneId,sbyte direction,bool inside,int distance){Entity=entity;ZoneId=zoneId;Direction=direction;Inside=inside;Distance=distance;}
    }
}
}
