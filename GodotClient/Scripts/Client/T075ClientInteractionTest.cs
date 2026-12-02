using System.Text.Json;
using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;
using LegoSpaceRTS.UI;

namespace LegoSpaceRTS.Client;

/// <summary>Real scene-tree input/GUI test. Only input events and clock stepping;
/// no calls to selection/command/controller actions, and no world mutation.</summary>
public partial class T075ClientInteractionTest : Node
{
    private T075MatchRoot _root = null!;
    private string _output = "";
    private readonly List<object> _steps = new();
    private readonly List<CommandEnvelope> _commands = new();
    private static bool _restarting;
    private static byte[]? _initial;
    private static string _matchHash = "";
    private static int _finalTick;
    private static int _humanCommands;
    private static int _aiCommands;
    private GodotSimBridge Bridge => _root.Bridge;
    private SimulationWorld World => Bridge.World;
    public void Configure(T075MatchRoot root, string output)
    {
        _root = root; _output = output;
        // Native focus is verified separately in the normal launcher. Keep OS
        // pointer motion from interleaving with synthesized GUI gestures here.
        root.GetWindow().SetFlag(Window.Flags.NoFocus, true);
        System.IO.Directory.CreateDirectory(output);
        Bridge.CommandQueued += c => _commands.Add(c);
        Callable.From(Begin).CallDeferred();
    }
    private void Check(bool condition, string message)
    { if (!condition) throw new InvalidOperationException(message); }
    private void Record(string name, object? detail = null)
    {
        object row = new { stage = name, tick = World.Tick.Value, selected = _root.Selection.Selected.Select(id => id.Value).ToArray(), detail };
        _steps.Add(row); GD.Print("T075 INPUT TEST: " + JsonSerializer.Serialize(row));
        System.IO.File.AppendAllText(System.IO.Path.Combine(_output, "interaction.jsonl"), JsonSerializer.Serialize(row) + "\n");
    }
    private async Task Frames(int count = 2)
    { for (int i = 0; i < count; i++) await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame); }
    private void Send(InputEvent ev) => GetViewport().PushInput(ev, true);
    private async Task Pointer(Vector2 position)
    {
        Send(new InputEventMouseMotion { Position = position, GlobalPosition = position }); await Frames();
    }
    private async Task Click(Vector2 position, MouseButton button = MouseButton.Left)
    {
        await Pointer(position);
        Send(new InputEventMouseButton { Position = position, GlobalPosition = position, ButtonIndex = button, Pressed = true });
        Send(new InputEventMouseButton { Position = position, GlobalPosition = position, ButtonIndex = button, Pressed = false });
        await Frames(12);
    }
    private Control Control(string name) => _root.FindChild(name, true, false) as Control ?? throw new InvalidOperationException("Missing UI: " + name);
    private Task Button(string name) => Click(Control(name).GetGlobalRect().GetCenter());
    private async Task Key(Key key, int frames = 2)
    {
        Input.ParseInputEvent(new InputEventKey { Keycode = key, PhysicalKeycode = key, Pressed = true }); await Frames(frames);
        Input.ParseInputEvent(new InputEventKey { Keycode = key, PhysicalKeycode = key, Pressed = false }); await Frames();
    }
    private async Task WorldClick(FixVec2 point, MouseButton button = MouseButton.Left, float height = 0)
    {
        Vector2 screen = _root.Camera.UnprojectPosition(point.ToWorld(height));
        Check(GetViewport().GetVisibleRect().HasPoint(screen), "World click is outside viewport: " + point);
        await Click(screen, button);
    }
    private async Task Select(EntityId id)
    {
        PresentationEntity entity = Bridge.Current!.Entities.Single(e => e.EntityId == id);
        await WorldClick(entity.Position, height: .5f);
        Check(_root.Selection.Selected.Count == 1 && _root.Selection.Selected[0] == id, "Physical input did not select entity " + id);
    }
    private async Task Minimap(FixVec2 point)
    {
        Control minimap = Control("MinimapSlot");
        Vector2 local = new(point.X.ToPresentationFloat() / 160f * minimap.Size.X, point.Y.ToPresentationFloat() / 160f * minimap.Size.Y);
        await Click(minimap.GlobalPosition + local);
    }
    private async Task Wait(Func<bool> predicate, int ticks, string label)
    {
        int end = World.Tick.Value + ticks;
        while (!predicate() && World.Tick.Value < end)
        {
            for (int i = 0; i < 10 && !predicate(); i++) Bridge.AdvanceOneTick();
            await Frames(1);
        }
        Check(predicate(), label + " timed out at " + World.Tick.Value);
        await Frames(3); Record(label);
    }
    private async Task Capture(string name)
    {
        await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
        Error result = GetViewport().GetTexture().GetImage().SavePng(System.IO.Path.Combine(_output, name + ".png"));
        Check(result == Error.Ok, "Screenshot failed: " + result);
    }
    private async void Begin()
    {
        try { await Run(); }
        catch (Exception e)
        {
            GD.PushError("T075 INPUT TEST FAIL: " + e);
            System.IO.File.WriteAllText(System.IO.Path.Combine(_output, "interaction-result.txt"), "FAIL\n" + e);
            AutomatedSmokeExit.Finish(this, 1);
        }
    }
    private async Task Run()
    {
        Bridge.SimulationPaused = true;
        await Frames(3);
        if (_restarting)
        {
            Check(_initial != null && _root.Match.Replay.InitialSnapshot.SequenceEqual(_initial), "Restart changed the deterministic opening.");
            Check(!_root.IsObserving && _root.PlayerInput.IsProcessing() && _root.Selection.IsProcessing(), "Restart did not restore human control.");
            Record("restart-input-PASS"); await Capture("10-restarted");
            string summary = JsonSerializer.Serialize(new { status = "PASS", finalTick = _finalTick, hash = _matchHash,
                humanCommands = _humanCommands, aiCommands = _aiCommands, replayMatched = true,
                actions = "play,camera,select,multi-select,deselect,move,harvest,delivery,invalid-build,build,production,attack,pause,resume,restart" }, new JsonSerializerOptions { WriteIndented = true });
            System.IO.File.WriteAllText(System.IO.Path.Combine(_output, "interaction-result.json"), summary);
            GD.Print("T075 INPUT TEST PASS " + summary); _restarting = false;
            AutomatedSmokeExit.Finish(this, 0); return;
        }
        _initial = _root.Match.Replay.InitialSnapshot;
        await Button("T075Play"); Bridge.SimulationPaused = true;
        Check(!_root.IsObserving && _root.PlayerInput.IsProcessingUnhandledInput() && _root.Selection.IsProcessing(), "Play did not enable human input.");
        Record("play-input-PASS", new { focus = GetWindow().HasFocus(), player = Bridge.PresentationViewerPlayer });
        int humanBeforeObserve = _commands.Count(c => c.PlayerSlot == 0);
        await Button("T075Observe"); Check(_root.IsObserving && !_root.PlayerInput.IsProcessingUnhandledInput(), "Observer still accepts human commands.");
        await Click(new Vector2(1100,500), MouseButton.Right);
        Check(_commands.Count(c => c.PlayerSlot == 0) == humanBeforeObserve, "Observer issued a human command.");
        await Button("T075Play"); Bridge.SimulationPaused = true; Record("observer-isolation-input-PASS");
        await Button("T075Help"); // dismiss initial help so it cannot obscure the field
        Vector3 cameraBefore = _root.Camera.Position; await Key(Godot.Key.Right, 6);
        Check(_root.Camera.Position.DistanceTo(cameraBefore) > .05f, "Keyboard camera did not move.");
        await Button("T075Economy");
        cameraBefore = _root.Camera.Position;
        Vector2 middle = new(1000,500);
        await Pointer(middle); Send(new InputEventMouseButton { Position=middle,GlobalPosition=middle,ButtonIndex=MouseButton.Middle,Pressed=true }); await Frames();
        await Pointer(middle+new Vector2(90,45)); Send(new InputEventMouseButton { Position=middle+new Vector2(90,45),GlobalPosition=middle+new Vector2(90,45),ButtonIndex=MouseButton.Middle,Pressed=false }); await Frames();
        Check(_root.Camera.Position.DistanceTo(cameraBefore)>.05f, "Middle drag did not pan.");
        float zoom = _root.Camera.ZoomCells; await Click(new Vector2(1000,500),MouseButton.WheelUp);
        Check(_root.Camera.ZoomCells < zoom, "Wheel did not zoom.");
        await Button("T075Economy"); Record("camera-input-PASS");
        EntityId crew = new(4), ore = new(13);
        Check(World.Entities.Ownership.Get(crew).PlayerSlot == 0, "Wrong human owner.");
        await Select(crew); await Capture("01-selected"); Record("select-input-PASS");
        await Button("Command0"); // actual Move button enters target mode
        await WorldClick(FixVec2.FromInts(65,77)); Bridge.AdvanceOneTick();
        await Wait(() => !World.Entities.Navigation.Get(crew).HasTarget && World.Tick.Value>10, 300, "move-button-input-PASS");
        await Key(Godot.Key.B); Check(_root.PlayerInput.BuildModeActive, "Build mode missing before cancellation.");
        await Key(Godot.Key.Escape); await Frames(8);
        Check(!_root.PlayerInput.BuildModeActive && _root.Selection.Selected.Count == 1 && _root.Selection.Selected[0] == crew, "Cancel build must preserve selection.");
        Record("cancel-build-input-PASS");
        FixVec2 before = World.Entities.Transform.Get(crew).Position;
        await WorldClick(FixVec2.FromInts(66, 78), MouseButton.Right);
        await Wait(() => !World.Entities.Transform.Get(crew).Position.Equals(before) && !World.Entities.Navigation.Get(crew).HasTarget, 350, "move-input-PASS");
        Check(_commands.Any(c => c.PlayerSlot == 0 && c.Type == SimCommandType.Move && c.Entities.Contains(crew)), "Move did not traverse command buffer.");
        cameraBefore = _root.Camera.Position; await Key(Godot.Key.C);
        Check(_root.Camera.Position.DistanceTo(cameraBefore) > .05f, "Center-selected did not move the camera.");
        await Button("T075Economy");
        await WorldClick(FixVec2.FromInts(76, 82)); Check(_root.Selection.Selected.Count == 0, "Empty click did not deselect.");
        Vector2 a = _root.Camera.UnprojectPosition(World.Entities.Transform.Get(new EntityId(5)).Position.ToWorld(.5f));
        Vector2 b = _root.Camera.UnprojectPosition(World.Entities.Transform.Get(new EntityId(6)).Position.ToWorld(.5f));
        Vector2 start = new(Mathf.Min(a.X,b.X)-20, Mathf.Min(a.Y,b.Y)-20), finish = new(Mathf.Max(a.X,b.X)+20,Mathf.Max(a.Y,b.Y)+20);
        await Pointer(start); Send(new InputEventMouseButton { Position=start, GlobalPosition=start, ButtonIndex=MouseButton.Left, Pressed=true });
        await Frames(); await Pointer(finish); Send(new InputEventMouseButton { Position=finish, GlobalPosition=finish, ButtonIndex=MouseButton.Left, Pressed=false }); await Frames();
        Check(_root.Selection.Selected.Contains(new EntityId(5)) && _root.Selection.Selected.Contains(new EntityId(6)), "Marquee did not select both Crew.");
        await Key(Godot.Key.Escape); Check(_root.Selection.Selected.Count == 0, "Escape did not deselect."); Record("multi-select-deselect-input-PASS");
        // Clear ordinary idle workers from the construction area by legally harvesting.
        foreach (uint id in new uint[]{3,5,6})
        { await Select(new EntityId(id)); await WorldClick(World.Entities.Transform.Get(new EntityId(14)).Position, MouseButton.Right); }
        await Select(crew); int bank = World.GetProcessedResourceTotal(0, ResourceType.Ore);
        await WorldClick(World.Entities.Transform.Get(ore).Position, MouseButton.Right);
        await Wait(() => World.Entities.ResourceCarrier.Get(crew).Amount == 8, 1000, "harvest-cargo-input-PASS");
        await Wait(() => World.Entities.ResourceCarrier.Get(crew).Amount == 0 && World.GetProcessedResourceTotal(0, ResourceType.Ore) >= bank + 8, 600, "harvest-delivery-input-PASS");
        Check(_commands.Any(c => c.PlayerSlot == 0 && c.Type == SimCommandType.Harvest), "Harvest did not reach command processing."); await Capture("02-delivery");
        await Select(crew); await Key(Godot.Key.B); Check(_root.PlayerInput.BuildModeActive, "B did not open Build Mode.");
        await Frames(8); await Button("Command2"); // actual contextual build UI: Service Bay
        Check(World.Content.TryGetBuilding(RockRaiderBasicAi.BayType, out BuildingDefinition bay), "Missing canonical Bay.");
        int buildCount = _commands.Count(c => c.PlayerSlot == 0 && c.Type == SimCommandType.Build);
        await WorldClick(T075MatchScenario.HumanStart); // occupied HQ must reject
        Check(_commands.Count(c => c.PlayerSlot == 0 && c.Type == SimCommandType.Build) == buildCount && _root.PlayerInput.BuildModeActive, "Invalid placement was accepted.");
        Record("invalid-placement-input-PASS", _root.PlayerInput.Feedback); await Capture("03-invalid-build");
        short ax = -1, ay = -1;
        for (short y = 81; y <= 92 && ax < 0; y++) for (short x = 62; x <= 74 && ax < 0; x++)
            if (ConstructionPlacement.Validate(World,0,new[]{crew},bay.Id,x,y,0).IsValid &&
                ServerCommandValidator.Validate(World,0,new CommandEnvelope(World.Tick.Next(),0,1,SimCommandType.Build,new[]{crew},FixVec2.FromInts(x,y),contentType:bay.Id))==NetworkCommandRejection.None) { ax=x; ay=y; }
        Check(ax >= 0, "No visible legal Bay placement in prepared human area.");
        FixVec2 center = new(Fix32.FromRatio(ax*2+bay.FootprintWidth,2)+Fix32.FromRatio(1,10), Fix32.FromRatio(ay*2+bay.FootprintHeight,2)+Fix32.FromRatio(1,10));
        await Minimap(center); // expose placement above the HUD through actual camera UI
        int buildOreBefore = World.GetProcessedResourceTotal(0, ResourceType.Ore);
        int incoming = World.Entities.Alive.Where(id => World.Entities.Ownership.TryGet(id,out Ownership own) && own.PlayerSlot==0 && World.Entities.ResourceReceiver.Has(id)).Sum(id => World.Entities.ResourceReceiver.Get(id).PendingHauledAmount);
        await WorldClick(center); Bridge.AdvanceOneTick(); await Frames(8);
        Record("placement-result", new { ax, ay, _root.PlayerInput.BuildStatus, _root.PlayerInput.Feedback });
        EntityId facility = World.Entities.Alive.Single(id => World.Entities.ConstructionSite.Has(id) && World.Entities.Ownership.Get(id).PlayerSlot == 0);
        Check(World.GetProcessedResourceTotal(0, ResourceType.Ore) == buildOreBefore + incoming - bay.OreCost, "Build cost was not charged exactly once.");
        await Capture("04-building");
        await Wait(() => World.Entities.Building.Get(facility).State == BuildingState.Completed, bay.BuildTicks + 500, "construction-input-PASS");
        await Select(facility); await Frames(10); await Capture("05-production-ui");
        Check(Control("Command3") is Button production && !production.Disabled, "Loader production UI unavailable: " + _root.PlayerInput.Feedback);
        int beforeProduction = World.GetProcessedResourceTotal(0, ResourceType.Ore);
        await Button("Command3"); Bridge.AdvanceOneTick();
        Check(World.Entities.Production.Get(facility).Count == 1, "Production click did not create a queue item.");
        Check(World.GetProcessedResourceTotal(0, ResourceType.Ore) < beforeProduction, "Production did not pay its cost.");
        EntityId loader = EntityId.None;
        await Wait(() => { loader = World.Entities.Alive.FirstOrDefault(id => World.Entities.Ownership.TryGet(id,out Ownership own) && own.PlayerSlot==0 && World.Entities.Selectable.TryGet(id,out Selectable sel) && sel.ContentType==RockRaiderBasicAi.ArmyType); return loader!=EntityId.None; }, 1100, "paid-production-input-PASS");
        await Select(loader); await Capture("06-produced-selected");
        // Public prepared-map northern route, avoiding the approaching AI army.
        foreach (FixVec2 waypoint in new[]{FixVec2.FromInts(82,65),FixVec2.FromInts(99,70)})
        {
            await Minimap(waypoint); await WorldClick(waypoint, MouseButton.Right);
            await Wait(() => !World.Entities.Navigation.Get(loader).HasTarget && FixVec2.Distance(World.Entities.Transform.Get(loader).Position,waypoint)<Fix32.FromInt(3), 1600, "offensive-move-input-PASS");
        }
        EntityId enemy = _root.Match.BotHq;
        Check(Bridge.Current!.Entities.Any(e => e.EntityId == enemy), "Enemy HQ is not currently visible to the human.");
        Fix32 hp = World.Entities.Health.Get(enemy).Current;
        await Minimap(T075MatchScenario.BotStart); await Key(Godot.Key.A);
        await WorldClick(World.Entities.Transform.Get(enemy).Position);
        Check(_commands.Any(c => c.PlayerSlot==0 && c.Type==SimCommandType.Attack && c.TargetEntity==enemy), "Attack cursor did not submit a legal Attack.");
        Bridge.AdvanceOneTick();
        Targeting orderedTarget = World.Entities.Targeting.Get(loader);
        Check(orderedTarget.CurrentTarget == enemy && orderedTarget.SelectionKind == TargetSelectionKind.DirectOrder,
            "Attack input was queued but did not become an authoritative direct order.");
        Record("direct-attack-state-PASS", new { attacker=loader.Value, target=enemy.Value, kind=orderedTarget.SelectionKind.ToString() });
        await Wait(() => World.Entities.Health.Get(enemy).Current < hp, 1400, "attack-damage-input-PASS");
        Record("actual-attack-damage", new { beforeRaw=hp.Raw, afterRaw=World.Entities.Health.Get(enemy).Current.Raw });
        await Capture("07-attack-damage");
        await Button("T075Pause"); Check(!Bridge.SimulationPaused, "Resume button did not resume.");
        int tick = World.Tick.Value; await Frames(8); Check(World.Tick.Value > tick, "Resume did not advance simulation.");
        await Button("T075Pause"); Check(Bridge.SimulationPaused, "Pause did not pause.");
        tick=World.Tick.Value; await Frames(5); Check(World.Tick.Value==tick, "Paused simulation advanced."); Record("pause-resume-input-PASS");
        byte[] replay = _root.Match.FinishReplay(World); ReplayLog tape = ReplayLog.Deserialize(replay);
        _matchHash = StateHasher.HashHex(World); _finalTick=World.Tick.Value;
        _humanCommands=tape.Commands.Count(c=>c.PlayerSlot==0); _aiCommands=tape.Commands.Count(c=>c.PlayerSlot==1);
        Check(_humanCommands>=6 && _aiCommands>10, "Both real player and AI must have acted.");
        SimulationRunner playback = tape.CreateRunnerAtTick(_finalTick);
        Check(StateHasher.HashHex(playback.World)==_matchHash, "Actual-input replay hash mismatch.");
        System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output,"human-vs-ai.replay"),replay);
        Record("human-and-ai-replay-PASS", new { hash=_matchHash, _humanCommands, _aiCommands });
        await Capture("08-before-restart");
        _restarting=true;
        Vector2 restart=Control("T075Restart").GetGlobalRect().GetCenter();
        await Pointer(restart); Send(new InputEventMouseButton { Position=restart,GlobalPosition=restart,ButtonIndex=MouseButton.Left,Pressed=true }); await Frames();
        Send(new InputEventMouseButton { Position=restart,GlobalPosition=restart,ButtonIndex=MouseButton.Left,Pressed=false });
        // The newly loaded scene's test verifies deterministic restart and exits.
    }
}
