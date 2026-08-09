using LegoSpaceRTS.SimCore;
using NUnit.Framework;

public class StressTests
{
    [Test] public void SixtyMoverScenarioStartsWithoutFriendlyOverlap()
    {
        SimulationWorld world=ScenarioFactory.CreateStress60(); EntityId[] ids=ScenarioFactory.OwnedIds(world,0);
        for(int i=0;i<ids.Length;i++) for(int j=i+1;j<ids.Length;j++)
        {
            Fix32 distance=FixVec2.Distance(world.Entities.Transform.Get(ids[i]).Position,world.Entities.Transform.Get(ids[j]).Position);
            Fix32 minimum=FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[i]).Footprint)+FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[j]).Footprint);
            Assert.That(distance.Raw,Is.GreaterThanOrEqualTo(minimum.Raw),$"Stress movers {ids[i]} and {ids[j]} start overlapped.");
        }
    }

    [Test] public void SixtyMoverFormationTargetsDoNotRequirePermanentOverlap()
    {
        SimulationWorld world=ScenarioFactory.CreateStress60(); EntityId[] ids=ScenarioFactory.OwnedIds(world,0); new SimulationRunner(world).StepTicks(1);
        for(int i=0;i<ids.Length;i++) for(int j=i+1;j<ids.Length;j++)
        {
            Fix32 distance=FixVec2.Distance(world.Entities.Navigation.Get(ids[i]).Target,world.Entities.Navigation.Get(ids[j]).Target);
            Fix32 minimum=FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[i]).Footprint)+FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[j]).Footprint);
            Assert.That(distance.Raw,Is.GreaterThanOrEqualTo(minimum.Raw),$"Formation slots for {ids[i]} and {ids[j]} overlap.");
        }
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
}
