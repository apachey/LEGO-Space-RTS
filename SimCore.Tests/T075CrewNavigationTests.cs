using LegoSpaceRTS.SimCore;
using NUnit.Framework;

namespace LegoSpaceRTS.SimCore.Tests;

public sealed class T075CrewNavigationTests
{
    private static SimulationWorld OriginalJam()
    {
        DirectoryInfo? directory = new(TestContext.CurrentContext.TestDirectory);
        while (directory != null && !Directory.Exists(Path.Combine(directory.FullName, "Tests", "Fixtures"))) directory = directory.Parent;
        return SnapshotSerializer.Deserialize(File.ReadAllBytes(Path.Combine(directory!.FullName,
            "Tests", "Fixtures", "T075", "original-tick-1425.snapshot")));
    }

    [Test]
    public void OriginalWorkerNineExhaustedGridPathStillSteersToExactHarvestApproach()
    {
        SimulationWorld world = OriginalJam(); EntityId id = new(9);
        NavigationAgent nav = world.Entities.Navigation.Get(id); Movement move = world.Entities.Movement.Get(id);
        Assert.That(world.Tick.Value, Is.EqualTo(1425));
        Assert.That(nav.HasTarget, Is.True);
        Assert.That(move.PathIndex, Is.EqualTo(world.GetCorridor(id)!.Cells.Count));
        Assert.That(FixVec2.Distance(world.Entities.Transform.Get(id).Position, nav.Target), Is.GreaterThan(Fix32.FromRatio(2, 5)));
        Assert.That(FixVec2.Distance(world.Entities.Transform.Get(id).Position,
            world.Entities.Transform.Get(world.Entities.Worker.Get(id).ResourceTarget).Position), Is.GreaterThan(HarvestSystem.InteractionRange));
        new MovementIntentSystem().Step(world);
        Assert.That(world.Entities.Movement.Get(id).DesiredMovement, Is.Not.EqualTo(FixVec2.Zero),
            "A consumed final grid cell is not arrival at the exact sub-cell interaction point.");
    }

    private static Fix32 ReceiverGap(SimulationWorld world, EntityId receiver, FixVec2 position)
    {
        Building b = world.Entities.Building.Get(receiver);
        Fix32 x = Fix32.Clamp(position.X, Fix32.FromInt(b.AnchorX), Fix32.FromInt(b.AnchorX + b.FootprintWidth));
        Fix32 y = Fix32.Clamp(position.Y, Fix32.FromInt(b.AnchorY), Fix32.FromInt(b.AnchorY + b.FootprintHeight));
        return FixVec2.Distance(position, new FixVec2(x, y));
    }

    [Test]
    public void PriorityMoverSelectsAnExecutableStepAroundAStationaryNeighbor()
    {
        SimulationWorld world = OriginalJam(); EntityId seven = new(7), nine = new(9);
        // Isolate the same contact from the original snapshot: a stopped neighbor
        // cannot yield, regardless of which mover owns right of way.
        world.Entities.Movement.Get(nine).State = MovementState.Holding;
        FixVec2 resolved = FixVec2.Zero;
        world.MovementTrace = sample => { if (sample.Entity == seven && sample.Stage == "resolved") resolved = sample.Step; };
        new MovementIntentSystem().Step(world);
        new LocalSeparationSystem().Step(world);
        Assert.That(resolved, Is.Not.EqualTo(FixVec2.Zero),
            "Candidate selection must consider immediate collision safety before right of way; safe sideways/away candidates exist.");
    }

    [Test]
    public void OriginalWorkerSevenDeliversItsEightOreOnceThenResumesHarvesting()
    {
        SimulationWorld world = OriginalJam(); SimulationRunner runner = new(world); EntityId seven = new(7);
        EntityId originalNode = world.Entities.Worker.Get(seven).ResourceTarget;
        Assert.That(world.Entities.ResourceCarrier.Get(seven).Amount, Is.EqualTo(8));
        SimulationRunner restored = new(OriginalJam());
        long initialOre = ResourceConservation.Measure(world, ResourceType.Ore).Total;
        Assert.That(world.Content.TryGetProduction(RockRaiderBasicAi.ArmyType, out UnitProductionDefinition loader), Is.True);
        int firstDepositTick = -1, firstLoadDeposits = 0, firstLoadAmount = 0; bool resumed = false;
        Dictionary<uint, (byte Cargo, EntityId Receiver)> before = new(); int pendingBefore = 0;
        void Observe(string stage, SimulationWorld w)
        {
            if (stage == nameof(ResourceBankingSystem))
            {
                pendingBefore = w.Entities.Alive.Where(w.Entities.ResourceReceiver.Has).Sum(id => w.Entities.ResourceReceiver.Get(id).PendingHauledAmount);
                before.Clear();
                foreach (EntityId id in w.Entities.Alive.Where(w.Entities.Worker.Has))
                    before[id.Value] = (w.Entities.ResourceCarrier.Get(id).Amount, w.Entities.Worker.Get(id).ReceiverTarget);
            }
            if (stage != nameof(HarvestSystem)) return;
            int deposited = 0;
            foreach (EntityId id in w.Entities.Alive.Where(w.Entities.Worker.Has))
            {
                var prior = before[id.Value]; byte now = w.Entities.ResourceCarrier.Get(id).Amount;
                if (now >= prior.Cargo) continue;
                Assert.That(now, Is.Zero);
                Assert.That(ReceiverGap(w, prior.Receiver, w.Entities.Transform.Get(id).Position), Is.LessThanOrEqualTo(Fix32.FromRatio(5, 4)));
                deposited += prior.Cargo;
                if (id == seven && !resumed)
                { firstLoadDeposits++; firstLoadAmount += prior.Cargo; firstDepositTick = w.Tick.Value; }
            }
            int pendingAfter = w.Entities.Alive.Where(w.Entities.ResourceReceiver.Has).Sum(id => w.Entities.ResourceReceiver.Get(id).PendingHauledAmount);
            Assert.That(pendingAfter - pendingBefore, Is.EqualTo(deposited), "Every removed cargo load is deposited exactly once, at a legal receiver edge.");
        }
        for (int i = 0; i < 600; i++)
        {
            runner.StepOneTick(Observe); restored.StepOneTick();
            int completedLoaders = world.Entities.Alive.Count(id => world.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.ArmyType);
            Assert.That(ResourceConservation.Measure(world, ResourceType.Ore).Total + completedLoaders * loader.OreCost, Is.EqualTo(initialOre),
                "Physical delivery preserves resources; only the already paid production may consume reserved Ore.");
            if (firstDepositTick > 0 && world.Entities.Worker.Get(seven).ResourceTarget == originalNode &&
                world.Entities.Worker.Get(seven).TaskState == WorkerTaskState.Mining && world.Entities.ResourceCarrier.Get(seven).Amount > 0) resumed = true;
            if (i % 50 == 0) Assert.That(StateHasher.Hash(restored.World), Is.EqualTo(StateHasher.Hash(world)));
        }
        TestContext.Out.WriteLine($"Original jam: first deposit tick={firstDepositTick}, resumed={resumed}, hash={StateHasher.HashHex(world)}");
        Assert.That(firstDepositTick, Is.InRange(1426, 1540), "The original full worker must physically clear the jam and deliver without a new order.");
        Assert.That(firstLoadDeposits, Is.EqualTo(1)); Assert.That(firstLoadAmount, Is.EqualTo(8));
        Assert.That(resumed, Is.True);
    }

    [TestCase((byte)0, 2)]
    [TestCase((byte)1, 3)]
    public void MultipleHumanOrderedCrewShareResourceAndHqWithoutPermanentCongestion(byte player, int count)
    {
        SimulationWorld world = T075MatchScenario.Create(); SimulationRunner runner = new(world);
        EntityId[] owned = ScenarioFactory.OwnedIds(world, player);
        EntityId[] workers = count == 2 ? new[] { owned[2], owned[3] } : new[] { owned[0], owned[2], owned[3] };
        EntityId node = world.Entities.Alive.Where(world.Entities.ResourceNode.Has).Where(id => world.Entities.Transform.Get(id).Position.Y == Fix32.FromInt(73))
            .OrderBy(id => FixVec2.Distance(world.Entities.Transform.Get(id).Position, world.Entities.Transform.Get(workers[0]).Position)).First();
        CommandEnvelope harvest = new(new SimTick(1), player, 1, SimCommandType.Harvest, workers, FixVec2.Zero, targetEntity: node);
        Assert.That(ServerCommandValidator.Validate(world, player, harvest), Is.EqualTo(NetworkCommandRejection.None));
        ReplayLog tape = new(SnapshotSerializer.Serialize(world)); tape.Commands.Add(harvest); world.Commands.Enqueue(harvest);
        long ore = ResourceConservation.Measure(world, ResourceType.Ore).Total;
        Dictionary<uint, int> deliveries = workers.ToDictionary(id => id.Value, _ => 0);
        Dictionary<uint, byte> cargo = workers.ToDictionary(id => id.Value, _ => (byte)0);
        int peakStuck = 0;
        for (int tick = 0; tick < 2400; tick++)
        {
            runner.StepOneTick();
            Assert.That(ResourceConservation.Measure(world, ResourceType.Ore).Total, Is.EqualTo(ore));
            foreach (EntityId id in workers)
            {
                byte now = world.Entities.ResourceCarrier.Get(id).Amount;
                if (now < cargo[id.Value]) deliveries[id.Value]++;
                cargo[id.Value] = now;
                peakStuck = Math.Max(peakStuck, world.Entities.Movement.Get(id).StuckTicks);
            }
            AssertLegalSeparation(world, workers);
        }
        Assert.That(deliveries.Values.All(n => n >= 2), Is.True, string.Join(", ", deliveries.Select(p => $"Crew {p.Key}: {p.Value} loads")));
        Assert.That(peakStuck, Is.LessThan(200), "Temporary receiver/resource contact must clear rather than become an idle deadlock.");
        tape.FinalTick = world.Tick.Value; tape.ExpectedFinalHash = StateHasher.Hash(world);
        Assert.That(StateHasher.Hash(tape.CreateRunnerAtTick(world.Tick.Value).World), Is.EqualTo(tape.ExpectedFinalHash));
        TestContext.Out.WriteLine($"{count} Crew/player {player}: loads={string.Join(',', deliveries.Values)}, peakStuck={peakStuck}, reversals={world.OscillationDiagnostics}, hash={StateHasher.HashHex(world)}");
    }

    private static void AssertLegalSeparation(SimulationWorld world, EntityId[] ids)
    {
        for (int i = 0; i < ids.Length; i++)
        for (int j = i + 1; j < ids.Length; j++)
        {
            Movement a = world.Entities.Movement.Get(ids[i]), b = world.Entities.Movement.Get(ids[j]);
            Fix32 distance = FixVec2.Distance(world.Entities.Transform.Get(ids[i]).Position, world.Entities.Transform.Get(ids[j]).Position);
            Fix32 nominal = FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[i]).Footprint) + FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[j]).Footprint);
            Assert.That(distance, Is.GreaterThanOrEqualTo(nominal * Fix32.FromRatio(85, 100) - Fix32.FromRaw(4)), "No collision bypass.");
            if (distance < nominal) Assert.That(Math.Max(a.CompressionTicks, b.CompressionTicks), Is.LessThanOrEqualTo(30));
        }
    }

    [Test]
    public void BlockedRouteWaitsThenRecoversWhenTheExistingTopologyOpens()
    {
        MapGrid map = new("map.test.t075.blocked-terminal");
        map.SetFlagsRect(new IntRect(40, 0, 4, 320), MapCellFlags.Impassable, MapCellFlags.Buildable);
        map.AddExcavatable(new ExcavatableFeature(1, new IntRect(40, 16, 4, 12)));
        const string crew = "unit.rock_raiders.crew";
        PrototypeContentCatalog content = PrototypeContentFactory.CreateM2Catalog();
        content.TryGetEntity(crew, out PrototypeEntityDefinition definition);
        MapDefinition fixture = new(map, Array.Empty<MapStart>(),
            new[] { new InitialEntitySpawn(0, crew, FixVec2.FromInts(15, 11), definition.Footprint, MovementLayer.Ground, SelectableKind.Worker, definition.VisionRadius) },
            Array.Empty<VisionTestRegion>());
        SimulationWorld world = ScenarioFactory.CreateFirstControllable(fixture, content, 1);
        EntityId id = ScenarioFactory.OwnedIds(world, 0).Single(); SimulationRunner runner = new(world);
        CommandEnvelope move = new(new SimTick(1), 0, 1, SimCommandType.Move, new[] { id }, new FixVec2(Fix32.FromRatio(101, 4), Fix32.FromRatio(87, 8)));
        Assert.That(ServerCommandValidator.Validate(world, 0, move), Is.EqualTo(NetworkCommandRejection.None));
        ReplayLog tape = new(SnapshotSerializer.Serialize(world)); tape.Commands.Add(move); world.Commands.Enqueue(move);
        runner.StepTicks(120);
        Assert.That(world.GetCorridor(id)!.IsValid, Is.False);
        Assert.That(world.Entities.Transform.Get(id).Position, Is.EqualTo(FixVec2.FromInts(15, 11)), "An empty route never permits direct movement through terrain.");
        CommandEnvelope open = new(new SimTick(121), 0, 2, SimCommandType.DebugOpenExcavatable, Array.Empty<EntityId>(), FixVec2.Zero, debugFeatureId: 1);
        tape.Commands.Add(open); world.Commands.Enqueue(open); runner.StepTicks(400);
        Assert.That(world.Entities.Navigation.Get(id).HasTarget, Is.False);
        Assert.That(FixVec2.Distance(world.Entities.Transform.Get(id).Position, move.TargetPosition), Is.LessThanOrEqualTo(Fix32.FromRatio(2, 5)));
        Assert.That(StateHasher.Hash(tape.CreateRunnerAtTick(world.Tick.Value).World), Is.EqualTo(StateHasher.Hash(world)));
        TestContext.Out.WriteLine($"Blocked route recovered: {StateHasher.HashHex(world)}");
    }
}
