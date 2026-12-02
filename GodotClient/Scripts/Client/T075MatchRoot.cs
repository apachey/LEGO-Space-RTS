using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;
using LegoSpaceRTS.UI;

namespace LegoSpaceRTS.Client;

/// <summary>The actual playable client; the smoke uses this same opening,
/// command adapter, presentation and outcome, with accelerated tick stepping.</summary>
public partial class T075MatchRoot : Node3D
{
    private GodotSimBridge _bridge = null!;
    private T075MatchDriver _match = null!;
    private RtsCameraController _camera = null!;
    private SelectionController _selection = null!;
    private RtsInputController _input = null!;
    private FogPresenter _fog = null!;
    private BasicHud _hud = null!;
    private Label _status = null!;
    private Label _hauling = null!;
    private Label _help = null!;
    private Button _pauseButton = null!;
    private static bool? _requestedPlayground;
    private bool _playground;
    public bool IsPlayground => _playground;
    public GodotSimBridge Bridge => _bridge;
    public SelectionController Selection => _selection;
    public RtsInputController PlayerInput => _input;
    public RtsCameraController Camera => _camera;
    public BasicHud Hud => _hud;
    public T075MatchDriver Match => _match;
    public bool IsObserving => _observing;
    private bool _smoke, _finished, _observing = true, _followArmy = true;
    private int _printed, _framesWaiting;
    private string? _captureDirectory, _pendingCapture;
    private readonly HashSet<string> _captured = new();
    private readonly Dictionary<uint, Label3D> _entityLabels = new();
    private readonly Dictionary<uint, byte> _lastCargo = new();
    private readonly Dictionary<uint, int> _delivered = new();
    private string _output = ProjectSettings.GlobalizePath("res://../Artifacts/T075-PlaySessions/" + DateTime.UtcNow.ToString("yyyyMMddTHHmmssfffZ") + "/Godot");

    public override void _Ready()
    {
        Engine.MaxFps = 60;
        GetWindow().Title = "LEGO Space RTS • T075 • Rock Raiders проти AI";
        string[] args = OS.GetCmdlineUserArgs(); _smoke = args.Contains("--t075-smoke");
        _playground = _requestedPlayground ?? (args.Contains("--t075-playground") || args.Contains("--t075-playground-test"));
        _requestedPlayground = _playground;
        if (_playground) GetWindow().Title = "LEGO Space RTS • Полігон руху — ТІЛЬКИ ТЕСТ";
        int capture = Array.IndexOf(args, "--t075-capture-dir");
        if (capture >= 0 && capture + 1 < args.Length) _captureDirectory = args[capture + 1];
        int output = Array.IndexOf(args, "--t075-output");
        if (output >= 0 && output + 1 < args.Length) _output = args[output + 1];
        InputBindings.ConfigureDefaults();
        PrototypeContentCatalog content = Godot.FileAccess.FileExists(RuntimeScenarioLoader.ContentPath)
            ? PrototypeContentCodec.Read(Godot.FileAccess.GetFileAsBytes(RuntimeScenarioLoader.ContentPath)) : PrototypeContentFactory.CreateM2Catalog();
        SimulationWorld world = _playground ? T075MovementPlaygroundScenario.Create(content) : T075MatchScenario.Create(content);
        _bridge = new(); AddChild(_bridge); _bridge.Configure(world, content.ContentHash); _bridge.ValidatePlayerCommands = true;
        _match = new(world);
        if (!_playground) _bridge.BeforeSimulationTick += w => _match.BeforeTick(w, _bridge.Enqueue);
        _bridge.CommandQueued += _match.RecordCommand;
        _bridge.AfterSimulationTick += AfterTick;
        _camera = new(); AddChild(_camera);
        _selection = new(); AddChild(_selection); _selection.Configure(_bridge, _camera);
        _input = new(); AddChild(_input); _input.Configure(_bridge, _selection, _camera);
        MapPresenter map = new(); AddChild(map); map.Configure(world);
        UnitViewManager views = new(); AddChild(views); views.Configure(_bridge, _selection, _input.Groups);
        _fog = new(); AddChild(_fog); _fog.Configure(_bridge);
        _hud = new(); AddChild(_hud); _hud.Configure(_bridge, _selection, _input, _camera);
        M7LightingRig.AddNeutralGameplayRig(this);
        BuildReviewControls(); SetObservation(_smoke);
        if (args.Contains("--t075-input-test"))
        { T075ClientInteractionTest test = new(); AddChild(test); test.Configure(this, _output); }
        if (args.Contains("--t075-movement-review"))
        { T075MovementReview test = new(); AddChild(test); test.Configure(this, _output); }
        if (args.Contains("--t075-playground-test"))
        { T075PlaygroundInputTest test = new(); AddChild(test); test.Configure(this, _output); }
        string traceDirectory = OS.GetEnvironment("T075_INPUT_TRACE");
        if (!string.IsNullOrEmpty(traceDirectory))
        {
            T075ClientProbe probe = new(); AddChild(probe);
            probe.Configure(traceDirectory, _bridge, _selection, _input, _camera, () => _observing);
        }
        _bridge.SimulationPaused = _smoke;
        if (_captureDirectory != null) { System.IO.Directory.CreateDirectory(_captureDirectory); _pendingCapture = "opening"; }
        GD.Print(_playground ? "T075 PLAYGROUND: TEST ONLY — 6 Crew, 3 Loader Dozers, receiver, Ore, enemy HQ; normal authoritative systems, no bot."
            : "T075 MATCH: 500 Ore / 120 Energy / 0 Crystal, 6 Crew and HQ per side; legal commands only.");
    }
    private void BuildReviewControls()
    {
        CanvasLayer layer = new() { Name = "T075ReviewControls", Layer = 30 }; AddChild(layer);
        PanelContainer panel = new() { Name = "MatchPanel", Position = new Vector2(18, 72), CustomMinimumSize = new Vector2(430, 0) }; layer.AddChild(panel);
        VBoxContainer box = new(); panel.AddChild(box);
        HBoxContainer modes = new(); box.AddChild(modes);
        Button normal = new() { Name = "T075NormalMatch", Text = "Звичайний матч проти AI", FocusMode = Control.FocusModeEnum.None };
        Button playground = new() { Name = "T075Playground", Text = "Полігон руху — ТЕСТ", FocusMode = Control.FocusModeEnum.None };
        modes.AddChild(normal); modes.AddChild(playground);
        normal.Pressed += () => RestartInMode(false);
        playground.Pressed += () => RestartInMode(true);
        _status = new Label { MouseFilter = Control.MouseFilterEnum.Ignore }; box.AddChild(_status);
        HBoxContainer buttons = new(); box.AddChild(buttons);
        Button AddButton(string name, string text, Action action)
        {
            Button button = new() { Name = name, Text = text, FocusMode = Control.FocusModeEnum.None };
            buttons.AddChild(button); button.Pressed += action; return button;
        }
        AddButton("T075Play", "Грати", () => SetObservation(false));
        AddButton("T075Observe", "Огляд AI", () => SetObservation(true)).Disabled = _playground;
        AddButton("T075Economy", "База", () =>
        { _followArmy = false; _camera.FrameGroundPointAtViewport((_observing ? T075MatchScenario.BotStart : T075MatchScenario.HumanStart).ToWorld(), new Vector2(.57f,.3f), 72); });
        AddButton("T075Help", "Керування", () => _help.Visible = !_help.Visible);
        _pauseButton = AddButton("T075Pause", "Пауза", () => _bridge.SimulationPaused = !_bridge.SimulationPaused);
        AddButton("T075Restart", "Спочатку", () => RestartInMode(_playground));
        HBoxContainer camera = new(); box.AddChild(camera);
        void CameraButton(string name, string text, Action action)
        { Button b = new() { Name = name, Text = text, FocusMode = Control.FocusModeEnum.None }; camera.AddChild(b); b.Pressed += action; }
        CameraButton("T075ZoomIn", "+", () => _camera.ZoomIncrement(1));
        CameraButton("T075ZoomOut", "−", () => _camera.ZoomIncrement(-1));
        CameraButton("T075Center", "До вибраних [C]", CenterSelection);
        camera.AddChild(new Label { Text = "Чутливість", MouseFilter = Control.MouseFilterEnum.Ignore });
        HSlider sensitivity = new() { Name = "T075ZoomSensitivity", MinValue = .05, MaxValue = 1, Step = .05, Value = _camera.ZoomSensitivity,
            CustomMinimumSize = new Vector2(90, 0), FocusMode = Control.FocusModeEnum.None, TooltipText = "Чутливість масштабу; типово ¼ попередньої" };
        camera.AddChild(sensitivity); sensitivity.ValueChanged += value => _camera.ZoomSensitivity = (float)value;
        if (_playground)
        {
            HBoxContainer previous = buttons;
            buttons = new HBoxContainer(); box.AddChild(buttons);
            AddButton("T075SelectCrew", "6 Crew", () => SelectPlaygroundUnits(false));
            AddButton("T075SelectLoaders", "3 Loader Dozer", () => SelectPlaygroundUnits(true));
            AddButton("T075Obstacles", "Перешкоди", () => _camera.FrameGroundPointAtViewport(FixVec2.FromInts(78, 70).ToWorld(), new Vector2(.6f, .4f), 60));
            AddButton("T075EnemyHq", "Ворожий HQ", () => _camera.FrameGroundPointAtViewport(FixVec2.FromInts(96, 82).ToWorld(), new Vector2(.6f, .4f), 60));
            buttons = previous;
        }
        _help = new Label { MouseFilter = Control.MouseFilterEnum.Ignore,
            Text = (_playground ? "ПОЛІГОН РУХУ — ТІЛЬКИ ТЕСТ • AI вимкнено\n6 Crew / 3 Loader доступні одразу кнопками вище.\n" : "Ви — Rock Raiders (бірюзові). AI — червоні.\n") +
                "Клік / рамка: вибір • Shift: додати • Esc: скасувати\nM: рух • G: збір • A: атака → один клік по цілі\nE: ремонт / взаємодія • B: споруда → клік • R: повернути\nДва пальці / стрілки: камера • pinch / ±: масштаб\nКнопки наказів унизу; ПКМ — додаткова контекстна дія.\n" +
                (_playground ? "Зліва: руда й приймальний HQ • справа: ворожий HQ.\nПерешкоди й проходи: вище та праворуч унизу." : "Service Bay → Loader Dozer • ціль: знищити HQ AI.") };
        _help.AddThemeFontSizeOverride("font_size",14); box.AddChild(_help);
        _hauling = new Label { MouseFilter = Control.MouseFilterEnum.Ignore };
        _hauling.AddThemeFontSizeOverride("font_size",14); box.AddChild(_hauling);
    }
    private void SetObservation(bool observing)
    {
        if (_playground) observing = false;
        _input.SuspendInput();
        _followArmy = true;
        _observing = observing; _bridge.PresentationViewerPlayer = observing ? (byte)1 : (byte)0;
        _bridge.RefreshPresentationNow(); _selection.SetSelection(Array.Empty<EntityId>());
        _input.SetProcessUnhandledInput(!observing); _selection.SetProcessUnhandledInput(!observing);
        _input.SetProcess(!observing); _selection.SetProcess(!observing);
        _camera.SetProcess(!observing);
        _camera.SetProcessUnhandledInput(!observing);
        _hauling.Visible = observing;
        _help.Visible = !observing; // observation follows the army, without edge-pan drift
        _hud.Visible = !observing; _fog.SetFogVisible(!observing);
        _camera.FrameGroundPointAtViewport((observing ? T075MatchScenario.BotStart : T075MatchScenario.HumanStart).ToWorld(), new Vector2(.57f,.3f), 72);
        if (_playground) _camera.FrameGroundPointAtViewport(T075MovementPlaygroundScenario.Focus.ToWorld(), new Vector2(.6f, .4f), 60);
        if (!observing) _selection.SetSelection(ScenarioFactory.OwnedIds(_bridge.World, 0).Where(_bridge.World.Entities.Worker.Has).ToArray());
    }
    private void RestartInMode(bool playground)
    { _requestedPlayground = playground; GetTree().ReloadCurrentScene(); }
    private void CenterSelection()
    {
        Vector3 sum = Vector3.Zero; int count = 0;
        foreach (EntityId id in _selection.Selected)
            if (_bridge.World.Entities.Transform.TryGet(id, out SimTransform t)) { sum += t.Position.ToWorld(); count++; }
        if (count > 0) _camera.CenterOn(sum / count);
    }
    private void SelectPlaygroundUnits(bool loaders)
    {
        if (!_playground) return;
        if (_observing) SetObservation(false);
        _selection.SetSelection(_bridge.World.Entities.Alive.Where(id => _bridge.World.Entities.Ownership.TryGet(id, out Ownership o) && o.PlayerSlot == 0 &&
            _bridge.World.Entities.Selectable.TryGet(id, out Selectable s) && (loaders ? s.ContentType == RockRaiderBasicAi.ArmyType : s.Kind == SelectableKind.Worker)));
        CenterSelection();
    }
    private void AfterTick(SimulationWorld world)
    {
        foreach (EntityId id in world.Entities.Alive)
            if (world.Entities.Worker.Has(id) && world.Entities.ResourceCarrier.TryGet(id, out ResourceCarrier cargo))
            {
                if (_lastCargo.TryGetValue(id.Value, out byte prior) && cargo.Amount < prior)
                    _delivered[id.Value] = _delivered.GetValueOrDefault(id.Value) + prior - cargo.Amount;
                _lastCargo[id.Value] = cargo.Amount;
            }
        _match.AfterTick(world);
        if (_match.Complete) _bridge.SimulationPaused = true;
        while (_printed < _match.Events.Count) GD.Print("T075 " + _match.Events[_printed++]);
    }
    public override void _Process(double delta)
    {
        if (_finished) return;
        UpdateEntityLabels();
        if (_pendingCapture != null)
        {
            _bridge.SimulationPaused = true;
            if (++_framesWaiting < 3) return;
            string name = _pendingCapture; _pendingCapture = null; _framesWaiting = 0;
            Image frame = GetViewport().GetTexture().GetImage();
            Error saved = frame.SavePng(System.IO.Path.Combine(_captureDirectory!, name + ".png"));
            if (saved != Error.Ok) throw new InvalidOperationException("T075 screenshot failed: " + saved);
            _captured.Add(name); _bridge.SimulationPaused = _smoke;
            if (name == "opening")
            { SetObservation(false); _camera.SetProcess(false); _pendingCapture = "human-controls"; return; }
            if (name == "human-controls") SetObservation(true);
        }
        if (_smoke)
            for (int i = 0; i < 40 && !_match.Complete && _bridge.World.Tick.Value < 12000; i++)
            {
                _bridge.AdvanceOneTick();
                if (PrepareCapture()) break;
            }
        _pauseButton.Text = _bridge.SimulationPaused ? "Продовжити" : "Пауза";
        _status.Text = _observing
            ? $"ОГЛЯД AI • накази вимкнені • {_bridge.World.Tick.Value / 20}s\n{_match.Bot.Status}"
            : $"{(_playground ? "ПОЛІГОН РУХУ — ТІЛЬКИ ТЕСТ" : "ВИ: ROCK RAIDERS • ЦІЛЬ: HQ AI")} • {_bridge.World.Tick.Value / 20}s\n{_input.TargetPrompt}\n{_input.Feedback}";
        UpdateHaulingStatus();
        if (_observing && _followArmy && _match.ArmyTick > 0 && _pendingCapture == null)
        {
            Vector3 center = Vector3.Zero; int count = 0;
            foreach (PresentationEntity entity in _bridge.Current!.Entities)
                if (entity.Owner == 1 && entity.ContentType == RockRaiderBasicAi.ArmyType && !entity.IsDestroyed)
                { center += entity.Position.ToWorld(); count++; }
            if (count > 0) _camera.CenterOn(center / count);
        }
        if (_pendingCapture == null && (_match.Complete || (_smoke && _bridge.World.Tick.Value >= 12000))) Finish();
    }
    private static string WorkerAction(Worker worker) => worker.TaskState switch
    {
        WorkerTaskState.MovingToResource => "до руди",
        WorkerTaskState.Mining => "збирає",
        WorkerTaskState.ReturningToReceiver => "до HQ",
        WorkerTaskState.AwaitingDelivery => "шукає приймач",
        _ => "очікує / будує"
    };
    private void UpdateHaulingStatus()
    {
        SimulationWorld world = _bridge.World; byte player = _observing ? (byte)1 : (byte)0;
        List<string> rows = new(); bool stalled = false;
        foreach (EntityId id in world.Entities.Alive)
        {
            if (!world.Entities.Ownership.TryGet(id, out Ownership owner) || owner.PlayerSlot != player || !world.Entities.Worker.TryGet(id, out Worker worker)) continue;
            ResourceCarrier cargo = world.Entities.ResourceCarrier.Get(id); Movement move = world.Entities.Movement.Get(id);
            bool waiting = world.Entities.Navigation.Get(id).HasTarget && move.StuckTicks > 100; stalled |= waiting;
            rows.Add($"Crew {id.Value}: {cargo.Amount}/{cargo.Capacity} • {WorkerAction(worker)} • здав {_delivered.GetValueOrDefault(id.Value)}" +
                (waiting ? $" • РУХ ЗАТРИМАНО {move.StuckTicks / 20}s" : ""));
        }
        _hauling.Text = string.Join("\n", rows);
        _hauling.Modulate = stalled ? new Color(1f, .65f, .35f) : Colors.White;
    }
    private void UpdateEntityLabels()
    {
        if (_bridge.Current == null) return;
        HashSet<uint> live = new();
        foreach (PresentationEntity entity in _bridge.Current.Entities)
        {
            if (entity.IsDestroyed) continue;
            string text = entity.ContentType == RockRaiderBasicAi.HqType ? "HQ" :
                entity.ContentType == RockRaiderBasicAi.BayType ? "Service Bay" :
                entity.ContentType == RockRaiderBasicAi.ArmyType ? "Loader Dozer" :
                entity.SelectableKind == SelectableKind.Worker ? "Crew" : "Руда";
            if (entity.IsConstructionSite) text += $" {entity.ConstructionProgressBasisPoints / 100}%";
            if (entity.Owner == (_observing ? (byte)1 : (byte)0) && _bridge.World.Entities.Worker.TryGet(entity.EntityId, out Worker worker) && _bridge.World.Entities.ResourceCarrier.TryGet(entity.EntityId, out ResourceCarrier cargo))
                text = $"Crew {entity.EntityId.Value} • {cargo.Amount}/{cargo.Capacity}\n{WorkerAction(worker)}";
            if (entity.Owner == 0) text = "Ви • " + text;
            else if (entity.Owner == 1) text = "AI • " + text;
            live.Add(entity.EntityId.Value);
            if (!_entityLabels.TryGetValue(entity.EntityId.Value, out Label3D? label))
            {
                label = new Label3D { Billboard = BaseMaterial3D.BillboardModeEnum.Enabled, FontSize = 30,
                    PixelSize = .018f, OutlineSize = 6, NoDepthTest = true };
                AddChild(label); _entityLabels.Add(entity.EntityId.Value, label);
            }
            label.Text = text; label.Position = entity.Position.ToWorld(entity.SelectableKind == SelectableKind.Building ? 2.5f : 1.8f);
        }
        foreach (uint id in _entityLabels.Keys.Where(id => !live.Contains(id)).ToArray())
        { _entityLabels[id].QueueFree(); _entityLabels.Remove(id); }
    }
    private bool PrepareCapture()
    {
        if (_captureDirectory == null) return false;
        string? name = _match.Complete ? "objective-destroyed" : _match.DamageTick > 0 ? "attack" : _match.ArmyTick > 0 ? "army" :
            _bridge.World.Tick.Value >= 1600 && !_captured.Contains("hauling") ? "hauling" : _match.BuildTick > 0 ? "service-bay" : _match.HarvestTick > 0 ? "harvest" : null;
        if (name == null || _captured.Contains(name)) return false;
        if (name == "attack" || name == "objective-destroyed") _camera.CenterOn(T075MatchScenario.AttackArea.ToWorld());
        if (name == "army") _camera.CenterOn(T075MatchScenario.Assembly.ToWorld());
        _pendingCapture = name; _framesWaiting = 0; return true;
    }
    private void Finish()
    {
        _finished = true; _bridge.SimulationPaused = true;
        System.IO.Directory.CreateDirectory(_output);
        System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output, "match.replay"), _match.FinishReplay(_bridge.World));
        string result = _match.VictoryTick > 0 ? "AI знищив ваш HQ" : _match.DefeatTick > 0 ? "Ви знищили HQ AI" : "Ліміт перевірки; матч не завершився";
        _status.Text += "\n" + result + " • Спочатку — повторити";
        bool stalledWorkers = _bridge.World.Entities.Alive.Any(id => _bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) && owner.PlayerSlot == 1 &&
            _bridge.World.Entities.Worker.Has(id) && _bridge.World.Entities.Navigation.Get(id).HasTarget && _bridge.World.Entities.Movement.Get(id).StuckTicks > 100);
        if (stalledWorkers) { result += " | Crew: затримка руху"; _status.Text += "\nУ Crew є затримка руху — див. лічильник"; }
        bool pass = _match.VictoryTick > 0 && _match.HarvestTick > 0 && _match.BuildTick > 0 && _match.ProductionTick > 0 && _match.DamageTick > 0 && !stalledWorkers;
        // The automated passive-player fixture requires an AI victory. A normal
        // human victory is a completed match, not a failed navigation fixture.
        string status = _smoke ? (pass ? "PASS" : "BLOCKING_NOW_WORKER_NAVIGATION") :
            _match.Complete ? "MATCH_COMPLETE" : "LIMIT_REACHED";
        GD.Print($"T075 GODOT {status}: {result}, tick={_bridge.World.Tick.Value}, hash={_bridge.StateHashHex()}");
        System.IO.File.WriteAllText(System.IO.Path.Combine(_output, "result.txt"), $"{result}\ntick={_bridge.World.Tick.Value}\nhash={_bridge.StateHashHex()}\n" + string.Join("\n", _match.Events));
        if (_smoke) AutomatedSmokeExit.Finish(this, pass ? 0 : 1);
    }
}
