using LegoSpaceRTS.SimCore;
using NUnit.Framework;
namespace LegoSpaceRTS.SimCore.Tests;

public sealed class T075MovementQualityTests
{
    private static SimulationWorld Load(string name)
    {
        DirectoryInfo? d=new(TestContext.CurrentContext.TestDirectory);
        while(d!=null&&!Directory.Exists(Path.Combine(d.FullName,"Tests","Fixtures")))d=d.Parent;
        return SnapshotSerializer.Deserialize(File.ReadAllBytes(Path.Combine(d!.FullName,"Tests","Fixtures","T075","MovementQuality",name+".snapshot")));
    }
    [Test]
    public void ArrivedRearRowWaitsStillThenCompletesItsRealSlots()
    {
        SimulationWorld w=Load("before-six");SimulationRunner r=new(w);
        EntityId[] ids=Enumerable.Range(1,6).Select(i=>new EntityId((uint)i)).ToArray();
        w.Commands.Enqueue(new CommandEnvelope(w.Tick.Next(),0,10000,SimCommandType.Move,ids,FixVec2.FromInts(73,88)));
        int held=0,heldMoving=0,reversals=0;Dictionary<uint,FixVec2> previous=new();HashSet<uint> alreadyHolding=new();
        for(int tick=0;tick<500;tick++)
        {
            r.StepOneTick();
            foreach(EntityId id in ids)
            {
                NavigationAgent n=w.Entities.Navigation.Get(id);Movement m=w.Entities.Movement.Get(id);
                if(!n.HasTarget||!n.Formation.IsActive)continue;
                int row=n.Formation.SlotIndex/Math.Max(1,n.Formation.Columns);
                bool waits=ids.Any(other=>{NavigationAgent o=w.Entities.Navigation.Get(other);return o.HasTarget&&o.Formation.IsActive&&o.Formation.CohortId==n.Formation.CohortId&&o.Formation.SlotIndex/Math.Max(1,o.Formation.Columns)<row;});
                if(waits&&n.Formation.LastReflowTick>=0&&FixVec2.Distance(w.Entities.Transform.Get(id).Position,FormationPlanner.GetArrivalStagingTarget(w,n))<=Fix32.FromRatio(2,5))
                {held++;if(alreadyHolding.Contains(id.Value)&&!m.CurrentVelocity.Equals(FixVec2.Zero))heldMoving++;alreadyHolding.Add(id.Value);}
                else alreadyHolding.Remove(id.Value);
                if(previous.TryGetValue(id.Value,out FixVec2 p)&&(long)p.X.Raw*m.CurrentVelocity.X.Raw+(long)p.Y.Raw*m.CurrentVelocity.Y.Raw<0)reversals++;
                if(!m.CurrentVelocity.Equals(FixVec2.Zero))previous[id.Value]=m.CurrentVelocity;
            }
        }
        TestContext.Out.WriteLine($"arrival holding samples={held}; moving holds={heldMoving}; reversals={reversals}; hash={StateHasher.HashHex(w)}");
        Assert.That(held,Is.GreaterThan(10),"The fixture must exercise actual rear-row waiting.");
        Assert.That(heldMoving,Is.Zero,"Waiting at a legal staging point must not drive across it every tick.");
        Assert.That(ids.All(id=>!w.Entities.Navigation.Get(id).HasTarget),Is.True,"Waiting is not successful arrival at the final slot.");
    }
    [Test]
    public void StoppedCompressedWorkersSeparateWithoutNewPlayerOrders()
    {
        SimulationWorld w=Load("six-harvest-congestion");SimulationRunner r=new(w);
        EntityId[] ids=Enumerable.Range(1,6).Select(i=>new EntityId((uint)i)).ToArray();
        w.Commands.Enqueue(new CommandEnvelope(w.Tick.Next(),0,10001,SimCommandType.Stop,ids,FixVec2.Zero));
        r.StepTicks(30);
        for(int i=0;i<ids.Length;i++)for(int j=i+1;j<ids.Length;j++)
            Assert.That(FixVec2.Distance(w.Entities.Transform.Get(ids[i]).Position,w.Entities.Transform.Get(ids[j]).Position).Raw,
                Is.GreaterThanOrEqualTo((FootprintRules.CollisionRadiusBuild(w.Entities.Navigation.Get(ids[i]).Footprint)+FootprintRules.CollisionRadiusBuild(w.Entities.Navigation.Get(ids[j]).Footprint)).Raw-2),"Idle units must not retain temporary compression forever.");
    }
    [Test]
    public void ThreePaidRallyUnitsChooseFreeDestinationsAndFinishWithoutExtraClicks()
    {
        SimulationWorld w=Load("before-rally-production");SimulationRunner r=new(w);EntityId bay=new(19);
        for(int t=0;t<1000&&(w.Entities.Building.Get(bay).State!=BuildingState.Completed||w.GetProcessedResourceTotal(0,ResourceType.Ore)<375);t++)r.StepOneTick();
        Assert.That(w.GetProcessedResourceTotal(0,ResourceType.Ore),Is.GreaterThanOrEqualTo(375));
        List<CommandEnvelope> commands=new(){new CommandEnvelope(w.Tick.Next(),0,10010,SimCommandType.SetRallyPoint,new[]{bay},FixVec2.FromInts(76,84))};
        for(uint i=0;i<3;i++)commands.Add(new CommandEnvelope(w.Tick.Next(),0,10011+i,SimCommandType.QueueProduction,Array.Empty<EntityId>(),FixVec2.Zero,targetEntity:bay,contentType:RockRaiderBasicAi.ArmyType));
        foreach(CommandEnvelope c in commands){Assert.That(ServerCommandValidator.Validate(w,0,c),Is.EqualTo(NetworkCommandRejection.None));w.Commands.Enqueue(c);}
        r.StepTicks(2500);
        EntityId[] own=w.Entities.Alive.Where(id=>w.Entities.Ownership.TryGet(id,out Ownership o)&&o.PlayerSlot==0&&w.Entities.Selectable.TryGet(id,out Selectable s)&&s.ContentType==RockRaiderBasicAi.ArmyType).ToArray();
        Assert.That(own.Length,Is.EqualTo(3));
        Assert.That(own.All(id=>!w.Entities.Navigation.Get(id).HasTarget),Is.True,"Sequential rally arrivals must not all demand the same occupied point.");
    }
    [Test]
    public void ContactGroupReassignsASlotOccupiedByAVisibleStationaryEnemy()
    {
        SimulationWorld w=Load("before-occupied-contact");SimulationRunner r=new(w);T075MatchDriver match=new(w);
        EntityId[] army={new(22),new(24),new(26)};
        void Step(int ticks){for(int t=0;t<ticks;t++){match.BeforeTick(w);r.StepOneTick();match.AfterTick(w);}}
        w.Commands.Enqueue(new CommandEnvelope(w.Tick.Next(),0,10000,SimCommandType.Move,army,FixVec2.FromInts(99,69)));
        Step(400);
        CommandEnvelope attack=new(w.Tick.Next(),0,10001,SimCommandType.Attack,army,FixVec2.Zero,targetEntity:new EntityId(18));
        Assert.That(ServerCommandValidator.Validate(w,0,attack),Is.EqualTo(NetworkCommandRejection.None));w.Commands.Enqueue(attack);
        Step(800);
        foreach(EntityId id in army)
        {
            Assert.That(w.Entities.Navigation.Get(id).HasTarget,Is.False,$"Attacker {id} still approaching; stuck={w.Entities.Movement.Get(id).StuckTicks}");
            Assert.That(w.Entities.Weapon.Get(id).FireSequence,Is.GreaterThan(0),$"Attacker {id} must actually strike HQ");
        }
    }
    [Test]
    public void LoaderLeavesOriginalCrowdedRallyAndCompletesItsRoute()
    {
        SimulationWorld w=Load("three-rally");SimulationRunner r=new(w);EntityId id=new(22);
        w.Commands.Enqueue(new CommandEnvelope(w.Tick.Next(),0,10000,SimCommandType.Move,new[]{id},FixVec2.FromInts(61,70)));
        r.StepTicks(1000);
        Assert.That(w.Entities.Navigation.Get(id).HasTarget,Is.False,AuthoritativeStateDumper.Dump(w));
        Assert.That(FixVec2.Distance(w.Entities.Transform.Get(id).Position,FixVec2.FromInts(61,70)),Is.LessThanOrEqualTo(Fix32.FromRatio(2,5)));
    }
    [Test]
    public void ThirdContactAttackerClearsOriginalCornerBehindStationaryAttackers()
    {
        SimulationWorld w=Load("contact-corner");SimulationRunner r=new(w);EntityId id=new(26);
        int healthBefore=w.Entities.Health.Get(new EntityId(18)).Current.Raw;
        r.StepTicks(1200);
        Assert.That(w.Entities.Navigation.Get(id).HasTarget,Is.False,AuthoritativeStateDumper.Dump(w));
        Assert.That(w.Entities.Health.Get(new EntityId(18)).Current.Raw,Is.LessThan(healthBefore));
    }
    [Test]
    public void OriginalSixWorkerCongestionDepositsAndKeepsExactAccounting()
    {
        SimulationWorld w=Load("six-harvest-congestion");SimulationRunner r=new(w);
        EntityId[] ids=Enumerable.Range(1,6).Select(i=>new EntityId((uint)i)).ToArray();
        long oreBefore=ResourceConservation.Measure(w,ResourceType.Ore).Total;
        int producedBefore=w.Entities.Alive.Count(id=>w.Entities.Selectable.TryGet(id,out Selectable s)&&s.ContentType==RockRaiderBasicAi.ArmyType);
        w.Content.TryGetProduction(RockRaiderBasicAi.ArmyType,out UnitProductionDefinition loader);
        SimulationRunner repeat=new(Load("six-harvest-congestion"));
        int[] delivered=new int[6];byte[] previous=ids.Select(id=>w.Entities.ResourceCarrier.Get(id).Amount).ToArray();
        int longestReversals=0;int[] reversals=new int[6];FixVec2[] velocity=new FixVec2[6];
        for(int tick=0;tick<1800;tick++)
        {
            r.StepOneTick();repeat.StepOneTick();
            int produced=w.Entities.Alive.Count(id=>w.Entities.Selectable.TryGet(id,out Selectable s)&&s.ContentType==RockRaiderBasicAi.ArmyType);
            Assert.That(ResourceConservation.Measure(w,ResourceType.Ore).Total+(produced-producedBefore)*loader.OreCost,Is.EqualTo(oreBefore));
            if(tick%100==0)Assert.That(StateHasher.Hash(repeat.World),Is.EqualTo(StateHasher.Hash(w)));
            for(int i=0;i<ids.Length;i++)
            {
                EntityId id=ids[i];byte now=w.Entities.ResourceCarrier.Get(id).Amount;
                if(now<previous[i]){Assert.That(now,Is.Zero);delivered[i]+=previous[i];}previous[i]=now;
                Movement m=w.Entities.Movement.Get(id);
                long dot=(long)velocity[i].X.Raw*m.CurrentVelocity.X.Raw+(long)velocity[i].Y.Raw*m.CurrentVelocity.Y.Raw;
                reversals[i]=dot<0?reversals[i]+1:0;longestReversals=Math.Max(longestReversals,reversals[i]);velocity[i]=m.CurrentVelocity;
            }
        }
        TestContext.Out.WriteLine($"original congestion delivered={string.Join(',',delivered)}; consecutive reversals={longestReversals}; hash={StateHasher.HashHex(w)}");
        Assert.That(delivered.All(amount=>amount>=8),Is.True,"Every worker must physically deliver its cargo, without changing the original crowd fixture.");
        Assert.That(longestReversals,Is.LessThan(10),"Stable avoidance must not alternate direction on every tick indefinitely.");
    }
}
