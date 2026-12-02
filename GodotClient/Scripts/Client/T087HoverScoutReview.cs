using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Client;

/// <summary>One accepted 4910, real fixed-tick travel, shared production presentation.</summary>
public partial class T087HoverScoutReview : Node3D
{
    private HoverScoutProductionView _model=null!;
    private Camera3D _camera=null!;
    private Label _status=null!;
    private MeshInstance3D _ring=null!;
    private SimulationRunner _runner=null!;
    private PresentationEntity _previous, _current;
    private readonly PresentationAnimationDriver _driver=new();
    private readonly PresentationAnimationTuning _tuning=new();
    private FixVec2 _start;
    private double _accumulator;
    private float _zoom=24, _orbit=216;
    private bool _movingPreview, _paused, _smoke;
    private int _lampMode, _frames, _idleTicks, _moveSamples, _idleSamples;
    private bool _outbound=true;
    private uint _sequence;
    private string? _capture;
    private LineEdit _comment=null!;
    private string _decision="PENDING";

    public override void _Ready()
    {
        string[] args=OS.GetCmdlineUserArgs();
        _smoke=args.Contains("--t087-smoke");
        _capture=T084HoverScoutReview.Argument(args,"--capture-path");
        if(float.TryParse(T084HoverScoutReview.Argument(args,"--t087-zoom"),out float z) && new[]{24f,44f,72f}.Contains(z)) _zoom=z;
        _movingPreview=args.Contains("--t087-moving");
        _lampMode=args.Contains("--t087-lamps-on")?2:0;
        LoadedScenario scenario=RuntimeScenarioLoader.LoadFirstControllable(2);
        _runner=new SimulationRunner(scenario.World);
        _current=PresentationSnapshot.Capture(_runner.World,0).Entities.First(e=>e.ContentType==HoverScoutProductionView.ContentType && e.Owner==0);
        _previous=_current; _start=_current.Position;

        _camera=new Camera3D {Current=true,Fov=36,Near=.1f,Far=400}; AddChild(_camera);
        // Same accepted M7 review lighting, post-process, pitch and camera bands.
        M7LookProfile look=M7LookProfile.CreateDefault();
        look.Outline.Enabled=true; look.WorldCycle.Enabled=true; look.WorldCycle.AnimatePreview=false;
        look.WorldCycle.Environment=(int)M7WorldEnvironment.Earth; look.WorldCycle.LocalTimeHours=14;
        look.Post.FilmGrain=0; look.Normalize();
        M7WorldLightingFrame light=M7WorldLightingEvaluator.Evaluate(look.WorldCycle);
        AddChild(new DirectionalLight3D {RotationDegrees=new(-light.KeyElevation,light.KeyAzimuth,0),
            LightColor=light.KeyColor,LightEnergy=light.KeyEnergy,ShadowEnabled=true,ShadowOpacity=light.ShadowOpacity});
        AddChild(new DirectionalLight3D {RotationDegrees=new(-light.FillElevation,light.FillAzimuth,0),LightColor=light.FillColor,LightEnergy=light.FillEnergy});
        AddChild(new WorldEnvironment {Environment=new Godot.Environment {
            BackgroundMode=Godot.Environment.BGMode.Color,BackgroundColor=light.BackgroundColor,
            AmbientLightSource=Godot.Environment.AmbientSource.Color,AmbientLightColor=light.AmbientColor,
            AmbientLightEnergy=light.AmbientEnergy,TonemapMode=(Godot.Environment.ToneMapper)look.Post.Tonemapper,
            TonemapExposure=Mathf.Pow(2,look.Post.Exposure)}});
        ShaderMaterial post=new() {Shader=new Shader {Code=M7LookLab.PostShader},RenderPriority=-128};
        M7LookLab.ApplyScreenCompositeParameters(post,look);
        AddChild(new MeshInstance3D {Mesh=new QuadMesh {Size=new(2,2),FlipFaces=true},MaterialOverride=post,
            ExtraCullMargin=16384,CastShadow=GeometryInstance3D.ShadowCastingSetting.Off});
        AddChild(new MeshInstance3D {Mesh=new BoxMesh {Size=new(300,.15f,300)},Position=new(0,-.08f,0),
            MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color("52605b"),Roughness=.92f}});
        // Fixed ground seams reveal actual travel while the camera follows the subject.
        for(int i=-80;i<=80;i+=4) AddChild(new MeshInstance3D {Mesh=new BoxMesh {Size=new(.08f,.002f,160)},
            Position=new(i,0,0),MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color("5a6860"),Roughness=1}});
        _model=new HoverScoutProductionView(); AddChild(_model);
        _ring=new MeshInstance3D {Mesh=new TorusMesh {InnerRadius=1.12f,OuterRadius=1.15f,Rings=48,RingSegments=6},
            MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color("f1da4a"),ShadingMode=BaseMaterial3D.ShadingModeEnum.Unshaded}};
        AddChild(_ring);
        CanvasLayer ui=new(); AddChild(ui);
        _status=new Label {Position=new(20,20)}; _status.AddThemeFontSizeOverride("font_size",18); ui.AddChild(_status);
        HBoxContainer buttons=new() {Position=new(20,175)}; ui.AddChild(buttons);
        AddButton(buttons,"Спокій [I]",()=>SetMovement(false));
        AddButton(buttons,"Рух [M]",()=>SetMovement(true));
        AddButton(buttons,"Лампи [L]",()=>_lampMode=(_lampMode+1)%3);
        AddButton(buttons,"Сигнал [Space]",()=>_model.TriggerSignal());
        AddButton(buttons,"Пауза [P]",()=>_paused=!_paused);
        AddButton(buttons,"Спочатку [R]",()=>GetTree().ReloadCurrentScene());
        HBoxContainer verdict=new() {Position=new(20,225)};ui.AddChild(verdict);
        _comment=new LineEdit {PlaceholderText="Коментар до руху / ламп",CustomMinimumSize=new(440,36)};verdict.AddChild(_comment);
        AddButton(verdict,"T087: ПРИЙНЯТИ",()=>RecordDecision("ACCEPT"));
        AddButton(verdict,"T087: ПРОБЛЕМА",()=>RecordDecision("PROBLEM"));
        if(_smoke) T087HoverScoutChecks.Run(this);
        Present(0);
        GD.Print("T087 REVIEW READY: 4910 presentation=PENDING geometry=ACCEPTED controls=I/M,L,Space,P,R,Q/E,Z/X/C");
    }

    private static void AddButton(HBoxContainer row,string text,Action action)
    {
        Button button=new() {Text=text}; button.Pressed+=action; row.AddChild(button);
    }

    private void RecordDecision(string decision)
    {
        // Append a separate presentation receipt only on an explicit human click.
        // No T084 receipt, geometry authorization or automatic acceptance is written.
        string path="user://t087-4910-presentation-review.jsonl";
        using Godot.FileAccess? file=Godot.FileAccess.Open(path,Godot.FileAccess.FileExists(path)?Godot.FileAccess.ModeFlags.ReadWrite:Godot.FileAccess.ModeFlags.Write);
        if(file is null) {_decision="ПОМИЛКА ЗАПИСУ";return;}
        file.SeekEnd();
        file.StoreLine(System.Text.Json.JsonSerializer.Serialize(new {
            scope="T087:4910:unit.rock_raiders.hover_scout", presentationRevision="4910-hover-lamps-pilot-v1",
            presentationBuild=typeof(T087HoverScoutReview).Assembly.ManifestModule.ModuleVersionId.ToString(),
            geometrySha256="0203d768d2dcd64b91a0c386f319e2908cde49da1ebca413711e82a39e50dbf6",
            decision, comment=_comment.Text, utc=DateTime.UtcNow.ToString("O"),
            zoom=_zoom, lampPreview=_lampMode, geometryAcceptance="UNCHANGED"}));
        _decision=decision;
    }

    private void SetMovement(bool enabled)
    {
        _movingPreview=enabled; _idleTicks=0;
        if(!enabled) _runner.World.Commands.Enqueue(new CommandEnvelope(_runner.World.Tick.Next(),0,++_sequence,
            SimCommandType.Stop,new[]{_current.EntityId},_current.Position));
    }

    private void StepSimulation()
    {
        // Review script issues existing commands; only SimCore determines travel/turn/stop.
        if(_movingPreview && _current.Movement!=MovementState.Moving && ++_idleTicks>=40)
        {
            FixVec2 target=_outbound?_start+FixVec2.FromInts(6,0):_start;
            _outbound=!_outbound; _idleTicks=0;
            _runner.World.Commands.Enqueue(new CommandEnvelope(_runner.World.Tick.Next(),0,++_sequence,
                SimCommandType.Move,new[]{_current.EntityId},target));
        }
        _previous=_current; _runner.StepOneTick();
        _current=PresentationSnapshot.Capture(_runner.World,0).Entities.First(e=>e.EntityId==_current.EntityId);
        if(_current.Movement==MovementState.Moving) _moveSamples++; else _idleSamples++;
    }

    private void Present(double delta)
    {
        float alpha=(float)(_accumulator/.05);
        _model.Position=_previous.Position.ToWorld().Lerp(_current.Position.ToWorld(),alpha)-_start.ToWorld();
        float a=_previous.Orientation.Raw*(Mathf.Tau/65536f), b=_current.Orientation.Raw*(Mathf.Tau/65536f);
        _model.RotationDegrees=new(0,HoverScoutProductionView.GameplayYawDegrees(Mathf.RadToDeg(Mathf.LerpAngle(a,b,alpha))),0);
        PresentationAnimationInput input=PresentationAnimationInput.FromSnapshots(_previous,_current,.05f,true,_zoom);
        _model.ApplyAnimationFrame(_driver.Update(input,(float)delta,_tuning));
        _model.LampPreview=_lampMode==0?null:_lampMode==2;
        _model.UpdateFromState(_current,delta,_zoom);
        _ring.Position=_model.Position+new Vector3(0,.015f,0);
        Vector2 size=GetViewport().GetVisibleRect().Size;
        float distance=_zoom/(Mathf.Tan(Mathf.DegToRad(18))*size.X/size.Y);
        float yaw=Mathf.DegToRad(_orbit), pitch=Mathf.DegToRad(58);
        Vector3 focus=_model.Position+Vector3.Up;
        _camera.Position=focus+new Vector3(Mathf.Sin(yaw)*Mathf.Cos(pitch),Mathf.Sin(pitch),Mathf.Cos(yaw)*Mathf.Cos(pitch))*distance;
        _camera.LookAt(focus);
        string lamps=_lampMode switch {1=>"вимкнено",2=>"увімкнено (порівняння)",_=>"за наявним сигналом"};
        string decision=_decision switch {"PENDING"=>"очікує рішення","ACCEPT"=>"ПРИЙНЯТО","PROBLEM"=>"ПРОБЛЕМА",_=>_decision};
        _status.Text=$"T087 · Hover Scout 4910 · ОГЛЯД ПРЕЗЕНТАЦІЇ · {decision}\n"+
            $"Геометрію вже прийнято · Відстань {_zoom} · {_model.CurrentLod}\n"+
            $"Стан: {(_current.Movement==MovementState.Moving?"рух":"спокій / осідання")} · Лампи: {lamps} · {(_paused?"ПАУЗА":"")}\n"+
            "Q / E — повернути · Z / X / C — 24 / 44 / 72 · R — повторити з початку\n"+
            "Оцінка лише T087: природність зависання, розмах, осідання, лампи, перетини";
    }

    public override void _Process(double delta)
    {
        double step=_paused?0:_smoke?1.0/60:Math.Clamp(delta,0,.1);
        _accumulator+=step;
        while(_accumulator>=.05-1e-10) {StepSimulation();_accumulator=Math.Max(0,_accumulator-.05);}
        Present(step);
        if(!_smoke || ++_frames<720) return;
        if(_movingPreview && (_moveSamples<20 || _idleSamples<20))
        {GD.PushError("T087 actual legal movement/idle not witnessed");AutomatedSmokeExit.Finish(this,2);return;}
        if(_capture is not null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(_capture)!);
            if(GetViewport().GetTexture().GetImage().SavePng(_capture)!=Error.Ok)
            {AutomatedSmokeExit.Finish(this,2);return;}
        }
        GD.Print($"T087 RUNTIME: PASS zoom={_zoom} lod={_model.CurrentLod} movingTicks={_moveSamples} idleTicks={_idleSamples} fixedReview=60Hz lamps={_lampMode} geometryAcceptance=unchanged presentationAcceptance=PENDING");
        AutomatedSmokeExit.Finish(this,0);
    }

    public override void _UnhandledInput(InputEvent ev)
    {
        if(ev is not InputEventKey {Pressed:true,Echo:false} key) return;
        switch(key.Keycode)
        {
            case Key.Z:_zoom=24;break; case Key.X:_zoom=44;break; case Key.C:_zoom=72;break;
            case Key.Q:_orbit-=45;break;case Key.E:_orbit+=45;break;
            case Key.I:SetMovement(false);break;case Key.M:SetMovement(true);break;
            case Key.L:_lampMode=(_lampMode+1)%3;break;case Key.Space:_model.TriggerSignal();break;
            case Key.P:_paused=!_paused;break;case Key.R:GetTree().ReloadCurrentScene();return;
            case Key.Escape:GetTree().Quit();return;default:return;
        }
        Present(0);GetViewport().SetInputAsHandled();
    }
}
