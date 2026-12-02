using LegoSpaceRTS.SimCore;
using System.Text.Json;

/// <summary>Read-only metrics on actual authoritative ticks; no scripted outcomes.</summary>
internal static class T075PointMovementComparison
{
    private sealed class Sample
    {
        public uint Entity { get; set; }
        public double Distance { get; set; }
        public double Travel { get; set; }
        public double DirectLowerBound { get; set; }
        public double AfterArrivalTravel { get; set; }
        public double AssignedDistance { get; set; }
        public double X { get; set; }
        public double Y { get; set; }
        public int StopsThenRestarts { get; set; }
        public int Reversals { get; set; }
        public int PeakStuckTicks { get; set; }
        public int Delivered { get; set; }
        public int Shots { get; set; }
        public bool Unfinished { get; set; }
    }
    public static int Run(string[] args)
    {
        string output = args.Length > 1 ? args[1] : "Artifacts/T075-Point-Movement-2026-11-04/Comparison";
        Directory.CreateDirectory(output);
        List<object> results = new();
        foreach (string name in new[] { "A-single", "B-six", "C-retarget", "D-close", "E-occupied", "F-crossing", "G-harvest", "H-loaders", "I-attack" })
        {
            if (args.Length > 2 && !name.StartsWith(args[2], StringComparison.Ordinal)) continue;
            SimulationWorld world = name == "G-harvest"
                ? SnapshotSerializer.Deserialize(File.ReadAllBytes("Tests/Fixtures/T075/MovementQuality/six-harvest-congestion.snapshot"))
                : T075MovementPlaygroundScenario.Create();
            EntityId[] ids = (name is "H-loaders" or "I-attack" ? new uint[] { 7, 8, 9 } :
                name == "A-single" ? new uint[] { 1 } : name == "E-occupied" ? new uint[] { 2 } : new uint[] { 1, 2, 3, 4, 5, 6 })
                .Select(i => new EntityId(i)).ToArray();
            FixVec2 target = name == "H-loaders" ? FixVec2.FromInts(72, 66) : FixVec2.FromInts(72, 94);
            if (name is not ("G-harvest" or "H-loaders" or "I-attack"))
            {
                for (int i = 0; i < 6; i++) world.Entities.Transform.Get(new EntityId((uint)i + 1)).Position = FixVec2.FromInts(65 + i % 3 * 2, 90 + i / 3 * 2);
                if (name == "D-close") world.Entities.Transform.Get(new EntityId(1)).Position = target + new FixVec2(Fix32.FromRatio(1, 5), Fix32.Zero);
                if (name == "E-occupied") world.Entities.Transform.Get(new EntityId(1)).Position = target;
                if (name == "F-crossing")
                    for (int i = 0; i < 6; i++) world.Entities.Transform.Get(ids[i]).Position = FixVec2.FromInts(i < 3 ? 65 : 74, 90 + i % 3 * 2);
            }
            SimulationRunner runner = new(world);
            // Establish real visibility before legal target commands; no reveal cheats.
            if (name == "I-attack") runner.StepOneTick();
            ReplayLog replay = new(SnapshotSerializer.Serialize(world));
            Dictionary<uint, Sample> metrics = ids.ToDictionary(id => id.Value, id => new Sample { Entity = id.Value });
            Dictionary<uint, FixVec2> previous = ids.ToDictionary(id => id.Value, id => world.Entities.Transform.Get(id).Position);
            Dictionary<uint, FixVec2> lastDelta = new();
            Dictionary<uint, bool> arrived = new(), moved = new();
            Dictionary<uint, int> stopped = new();
            Dictionary<uint, byte> cargo = ids.ToDictionary(id => id.Value, id => world.Entities.ResourceCarrier.TryGet(id, out ResourceCarrier c) ? c.Amount : (byte)0);
            Dictionary<uint, FixVec2> requested = ids.ToDictionary(id => id.Value, _ => target);
            uint sequence = 30000;
            void Move(EntityId[] group, FixVec2 point)
            {
                foreach (EntityId id in group)
                {
                    metrics[id.Value].DirectLowerBound += FixVec2.Distance(world.Entities.Transform.Get(id).Position, point).Raw / 65536.0;
                    requested[id.Value] = point; arrived[id.Value] = false;
                }
                Submit(new CommandEnvelope(world.Tick.Next(), 0, sequence++, SimCommandType.Move, group, point));
            }
            void Submit(CommandEnvelope command)
            {
                NetworkCommandRejection rejection = ServerCommandValidator.Validate(world, 0, command);
                if (rejection != NetworkCommandRejection.None) throw new InvalidOperationException(name + ": " + rejection);
                world.Commands.Enqueue(command); replay.Commands.Add(command);
            }
            if (name == "I-attack")
            {
                EntityId hq = world.Entities.Alive.Single(id => world.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.HqType && world.Entities.Ownership.Get(id).PlayerSlot == 1);
                target = world.Entities.Transform.Get(hq).Position;
                Submit(new CommandEnvelope(world.Tick.Next(), 0, sequence++, SimCommandType.Attack, ids, FixVec2.Zero, targetEntity: hq));
            }
            else if (name == "F-crossing")
            { Move(ids.Take(3).ToArray(), FixVec2.FromInts(74, 92)); Move(ids.Skip(3).ToArray(), FixVec2.FromInts(65, 92)); }
            else if (name != "G-harvest") Move(ids, target);
            int safetyCancels = 0, stagingSamples = 0; double minimumSeparationRatio = double.MaxValue;
            using StreamWriter trace = new(Path.Combine(output, name + ".jsonl"));
            world.MovementTrace = s =>
            {
                if (!metrics.ContainsKey(s.Entity.Value)) return;
                if (s.Stage == "safety-cancel") safetyCancels++;
                if (name == "G-harvest" && (s.Stage is "selected" or "resolved" or "safety-cancel" or "idle-yield" || s.Stage == "candidate" && world.Tick.Value is >= 2030 and <= 2060))
                    trace.WriteLine(JsonSerializer.Serialize(new { tick = world.Tick.Value, id = s.Entity.Value, other = s.Other.Value, s.Stage, s.CandidateIndex, s.Score, x = s.Step.X.Raw, y = s.Step.Y.Raw }));
            };
            int ticks = name == "G-harvest" ? 1800 : name == "H-loaders" ? 1500 : 1000;
            for (int tick = 0; tick < ticks; tick++)
            {
                if (name == "C-retarget" && tick is 120 or 240 or 360)
                { target = FixVec2.FromInts(72, 94) + new FixVec2(Fix32.FromRatio(tick / 120, 2), Fix32.Zero); Move(ids, target); }
                runner.StepOneTick();
                foreach (EntityId id in ids)
                {
                    if (!world.Entities.Transform.TryGet(id, out SimTransform transform)) continue;
                    Movement motion = world.Entities.Movement.Get(id); NavigationAgent nav = world.Entities.Navigation.Get(id);
                    FixVec2 delta = transform.Position - previous[id.Value]; previous[id.Value] = transform.Position;
                    double travel = delta.Length().Raw / 65536.0; Sample m = metrics[id.Value]; m.Travel += travel;
                    if (arrived.GetValueOrDefault(id.Value)) m.AfterArrivalTravel += travel;
                    if (!nav.HasTarget && tick > 0) arrived[id.Value] = true;
                    if (travel > .0001)
                    {
                        if (moved.GetValueOrDefault(id.Value) && stopped.GetValueOrDefault(id.Value) >= 3) m.StopsThenRestarts++;
                        stopped[id.Value] = 0; moved[id.Value] = true;
                        if (lastDelta.TryGetValue(id.Value, out FixVec2 prior) && (long)prior.X.Raw * delta.X.Raw + (long)prior.Y.Raw * delta.Y.Raw < 0) m.Reversals++;
                        lastDelta[id.Value] = delta;
                    }
                    else stopped[id.Value] = stopped.GetValueOrDefault(id.Value) + 1;
                    m.PeakStuckTicks = Math.Max(m.PeakStuckTicks, motion.StuckTicks);
                    if (nav.Formation.IsActive && nav.Formation.LastReflowTick >= 0 && ids.Any(other => world.Entities.Navigation.TryGet(other, out NavigationAgent n) && n.HasTarget && n.Formation.IsActive && n.Formation.CohortId == nav.Formation.CohortId && n.Formation.SlotIndex / n.Formation.Columns < nav.Formation.SlotIndex / nav.Formation.Columns)) stagingSamples++;
                    if (world.Entities.ResourceCarrier.TryGet(id, out ResourceCarrier carrier))
                    { if (carrier.Amount < cargo[id.Value]) m.Delivered += cargo[id.Value] - carrier.Amount; cargo[id.Value] = carrier.Amount; }
                    if (world.Entities.Weapon.TryGet(id, out WeaponState weapon)) m.Shots = (int)weapon.FireSequence;
                    FixVec2 destination = name is "G-harvest" or "I-attack" ? nav.Target : requested[id.Value];
                    m.Distance = FixVec2.Distance(transform.Position, destination).Raw / 65536.0;
                    m.AssignedDistance = FixVec2.Distance(nav.Target, destination).Raw / 65536.0;
                    m.X = transform.Position.X.Raw / 65536.0; m.Y = transform.Position.Y.Raw / 65536.0;
                    m.Unfinished = nav.HasTarget;
                    if (name == "G-harvest")
                        trace.WriteLine(JsonSerializer.Serialize(new { tick = world.Tick.Value, id = id.Value, stage = "state", x = transform.Position.X.Raw, y = transform.Position.Y.Raw, tx = nav.Target.X.Raw, ty = nav.Target.Y.Raw, vx = motion.CurrentVelocity.X.Raw, vy = motion.CurrentVelocity.Y.Raw, motion.PathIndex, motion.StuckTicks, motion.CompressionTicks, nav.PathDirty, state = world.Entities.Worker.Get(id).TaskState.ToString() }));
                }
                for (int i = 0; i < ids.Length; i++) for (int j = i + 1; j < ids.Length; j++)
                {
                    if (!world.Entities.Transform.Has(ids[i]) || !world.Entities.Transform.Has(ids[j])) continue;
                    double nominal = (FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[i]).Footprint) + FootprintRules.CollisionRadiusBuild(world.Entities.Navigation.Get(ids[j]).Footprint)).Raw / 65536.0;
                    minimumSeparationRatio = Math.Min(minimumSeparationRatio, FixVec2.Distance(world.Entities.Transform.Get(ids[i]).Position, world.Entities.Transform.Get(ids[j]).Position).Raw / 65536.0 / nominal);
                }
            }
            replay.FinalTick = world.Tick.Value; replay.ExpectedFinalHash = StateHasher.Hash(world);
            File.WriteAllBytes(Path.Combine(output, name + ".replay"), replay.Serialize());
            SimulationRunner playback = replay.CreateRunner(); playback.StepTicks(replay.FinalTick - playback.World.Tick.Value);
            bool replayMatches = StateHasher.Hash(playback.World) == replay.ExpectedFinalHash;
            if (!replayMatches) throw new InvalidOperationException(name + ": replay differs");
            File.WriteAllBytes(Path.Combine(output, name + "-final.snapshot"), SnapshotSerializer.Serialize(world));
            results.Add(new { name, ticks, units = metrics.Values, safetyCancels, stagingSamples, minimumSeparationRatio, replayMatches, hash = StateHasher.HashHex(world) });
            Console.WriteLine($"{name}: travel={metrics.Values.Sum(m => m.Travel):F3}, max destination distance={metrics.Values.Max(m => m.Distance):F3}, restarts={metrics.Values.Sum(m => m.StopsThenRestarts)}, reversals={metrics.Values.Sum(m => m.Reversals)}, unfinished={metrics.Values.Count(m => m.Unfinished)}, replay={replayMatches}");
        }
        File.WriteAllText(Path.Combine(output, "metrics.json"), JsonSerializer.Serialize(results, new JsonSerializerOptions { WriteIndented = true }));
        return 0;
    }
}
