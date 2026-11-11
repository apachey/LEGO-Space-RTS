// Diagnostic-only trace for the Stress60 corridor deadlock architecture review.
// Reads public SimCore state; never mutates the world outside normal ticks.
using System.Globalization;
using LegoSpaceRTS.SimCore;

CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
string mode = args.Length > 0 ? args[0] : "table";
if (mode == "lab") { Lab.Run(); return; }
int[] dumpTicks = args.Length > 1 ? args[1].Split(',').Select(int.Parse).ToArray() : new[] { 200, 600, 1500, 3000, 6999 };
int maxTick = dumpTicks.Max();
int subset = int.TryParse(Environment.GetEnvironmentVariable("STRESS_SUBSET"), out int sv) ? sv : 60;
SimulationRunner runner = new(subset == 60 ? ScenarioFactory.CreateStress60() : Lab.BuildSubset(subset, false));
SimulationWorld w = runner.World;
EntityId[] ids = ScenarioFactory.OwnedIds(w, 0);

static double D(Fix32 v) => v.Raw / 65536.0;

for (int t = 1; t <= maxTick; t++)
{
    runner.StepOneTick();
    if (mode == "series" && t % 100 == 0)
    {
        int moving = 0, stuck20 = 0, stuck100 = 0, idle = 0, east = 0, inGap = 0;
        foreach (EntityId id in ids)
        {
            Movement m = w.Entities.Movement.Get(id); NavigationAgent n = w.Entities.Navigation.Get(id); SimTransform tr = w.Entities.Transform.Get(id);
            if (!n.HasTarget) idle++;
            else if (m.StuckTicks >= 100) stuck100++;
            else if (m.StuckTicks >= 20) stuck20++;
            else moving++;
            double x = D(tr.Position.X);
            if (x > 84) east++; else if (x >= 76) inGap++;
        }
        Console.WriteLine($"t={t} moving={moving} stuck20={stuck20} stuck100={stuck100} done={idle} westOrIn={60 - east - inGap} inSpine={inGap} east={east} deadlocks={w.DeadlockDiagnostics} osc={w.OscillationDiagnostics} paths={w.PathRequestsProcessed}");
    }
    if (Array.IndexOf(dumpTicks, t) < 0 || mode == "series") continue;
    if (mode == "why") { Why.Dump(w, ids, t); continue; }
    if (mode == "waypoints")
    {
        Console.WriteLine($"=== tick {t}: current steering waypoint per mover (build cells)");
        foreach (var g in ids.Where(i => w.Entities.Navigation.Get(i).HasTarget && w.GetCorridor(i) is { } c && w.Entities.Movement.Get(i).PathIndex < c.Cells.Count)
            .GroupBy(i => { RouteCorridor c = w.GetCorridor(i)!; FixVec2 p = MapGrid.NavCellCenterToBuild(c.Cells[w.Entities.Movement.Get(i).PathIndex]); return (w.Entities.Navigation.Get(i).Footprint, D(p.X), D(p.Y)); })
            .OrderBy(g => g.Key.Item2).ThenBy(g => g.Key.Item3))
        {
            double minD = g.Min(i => D(FixVec2.Distance(w.Entities.Transform.Get(i).Position, new FixVec2(Fix32.FromRaw((int)(g.Key.Item2 * 65536)), Fix32.FromRaw((int)(g.Key.Item3 * 65536))))));
            Console.WriteLine($"wp=({g.Key.Item2:F2},{g.Key.Item3:F2}) fp={g.Key.Item1,-6} movers={g.Count(),2} stuck100={g.Count(i => w.Entities.Movement.Get(i).StuckTicks >= 100),2} closest={minD:F2} ids=[{string.Join(",", g.Select(i => i.Value))}]");
        }
        foreach (uint sample in new uint[] { 5, 19, 13, 45, 59 })
        {
            EntityId sid = ids.First(i => i.Value == sample); RouteCorridor? sc = w.GetCorridor(sid);
            if (sc is null) continue;
            Console.WriteLine($"corridor id={sample} fp={w.Entities.Navigation.Get(sid).Footprint}: " + string.Join(" -> ", sc.Cells.Select(c => { FixVec2 p = MapGrid.NavCellCenterToBuild(c); return $"({D(p.X):F1},{D(p.Y):F1})"; })));
        }
        continue;
    }
    Console.WriteLine($"=== tick {t} deadlocks={w.DeadlockDiagnostics} osc={w.OscillationDiagnostics} stuckRec={w.StuckRecoveryDiagnostics} paths={w.PathRequestsProcessed}");
    Console.WriteLine("id fp   x      y     tgtX   tgtY  dist  spd  state        stuck comp pi/len row stg near gap  nearState");
    foreach (EntityId id in ids.OrderBy(i => -w.Entities.Transform.Get(i).Position.X.Raw))
    {
        Movement m = w.Entities.Movement.Get(id); NavigationAgent n = w.Entities.Navigation.Get(id); SimTransform tr = w.Entities.Transform.Get(id);
        RouteCorridor? c = w.GetCorridor(id);
        EntityId near = EntityId.None; double gap = 1e9;
        foreach (EntityId o in ids)
        {
            if (o == id) continue;
            NavigationAgent on = w.Entities.Navigation.Get(o);
            double g = D(FixVec2.Distance(tr.Position, w.Entities.Transform.Get(o).Position)) - D(FootprintRules.CollisionRadiusBuild(n.Footprint)) - D(FootprintRules.CollisionRadiusBuild(on.Footprint));
            if (g < gap) { gap = g; near = o; }
        }
        int row = n.Formation.IsActive ? n.Formation.SlotIndex / Math.Max(1, n.Formation.Columns) : -1;
        bool staged = n.HasTarget && n.Formation.IsActive && (n.Formation.LastReflowTick >= 0);
        Movement nm = w.Entities.Movement.Get(near); NavigationAgent nn = w.Entities.Navigation.Get(near);
        string nearState = !nn.HasTarget ? "DONE" : nm.StuckTicks >= 20 ? "stuck" + nm.StuckTicks : "moving";
        Console.WriteLine($"{id.Value,2} {n.Footprint.ToString()[..2]} {D(tr.Position.X),7:F2} {D(tr.Position.Y),7:F2} {D(n.Target.X),7:F2} {D(n.Target.Y),7:F2} {D(FixVec2.Distance(tr.Position, n.Target)),6:F2} {D(m.CurrentSpeed),4:F2} {(n.HasTarget ? m.State.ToString() : "DONE"),-12} {m.StuckTicks,5} {m.CompressionTicks,4} {m.PathIndex,3}/{(c?.Cells.Count ?? 0),-3} {row,3} {(staged ? "S" : "-")}  {near.Value,3} {gap,5:F2} {nn.Footprint.ToString()[..2]}:{nearState}");
    }
}

// Re-evaluates LocalSeparationSystem's candidate rules for every long-stuck mover from
// public state (+ reflection for the internal PendingVelocity) and classifies why no move exists.
static class Why
{
    static readonly int[] Cos = { 65536, 63303, 63303, 56756, 56756, 46341, 46341, 32768, 32768, 0, 0, 32768, 0, -65536 };
    static readonly int[] Sin = { 0, 16962, -16962, 32768, -32768, 46341, -46341, 56756, -56756, 65536, -65536, 0, 0, 0 };
    static double D(Fix32 v) => v.Raw / 65536.0;
    static int Prio(EntityId a, NavigationAgent an, EntityId b, NavigationAgent bn)
    { int c = FootprintRules.MovementPriority(an.Footprint).CompareTo(FootprintRules.MovementPriority(bn.Footprint)); return c != 0 ? c : b.Value.CompareTo(a.Value); }
    static FixVec2 Rot(FixVec2 v, int c, int s) => new(Fix32.FromRaw((int)(((long)v.X.Raw * c - (long)v.Y.Raw * s) >> 16)), Fix32.FromRaw((int)(((long)v.X.Raw * s + (long)v.Y.Raw * c) >> 16)));

    public static void Dump(SimulationWorld w, EntityId[] ids, int tick)
    {
        var pending = (Dictionary<uint, FixVec2>)typeof(SimulationWorld).GetField("PendingVelocity", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)!.GetValue(w)!;
        FixVec2 Pend(EntityId i) => pending.TryGetValue(i.Value, out FixVec2 v) ? v : FixVec2.Zero;
        var outcome = new SortedDictionary<string, int>(); var reasons = new SortedDictionary<string, int>();
        Console.WriteLine($"=== tick {tick}: why long-stuck movers (StuckTicks>=100) cannot move");
        foreach (EntityId id in ids)
        {
            Movement m = w.Entities.Movement.Get(id); NavigationAgent n = w.Entities.Navigation.Get(id); SimTransform tr = w.Entities.Transform.Get(id);
            if (!n.HasTarget || m.StuckTicks < 100) continue;
            FixVec2 desired = m.DesiredMovement * SimClock.TickSeconds;
            if (desired.Equals(FixVec2.Zero)) { Add(outcome, "no-intent (waiting for path / staged)"); continue; }
            RouteCorridor? cor = w.GetCorridor(id);
            long bestScore = long.MaxValue; int best = -1; var local = new Dictionary<string, int>(); string blockers = "";
            for (int ci = 0; ci < 14; ci++)
            {
                FixVec2 cand = ci == 11 ? desired * Fix32.Half : ci == 12 ? FixVec2.Zero : Rot(desired, Cos[ci], Sin[ci]);
                FixVec2 exec = MovementKinematics.ExecutableStep(m, cand); FixVec2 imm = tr.Position + exec; NavCell cell = MapGrid.BuildToNav(imm);
                string? reject = null; long score = 0;
                if (!w.Pathfinder.IsPassable(cell, n.Footprint)) reject = "terrain/clearance";
                else if (cor != null && !cor.Contains(cell, m.PathIndex)) reject = "corridor-window";
                else
                {
                    long dot = ((long)cand.X.Raw * desired.X.Raw + (long)cand.Y.Raw * desired.Y.Raw) >> 16; score = -dot * 8 + (long)ci * (m.StuckTicks >= 20 ? 2 : 12) * 65536;
                    if (cand.Equals(FixVec2.Zero)) score += 65536;
                    foreach (EntityId o in ids)
                    {
                        if (o == id) continue; SimTransform ot = w.Entities.Transform.Get(o); NavigationAgent on = w.Entities.Navigation.Get(o); Movement om = w.Entities.Movement.Get(o);
                        Fix32 cur = FixVec2.Distance(tr.Position, ot.Position); if (D(cur) > 8) continue;
                        int pr = Prio(id, n, o, on); if (pr > 0) continue;
                        FixVec2 ostep = MovementKinematics.ExecutableStep(om, Pend(o));
                        Fix32 min = FootprintRules.CollisionRadiusBuild(n.Footprint) + FootprintRules.CollisionRadiusBuild(on.Footprint);
                        Fix32 allowed = m.CompressionTicks < 30 && om.CompressionTicks < 30 ? min * Fix32.FromRatio(85, 100) : min;
                        Fix32 next = FixVec2.Distance(imm, ot.Position + ostep); Fix32 esc = FixVec2.Distance(imm, ot.Position); bool yieldingEscape = esc > cur;
                        if (cur >= allowed && next < allowed && !yieldingEscape) { reject = "would-collide"; blockers += $" {o.Value}"; break; }
                        if (cur < allowed)
                        {
                            if (next < cur && !yieldingEscape) { reject = "overlapped:must-not-close"; blockers += $" {o.Value}"; break; }
                            if (esc <= cur && !cand.Equals(FixVec2.Zero)) { reject = "overlapped:must-separate-from-higher-priority"; blockers += $" {o.Value}"; break; }
                        }
                    }
                }
                if (reject != null) { if (ci != 12) Add(local, reject); continue; }
                if (score < bestScore) { bestScore = score; best = ci; }
            }
            string result;
            if (best == 12 || best < 0) { result = "A: every non-stop candidate rejected"; foreach (var kv in local) reasons[kv.Key] = reasons.GetValueOrDefault(kv.Key) + kv.Value; }
            else
            {
                // Final safety pass: who cancels this mover's chosen step?
                FixVec2 cand = best == 11 ? desired * Fix32.Half : Rot(desired, Cos[best], Sin[best]); FixVec2 step = MovementKinematics.ExecutableStep(m, cand); string veto = "";
                foreach (EntityId o in ids)
                {
                    if (o == id) continue; SimTransform ot = w.Entities.Transform.Get(o); NavigationAgent on = w.Entities.Navigation.Get(o); Movement om = w.Entities.Movement.Get(o);
                    Fix32 cur = FixVec2.Distance(tr.Position, ot.Position); if (D(cur) > 8) continue;
                    FixVec2 opend = Pend(o); FixVec2 ostep = MovementKinematics.ExecutableStep(om, opend);
                    Fix32 min = FootprintRules.CollisionRadiusBuild(n.Footprint) + FootprintRules.CollisionRadiusBuild(on.Footprint);
                    Fix32 allowed = m.CompressionTicks < 30 && om.CompressionTicks < 30 ? min * Fix32.FromRatio(85, 100) : min;
                    Fix32 proj = FixVec2.Distance(tr.Position + step, ot.Position + ostep);
                    bool unsafeStep = cur >= allowed ? proj < allowed : proj < cur; if (!unsafeStep) continue;
                    bool selfOwns = Prio(id, n, o, on) > 0;
                    bool cancelled = selfOwns ? !(!opend.Equals(FixVec2.Zero) && FixVec2.Distance(tr.Position, ot.Position + ostep) > cur ? false : !opend.Equals(FixVec2.Zero)) : !(FixVec2.Distance(tr.Position + step, ot.Position) > cur && !opend.Equals(FixVec2.Zero));
                    if (cancelled) { veto = selfOwns ? (opend.Equals(FixVec2.Zero) ? "B: right-of-way owner vetoed by STATIONARY lower-priority mover" : "B2: owner cancelled (yielder escaping)") : "C: yielder cancelled by final safety"; blockers = $" {o.Value}({on.Footprint},{(on.HasTarget ? "stuck" + om.StuckTicks : "DONE")})"; break; }
                }
                result = veto.Length > 0 ? veto : $"D: has a legal step (candidate {best}) — creeping/oscillating";
            }
            Add(outcome, result);
            Console.WriteLine($"id={id.Value,2} {n.Footprint,-6} pos=({D(tr.Position.X):F1},{D(tr.Position.Y):F1}) stuck={m.StuckTicks,4} comp={m.CompressionTicks,2} -> {result} | rejects: {string.Join(", ", local.Select(k => k.Key + "x" + k.Value))} | vs:{string.Join(" ", blockers.Split(' ', StringSplitOptions.RemoveEmptyEntries).Distinct())}");
        }
        Console.WriteLine("--- outcome histogram"); foreach (var kv in outcome) Console.WriteLine($"{kv.Value,3}  {kv.Key}");
        Console.WriteLine("--- rejected-candidate reasons across category A movers"); foreach (var kv in reasons) Console.WriteLine($"{kv.Value,4}  {kv.Key}");
    }
    static void Add(IDictionary<string, int> d, string k) => d[k] = d.TryGetValue(k, out int v) ? v + 1 : 1;
}

// Minimal-configuration experiments. Open flat map unless stated; canonical systems untouched.
static class Lab
{
    static double D(Fix32 v) => v.Raw / 65536.0;
    static EntityId Spawn(SimulationWorld w, FootprintClass fp, int x, int y)
    {
        FixVec2 p = FixVec2.FromInts(x, y); EntityId id = w.Entities.Create();
        w.Entities.Ownership.Set(id, new Ownership { PlayerSlot = 0 });
        w.Entities.Transform.Set(id, new SimTransform { Position = p, Orientation = Angle16.Zero });
        w.Entities.Movement.Set(id, new Movement { MaxSpeed = Fix32.FromInt(2), Acceleration = Fix32.FromInt(4), Deceleration = Fix32.FromInt(4), TurnRatePerTick = 4096, ReversePolicy = ReversePolicy.None, State = MovementState.Idle, LastPosition = p });
        w.Entities.Navigation.Set(id, new NavigationAgent { Footprint = fp, Layer = MovementLayer.Ground, Target = p, PathTopologyVersion = w.Map.TopologyVersion });
        w.Entities.Selectable.Set(id, new Selectable { IsSelectable = true, Kind = SelectableKind.CombatSupport });
        w.Entities.Vision.Set(id, new Vision { RadiusBuildCells = 8, LastFogX = -1, LastFogY = -1 });
        w.GetQueue(id); return id;
    }
    static void Move(SimulationWorld w, uint seq, FixVec2 target, params EntityId[] ids) => w.Commands.Enqueue(new CommandEnvelope(new SimTick(1), 0, seq, SimCommandType.Move, ids, target));

    static void Pair(string name, FootprintClass moverFp, FootprintClass parkedFp, bool moverFirst, int lateralOffsetTenths = 0)
    {
        SimulationWorld w = new(new MapGrid("map.lab.open"), 2);
        EntityId mover, parked;
        if (moverFirst) { mover = Spawn(w, moverFp, 20, 40); parked = Spawn(w, parkedFp, 40, 40); }
        else { parked = Spawn(w, parkedFp, 40, 40); mover = Spawn(w, moverFp, 20, 40); }
        if (lateralOffsetTenths != 0) { ref SimTransform t = ref w.Entities.Transform.Get(parked); t.Position = new FixVec2(Fix32.FromInt(40), Fix32.FromInt(40) + Fix32.FromRatio(lateralOffsetTenths, 10)); }
        w.Spatial.Rebuild(w.Entities); Move(w, 1, FixVec2.FromInts(60, 40), mover);
        SimulationRunner r = new(w); int arrived = -1;
        for (int t = 1; t <= 3000 && arrived < 0; t++) { r.StepOneTick(); if (!w.Entities.Navigation.Get(mover).HasTarget) arrived = t; }
        SimTransform mt = w.Entities.Transform.Get(mover); Movement mm = w.Entities.Movement.Get(mover);
        Console.WriteLine($"{name,-58} mover id={mover.Value} parked id={parked.Value} -> {(arrived >= 0 ? $"ARRIVED tick {arrived}" : $"STUCK FOREVER at ({D(mt.Position.X):F2},{D(mt.Position.Y):F2}) stuckTicks={mm.StuckTicks} deadlockDiag={w.DeadlockDiagnostics}")}");
    }

    static void Subset(string name, int count, bool homogeneous, int ticks = 7000)
    {
        SimulationWorld w = BuildSubset(count, homogeneous); EntityId[] ids = ScenarioFactory.OwnedIds(w, 0);
        SimulationRunner r = new(w); Dictionary<EntityId, FixVec2> targets = new();
        for (int t = 1; t <= ticks; t++) { r.StepOneTick(); if (t == 1) foreach (EntityId id in ids) targets[id] = w.Entities.Navigation.Get(id).Target; }
        Report(name, count, ticks, w, ids, targets);
    }

    // Stress60 phase 1 restricted to the first `count` grid slots, built with the fixture's own private helpers.
    public static SimulationWorld BuildSubset(int count, bool homogeneous)
    {
        SimulationWorld w = new(DevMapFactory.Create(), 2); PrototypeContentCatalog content = PrototypeContentFactory.CreateM2Catalog();
        var spawn = typeof(ScenarioFactory).GetMethod("SpawnPrototypeMover", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!;
        var fin = typeof(ScenarioFactory).GetMethod("FinalizeScenario", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!;
        for (int i = 0; i < count; i++) spawn.Invoke(null, new object[] { w, content, (byte)0, homogeneous ? FootprintClass.Medium : (FootprintClass)(i % 5), FixVec2.FromInts(20 + (i % 10) * 4, 58 + (i / 10) * 4) });
        fin.Invoke(null, new object[] { w });
        Move(w, 1, FixVec2.FromInts(138, 80), ScenarioFactory.OwnedIds(w, 0));
        return w;
    }

    static void Report(string name, int count, int ticks, SimulationWorld w, EntityId[] ids, Dictionary<EntityId, FixVec2> targets)
    {
        int done = 0, west = 0, staged = 0, stuck = 0;
        foreach (EntityId id in ids)
        {
            SimTransform tr = w.Entities.Transform.Get(id); NavigationAgent n = w.Entities.Navigation.Get(id); Movement m = w.Entities.Movement.Get(id);
            if (D(FixVec2.Distance(tr.Position, targets[id])) <= 1.0) done++;
            if (D(tr.Position.X) < 84) west++;
            if (n.HasTarget && n.Formation.IsActive && n.Formation.LastReflowTick >= 0) staged++;
            if (n.HasTarget && m.StuckTicks >= 100) stuck++;
        }
        Console.WriteLine($"{name,-34} movers={count,2} done@{ticks}={done,2} stillWestOfGap={west,2} heldBySequencer={staged,2} stuck100={stuck,2} deadlockDiag={w.DeadlockDiagnostics,3} osc={w.OscillationDiagnostics}");
    }

    public static void Run()
    {
        Console.WriteLine("--- L1: one mover, one PARKED friendly exactly on its straight line, open flat map, no walls");
        Pair("Huge mover vs parked Tiny (mover owns right-of-way)", FootprintClass.Huge, FootprintClass.Tiny, true);
        Pair("Tiny mover vs parked Huge (mover must yield)", FootprintClass.Tiny, FootprintClass.Huge, true);
        Pair("Medium mover(id1) vs parked Medium(id2): mover owns", FootprintClass.Medium, FootprintClass.Medium, true);
        Pair("Medium mover(id2) vs parked Medium(id1): mover yields", FootprintClass.Medium, FootprintClass.Medium, false);
        Pair("Huge mover vs parked Tiny offset 1.0 cell sideways", FootprintClass.Huge, FootprintClass.Tiny, true, 10);
        Pair("Huge mover vs parked Tiny offset 1.9 cells sideways", FootprintClass.Huge, FootprintClass.Tiny, true, 19);
        Console.WriteLine("--- L2: Stress60 phase 1 with only the first N grid slots (same map, same single Move)");
        foreach (int n in new[] { 5, 10, 15, 20, 30, 45, 60 }) Subset("mixed footprints", n, false);
        foreach (int n in new[] { 10, 20, 30, 60 }) Subset("all Medium (no priority classes)", n, true);
    }
}
