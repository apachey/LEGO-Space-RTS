using LegoSpaceRTS.SimCore;
using NUnit.Framework;

namespace LegoSpaceRTS.SimCore.Tests;

public sealed class T075BasicAiTests
{
    private static void Step(SimulationWorld world, SimulationRunner runner, T075MatchDriver match, int count)
    {
        for (int i = 0; i < count && !match.Complete; i++)
        { match.BeforeTick(world); runner.StepOneTick(); match.AfterTick(world); }
    }
    private static byte[] Encode(IEnumerable<CommandEnvelope> commands)
    {
        using MemoryStream ms = new(); using BinaryWriter writer = new(ms);
        foreach (CommandEnvelope command in commands) command.Write(writer);
        return ms.ToArray();
    }
    [Test]
    public void OpeningUsesCanonicalResourcesAndSixCrewForBothPlayers()
    {
        SimulationWorld world = T075MatchScenario.Create();
        foreach (byte player in new byte[] {0,1})
        {
            Assert.That(world.GetProcessedResourceTotal(player, ResourceType.Ore), Is.EqualTo(500));
            Assert.That(world.GetProcessedResourceTotal(player, ResourceType.Crystal), Is.Zero);
            EntityId[] own = world.Entities.Alive.Where(id => world.Entities.Ownership.TryGet(id, out Ownership o) && o.PlayerSlot == player).ToArray();
            Assert.That(own.Count(world.Entities.Worker.Has), Is.EqualTo(6));
            EntityId hq = own.Single(world.Entities.Building.Has);
            Assert.That(EnergyDomainSystem.TryResolveForEntity(world, hq, player, out EntityId energy), Is.True);
            Assert.That(world.Entities.EnergyDomain.Get(energy).Reserve, Is.EqualTo(Fix32.FromInt(120)));
        }
    }
    [Test]
    public void KnowledgeAndDecisionAreReadOnlyAndDoNotExposeHiddenEnemies()
    {
        SimulationWorld world = T075MatchScenario.Create(); ulong before = StateHasher.Hash(world);
        T075PlayerKnowledge view = T075PlayerKnowledge.Capture(world, 1);
        byte[] commands = Encode(new RockRaiderBasicAi().Decide(view));
        Assert.That(view.VisibleEnemies, Is.Empty);
        Assert.That(StateHasher.Hash(world), Is.EqualTo(before));
        foreach (EntityId id in world.Entities.Alive)
            if (world.Entities.Ownership.TryGet(id, out Ownership o) && o.PlayerSlot == 0)
                world.Entities.Transform.Get(id).Position = FixVec2.FromInts(50, 60);
        Assert.That(Encode(new RockRaiderBasicAi().Decide(T075PlayerKnowledge.Capture(world, 1))), Is.EqualTo(commands));
        Assert.That(view.PlacementChecks, Is.LessThanOrEqualTo(6));
    }
    [Test]
    public void BlockedSiteUsesAnotherVisibleLegalSiteOrWaitsWithoutInvalidBuildSpam()
    {
        SimulationWorld world = T075MatchScenario.Create();
        world.Map.SetFlagsRect(new IntRect(176,166,16,12), MapCellFlags.Impassable, MapCellFlags.Buildable);
        T075PlayerKnowledge view = T075PlayerKnowledge.Capture(world, 1);
        foreach (CommandEnvelope command in new RockRaiderBasicAi().Decide(view))
            if (command.Type == SimCommandType.Build)
                Assert.That(ConstructionPlacement.Validate(world, 1, command.Entities, command.ContentType,
                    (short)command.TargetPosition.X.FloorToInt(), (short)command.TargetPosition.Y.FloorToInt(), 0).IsValid, Is.True);
    }
    [Test]
    public void NoOreOrVisibleDepositDoesNotInventResourcesOrRetryInvalidCommands()
    {
        SimulationWorld world = T075MatchScenario.Create();
        foreach (EntityId id in world.Entities.Alive)
        {
            if (world.Entities.ResourceBank.Has(id)) world.Entities.ResourceBank.Get(id).ProcessedAmount = 0;
            if (world.Entities.ResourceNode.Has(id)) world.Entities.ResourceNode.Get(id).Remaining = 0;
        }
        SimulationRunner runner = new(world); T075MatchDriver match = new(world);
        Step(world, runner, match, 1000);
        Assert.That(match.Replay.Commands, Is.Empty);
        Assert.That(world.GetProcessedResourceTotal(1, ResourceType.Ore), Is.Zero);
        Assert.That(match.Bot.Status, Does.Contain("руди"));
    }
    [Test]
    public void DestroyedBuilderIsReplacedUsingAssistCommandAndCanonicalProgress()
    {
        SimulationWorld world = T075MatchScenario.Create(); SimulationRunner runner = new(world); T075MatchDriver match = new(world);
        Step(world, runner, match, 100);
        EntityId site = world.Entities.Alive.Single(world.Entities.ConstructionSite.Has);
        EntityId builder = world.Entities.ConstructionSite.Get(site).AssignedBuilder;
        Assert.That(builder, Is.Not.EqualTo(EntityId.None)); world.Entities.Destroy(builder);
        int totalProgress = world.Entities.ConstructionSite.Get(site).ProgressTicks;
        int startTick = world.Tick.Value;
        while (world.Tick.Value < startTick + 1400 && match.BuildTick < 0)
        {
            int before = world.Entities.ConstructionSite.Get(site).ProgressTicks;
            Step(world, runner, match, 1);
            int after = world.Entities.ConstructionSite.Has(site) ? world.Entities.ConstructionSite.Get(site).ProgressTicks : 800;
            Assert.That(after - before, Is.LessThanOrEqualTo(1), "Bot must not repeatedly add builders after a stale primary-builder handle.");
            totalProgress += after - before;
        }
        Assert.That(match.Replay.Commands.Any(c => c.Type == SimCommandType.AssistConstruction), Is.True);
        Assert.That(totalProgress, Is.EqualTo(800), "Full canonical amount of builder work must be performed.");
        Assert.That(match.BuildTick, Is.GreaterThan(800), "No instant construction after builder loss.");
    }
    [Test]
    public void DepletedResourceIsReplacedAndOpeningHarvestPrecedesConstruction()
    {
        SimulationWorld world = T075MatchScenario.Create(); SimulationRunner runner = new(world); T075MatchDriver match = new(world);
        Step(world, runner, match, 300);
        Assert.That(match.Replay.Commands[0].Type, Is.EqualTo(SimCommandType.Harvest));
        Assert.That(match.Replay.Commands.FindIndex(c => c.Type == SimCommandType.Build), Is.GreaterThan(0));
        EntityId first = match.Replay.Commands.First(c => c.Type == SimCommandType.Harvest).TargetEntity;
        world.Entities.ResourceNode.Get(first).Remaining = 0;
        Step(world, runner, match, 1000);
        Assert.That(match.Replay.Commands.Any(c => c.Type == SimCommandType.Harvest && c.TargetEntity != first && c.ExecutionTick.Value > 300), Is.True);
    }
    [Test]
    public void FreshAiAfterSnapshotContinuesIdenticallyAndReplacesDestroyedArmy()
    {
        SimulationWorld world = T075MatchScenario.Create(); SimulationRunner runner = new(world); T075MatchDriver match = new(world);
        Step(world, runner, match, 2200);
        EntityId first = world.Entities.Alive.First(id => world.Entities.Selectable.Get(id).ContentType == RockRaiderBasicAi.ArmyType);
        world.Entities.Destroy(first);
        SimulationWorld restored = SnapshotSerializer.Deserialize(SnapshotSerializer.Serialize(world));
        SimulationRunner other = new(restored); RockRaiderBasicAi freshBot = new();
        Assert.That(world.Content.TryGetProduction(RockRaiderBasicAi.ArmyType, out UnitProductionDefinition definition), Is.True);
        for (int i = 0; i < definition.BuildTicks * 3 + 200; i++)
        {
            if (world.Tick.Value % 10 == 0)
            {
                var left = match.Bot.Decide(T075PlayerKnowledge.Capture(world, 1));
                var right = freshBot.Decide(T075PlayerKnowledge.Capture(restored, 1));
                Assert.That(Encode(right), Is.EqualTo(Encode(left)));
                foreach (var command in left) world.Commands.Enqueue(command);
                foreach (var command in right) restored.Commands.Enqueue(command);
            }
            runner.StepOneTick(); other.StepOneTick();
            if (world.Tick.Value % 200 == 0) Assert.That(StateHasher.Hash(restored), Is.EqualTo(StateHasher.Hash(world)));
        }
        Assert.That(world.Entities.Alive.Count(id => world.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.ArmyType), Is.EqualTo(3));
    }
    [Test]
    public void CompleteMatchReplaysAllCommandsAndMatchesEveryLiveBoundaryHash()
    {
        SimulationWorld world = T075MatchScenario.Create(); SimulationRunner runner = new(world); T075MatchDriver match = new(world);
        Step(world, runner, match, 12000);
        Assert.That(match.VictoryTick, Is.GreaterThan(match.DamageTick), string.Join("\n", match.Events));
        Assert.That(match.DamageTick, Is.GreaterThan(match.ArmyTick));
        Assert.That(match.ArmyTick, Is.GreaterThan(match.ProductionTick));
        Assert.That(match.ProductionTick, Is.GreaterThan(match.BuildTick));
        Assert.That(match.BuildTick, Is.GreaterThan(match.HarvestTick));
        Assert.That(match.HarvestTick, Is.Positive);
        ReplayLog tape = ReplayLog.Deserialize(match.FinishReplay(world));
        Assert.That(match.RejectedCommands, Is.Zero, string.Join("\n", match.Events));
        Assert.That(tape.Commands.All(c => c.Type < SimCommandType.DebugOpenExcavatable && c.PlayerSlot == 1), Is.True);
        Assert.That(tape.Commands.GroupBy(c => c.ExecutionTick).Max(g => g.Count()), Is.LessThanOrEqualTo(RockRaiderBasicAi.MaximumCommandsPerDecision));
        Assert.That(StateHasher.Hash(tape.CreateRunnerAtTick(world.Tick.Value).World), Is.EqualTo(StateHasher.Hash(world)));
        // Feed recorded one-tick inputs at the original boundaries, without AI.
        // Unlike preloaded playback this has the same pending command buffer as live play.
        SimulationRunner streamed = new(SnapshotSerializer.Deserialize(tape.InitialSnapshot)); int index = 0, hashIndex = 0;
        while (streamed.World.Tick.Value < world.Tick.Value)
        {
            while (index < tape.Commands.Count && tape.Commands[index].ExecutionTick.Equals(streamed.World.Tick.Next())) streamed.World.Commands.Enqueue(tape.Commands[index++]);
            streamed.StepOneTick();
            if (hashIndex < match.LiveHashes.Count && match.LiveHashes[hashIndex].Tick.Equals(streamed.World.Tick))
                Assert.That(StateHasher.Hash(streamed.World), Is.EqualTo(match.LiveHashes[hashIndex++].StateHash), "streamed tick " + streamed.World.Tick.Value);
        }
        Assert.That(hashIndex, Is.EqualTo(match.LiveHashes.Count));
        TestContext.Out.WriteLine($"T075 legal sequence/replay PASS: final={StateHasher.HashHex(world)}, live-boundary-hashes={hashIndex}, rejected={match.RejectedCommands}");
        Assert.That(world.Entities.Alive.Where(id => world.Entities.Ownership.TryGet(id, out Ownership o) && o.PlayerSlot == 1 && world.Entities.Worker.Has(id))
            .Any(id => world.Entities.Navigation.Get(id).HasTarget && world.Entities.Movement.Get(id).StuckTicks > 100), Is.False, "Prepared opening must not strand its economy in an idle traffic deadlock.");
        // A fresh policy on a restored snapshot makes identical decisions without controller state.
        T075PlayerKnowledge knowledge = T075PlayerKnowledge.Capture(world, 1);
        SimulationWorld restored = SnapshotSerializer.Deserialize(SnapshotSerializer.Serialize(world));
        Assert.That(Encode(new RockRaiderBasicAi().Decide(T075PlayerKnowledge.Capture(restored, 1))),
            Is.EqualTo(Encode(new RockRaiderBasicAi().Decide(knowledge))));
    }
}
