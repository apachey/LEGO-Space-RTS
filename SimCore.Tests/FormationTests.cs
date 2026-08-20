using LegoSpaceRTS.SimCore;
using NUnit.Framework;

public class FormationTests
{
    [Test] public void SlotsRotateWithHeadingAndSpreadIncreasesSeparation()
    {
        FixVec2 center=FixVec2.FromInts(40,40); FixVec2 heading=FixVec2.FromInts(1,0);
        FixVec2 normal=FormationPlanner.GetSlot(center,0,9,FootprintClass.Medium,heading,3,false);
        FixVec2 spread=FormationPlanner.GetSlot(center,0,9,FootprintClass.Medium,heading,3,true);
        Assert.That(FixVec2.Distance(center,spread),Is.GreaterThan(FixVec2.Distance(center,normal)));
        FixVec2 north=FormationPlanner.GetSlot(center,0,9,FootprintClass.Medium,FixVec2.FromInts(0,1),3,false);
        Assert.That(north,Is.Not.EqualTo(normal));
    }

    [TestCase(FootprintClass.Tiny)]
    [TestCase(FootprintClass.Small)]
    [TestCase(FootprintClass.Medium)]
    [TestCase(FootprintClass.Large)]
    [TestCase(FootprintClass.Huge)]
    public void CompletedFormationSlotsLeaveCanonicalSettlingMargin(FootprintClass footprint)
    {
        FixVec2 center=FixVec2.FromInts(40,40);
        FixVec2 first=FormationPlanner.GetSlot(center,0,2,footprint,FixVec2.FromInts(1,0),2,false);
        FixVec2 second=FormationPlanner.GetSlot(center,1,2,footprint,FixVec2.FromInts(1,0),2,false);
        Fix32 canonicalMinimum=FootprintRules.CollisionRadiusBuild(footprint)*Fix32.FromInt(2)+Fix32.FromRatio(35,100);

        Assert.That(FixVec2.Distance(first,second).Raw,Is.GreaterThanOrEqualTo(canonicalMinimum.Raw),
            $"{footprint} arrival slots would keep local separation active after the Move completed.");
    }

    [Test]
    public void MultiUnitMoveCreatesPersistentDeterministicCohortIntent()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(4);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        FixVec2 anchor=FixVec2.FromInts(60,74);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,77,SimCommandType.Move,ids,anchor));
        new SimulationRunner(world).StepOneTick();

        FormationIntent first=world.Entities.Navigation.Get(ids[0]).Formation;
        Assert.That(first.IsActive,Is.True);Assert.That(first.CohortId,Is.EqualTo(77));Assert.That(first.Anchor,Is.EqualTo(anchor));
        for(int i=0;i<ids.Length;i++)
        {
            FormationIntent intent=world.Entities.Navigation.Get(ids[i]).Formation;
            Assert.That(intent.CohortId,Is.EqualTo(first.CohortId));Assert.That(intent.MemberCount,Is.EqualTo(ids.Length));
        }

        SimulationWorld restored=SnapshotSerializer.Deserialize(SnapshotSerializer.Serialize(world));
        for(int i=0;i<ids.Length;i++)Assert.That(restored.Entities.Navigation.Get(ids[i]).Formation.CohortId,Is.EqualTo(first.CohortId));
    }

    [Test]
    public void FormationTransitUsesNinetyPercentOfSlowestActiveMemberSpeed()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(4);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,76,SimCommandType.Move,ids,FixVec2.FromInts(60,74)));
        SimulationRunner runner=new(world);runner.StepOneTick();

        Fix32 slowest=world.Entities.Movement.Get(ids[0]).MaxSpeed;
        for(int i=1;i<ids.Length;i++)slowest=Fix32.Min(slowest,world.Entities.Movement.Get(ids[i]).MaxSpeed);
        Fix32 expectedLimit=slowest*Fix32.FromRatio(9,10);

        for(int i=0;i<ids.Length;i++)Assert.That(world.Entities.Movement.Get(ids[i]).DesiredMovement.Length().Raw,
            Is.LessThanOrEqualTo(expectedLimit.Raw));
    }

    [Test]
    public void MoveAssignsSameRoleUnitsToNearestFinalSlotsInsteadOfEntityOrder()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(4);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        EntityId small=ids[1],medium=ids[2];
        ref SimTransform smallTransform=ref world.Entities.Transform.Get(small);smallTransform.Position=FixVec2.FromInts(24,82);
        ref SimTransform mediumTransform=ref world.Entities.Transform.Get(medium);mediumTransform.Position=FixVec2.FromInts(24,66);
        world.Spatial.Rebuild(world.Entities);

        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,78,SimCommandType.Move,new[]{small,medium},FixVec2.FromInts(60,74)));
        new SimulationRunner(world).StepOneTick();

        FormationIntent smallIntent=world.Entities.Navigation.Get(small).Formation;
        FormationIntent mediumIntent=world.Entities.Navigation.Get(medium).Formation;
        Assert.That(smallIntent.SlotIndex,Is.EqualTo(1),"The upper unit should receive the upper slot instead of crossing the other unit's route.");
        Assert.That(mediumIntent.SlotIndex,Is.EqualTo(0),"The lower unit should receive the lower slot instead of crossing the other unit's route.");
    }

    [Test]
    public void MinimumCostAssignmentFindsGlobalOptimumAndUsesStableTieBreaks()
    {
        long[,] costs=
        {
            { 1, 2, 2 },
            { 1, 100, 100 },
            { 100, 1, 1 }
        };

        int[] assignment=FormationSlotAssignment.Solve(costs);

        Assert.That(assignment,Is.EqualTo(new[]{1,0,2}));
        Assert.That(FormationSlotAssignment.Solve(new long[,]{{5,5},{5,5}}),Is.EqualTo(new[]{0,1}));
    }

    [Test]
    public void SpatialAssignmentDoesNotSwapCanonicalRoleBands()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(4);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        EntityId worker=ids[0],heavy=ids[3];
        ref SimTransform workerTransform=ref world.Entities.Transform.Get(worker);workerTransform.Position=FixVec2.FromInts(50,74);
        ref SimTransform heavyTransform=ref world.Entities.Transform.Get(heavy);heavyTransform.Position=FixVec2.FromInts(20,74);
        world.Spatial.Rebuild(world.Entities);

        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,79,SimCommandType.Move,new[]{worker,heavy},FixVec2.FromInts(60,74)));
        new SimulationRunner(world).StepOneTick();

        Assert.That(world.Entities.Navigation.Get(heavy).Formation.SlotIndex,Is.EqualTo(0),"Heavy/frontline role must keep the front band.");
        Assert.That(world.Entities.Navigation.Get(worker).Formation.SlotIndex,Is.EqualTo(1),"Worker/support role must keep the rear band.");
    }

    [Test]
    public void CollectiveSlotCloudRemainsPassableAndNonOverlappingNearTerrain()
    {
        SimulationWorld world=ScenarioFactory.CreateRepresentative24();EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        EntityId[] cohort=new EntityId[10];System.Array.Copy(ids,10,cohort,0,10);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,80,SimCommandType.Move,cohort,FixVec2.FromInts(42,107)));
        new SimulationRunner(world).StepOneTick();

        Fix32 minimum=FootprintRules.CollisionRadiusBuild(FootprintClass.Huge)*Fix32.FromInt(2)+Fix32.FromRatio(35,100);
        for(int i=0;i<cohort.Length;i++)
        {
            NavigationAgent first=world.Entities.Navigation.Get(cohort[i]);FixVec2 firstTarget=FormationPlanner.GetFinalSlotTarget(world,first);
            Assert.That(world.Pathfinder.IsPassable(MapGrid.BuildToNav(firstTarget),FootprintClass.Huge),Is.True);
            for(int j=i+1;j<cohort.Length;j++)
            {
                FixVec2 secondTarget=FormationPlanner.GetFinalSlotTarget(world,world.Entities.Navigation.Get(cohort[j]));
                Assert.That(FixVec2.Distance(firstTarget,secondTarget).Raw,Is.GreaterThanOrEqualTo(minimum.Raw),$"Slots {i}/{j} collapsed near terrain.");
            }
        }
    }

    [Test]
    public void StopAndReplacementMoveDissolveOldCohortMembership()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(3);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        SimulationRunner runner=new(world);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,1,SimCommandType.Move,ids,FixVec2.FromInts(60,74)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(2),0,2,SimCommandType.Move,new[]{ids[0]},FixVec2.FromInts(50,70)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(2),0,3,SimCommandType.Stop,new[]{ids[1]},FixVec2.Zero));
        runner.StepTicks(2);

        Assert.That(world.Entities.Navigation.Get(ids[0]).Formation.IsActive,Is.False);
        Assert.That(world.Entities.Navigation.Get(ids[1]).Formation.IsActive,Is.False);
        Assert.That(world.Entities.Navigation.Get(ids[2]).Formation.IsActive,Is.True);
    }

    [Test]
    public void ThreeSecondCohortStallReflowsOnlyOncePerTick()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(4);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,9,SimCommandType.Move,ids,FixVec2.FromInts(60,74)));
        new SimulationRunner(world).StepOneTick();
        int initialColumns=world.Entities.Navigation.Get(ids[0]).Formation.Columns;
        for(int i=0;i<ids.Length;i++)
        {
            ref SimTransform transform=ref world.Entities.Transform.Get(ids[i]);transform.Position=FixVec2.FromInts(58+i,74);
        }
        world.Spatial.Rebuild(world.Entities);

        Assert.That(FormationPlanner.ReflowCohort(world,ids[0]),Is.True);
        Assert.That(FormationPlanner.ReflowCohort(world,ids[1]),Is.True);

        Assert.That(world.FormationReflowDiagnostics,Is.EqualTo(1));
        for(int i=0;i<ids.Length;i++)
        {
            FormationIntent intent=world.Entities.Navigation.Get(ids[i]).Formation;
            Assert.That(intent.Columns,Is.EqualTo(initialColumns));
            Assert.That(intent.LastReflowTick,Is.EqualTo(world.Tick.Value));
        }
    }

    [Test]
    public void TransitStallDoesNotRewriteAssignedFinalSlots()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(3);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,12,SimCommandType.Move,ids,FixVec2.FromInts(120,74)));
        new SimulationRunner(world).StepOneTick();

        for(int i=0;i<ids.Length;i++)
        {
            NavigationAgent nav=world.Entities.Navigation.Get(ids[i]);
            Assert.That(FormationPlanner.ReflowCohort(world,ids[i]),Is.False);
            Assert.That(world.Entities.Navigation.Get(ids[i]).Formation.SlotIndex,Is.EqualTo(nav.Formation.SlotIndex));
            Assert.That(world.Entities.Navigation.Get(ids[i]).Target,Is.EqualTo(nav.Target));
        }
        Assert.That(world.FormationReflowDiagnostics,Is.Zero);
    }

    [Test]
    public void ArrivalReflowReassignsOnlyStillMovingRoleCompatibleSlots()
    {
        SimulationWorld world=ScenarioFactory.CreateFirstControllable(4);EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        FixVec2 anchor=FixVec2.FromInts(60,74);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1),0,13,SimCommandType.Move,ids,anchor));
        new SimulationRunner(world).StepOneTick();

        EntityId small=ids[1],medium=ids[2];
        ref NavigationAgent smallNav=ref world.Entities.Navigation.Get(small);ref NavigationAgent mediumNav=ref world.Entities.Navigation.Get(medium);
        smallNav.Formation.SlotIndex=1;mediumNav.Formation.SlotIndex=2;
        FixVec2 slot1=FormationPlanner.GetSlot(anchor,1,4,smallNav.Formation.SpacingFootprint,smallNav.Formation.Heading,smallNav.Formation.Columns);
        FixVec2 slot2=FormationPlanner.GetSlot(anchor,2,4,mediumNav.Formation.SpacingFootprint,mediumNav.Formation.Heading,mediumNav.Formation.Columns);
        world.Entities.Transform.Get(small).Position=slot2;world.Entities.Transform.Get(medium).Position=slot1;
        for(int i=0;i<ids.Length;i++)if(ids[i]!=small&&ids[i]!=medium)
        {
            ref NavigationAgent nav=ref world.Entities.Navigation.Get(ids[i]);nav.HasTarget=false;nav.Formation=default;
        }

        Assert.That(FormationPlanner.ReflowCohort(world,small),Is.True);

        Assert.That(smallNav.Formation.SlotIndex,Is.EqualTo(2));
        Assert.That(mediumNav.Formation.SlotIndex,Is.EqualTo(1));
        Assert.That(smallNav.Target,Is.EqualTo(FormationPlanner.ResolvePassableSlot(world,slot2,smallNav.Footprint)));
        Assert.That(mediumNav.Target,Is.EqualTo(FormationPlanner.ResolvePassableSlot(world,slot1,mediumNav.Footprint)));
    }
}
