using LegoSpaceRTS.SimCore;
using NUnit.Framework;

public class StressTests
{
    [Test] public void SixtyMoverSharedRouteDetectsBoundedMixedFootprintPortal()
    {
        SimulationWorld world=ScenarioFactory.CreateStress60();
        EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        new SimulationRunner(world).StepOneTick();
        FormationIntent intent=world.Entities.Navigation.Get(ids[0]).Formation;

        Assert.That(CohortPortalPlanner.TryBuildPlan(world,intent,out CohortPortalPlan plan),Is.True);
        Assert.That(plan.Entry.X.FloorToInt(),Is.InRange(70,90));
        Assert.That(plan.Exit.X.FloorToInt(),Is.InRange(70,90));
        Assert.That(plan.LaneCapacity,Is.InRange(1,intent.Columns-1));
        Assert.That(plan.AdmissionLimit,Is.EqualTo(plan.LaneCapacity*6));
    }

    [Test] public void PortalFlowHoldsOnlyRearApproachMembersWithoutReportingThemStuck()
    {
        SimulationWorld world=ScenarioFactory.CreateStress60();
        EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        SimulationRunner runner=new(world);
        for(int tick=0;tick<800&&world.PortalFlowHeldCount==0;tick++)runner.StepOneTick();

        Assert.That(world.PortalFlowHeldCount,Is.GreaterThan(0));
        Assert.That(world.PortalFlowHeldCount,Is.LessThan(ids.Length));
        for(int i=0;i<ids.Length;i++)if(world.IsPortalFlowHeld(ids[i]))
            Assert.That(world.Entities.Movement.Get(ids[i]).StuckTicks,Is.Zero,$"Intentional portal wait for {ids[i]} was diagnosed as a movement stall.");
    }

    [Test] public void SixtyMoverScenarioStartsWithoutFriendlyOverlap()
    {
        SimulationWorld world = ScenarioFactory.CreateStress60();
        EntityId[] ids = ScenarioFactory.OwnedIds(world, 0);
        for (int i = 0; i < ids.Length; i++)
        for (int j = i + 1; j < ids.Length; j++)
        {
            Fix32 distance = FixVec2.Distance(world.Entities.Transform.Get(ids[i]).Position, world.Entities.Transform.Get(ids[j]).Position);
            Fix32 minimum = CollisionRadiusSum(world, ids[i], ids[j]);
            Assert.That(distance.Raw, Is.GreaterThanOrEqualTo(minimum.Raw), $"Stress movers {ids[i]} and {ids[j]} start overlapped.");
        }
    }

    [Test] public void SixtyMoverFormationTargetsDoNotRequirePermanentOverlap()
    {
        SimulationWorld world = ScenarioFactory.CreateStress60();
        EntityId[] ids = ScenarioFactory.OwnedIds(world, 0);
        new SimulationRunner(world).StepOneTick();
        for (int i = 0; i < ids.Length; i++)
        for (int j = i + 1; j < ids.Length; j++)
        {
            Fix32 distance = FixVec2.Distance(world.Entities.Navigation.Get(ids[i]).Target, world.Entities.Navigation.Get(ids[j]).Target);
            Fix32 minimum = CollisionRadiusSum(world, ids[i], ids[j]);
            Assert.That(distance.Raw, Is.GreaterThanOrEqualTo(minimum.Raw), $"Formation slots for {ids[i]} and {ids[j]} overlap.");
        }
    }

    [Test] public void SixtyMoverFirstPhaseAvoidsRepeatedDirectionReversals()
    {
        SimulationRunner runner = new(ScenarioFactory.CreateStress60());
        EntityId[] ids = ScenarioFactory.OwnedIds(runner.World, 0);
        System.Collections.Generic.Dictionary<EntityId, FixVec2> positions = new();
        System.Collections.Generic.Dictionary<EntityId, FixVec2> previousDeltas = new();
        System.Collections.Generic.Dictionary<EntityId, int> reversalTicks = new();
        System.Text.StringBuilder incidents = new();
        for (int i = 0; i < ids.Length; i++) positions[ids[i]] = runner.World.Entities.Transform.Get(ids[i]).Position;

        for (int tick = 0; tick < 700; tick++)
        {
            runner.StepOneTick();
            for (int i = 0; i < ids.Length; i++)
            {
                EntityId id = ids[i];
                FixVec2 position = runner.World.Entities.Transform.Get(id).Position;
                FixVec2 delta = position - positions[id];
                positions[id] = position;
                if (delta.Equals(FixVec2.Zero)) continue;
                if (previousDeltas.TryGetValue(id, out FixVec2 previous))
                {
                    long dot = (long)previous.X.Raw * delta.X.Raw + (long)previous.Y.Raw * delta.Y.Raw;
                    if (dot < 0)
                    {
                        if (reversalTicks.TryGetValue(id, out int prior) && runner.World.Tick.Value - prior <= 10 && incidents.Length < 2_000)
                        {
                            Movement movement = runner.World.Entities.Movement.Get(id);
                            incidents.Append($"id={id.Value},tick={runner.World.Tick.Value},stuck={movement.StuckTicks},compression={movement.CompressionTicks}; ");
                        }
                        reversalTicks[id] = runner.World.Tick.Value;
                    }
                }
                previousDeltas[id] = delta;
            }
        }

        Assert.That(runner.World.OscillationDiagnostics, Is.LessThanOrEqualTo(4),
            $"The opening movement phase repeatedly reverses movers before the first command completes. {incidents}");
    }

    [Test] public void SixtyMoversRemainInsideMapAndSimulationAdvances()
    {
        SimulationRunner r = new(ScenarioFactory.CreateStress60()); r.StepTicks(1600); Assert.That(r.World.Tick.Value, Is.EqualTo(1600));
        foreach (EntityId id in r.World.Entities.Alive)
        {
            if (!r.World.Entities.Ownership.TryGet(id, out Ownership o) || o.PlayerSlot != 0) continue; SimTransform t = r.World.Entities.Transform.Get(id);
            Assert.That(t.Position.X.FloorToInt(), Is.InRange(0,159)); Assert.That(t.Position.Y.FloorToInt(), Is.InRange(0,159));
        }
    }

    private static Fix32 CollisionRadiusSum(SimulationWorld world, EntityId a, EntityId b)
        => FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(a).Footprint)
         + FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(b).Footprint);
}
