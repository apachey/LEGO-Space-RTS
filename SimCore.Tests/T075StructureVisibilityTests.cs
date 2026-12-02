using LegoSpaceRTS.SimCore;
using NUnit.Framework;

namespace LegoSpaceRTS.SimCore.Tests;

public sealed class T075StructureVisibilityTests
{
    [TestCase((byte)0)]
    [TestCase((byte)1)]
    public void VisibleWallPermitsHumanAndAiAttackWithoutRevealingTerrainBehindHq(byte viewer)
    {
        SimulationWorld world = T075MatchScenario.Create();
        EntityId hq = world.Entities.Alive.Single(id => world.Entities.Building.Has(id) && world.Entities.Ownership.Get(id).PlayerSlot != viewer);
        EntityId source = ScenarioFactory.OwnedIds(world, viewer)[0];
        FixVec2 center = world.Entities.Transform.Get(hq).Position;
        world.Entities.Transform.Get(source).Position = center + FixVec2.FromInts(7, 0);
        world.Entities.Movement.Get(source).LastPosition = world.Entities.Transform.Get(source).Position;
        new VisionSystem().Step(world);
        Assert.That(world.Fog.IsVisible(viewer, center.X.FloorToInt(), center.Y.FloorToInt()), Is.False, "Structure still occludes its interior.");
        Assert.That(world.Fog.IsVisible(viewer, center.X.FloorToInt() - 6, center.Y.FloorToInt()), Is.False, "No vision behind structure.");
        Assert.That(EntityVisibility.IsVisible(world, viewer, hq), Is.True);
        Assert.That(TargetingSystem.IsLegalTarget(world, source, hq, true), Is.True);
        Assert.That(PresentationSnapshot.Capture(world, viewer).Entities.Any(e => e.EntityId == hq), Is.True);
        Assert.That(NetworkSnapshotState.Capture(world, viewer).Entities.Any(e => e.EntityId == hq), Is.True);
        ServerCommandSession session = new(2, viewer, 1234);
        CommandEnvelope command = new(new SimTick(999), viewer, 1, SimCommandType.Attack, new[] { source }, FixVec2.Zero, targetEntity: hq);
        NetworkCommandAcknowledgment ack = new ServerCommandAuthority().Process(world, session, NetworkCommandProtocol.EncodeRequest(1234, command), out _);
        Assert.That(ack.Accepted, Is.True, ack.Rejection.ToString());
    }
    [Test]
    public void CompletelyHiddenStructureStaysUnavailableInKnowledgePresentationAndTargetValidation()
    {
        SimulationWorld world = T075MatchScenario.Create();
        EntityId enemyHq = world.Entities.Alive.Single(id => world.Entities.Building.Has(id) && world.Entities.Ownership.Get(id).PlayerSlot == 0);
        Assert.That(EntityVisibility.IsVisible(world, 1, enemyHq), Is.False);
        Assert.That(PresentationSnapshot.Capture(world, 1).Entities.Any(e => e.EntityId == enemyHq), Is.False);
        Assert.That(T075PlayerKnowledge.Capture(world, 1).VisibleEnemies.Any(e => e.Id == enemyHq), Is.False);
    }
}
