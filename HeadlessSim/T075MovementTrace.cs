using LegoSpaceRTS.SimCore;
using System.Text.Json;

internal static class T075MovementTrace
{
    private static object Point(FixVec2 p) => new { xRaw = p.X.Raw, yRaw = p.Y.Raw };
    private static bool SampleTick(int tick) => (tick >= 1380 && tick <= 1450) || tick == 1500 || tick == 1800 || tick == 3600 || tick == 6555;
    public static int Run(string[] args)
    {
        string output = args.Length > 1 ? args[1] : "Artifacts/T075-Crew-Repair-2026-10-19/Before";
        string replayPath = args.Length > 2 ? args[2] : "Artifacts/T075-Crew-Repair-2026-10-19/Before/match.replay";
        Directory.CreateDirectory(output);
        ReplayLog? tape = replayPath.EndsWith(".snapshot", StringComparison.Ordinal)
            ? null : ReplayLog.Deserialize(File.ReadAllBytes(replayPath));
        SimulationRunner runner = tape == null ? new(SnapshotSerializer.Deserialize(File.ReadAllBytes(replayPath))) : tape.CreateRunner();
        using StreamWriter log = new(Path.Combine(output, "movement.jsonl"));
        void Write(object value) => log.WriteLine(JsonSerializer.Serialize(value));
        runner.World.MovementTrace = sample =>
        {
            if (!SampleTick(runner.World.Tick.Value) || sample.Entity.Value < 7 || sample.Entity.Value > 12) return;
            Write(new { tick = runner.World.Tick.Value, stage = sample.Stage, entity = sample.Entity.Value, other = sample.Other.Value,
                candidate = sample.CandidateIndex, step = Point(sample.Step), score = sample.Score });
        };
        void Observe(string stage, SimulationWorld world)
        {
            if (!SampleTick(world.Tick.Value) || (stage != "NavigationRequestSystem" && stage != "MovementIntentSystem" && stage != "LocalSeparationSystem" && stage != "TransformMovementSystem" && stage != "HarvestSystem")) return;
            foreach (EntityId id in world.Entities.Alive)
            {
                if (id.Value < 7 || id.Value > 12) continue;
                Movement move = world.Entities.Movement.Get(id); NavigationAgent nav = world.Entities.Navigation.Get(id);
                Worker worker = world.Entities.Worker.Get(id); SimTransform transform = world.Entities.Transform.Get(id);
                RouteCorridor? path = world.GetCorridor(id);
                FixVec2? waypoint = path != null && move.PathIndex < path.Cells.Count ? MapGrid.NavCellCenterToBuild(path.Cells[move.PathIndex]) : null;
                world.Entities.ResourceCarrier.TryGet(id, out ResourceCarrier cargo);
                Write(new { tick = world.Tick.Value, stage, entity = id.Value, pos = Point(transform.Position), target = Point(nav.Target),
                    desired = Point(move.DesiredMovement), velocity = Point(move.CurrentVelocity), move.StuckTicks, move.CompressionTicks, nav.HasTarget, nav.PathDirty,
                    pathIndex = move.PathIndex, waypoint = waypoint.HasValue ? Point(waypoint.Value) : null,
                    path = path?.Cells.Select(c => new { x = c.X, y = c.Y }).ToArray(), targetPassable = world.Pathfinder.IsPassable(MapGrid.BuildToNav(nav.Target), nav.Footprint),
                    worker = worker.TaskState.ToString(), receiver = worker.ReceiverTarget.Value, resource = worker.ResourceTarget.Value, cargo = cargo.Amount });
            }
        }
        while (runner.World.Tick.Value < 6555)
        {
            runner.StepOneTick(Observe);
            if (runner.World.Tick.Value == 1000 || runner.World.Tick.Value == 1400 || runner.World.Tick.Value == 1425)
                File.WriteAllBytes(Path.Combine(output, $"tick-{runner.World.Tick.Value}.snapshot"), SnapshotSerializer.Serialize(runner.World));
        }
        string hash = StateHasher.HashHex(runner.World);
        File.WriteAllText(Path.Combine(output, "final-state.txt"), AuthoritativeStateDumper.Dump(runner.World));
        if (tape == null)
            Console.WriteLine($"snapshot-continuation final={hash}; no recorded final-hash assertion (original pending commands retained)");
        else
            Console.WriteLine($"trace final={hash} oldExpected={tape.ExpectedFinalHash:X16} observationalHashMatched={StateHasher.Hash(runner.World) == tape.ExpectedFinalHash}");
        return 0;
    }
}
