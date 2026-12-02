using Godot;
using LegoSpaceRTS.SimCore;
using LegoSpaceRTS.Presentation;
using System.Text.Json;

namespace LegoSpaceRTS.Client;

/// <summary>Delivered Godot GUI events. Synthetic gestures are explicitly not
/// evidence of physical macOS trackpad gesture recognition.</summary>
public partial class T075PlaygroundInputTest : Node
{
    private static int _phase;
    private static byte[]? _opening;
    private T075MatchRoot _root = null!;
    private string _output = "";
    private GodotSimBridge Bridge => _root.Bridge;
    private SimulationWorld World => Bridge.World;
    public void Configure(T075MatchRoot root, string output)
    {
        _root = root; _output = output; System.IO.Directory.CreateDirectory(output);
        if (DisplayServer.GetName() != "headless") GetWindow().SetFlag(Window.Flags.NoFocus, true);
        Callable.From(Begin).CallDeferred();
    }
    private void Check(bool ok, string message) { if (!ok) throw new InvalidOperationException(message); }
    private void Record(string stage) { GD.Print("T075 PLAYGROUND INPUT: " + stage); System.IO.File.AppendAllText(System.IO.Path.Combine(_output, "stages.txt"), stage + "\n"); }
    private async Task Frames(int n = 3) { for (int i = 0; i < n; i++) await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame); }
    private Control Control(string name) => _root.FindChild(name, true, false) as Control ?? throw new InvalidOperationException("Missing control " + name);
    private void Send(InputEvent ev) => GetViewport().PushInput(ev, true);
    private async Task Pointer(Vector2 p) { Send(new InputEventMouseMotion { Position = p, GlobalPosition = p }); await Frames(); }
    private async Task Click(Vector2 p)
    {
        await Pointer(p);
        Send(new InputEventMouseButton { Position = p, GlobalPosition = p, ButtonIndex = MouseButton.Left, Pressed = true });
        Send(new InputEventMouseButton { Position = p, GlobalPosition = p, ButtonIndex = MouseButton.Left, Pressed = false });
        await Frames(8);
    }
    private Task Button(string name) => Click(Control(name).GetGlobalRect().GetCenter());
    private async Task ReloadButton(string name)
    {
        Vector2 p = Control(name).GetGlobalRect().GetCenter(); await Pointer(p);
        Send(new InputEventMouseButton { Position = p, GlobalPosition = p, ButtonIndex = MouseButton.Left, Pressed = true }); await Frames();
        Send(new InputEventMouseButton { Position = p, GlobalPosition = p, ButtonIndex = MouseButton.Left, Pressed = false });
        // The old scene is removed by this release. Only the new scene may
        // await subsequent frames and verify the restored opening.
    }
    private async Task Key(Key key)
    {
        Input.ParseInputEvent(new InputEventKey { Keycode = key, PhysicalKeycode = key, Pressed = true }); await Frames();
        Input.ParseInputEvent(new InputEventKey { Keycode = key, PhysicalKeycode = key, Pressed = false }); await Frames();
    }
    private Task WorldClick(FixVec2 p, float height = 0) => Click(_root.Camera.UnprojectPosition(p.ToWorld(height)));
    private async Task Wait(Func<bool> done, int ticks, string label)
    {
        int limit = World.Tick.Value + ticks;
        do { for (int i = 0; i < 10 && !done(); i++) Bridge.AdvanceOneTick(); await Frames(1); } while (!done() && World.Tick.Value < limit);
        Check(done(), label + " at tick " + World.Tick.Value); Record(label);
    }
    private async Task Capture(string name)
    {
        if (DisplayServer.GetName() == "headless") return;
        await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
        Check(GetViewport().GetTexture().GetImage().SavePng(System.IO.Path.Combine(_output, name + ".png")) == Error.Ok, "Capture failed");
    }
    private async void Begin()
    {
        try { await Run(); }
        catch (Exception e)
        {
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output, "failure.snapshot"), SnapshotSerializer.Serialize(World));
            System.IO.File.WriteAllText(System.IO.Path.Combine(_output, "failure-state.txt"), AuthoritativeStateDumper.Dump(World));
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output, "failure.replay"), _root.Match.FinishReplay(World));
            System.IO.File.WriteAllText(System.IO.Path.Combine(_output, "failure-input.txt"), _root.PlayerInput.TargetPrompt + "\n" + _root.PlayerInput.Feedback + "\n" +
                string.Join("\n", _root.Match.Replay.Commands.Select(c => c.Type + " " + c.ExecutionTick + " target=" + c.TargetEntity + " point=" + c.TargetPosition)));
            GD.PushError("T075 PLAYGROUND INPUT FAIL " + e);
            System.IO.File.WriteAllText(System.IO.Path.Combine(_output, "result.json"), JsonSerializer.Serialize(new { status = "FAIL", phase = _phase, error = e.ToString() }));
            AutomatedSmokeExit.Finish(this, 1);
        }
    }
    private async Task Run()
    {
        Bridge.SimulationPaused = true; await Frames(4);
        if (_phase == 1)
        {
            Check(_root.IsPlayground && _opening!.SequenceEqual(_root.Match.Replay.InitialSnapshot), "Playground restart must restore the identical authored opening");
            _phase = 2; await ReloadButton("T075NormalMatch"); return;
        }
        if (_phase == 2)
        {
            Check(!_root.IsPlayground && World.Map.StableKey == T075MatchScenario.MapKey, "Normal match mode did not load");
            SimulationWorld initial = SnapshotSerializer.Deserialize(_root.Match.Replay.InitialSnapshot);
            Check(initial.Entities.Alive.Count(initial.Entities.Worker.Has) == 12 && !initial.Entities.Alive.Any(id => initial.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.ArmyType), "Test units contaminated normal match");
            Record("normal-match-isolation-PASS"); _phase = 3; await ReloadButton("T075Playground"); return;
        }
        if (_phase == 3)
        {
            Check(_root.IsPlayground && _opening!.SequenceEqual(_root.Match.Replay.InitialSnapshot), "Switching back did not restore test-only opening");
            await Capture("04-restarted-playground");
            var result = new { status = "PASS", source = "Godot Viewport.PushInput / Input.ParseInputEvent", physicalTrackpadTested = false,
                renderer = DisplayServer.GetName(), modes = "normal human-vs-AI / isolated movement playground", replay = "matched", units = "6 Crew + 3 Loader Dozer" };
            System.IO.File.WriteAllText(System.IO.Path.Combine(_output, "result.json"), JsonSerializer.Serialize(result, new JsonSerializerOptions { WriteIndented = true }));
            GD.Print("T075 PLAYGROUND INPUT PASS"); _phase = 0; AutomatedSmokeExit.Finish(this, 0); return;
        }
        Check(_root.IsPlayground && World.Map.StableKey == T075MovementPlaygroundScenario.MapKey, "Expected explicit playground mode");
        _opening = _root.Match.Replay.InitialSnapshot;
        EntityId[] crew = ScenarioFactory.OwnedIds(World, 0).Where(World.Entities.Worker.Has).ToArray();
        EntityId[] loaders = ScenarioFactory.OwnedIds(World, 0).Where(id => World.Entities.Selectable.Get(id).ContentType == RockRaiderBasicAi.ArmyType).ToArray();
        Check(crew.Length == 6 && loaders.Length == 3, "Required immediate test units unavailable");
        await Capture("01-playground-opening"); await Button("T075Help");
        await Button("T075SelectCrew"); Check(_root.Selection.Selected.SequenceEqual(crew), "Crew selection button failed");
        int commands = _root.Match.Replay.Commands.Count; EntityId[] selected = _root.Selection.Selected.ToArray();
        Vector2 worldPointer = new(1100, 430); await Pointer(worldPointer);
        Vector3 camera = _root.Camera.GlobalPosition;
        Send(new InputEventPanGesture { Position = worldPointer, Delta = new Vector2(2, -1) }); await Frames();
        Check(_root.Camera.GlobalPosition.DistanceTo(camera) > .05f, "Pan gesture ignored");
        float zoom = _root.Camera.ZoomCells;
        Send(new InputEventMagnifyGesture { Position = worldPointer, Factor = 1.2f }); await Frames(50);
        Check(_root.Camera.ZoomCells < zoom && _root.Camera.ZoomCells > zoom * .9f, "Smooth pinch/sensitivity invalid");
        zoom = _root.Camera.ZoomCells;
        Send(new InputEventMouseButton { Position = worldPointer, GlobalPosition = worldPointer, ButtonIndex = MouseButton.WheelUp, Factor = .25f, Pressed = true });
        Send(new InputEventMouseButton { Position = worldPointer, GlobalPosition = worldPointer, ButtonIndex = MouseButton.WheelUp, Factor = .25f, Pressed = false });
        await Frames(50);
        Check(_root.Camera.ZoomCells < zoom && _root.Camera.ZoomCells > zoom * .99f, "Fractional wheel factor became a full discrete jump");
        Check(_root.Selection.Selected.SequenceEqual(selected) && _root.Match.Replay.Commands.Count == commands, "Camera gestures changed selection or issued orders");
        Vector2 ui = Control("T075Help").GetGlobalRect().GetCenter(); await Pointer(ui);
        camera = _root.Camera.GlobalPosition; zoom = _root.Camera.ZoomCells;
        Send(new InputEventPanGesture { Position = ui, Delta = new Vector2(4, 4) });
        Send(new InputEventMagnifyGesture { Position = ui, Factor = 2 }); await Frames(12);
        Check(_root.Camera.GlobalPosition.DistanceTo(camera) < .001f && Mathf.Abs(_root.Camera.ZoomCells - zoom) < .001f, "Gesture over menu moved the world");
        await Pointer(worldPointer);
        Send(new InputEventMouseButton { Position = worldPointer, ButtonIndex = MouseButton.Left, Pressed = true }); await Frames();
        Check(_root.Selection.IsDragging, "Primary marquee did not start");
        Send(new InputEventPanGesture { Position = worldPointer, Delta = new Vector2(.1f, .1f) }); await Frames();
        Send(new InputEventMouseButton { Position = worldPointer, ButtonIndex = MouseButton.Left, Pressed = false }); await Frames();
        Check(!_root.Selection.IsDragging && _root.Selection.Selected.SequenceEqual(selected), "Gesture completed an accidental selection");
        await Button("T075ZoomOut"); await Frames(30); await Button("T075ZoomIn"); await Frames(30);
        zoom = _root.Camera.ZoomCells; await Key(Godot.Key.Minus); await Frames(40); Check(_root.Camera.ZoomCells > zoom, "Keyboard zoom missing");
        Record("synthetic-pan-pinch-fractional-wheel-UI-focus-and-primary-marquee-PASS");
        await Button("T075SelectCrew"); await Key(Godot.Key.M); await WorldClick(FixVec2.FromInts(68, 78)); Bridge.AdvanceOneTick();
        await Wait(() => crew.All(id => !World.Entities.Navigation.Get(id).HasTarget), 1000, "primary-Move-mode-PASS");
        await Key(Godot.Key.G); await WorldClick(FixVec2.FromInts(64, 73), .5f); Bridge.AdvanceOneTick();
        Check(_root.Match.Replay.Commands.Any(c => c.Type == SimCommandType.Harvest && c.Entities.Length == 6), "Gather mode did not submit six legal workers");
        int[] deliveries = new int[6]; byte[] cargo = crew.Select(id => World.Entities.ResourceCarrier.Get(id).Amount).ToArray();
        int end = World.Tick.Value + 1800;
        while (deliveries.Any(v => v == 0) && World.Tick.Value < end)
        {
            for (int t = 0; t < 10; t++)
            {
                Bridge.AdvanceOneTick();
                for (int i = 0; i < crew.Length; i++) { byte amount = World.Entities.ResourceCarrier.Get(crew[i]).Amount; if (amount < cargo[i]) deliveries[i] += cargo[i] - amount; cargo[i] = amount; }
            }
            await Frames(1);
        }
        Check(deliveries.All(v => v > 0), "Each playground worker must physically deliver"); Record("primary-Gather-mode-and-six-deliveries-PASS"); await Capture("02-harvesting");
        await Button("T075SelectLoaders"); Check(_root.Selection.Selected.SequenceEqual(loaders), "Three Loader Dozers unavailable");
        // The same real units maneuver through the authored obstacle area.
        await Button("T075Obstacles");
        commands = _root.Match.Replay.Commands.Count;
        await Key(Godot.Key.M); await WorldClick(FixVec2.FromInts(72, 70)); Bridge.AdvanceOneTick();
        Check(_root.Match.Replay.Commands.Count == commands + 1 && _root.Match.Replay.Commands.Last().Type == SimCommandType.Move, "Obstacle Move did not pass actual UI routing");
        await Wait(() => loaders.All(id => !World.Entities.Navigation.Get(id).HasTarget), 1500, "three-Loader-movement-PASS");
        await Button("T075SelectLoaders"); await Button("T075EnemyHq");
        commands = _root.Match.Replay.Commands.Count;
        await Key(Godot.Key.M); await WorldClick(FixVec2.FromInts(86, 80)); Bridge.AdvanceOneTick();
        Check(_root.Match.Replay.Commands.Count == commands + 1 && _root.Match.Replay.Commands.Last().Type == SimCommandType.Move, "Return Move did not pass actual UI routing");
        await Wait(() => loaders.All(id => !World.Entities.Navigation.Get(id).HasTarget), 1500, "three-Loader-return-PASS");
        await Button("T075SelectLoaders"); await Button("T075EnemyHq");
        EntityId enemy = World.Entities.Alive.Single(id => World.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.HqType && World.Entities.Ownership.Get(id).PlayerSlot == 1);
        await Capture("03a-before-attack");
        await Key(Godot.Key.A); await WorldClick(World.Entities.Transform.Get(enemy).Position, .5f); Bridge.AdvanceOneTick();
        Check(_root.Match.Replay.Commands.Last().Type == SimCommandType.Attack && _root.Match.Replay.Commands.Last().TargetEntity == enemy,
            "Attack input did not hit the visible HQ: " + _root.PlayerInput.Feedback);
        await Wait(() => loaders.All(id => World.Entities.Weapon.Get(id).FireSequence > 0), 1200, "three-Loader-primary-Attack-mode-PASS");
        Check(World.Entities.Health.Get(enemy).Current < World.Entities.Health.Get(enemy).Maximum, "HQ was not damaged"); await Capture("03-three-loader-attack");
        byte[] bytes = _root.Match.FinishReplay(World); ReplayLog tape = ReplayLog.Deserialize(bytes); SimulationRunner replay = tape.CreateRunner(); replay.StepTicks(tape.FinalTick - replay.World.Tick.Value);
        Check(StateHasher.Hash(replay.World) == tape.ExpectedFinalHash, "Playground input replay mismatch");
        System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output, "playground.replay"), bytes); Record("authoritative-command-replay-PASS");
        _phase = 1; await ReloadButton("T075Restart");
    }
}
