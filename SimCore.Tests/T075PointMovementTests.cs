using LegoSpaceRTS.SimCore;
using NUnit.Framework;

namespace LegoSpaceRTS.SimCore.Tests;

public sealed class T075PointMovementTests
{
    private static EntityId[] Crew => Enumerable.Range(1, 6).Select(i => new EntityId((uint)i)).ToArray();
    private static FixVec2 Goal => FixVec2.FromInts(72, 94);
    private static SimulationWorld Open()
    {
        SimulationWorld world = T075MovementPlaygroundScenario.Create();
        for (int i = 0; i < 6; i++) world.Entities.Transform.Get(Crew[i]).Position = FixVec2.FromInts(65 + i % 3 * 2, 90 + i / 3 * 2);
        world.Spatial.Rebuild(world.Entities);
        return world;
    }
    private static void Move(SimulationWorld world, EntityId[] ids, FixVec2 goal, uint sequence = 31000)
    {
        CommandEnvelope command = new(world.Tick.Next(), 0, sequence, SimCommandType.Move, ids, goal);
        Assert.That(ServerCommandValidator.Validate(world, 0, command), Is.EqualTo(NetworkCommandRejection.None));
        world.Commands.Enqueue(command);
    }
    private static void CheckSeparation(SimulationWorld world, EntityId[] ids, bool settled = false)
    {
        for (int i = 0; i < ids.Length; i++) for (int j = i + 1; j < ids.Length; j++)
        {
            Fix32 nominal = FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[i]).Footprint) + FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[j]).Footprint);
            Fix32 minimum = settled ? nominal : nominal * Fix32.FromRatio(85, 100);
            Assert.That(FixVec2.Distance(world.Entities.Transform.Get(ids[i]).Position, world.Entities.Transform.Get(ids[j]).Position).Raw,
                Is.GreaterThanOrEqualTo(minimum.Raw - 3), $"Physical separation {ids[i]}/{ids[j]} at {world.Tick}");
        }
    }
    [Test]
    public void FreeSingleMoveReachesTheClickedPointWithoutAnArrivalOrbit()
    {
        SimulationWorld w = Open(); SimulationRunner r = new(w); EntityId id = Crew[0];
        Move(w, new[] { id }, Goal);
        FixVec2 before = w.Entities.Transform.Get(id).Position; Fix32 travel = Fix32.Zero;
        for (int i = 0; i < 500; i++)
        { r.StepOneTick(); FixVec2 now = w.Entities.Transform.Get(id).Position; travel += FixVec2.Distance(before, now); before = now; }
        Assert.That(w.Entities.Navigation.Get(id).HasTarget, Is.False);
        Assert.That(FixVec2.Distance(before, Goal), Is.LessThanOrEqualTo(Fix32.FromRatio(1, 40)));
        Assert.That(travel, Is.LessThan(FixVec2.Distance(FixVec2.FromInts(65, 90), Goal) + Fix32.FromRatio(1, 5)));
        r.StepTicks(100); Assert.That(w.Entities.Transform.Get(id).Position, Is.EqualTo(before));
    }
    [Test]
    public void SixMoveUsesCompactReachableTargetsAndHasNoRowStagingOrPostArrivalShuffle()
    {
        SimulationWorld w = Open(); SimulationRunner r = new(w); Move(w, Crew, Goal); r.StepOneTick();
        for (int i = 0; i < 1000; i++)
        {
            r.StepOneTick(); CheckSeparation(w, Crew);
            foreach (EntityId id in Crew)
            {
                NavigationAgent nav = w.Entities.Navigation.Get(id); RouteCorridor? path = w.GetCorridor(id);
                if (nav.HasTarget && !nav.PathDirty && path?.IsValid == true)
                    Assert.That(path.Cells[^1], Is.EqualTo(MapGrid.BuildToNav(nav.Target)),
                        "Ordinary Move must not substitute a row-wait destination for its current physical arrival goal.");
            }
        }
        Assert.That(Crew.All(id => !w.Entities.Navigation.Get(id).HasTarget), Is.True);
        foreach (EntityId id in Crew)
            Assert.That(FixVec2.Distance(w.Entities.Transform.Get(id).Position, Goal), Is.LessThan(Fix32.FromRatio(3, 2)),
                "Closer free positions exist than the old outer row/grid shell.");
        CheckSeparation(w, Crew, true);
        FixVec2[] settled = Crew.Select(id => w.Entities.Transform.Get(id).Position).ToArray(); r.StepTicks(100);
        Assert.That(Crew.Select(id => w.Entities.Transform.Get(id).Position), Is.EqualTo(settled));
    }
    [Test]
    public void CloseLegalUnitKeepsItsPositionWhenTheGroupReceivesMove()
    {
        SimulationWorld w = Open(); EntityId id = Crew[0]; FixVec2 position = Goal + new FixVec2(Fix32.FromRatio(1, 5), Fix32.Zero);
        w.Entities.Transform.Get(id).Position = position; w.Spatial.Rebuild(w.Entities);
        Move(w, Crew, Goal); SimulationRunner r = new(w);
        for (int tick = 0; tick < 1000; tick++)
        { r.StepOneTick(); Assert.That(w.Entities.Transform.Get(id).Position, Is.EqualTo(position), "An already close legal unit must not join a distant row."); }
        Assert.That(Crew.All(c => !w.Entities.Navigation.Get(c).HasTarget), Is.True);
    }
    [Test]
    public void OccupiedPointDoesNotDisplaceItsOccupantOrRequireADistantEndpoint()
    {
        SimulationWorld w = Open(); EntityId occupant = Crew[0], mover = Crew[1];
        w.Entities.Transform.Get(occupant).Position = Goal; w.Spatial.Rebuild(w.Entities);
        Move(w, new[] { mover }, Goal); SimulationRunner r = new(w);
        r.StepTicks(600);
        Assert.That(w.Entities.Transform.Get(occupant).Position, Is.EqualTo(Goal));
        Assert.That(w.Entities.Navigation.Get(mover).HasTarget, Is.False);
        Assert.That(FixVec2.Distance(w.Entities.Transform.Get(mover).Position, Goal), Is.LessThan(Fix32.FromRatio(6, 5)));
        CheckSeparation(w, new[] { occupant, mover }, true);
    }
    [Test]
    public void PlaygroundIsIsolatedFromNormalOpeningAndRetainsCanonicalUnitProfiles()
    {
        SimulationWorld test = T075MovementPlaygroundScenario.Create(), normal = T075MatchScenario.Create();
        EntityId[] loaders = test.Entities.Alive.Where(id => test.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.ArmyType).ToArray();
        Assert.That(loaders.Length, Is.EqualTo(3));
        Assert.That(test.Entities.Alive.Count(id => test.Entities.Worker.Has(id)), Is.EqualTo(6));
        Assert.That(normal.Entities.Alive.Count(id => normal.Entities.Worker.Has(id)), Is.EqualTo(12));
        Assert.That(normal.Entities.Alive.Any(id => normal.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.ArmyType), Is.False);
        Assert.That(normal.Map.StableKey, Is.Not.EqualTo(test.Map.StableKey));
        foreach (EntityId id in loaders)
        {
            test.Content.TryGetEntity("unit.rock_raiders.loader_dozer", out PrototypeEntityDefinition unit);
            test.Content.TryGetMovement(unit.MovementProfileKey, out PrototypeMovementProfile profile);
            Assert.That(test.Entities.Navigation.Get(id).Footprint, Is.EqualTo(unit.Footprint));
            Assert.That(test.Entities.Movement.Get(id).MaxSpeed, Is.EqualTo(profile.MaxSpeed));
        }
    }
}
