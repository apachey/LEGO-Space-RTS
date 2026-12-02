using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;
using LegoSpaceRTS.UI;

namespace LegoSpaceRTS.Client;

public partial class RtsCompositionRoot : Node3D
{
    protected bool T084PreparedGame;
    private static bool _forceM7MaterialLab;
    private static bool _forceM7StyleLab;
    private static bool _forceM7PaletteLab;
    private static bool _forceM7LookLab;
    private static bool _forceM7HudLab;
    private static bool _forceM7AcceptanceCandidate;
    private static bool _forceM85AssetPipelineLab;

    public override void _Ready()
    {
        Engine.MaxFps = 60;
        string[] commandLineArgs = OS.GetCmdlineUserArgs();
        if(commandLineArgs.Contains("--t087-batch-review"))
        {
            if(commandLineArgs.Contains("--t087-background-capture"))
            {
                // Real GPU render into an offscreen viewport; the main window
                // stays minimized/unfocusable. Human review keeps its normal window.
                GetWindow().SetFlag(Window.Flags.NoFocus,true);
                GetWindow().Mode=Window.ModeEnum.Minimized;
                SubViewport capture=new() {Size=new Vector2I(1280,720),OwnWorld3D=true,
                    RenderTargetUpdateMode=SubViewport.UpdateMode.Always};
                AddChild(capture);capture.AddChild(new T087BatchReview());
            }
            else AddChild(new T087BatchReview());
            return;
        }
        if (commandLineArgs.Contains("--t087-review"))
        {
            AddChild(new T087HoverScoutReview());
            return;
        }
        T084PreparedGame |= commandLineArgs.Contains("--t084-game");
        GD.Print($"T084 LAUNCH: engineReview={OS.GetCmdlineArgs().Contains("--t084-review")} userReview={commandLineArgs.Contains("--t084-review")} userGame={commandLineArgs.Contains("--t084-game")} preparedGame={T084PreparedGame}");
        if (commandLineArgs.Contains("--t084-batch-review"))
        {
            AddChild(new T084BatchReview());
            return;
        }
        if (commandLineArgs.Contains("--t084-limb-diagnostic"))
        {
            AddChild(new T084LimbDiagnostic());
            return;
        }
        if (commandLineArgs.Contains("--t084-review") && !T084PreparedGame)
        {
            AddChild(new T084HoverScoutReview());
            return;
        }
        if (_forceM85AssetPipelineLab || commandLineArgs.Contains("--m85-asset-pipeline"))
        {
            M85AssetPipelineLab lab = new();
            AddChild(lab);
            lab.Configure(ReturnFromM85AssetPipelineLab, commandLineArgs);
            return;
        }
        if (_forceM7AcceptanceCandidate || commandLineArgs.Contains("--m7-acceptance-candidate"))
        {
            M7VisualAcceptanceCandidate candidate = new();
            AddChild(candidate);
            candidate.Configure(ReturnFromM7AcceptanceCandidate, commandLineArgs);
            return;
        }
        if (_forceM7HudLab || commandLineArgs.Contains("--m7-hud-lab"))
        {
            M7HudLab lab = new();
            AddChild(lab);
            lab.Configure(ReturnFromM7HudLab, commandLineArgs);
            return;
        }
        if (_forceM7LookLab || commandLineArgs.Contains("--m7-look-lab"))
        {
            M7LookLab lab = new();
            AddChild(lab);
            lab.Configure(ReturnFromM7LookLab, commandLineArgs);
            return;
        }
        if (_forceM7PaletteLab || commandLineArgs.Contains("--m7-palette-lab"))
        {
            M7PaletteRatioLab lab = new();
            AddChild(lab);
            lab.Configure(ReturnFromM7PaletteLab, commandLineArgs);
            return;
        }
        if (_forceM7StyleLab || commandLineArgs.Contains("--m7-style-lab"))
        {
            M7VisualStyleLab lab = new();
            AddChild(lab);
            lab.Configure(ReturnFromM7StyleLab, commandLineArgs);
            return;
        }
        if (_forceM7MaterialLab || commandLineArgs.Contains("--m7-material-lab"))
        {
            M7MaterialLab lab = new();
            AddChild(lab);
            lab.Configure(ReturnFromM7MaterialLab, commandLineArgs);
            return;
        }

        GD.Print($"T084 MODE: {(T084PreparedGame ? "prepared ordinary game" : "ordinary game")}");
        InputBindings.ConfigureDefaults();
        LoadedScenario scenario = T084PreparedGame ? RuntimeScenarioLoader.LoadFirstControllable(2) : RuntimeScenarioLoader.LoadActive();
        SimulationWorld world = scenario.World;

        GodotSimBridge bridge = new() { Name = "SimulationBridge" }; AddChild(bridge); bridge.Configure(world, scenario.GameplayContentHash);
        RtsCameraController camera = new() { Name = "RTSCamera" }; AddChild(camera);
        camera.CenterOn(ComputeInitialPlayerFocus(world, 0));
        SelectionController selection = new() { Name = "Selection" }; AddChild(selection); selection.Configure(bridge, camera);
        RtsInputController input = new() { Name = "InputAndCommands" }; AddChild(input); input.Configure(bridge, selection, camera);
        MapPresenter map = new() { Name = "MapPresentation" }; AddChild(map); map.Configure(world);
        UnitViewManager views = new() { Name = "UnitViews" }; AddChild(views); views.Configure(bridge, selection, input.Groups);
        FogPresenter fog = new() { Name = "FogPresentation" }; AddChild(fog); fog.Configure(bridge);
        DebugRenderer debug = new() { Name = "DebugVisualization" }; AddChild(debug); debug.Configure(bridge);
        BasicHud hud = new(); AddChild(hud); hud.Configure(bridge, selection, input, camera);
        DebugHud developerHud = new(); AddChild(developerHud); developerHud.Configure(bridge, input, debug, fog, PrepareM5Acceptance, OpenM85AssetPipelineLab, OpenM7AcceptanceCandidate, OpenM7LookLab, OpenM7HudLab, OpenM7PaletteLab, OpenM7MaterialLab);
        if (scenario.IsM5Acceptance)
        {
            bool pauseInitially = !commandLineArgs.Contains("--smoke") && !commandLineArgs.Contains("--capture-smoke");
            M5PlaytestHud playtestHud = new(); AddChild(playtestHud); playtestHud.Configure(bridge, selection, camera, RestartM5Acceptance, pauseInitially);
        }
        GD.Print($"Prototype content source: {(scenario.LoadedFromCompiledData ? "compiled runtime data" : "built-in deterministic fallback")}, content hash={scenario.GameplayContentHash:X16}");

        M7LightingRig.AddNeutralGameplayRig(this);
        if (T084PreparedGame)
        {
            PresentationEntity scout = bridge.Current!.Entities.First(e => e.ContentType == HoverScoutProductionView.ContentType && e.Owner == 0);
            camera.FrameGroundPointAtViewport(scout.Position.ToWorld(.5f), new Vector2(.5f,.43f), 24);
            if (commandLineArgs.Contains("--t084-smoke")) camera.SetProcess(false);
            selection.SetSelection(new[] {scout.EntityId});
            T084GameSmoke smoke = new(); AddChild(smoke); smoke.Configure(views, scout.EntityId, bridge);
        }

        if (commandLineArgs.Contains("--smoke") || commandLineArgs.Contains("--capture-smoke"))
        {
            GodotSmokeRunner smoke = new() { Name = "GodotSmokeRunner" };
            AddChild(smoke);
            smoke.Configure(bridge, selection, camera, input, views, commandLineArgs);
        }
    }

    private void PrepareM5Acceptance()
    {
        RuntimeScenarioLoader.ForceM5Acceptance = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void RestartM5Acceptance()
    {
        RuntimeScenarioLoader.ForceM5Acceptance = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void OpenM7MaterialLab()
    {
        _forceM7MaterialLab = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void OpenM85AssetPipelineLab()
    {
        _forceM85AssetPipelineLab = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void OpenM7AcceptanceCandidate()
    {
        _forceM7AcceptanceCandidate = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void OpenM7StyleLab()
    {
        _forceM7StyleLab = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void OpenM7LookLab()
    {
        _forceM7LookLab = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void OpenM7HudLab()
    {
        _forceM7HudLab = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void OpenM7PaletteLab()
    {
        _forceM7PaletteLab = true;
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void ReturnFromM7PaletteLab()
    {
        _forceM7PaletteLab = false;
        if (OS.GetCmdlineUserArgs().Contains("--m7-palette-lab"))
        {
            GetTree().Quit();
            return;
        }
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void ReturnFromM85AssetPipelineLab()
    {
        _forceM85AssetPipelineLab = false;
        if (OS.GetCmdlineUserArgs().Contains("--m85-asset-pipeline"))
        {
            GetTree().Quit();
            return;
        }
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void ReturnFromM7AcceptanceCandidate()
    {
        _forceM7AcceptanceCandidate = false;
        if (OS.GetCmdlineUserArgs().Contains("--m7-acceptance-candidate"))
        {
            GetTree().Quit();
            return;
        }
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void ReturnFromM7LookLab()
    {
        _forceM7LookLab = false;
        if (OS.GetCmdlineUserArgs().Contains("--m7-look-lab"))
        {
            GetTree().Quit();
            return;
        }
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void ReturnFromM7HudLab()
    {
        _forceM7HudLab = false;
        if (OS.GetCmdlineUserArgs().Contains("--m7-hud-lab"))
        {
            GetTree().Quit();
            return;
        }
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void ReturnFromM7StyleLab()
    {
        _forceM7StyleLab = false;
        if (OS.GetCmdlineUserArgs().Contains("--m7-style-lab"))
        {
            GetTree().Quit();
            return;
        }
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private void ReturnFromM7MaterialLab()
    {
        _forceM7MaterialLab = false;
        if (OS.GetCmdlineUserArgs().Contains("--m7-material-lab"))
        {
            GetTree().Quit();
            return;
        }
        Callable.From(() => GetTree().ReloadCurrentScene()).CallDeferred();
    }

    private static Vector3 ComputeInitialPlayerFocus(SimulationWorld world, byte playerSlot)
    {
        Vector3 sum = Vector3.Zero;
        int count = 0;
        IReadOnlyList<EntityId> alive = world.Entities.Alive;
        for (int i = 0; i < alive.Count; i++)
        {
            EntityId id = alive[i];
            if (!world.Entities.Ownership.TryGet(id, out Ownership ownership) || ownership.PlayerSlot != playerSlot) continue;
            if (!world.Entities.Transform.TryGet(id, out SimTransform transform)) continue;
            sum += transform.Position.ToWorld();
            count++;
        }
        if (count > 0) return sum / count;
        float center = MapGrid.BuildWidth * GodotConversions.WorldUnitsPerBuildCell * 0.5f;
        return new Vector3(center, 0f, center);
    }

}
