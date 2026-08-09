using System;
using System.Collections.Generic;
using LegoSpaceRTS.SimCore;
using NUnit.Framework;

public class ReservationYieldTests
{
    [Test]
    public void PassageBatchOwnershipPersistsUntilPriorFlowClears()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId[] west={Spawn(world,FootprintClass.Small,36,76),Spawn(world,FootprintClass.Tiny,36,80),Spawn(world,FootprintClass.Medium,36,84)};
        EntityId[] east={Spawn(world,FootprintClass.Small,70,76),Spawn(world,FootprintClass.Tiny,70,80),Spawn(world,FootprintClass.Medium,70,84)};
        for(int i=0;i<3;i++){Move(world,(uint)(i+1),west[i],74,76+i*4);Move(world,(uint)(i+4),east[i],32,76+i*4);}
        EntityId[] all=Combine(west,east);SimulationRunner runner=new(world);sbyte priorOwner=0;int priorOccupancy=0,ownerChanges=0;
        for(int tick=0;tick<2000&&(tick==0||!AllComplete(world,all));tick++)
        {
            runner.StepOneTick();
            if(TryPassageSample(world,all,out PassageDiagnostic sample)&&sample.OwnerDirection!=0)
            {
                if(priorOwner!=0&&sample.OwnerDirection!=priorOwner){Assert.That(sample.Occupancy,Is.Zero,$"Passage ownership changed at tick {world.Tick.Value} while the prior direction still occupied the zone.");ownerChanges++;}
                priorOwner=sample.OwnerDirection;priorOccupancy=sample.Occupancy;
            }
        }
        Assert.That(AllComplete(world,all),Is.True,$"Persistent batch scenario did not complete: {DescribeActive(world,all)}");Assert.That(ownerChanges,Is.GreaterThanOrEqualTo(1));Assert.That(world.DeadlockDiagnostics,Is.Zero);
    }

    [Test]
    public void ExistingLightOccupantClearsBeforeHeavyCommitmentAndOppositeFlowResumes()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId occupant=Spawn(world,FootprintClass.Tiny,54,80),heavy=Spawn(world,FootprintClass.Huge,34,80),opposite=Spawn(world,FootprintClass.Small,72,83);
        Move(world,1,occupant,36,80);Move(world,2,heavy,72,80);Move(world,3,opposite,34,83);
        SimulationRunner runner=new(world);bool occupantClearing=false,heavyWaited=false,heavyEntered=false,oppositeEventuallyEntered=false;
        for(int tick=0;tick<1400&&(tick==0||!AllComplete(world,new[]{occupant,heavy,opposite}));tick++)
        {
            runner.StepOneTick();
            occupantClearing|=world.Entities.Movement.Get(occupant).State==MovementState.PassageClearing;
            heavyWaited|=world.Entities.Movement.Get(heavy).State==MovementState.PassageWaiting;
            heavyEntered|=world.Entities.Movement.Get(heavy).State==MovementState.PassageEntering||world.Entities.Movement.Get(heavy).State==MovementState.PassageClearing;
            if(heavyEntered)oppositeEventuallyEntered|=world.Entities.Movement.Get(opposite).State==MovementState.PassageEntering||world.Entities.Movement.Get(opposite).State==MovementState.PassageClearing;
        }
        Assert.That(occupantClearing,Is.True);Assert.That(heavyWaited,Is.True);Assert.That(heavyEntered,Is.True);Assert.That(oppositeEventuallyEntered,Is.True);
        Assert.That(AllComplete(world,new[]{occupant,heavy,opposite}),Is.True);Assert.That(world.DeadlockDiagnostics,Is.Zero);
    }

    [Test]
    public void SequentialPassageContentionEpisodesRemainBounded()
    {
        SimulationWorld world=CreateCorridorWorld();EntityId a=Spawn(world,FootprintClass.Large,34,78),b=Spawn(world,FootprintClass.Small,72,82);
        Move(world,1,a,72,78);Move(world,2,b,34,82);SimulationRunner runner=new(world);
        for(int i=0;i<900&&(i==0||!AllComplete(world,new[]{a,b}));i++)runner.StepOneTick();Assert.That(AllComplete(world,new[]{a,b}),Is.True);
        int secondTick=world.Tick.Value+1;
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(secondTick),0,3,SimCommandType.Move,new[]{a},FixVec2.FromInts(34,78)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(secondTick),0,4,SimCommandType.Move,new[]{b},FixVec2.FromInts(72,82)));
        bool secondEpisodeObserved=false;
        for(int i=0;i<900&&(i==0||!AllComplete(world,new[]{a,b}));i++)
        {
            runner.StepOneTick();secondEpisodeObserved|=world.Entities.Movement.Get(a).State==MovementState.PassageEntering||world.Entities.Movement.Get(b).State==MovementState.PassageEntering;
        }
        Assert.That(secondEpisodeObserved,Is.True);Assert.That(AllComplete(world,new[]{a,b}),Is.True);Assert.That(world.DeadlockDiagnostics,Is.Zero);
    }

    [Test]
    public void MixedTenMoverPassageContentionCompletesWithoutFalseProgress()
    {
        SimulationWorld world=CreateCorridorWorld();List<EntityId> west=new(),east=new();FootprintClass[] footprints={FootprintClass.Tiny,FootprintClass.Small,FootprintClass.Medium,FootprintClass.Large,FootprintClass.Huge};uint sequence=1;
        for(int i=0;i<5;i++)
        {
            int row=i%5,column=i/5,y=68+row*4;int westX=46-column*4,eastX=60+column*4;EntityId w=Spawn(world,footprints[row],westX,y),e=Spawn(world,footprints[row],eastX,y);west.Add(w);east.Add(e);
            Move(world,sequence++,w,eastX+8,y);Move(world,sequence++,e,westX-8,y);
        }
        EntityId[] all=Combine(west.ToArray(),east.ToArray());SimulationRunner runner=new(world);bool[] active=new bool[all.Length];Array.Fill(active,true);MovementState[] priorStates=new MovementState[all.Length];List<string> timeline=new();sbyte priorOwner=0;
        for(int tick=0;tick<3000&&(tick==0||!AllComplete(world,all));tick++)
        {
            runner.StepOneTick();
            if(TryPassageSample(world,all,out PassageDiagnostic sample)&&sample.OwnerDirection!=priorOwner){timeline.Add($"t{world.Tick.Value}:owner={sample.OwnerDirection}:occupancy={sample.Occupancy}:wait={sample.WaitingNegative}/{sample.WaitingPositive}");priorOwner=sample.OwnerDirection;}
            for(int i=0;i<all.Length;i++)
            {
                EntityId id=all[i];MovementState state=world.Entities.Movement.Get(id).State;
                if((id.Value==8||id.Value==10)&&state!=priorStates[i]&&timeline.Count<200)timeline.Add($"t{world.Tick.Value}:{id}={state}{(state==MovementState.StuckRecovery?$":near={DescribeNearby(world,id,all)}":string.Empty)}");priorStates[i]=state;
                if(active[i]&&!world.Entities.Navigation.Get(id).HasTarget){active[i]=false;timeline.Add($"t{world.Tick.Value}:complete={id}");}
                bool claimsProgress=state==MovementState.Moving||state==MovementState.PassageEntering||state==MovementState.PassageClearing;
                PassageDiagnostic details=world.TryGetPassageDiagnostic(id,out PassageDiagnostic found)?found:default;
                if(claimsProgress)Assert.That(world.Entities.Movement.Get(id).StuckTicks,Is.LessThan(100),$"{id} masqueraded as progress for five seconds at tick {world.Tick.Value}; state={state}, passage={details.PassageId}, owner={details.OwnerDirection}, entry={details.EntryPermitted}, reservation={world.HasReservationPermit(id)}, nearby={DescribeNearby(world,id,all)}.");
                if(state==MovementState.PassageWaiting||state==MovementState.PassageCommittedWaiting)Assert.That(world.TryGetPassageDiagnostic(id,out PassageDiagnostic diagnostic)&&!diagnostic.EntryPermitted,Is.True,"Waiting entity lost its explicit safety/arbitration state.");
            }
        }
        Assert.That(AllComplete(world,all),Is.True,$"Medium-scale mixed passage traffic did not complete: {DescribeActive(world,all)}; timeline={string.Join(",",timeline)}");Assert.That(world.DeadlockDiagnostics,Is.Zero);
    }

    [Test]
    public void PassageOwnershipTimelineAndFinalHashRepeatExactly()
    {
        SimulationWorld a=CreateMediumRepeatScenario(),b=CreateMediumRepeatScenario();SimulationRunner ra=new(a),rb=new(b);EntityId[] aIds=ScenarioFactory.OwnedIds(a,0),bIds=ScenarioFactory.OwnedIds(b,0);
        for(int tick=0;tick<1200;tick++)
        {
            ra.StepOneTick();rb.StepOneTick();Assert.That(StateHasher.Hash(a),Is.EqualTo(StateHasher.Hash(b)),$"State diverged at tick {tick+1}.");
            for(int i=0;i<aIds.Length;i++)
            {
                bool ad=a.TryGetPassageDiagnostic(aIds[i],out PassageDiagnostic da),bd=b.TryGetPassageDiagnostic(bIds[i],out PassageDiagnostic db);Assert.That(ad,Is.EqualTo(bd));
                if(ad){Assert.That(da.PassageId,Is.EqualTo(db.PassageId));Assert.That(da.OwnerDirection,Is.EqualTo(db.OwnerDirection));Assert.That(da.State,Is.EqualTo(db.State));Assert.That(da.StateTicks,Is.EqualTo(db.StateTicks));}
            }
        }
    }

    [Test]
    public void EqualPriorityHeadOnMoversExchangeWithoutDeadlock()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId a=Spawn(world,FootprintClass.Tiny,40,80),b=Spawn(world,FootprintClass.Tiny,62,80);
        Move(world,1,a,62,80); Move(world,2,b,40,80);

        RunUntilComplete(world,new[]{a,b},700);

        Assert.That(world.DeadlockDiagnostics,Is.Zero);
        Assert.That(FixVec2.Distance(world.Entities.Transform.Get(a).Position,FixVec2.FromInts(62,80)).Raw,Is.LessThanOrEqualTo(Fix32.One.Raw));
        Assert.That(FixVec2.Distance(world.Entities.Transform.Get(b).Position,FixVec2.FromInts(40,80)).Raw,Is.LessThanOrEqualTo(Fix32.One.Raw));
    }

    [Test]
    public void OpposingGroupsShareConstrainedCorridor()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId[] west={Spawn(world,FootprintClass.Tiny,38,77),Spawn(world,FootprintClass.Small,38,80),Spawn(world,FootprintClass.Tiny,38,83)};
        EntityId[] east={Spawn(world,FootprintClass.Tiny,68,77),Spawn(world,FootprintClass.Small,68,80),Spawn(world,FootprintClass.Tiny,68,83)};
        for(int i=0;i<west.Length;i++){Move(world,(uint)(i+1),west[i],72,77+i*3);Move(world,(uint)(i+4),east[i],34,77+i*3);}

        EntityId[] traffic=Combine(west,east);SimulationRunner runner=new(world);MovementState prior=MovementState.Idle;List<string> timeline=new();
        for(int tick=0;tick<2000&&(tick==0||!AllComplete(world,traffic));tick++)
        {
            runner.StepOneTick();MovementState state=world.Entities.Movement.Get(west[0]).State;
            if(state!=prior&&timeline.Count<100){SimTransform transform=world.Entities.Transform.Get(west[0]);PassageDiagnostic diagnostic=world.TryGetPassageDiagnostic(west[0],out PassageDiagnostic found)?found:default;timeline.Add($"t{world.Tick.Value}:{state}:x={transform.Position.X.Raw}:owner={diagnostic.OwnerDirection}:entry={diagnostic.EntryPermitted}");prior=state;}
        }

        Assert.That(world.DeadlockDiagnostics,Is.Zero);
        Assert.That(AllComplete(world,traffic),Is.True,$"Opposing corridor groups did not complete: {DescribeActive(world,traffic)}; oscillation={world.OscillationDiagnostics}; timeline={string.Join(",",timeline)}");
    }

    [Test]
    public void HeavyMoverReceivesRightOfWayThroughLightTraffic()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId heavy=Spawn(world,FootprintClass.Huge,35,80);
        EntityId small=Spawn(world,FootprintClass.Small,53,78);
        EntityId tiny=Spawn(world,FootprintClass.Tiny,57,82);
        Move(world,1,heavy,72,80);Move(world,2,small,37,78);Move(world,3,tiny,39,82);

        bool lightYielded=false;
        SimulationRunner runner=new(world);
        for(int i=0;i<1100&&(i==0||!AllComplete(world,new[]{heavy,small,tiny}));i++)
        {
            runner.StepOneTick();
            MovementState smallState=world.Entities.Movement.Get(small).State,tinyState=world.Entities.Movement.Get(tiny).State;
            lightYielded|=smallState==MovementState.Yielding||smallState==MovementState.PassageWaiting||smallState==MovementState.PassageCommittedWaiting||smallState==MovementState.PassageClearing
                ||tinyState==MovementState.Yielding||tinyState==MovementState.PassageWaiting||tinyState==MovementState.PassageCommittedWaiting||tinyState==MovementState.PassageClearing;
        }

        Assert.That(lightYielded,Is.True,"Lower-priority traffic never entered deterministic yield.");
        Assert.That(AllComplete(world,new[]{heavy,small,tiny}),Is.True,"Yielded traffic did not resume after the heavy passage cleared.");
        Assert.That(world.DeadlockDiagnostics,Is.Zero);
    }

    [Test]
    public void YieldedTrafficRetriesAndResumes()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId large=Spawn(world,FootprintClass.Large,36,80),tiny=Spawn(world,FootprintClass.Tiny,64,80);
        Move(world,1,large,68,80);Move(world,2,tiny,34,80);
        SimulationRunner runner=new(world);bool yielded=false,resumed=false;
        for(int i=0;i<1000&&(i==0||!AllComplete(world,new[]{large,tiny}));i++)
        {
            runner.StepOneTick();MovementState state=world.Entities.Movement.Get(tiny).State;
            yielded|=state==MovementState.Yielding||state==MovementState.PassageWaiting||state==MovementState.PassageCommittedWaiting;
            if(yielded&&(state==MovementState.Moving||state==MovementState.PassageEntering||state==MovementState.PassageClearing))resumed=true;
        }
        Assert.That(yielded,Is.True);Assert.That(resumed,Is.True);Assert.That(AllComplete(world,new[]{large,tiny}),Is.True);
    }

    [Test]
    public void ReservationStarvationRecoveryIsBounded()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId huge=Spawn(world,FootprintClass.Huge,34,80);
        EntityId[] light={Spawn(world,FootprintClass.Tiny,52,76),Spawn(world,FootprintClass.Small,55,79),Spawn(world,FootprintClass.Tiny,58,82),Spawn(world,FootprintClass.Small,61,84)};
        Move(world,1,huge,74,80);
        for(int i=0;i<light.Length;i++)Move(world,(uint)(i+2),light[i],35+i*3,76+i*2);
        EntityId[] all=Combine(new[]{huge},light);

        RunUntilComplete(world,all,1200);

        Assert.That(AllComplete(world,all),Is.True);
        Assert.That(world.DeadlockDiagnostics,Is.Zero,"Reachable traffic remained without route progress for five seconds.");
    }

    [Test]
    public void ReservationAndYieldTimelineRepeatsExactly()
    {
        SimulationWorld a=CreateRepeatScenario(),b=CreateRepeatScenario();SimulationRunner ra=new(a),rb=new(b);
        for(int i=0;i<800;i++)
        {
            ra.StepOneTick();rb.StepOneTick();
            Assert.That(StateHasher.Hash(a),Is.EqualTo(StateHasher.Hash(b)),$"Reservation/yield state diverged at tick {i+1}.");
        }
    }

    [Test]
    public void OpposingTrafficNeverPersistsBelowFriendlyCompressionLimit()
    {
        SimulationWorld world=CreateRepeatScenario();EntityId[] ids=ScenarioFactory.OwnedIds(world,0);SimulationRunner runner=new(world);
        Dictionary<ulong,int> compressedTicks=new();
        for(int tick=0;tick<900;tick++)
        {
            runner.StepOneTick();
            for(int i=0;i<ids.Length;i++)for(int j=i+1;j<ids.Length;j++)
            {
                Fix32 nominal=FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[i]).Footprint)+FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[j]).Footprint);
                Fix32 distance=FixVec2.Distance(world.Entities.Transform.Get(ids[i]).Position,world.Entities.Transform.Get(ids[j]).Position);
                Assert.That(distance.Raw,Is.GreaterThanOrEqualTo((nominal*Fix32.FromRatio(85,100)).Raw-Fix32.FromRatio(1,100).Raw),$"Illegal overlap at tick {world.Tick.Value}.");
                ulong key=((ulong)ids[i].Value<<32)|ids[j].Value;
                compressedTicks[key]=distance<nominal?(compressedTicks.TryGetValue(key,out int prior)?prior+1:1):0;
                Assert.That(compressedTicks[key],Is.LessThanOrEqualTo(30),$"Friendly compression persisted beyond 1.5 seconds for {ids[i]}/{ids[j]}.");
            }
        }
    }

    private static SimulationWorld CreateRepeatScenario()
    {
        SimulationWorld world=CreateCorridorWorld();
        EntityId huge=Spawn(world,FootprintClass.Huge,34,80);
        EntityId large=Spawn(world,FootprintClass.Large,38,76);
        EntityId small=Spawn(world,FootprintClass.Small,64,78);
        EntityId tiny=Spawn(world,FootprintClass.Tiny,68,83);
        Move(world,1,huge,72,80);Move(world,2,large,68,76);Move(world,3,small,36,78);Move(world,4,tiny,34,83);
        return world;
    }

    private static SimulationWorld CreateMediumRepeatScenario()
    {
        SimulationWorld world=CreateCorridorWorld();FootprintClass[] footprints={FootprintClass.Huge,FootprintClass.Large,FootprintClass.Medium,FootprintClass.Small,FootprintClass.Tiny};uint sequence=1;
        for(int i=0;i<5;i++)
        {
            int y=70+i*4;EntityId west=Spawn(world,footprints[i],34,y),east=Spawn(world,footprints[4-i],72,y);
            Move(world,sequence++,west,72,y);Move(world,sequence++,east,34,y);
        }
        return world;
    }

    private static bool TryPassageSample(SimulationWorld world,EntityId[] ids,out PassageDiagnostic sample)
    {
        for(int i=0;i<ids.Length;i++)if(world.TryGetPassageDiagnostic(ids[i],out sample))return true;sample=default;return false;
    }

    private static string DescribeNearby(SimulationWorld world,EntityId id,EntityId[] ids)
    {
        FixVec2 center=world.Entities.Transform.Get(id).Position;List<string> result=new();
        for(int i=0;i<ids.Length;i++)if(ids[i]!=id)
        {
            Fix32 distance=FixVec2.Distance(center,world.Entities.Transform.Get(ids[i]).Position);if(distance>Fix32.FromInt(5))continue;
            result.Add($"{ids[i]}:{distance.Raw}:{world.Entities.Movement.Get(ids[i]).State}");
        }
        return string.Join(",",result);
    }

    private static string DescribeActive(SimulationWorld world,EntityId[] ids)
    {
        List<string> result=new();for(int i=0;i<ids.Length;i++)if(world.Entities.Navigation.Get(ids[i]).HasTarget)
        {
            PassageDiagnostic diagnostic=world.TryGetPassageDiagnostic(ids[i],out PassageDiagnostic found)?found:default;
            SimTransform transform=world.Entities.Transform.Get(ids[i]);NavigationAgent navigation=world.Entities.Navigation.Get(ids[i]);Movement movement=world.Entities.Movement.Get(ids[i]);Fix32 remaining=FixVec2.Distance(transform.Position,navigation.Target);NavPath? path=world.GetPath(ids[i]);
            FixVec2 waypoint=path!=null&&movement.PathIndex<path.Cells.Count?MapGrid.NavCellCenterToBuild(path.Cells[movement.PathIndex]):navigation.Target;
            result.Add($"{ids[i]}:{movement.State}:stuck={movement.StuckTicks}:pos=({transform.Position.X.Raw},{transform.Position.Y.Raw}):remaining={remaining.Raw}:speed={movement.CurrentSpeed.Raw}:velocity=({movement.CurrentVelocity.X.Raw},{movement.CurrentVelocity.Y.Raw}):path={movement.PathIndex}/{path?.Cells.Count??0}:waypoint=({waypoint.X.Raw},{waypoint.Y.Raw}):p={diagnostic.PassageId}:owner={diagnostic.OwnerDirection}:occupancy={diagnostic.Occupancy}:wait={diagnostic.WaitingNegative}/{diagnostic.WaitingPositive}:entry={diagnostic.EntryPermitted}:reserve={world.HasReservationPermit(ids[i])}");
        }
        return string.Join(";",result);
    }

    private static SimulationWorld CreateCorridorWorld()
    {
        MapGrid map=new("map.test.reservation_corridor");
        map.SetFlagsRect(new IntRect(100,0,16,148),MapCellFlags.Impassable|MapCellFlags.GroundOccluder,MapCellFlags.Buildable);
        map.SetFlagsRect(new IntRect(100,172,16,148),MapCellFlags.Impassable|MapCellFlags.GroundOccluder,MapCellFlags.Buildable);
        SimulationWorld world=new(map,2);world.Spatial.Rebuild(world.Entities);return world;
    }

    private static EntityId Spawn(SimulationWorld world,FootprintClass footprint,int x,int y)
    {
        PrototypeContentCatalog content=PrototypeContentFactory.CreateM2Catalog();
        string key=footprint switch
        {
            FootprintClass.Tiny=>"unit.rock_raiders.crew",FootprintClass.Small=>"unit.rock_raiders.hover_scout",
            FootprintClass.Medium=>"unit.rock_raiders.loader_dozer",FootprintClass.Large=>"unit.rock_raiders.chrome_crusher",_=>"prototype.nav.huge"
        };
        content.TryGetEntity(key,out PrototypeEntityDefinition definition);content.TryGetMovement(definition.MovementProfileKey,out PrototypeMovementProfile profile);
        EntityId id=world.Entities.Create();FixVec2 position=FixVec2.FromInts(x,y);
        world.Entities.Ownership.Set(id,new Ownership{PlayerSlot=0});world.Entities.Transform.Set(id,new SimTransform{Position=position,Orientation=Angle16.Zero});
        world.Entities.Movement.Set(id,new Movement{MaxSpeed=profile.MaxSpeed,Acceleration=profile.Acceleration,Deceleration=profile.Deceleration,TurnRatePerTick=profile.TurnRatePerTick,ReversePolicy=profile.ReversePolicy,State=MovementState.Idle,LastPosition=position});
        world.Entities.Navigation.Set(id,new NavigationAgent{Footprint=footprint,Layer=profile.Layer,Target=position,PathTopologyVersion=world.Map.TopologyVersion});
        world.Entities.Selectable.Set(id,new Selectable{IsSelectable=true,ContentType=definition.Id,Kind=definition.SelectableKind});
        world.Entities.Vision.Set(id,new Vision{RadiusBuildCells=definition.VisionRadius,LastFogX=-1,LastFogY=-1});
        world.GetQueue(id);world.Spatial.Rebuild(world.Entities);return id;
    }

    private static void Move(SimulationWorld world,uint sequence,EntityId id,int x,int y)
        =>world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,sequence,SimCommandType.Move,new[]{id},FixVec2.FromInts(x,y)));

    private static void RunUntilComplete(SimulationWorld world,EntityId[] ids,int maxTicks)
    {
        SimulationRunner runner=new(world);for(int i=0;i<maxTicks&&(i==0||!AllComplete(world,ids));i++)runner.StepOneTick();
    }

    private static bool AllComplete(SimulationWorld world,EntityId[] ids)
    {
        for(int i=0;i<ids.Length;i++)if(world.Entities.Navigation.Get(ids[i]).HasTarget)return false;return true;
    }

    private static EntityId[] Combine(EntityId[] a,EntityId[] b)
    {
        EntityId[] result=new EntityId[a.Length+b.Length];Array.Copy(a,result,a.Length);Array.Copy(b,0,result,a.Length,b.Length);return result;
    }
}
