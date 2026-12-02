using System.Diagnostics;
using LegoSpaceRTS.SimCore;

internal static class T075MatchDiagnostic
{
    public static int Run(string[] args)
    {
        string output = args.Length > 1 ? args[1] : "Artifacts/T075-Basic-AI-2026-10-19";
        Directory.CreateDirectory(output);
        SimulationWorld world = T075MatchScenario.Create(); SimulationRunner runner = new(world);
        T075MatchDriver driver = new(world); Stopwatch timer = Stopwatch.StartNew();
        int printed = 0;
        while (world.Tick.Value < 12000 && !driver.Complete)
        {
            driver.BeforeTick(world); runner.StepOneTick(); driver.AfterTick(world);
            while (printed < driver.Events.Count) Console.WriteLine(driver.Events[printed++]);
            if (world.Tick.Value % 1000 == 0) Console.WriteLine($"tick={world.Tick.Value} ore={world.GetProcessedResourceTotal(1, ResourceType.Ore)} {driver.Bot.Status}");
        }
        byte[] bytes = driver.FinishReplay(world); File.WriteAllBytes(Path.Combine(output, "match.replay"), bytes);
        ReplayLog replay = ReplayLog.Deserialize(bytes);
        SimulationRunner playback = replay.CreateRunnerAtTick(world.Tick.Value);
        string hash = StateHasher.HashHex(world);
        EntityId[] stalledWorkers = world.Entities.Alive.Where(id => world.Entities.Ownership.TryGet(id, out Ownership o) && o.PlayerSlot == 1 &&
            world.Entities.Worker.Has(id) && world.Entities.Navigation.Get(id).HasTarget && world.Entities.Movement.Get(id).StuckTicks > 100).ToArray();
        bool sequencePassed = driver.HarvestTick > 0 && driver.BuildTick > driver.HarvestTick && driver.ProductionTick > driver.BuildTick &&
            driver.ArmyTick >= driver.ProductionTick && driver.DamageTick > driver.ArmyTick && driver.VictoryTick > driver.DamageTick &&
            StateHasher.HashHex(playback.World) == hash && driver.RejectedCommands == 0;
        bool passed = sequencePassed && stalledWorkers.Length == 0;
        var result = new { status = passed ? "PASS" : "BLOCKING_NOW_WORKER_NAVIGATION", matchSequencePassed = sequencePassed,
            stalledWorkerIds = stalledWorkers.Select(id => id.Value).ToArray(), finalTick = world.Tick.Value, stateHash = hash,
            driver.HarvestTick, driver.BuildTick, driver.ProductionTick, driver.ArmyTick, driver.DamageTick, driver.VictoryTick,
            commands = replay.Commands.Count, rejectedCommands = driver.RejectedCommands, decisions = driver.Bot.Decisions, elapsedMs = timer.ElapsedMilliseconds,
            replayHashMatched = StateHasher.HashHex(playback.World) == hash, events = driver.Events };
        string json = System.Text.Json.JsonSerializer.Serialize(result, new System.Text.Json.JsonSerializerOptions { WriteIndented = true });
        File.WriteAllText(Path.Combine(output, "match-result.json"), json + "\n"); Console.WriteLine(json);
        if (!passed)
        {
            foreach (EntityId id in world.Entities.Alive)
                if (world.Entities.Ownership.TryGet(id, out Ownership o) && o.PlayerSlot == 1)
                {
                    Console.WriteLine($"id={id} type={world.Entities.Selectable.Get(id).ContentType} pos={world.Entities.Transform.Get(id).Position}");
                    if (world.Entities.Builder.TryGet(id, out Builder b)) Console.WriteLine($"builder={b.JobState} target={b.ConstructionTarget}");
                    if (world.Entities.Navigation.TryGet(id, out NavigationAgent n)) Console.WriteLine($"nav={n.HasTarget} target={n.Target}");
                }
        }
        return passed ? 0 : 1;
    }
}
