using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Client;

/// <summary>One shared T087 batch review, existing fixed-tick travel and production presentation.</summary>
public partial class T087BatchReview : Node3D
{
    private T087ProductionView _model=null!;
    private Camera3D _camera=null!;
    private Label _status=null!;
    private Button _accept=null!;
    private Label _saved=null!;
    private double _draftIdle;
    private bool _loading;
    private MeshInstance3D _ring=null!;
    private SimulationRunner _runner=null!;
    private PresentationEntity _previous, _current;
    private readonly PresentationAnimationDriver _driver=new();
    private readonly PresentationAnimationTuning _tuning=new();
    private FixVec2 _start;
    private double _accumulator;
    private float _zoom=24, _orbit=216;
    private bool _movingPreview, _paused, _smoke, _smokeMoving;
    private int _lampMode, _frames, _idleTicks, _moveSamples, _idleSamples, _index;
    private bool _toolPreview,_scripted,_referenceCapture,_gaitCapture;
    private string[] _reviewNumbers=Array.Empty<string>();
    private Label _robotOptions=null!;
    private double _previewElapsed;
    private int _previewStage,_turnSamples;
    private T087ProductionView.Entry[] _entries=Array.Empty<T087ProductionView.Entry>();
    private Button _tools=null!,_lamps=null!,_sawView=null!;
    private readonly List<string> _failures=new();
        private string _bindingHash="";
    private uint _sequence,_previewShots;
    private string? _capture;
    private LineEdit _comment=null!;
    private string _decision="PENDING";

    public override void _Ready()
    {
        string[] args=OS.GetCmdlineUserArgs();
        _smoke=args.Contains("--t087-smoke");_referenceCapture=args.Contains("--t087-reference-capture");_gaitCapture=args.Contains("--t087-gait-capture");
        _bindingHash=Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(Godot.FileAccess.GetFileAsBytes("res://Assets/T084Batch/t087-bindings.json")));
        _capture=T084HoverScoutReview.Argument(args,"--capture-path");
        if(float.TryParse(T084HoverScoutReview.Argument(args,"--t087-zoom"),out float z) && new[]{24f,44f,72f}.Contains(z)) _zoom=z;
        _movingPreview=args.Contains("--t087-moving");_smokeMoving=_movingPreview;
        _lampMode=args.Contains("--t087-lamps-on")?2:0;
        _entries=T087ProductionView.Entries.OrderBy(e=>Array.IndexOf(new[]{"1195","1277","4920","4940","5617","7300","7301","7302","7303","7311","7691","7694","7695"},e.Number)).ToArray();
        _reviewNumbers=System.Text.Json.JsonSerializer.Deserialize<string[]>(Godot.FileAccess.GetFileAsString("res://Assets/T084Batch/t087-review-scope.json"))!;
        if(!args.Contains("--t087-regression-all"))_entries=_entries.Where(e=>_reviewNumbers.Contains(e.Number)).ToArray();
        _entries=_entries.Where(e=>e.Profile.Readiness=="READY").ToArray();
        if(args.Contains("--t087-journal-test"))T087ReviewJournal.Test();
        string? number=T084HoverScoutReview.Argument(args,"--t087-unit");
        if(number is not null)_entries=T087ProductionView.Entries.Where(e=>e.Number==number).ToArray();
        if(_entries.Length==0)throw new InvalidOperationException("No requested T087 unit");
        if(_smoke)Engine.MaxFps=0;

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

        _ring=new MeshInstance3D {Mesh=new TorusMesh {InnerRadius=1.12f,OuterRadius=1.15f,Rings=48,RingSegments=6},
            MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color("f1da4a"),ShadingMode=BaseMaterial3D.ShadingModeEnum.Unshaded}};
        AddChild(_ring);
        CanvasLayer ui=new(); AddChild(ui);
        _status=new Label {Position=new(20,20)}; _status.AddThemeFontSizeOverride("font_size",18); ui.AddChild(_status);
        HBoxContainer navigation=new() {Position=new(20,165)};ui.AddChild(navigation);
        AddButton(navigation,"← Попередня",()=>Change(-1));AddButton(navigation,"Наступна →",()=>Change(1));
        AddButton(navigation,"Повернути ↶",()=>_orbit-=45);AddButton(navigation,"Повернути ↷",()=>_orbit+=45);
        AddButton(navigation,"7302: хода",()=>ShowRobot());
        foreach(float band in new[]{24f,44f,72f}) {float distance=band;AddButton(navigation,band.ToString(),()=>_zoom=distance);}
        HBoxContainer buttons=new() {Position=new(20,210)};ui.AddChild(buttons);
        AddButton(buttons,"Спокій [I]",()=>{_scripted=false;SetMovement(false);});AddButton(buttons,"Старт / рух [M]",()=>{_scripted=false;SetMovement(true);});
        HBoxContainer transitions=new() {Position=new(20,255)};ui.AddChild(transitions);
        AddButton(transitions,"Стоп / осідання [S]",()=>{_scripted=false;SetMovement(false);});
        AddButton(transitions,"Поворот [T]",()=>{_scripted=false;TurnMovement();});
        AddButton(transitions,"Спокій → рух → стоп [A]",()=>{LoadCurrent();_scripted=true;});
        _sawView=AddButton(transitions,"Пилки: робочий ракурс",()=>{
            _scripted=false;SetMovement(false);_toolPreview=true;
            _orbit=45-Mathf.RadToDeg(_current.Orientation.Raw*(Mathf.Tau/65536f));});
        _lamps=AddButton(buttons,"Лампи [L]",()=>_lampMode=(_lampMode+1)%3);
        _tools=AddButton(buttons,"Механіка / імпульс [Space]",()=>ToggleTools());
        AddButton(buttons,"Пауза [P]",()=>_paused=!_paused);AddButton(buttons,"Спочатку [R]",()=>LoadCurrent());
        HBoxContainer verdict=new() {Position=new(20,300)};ui.AddChild(verdict);
        _comment=new LineEdit {PlaceholderText="Коментар до презентації",CustomMinimumSize=new(240,36)};verdict.AddChild(_comment);
        _accept=AddButton(verdict,"T087: ПРИЙНЯТИ",()=>RecordDecision("ACCEPT"));
        AddButton(verdict,"T087: ПРОБЛЕМА",()=>RecordDecision("PROBLEM"));
        _saved=new Label {Position=new(20,348),Size=new(530,48),AutowrapMode=TextServer.AutowrapMode.WordSmart,Text="Коментар зберігається автоматично; ПРОБЛЕМА записує рішення."};ui.AddChild(_saved);
        _comment.TextChanged+=text=>{if(!_loading){_draftIdle=0;}};
        GetTree().AutoAcceptQuit=false;
        _robotOptions=new Label {Position=new(20,440),Visible=false,Text="7302 — нова стилізована механічна хода.\n"+
            "Опорна стопа стоїть; друга піднімається й переставляється.\n"+
            "M — старт, S — завершення кроку, T — поворот, A — повний цикл.\n"+
            "Презентація очікує рішення; геометрію вже прийнято."};ui.AddChild(_robotOptions);
        LoadCurrent();
        GD.Print("T087 BATCH REVIEW READY: presentation-only geometry=ACCEPTED");
    }

    private static Button AddButton(HBoxContainer row,string text,Action action)
    {Button button=new() {Text=text};button.Pressed+=action;row.AddChild(button);return button;}

    private void Change(int direction)
    {SaveDraft();if(_entries.Length==1 && _entries[0].Number=="7302")
        {_entries=T087ProductionView.Entries.Where(e=>e.Profile.Readiness=="READY" && _reviewNumbers.Contains(e.Number)).OrderBy(e=>e.Number).ToArray();_index=0;}
        else _index=(_index+direction+_entries.Length)%_entries.Length;LoadCurrent();}
    private void ShowRobot()
    {SaveDraft();_entries=T087ProductionView.Entries.Where(e=>e.Number=="7302").ToArray();_index=0;LoadCurrent();}

    private void LoadCurrent()
    {
        SaveDraft();
        for(int attempt=0;attempt<_entries.Length;attempt++)
        {
            try {LoadCore();return;}
            catch(Exception error)
            {
                string failure=_entries[_index].Number+": "+error.Message;_failures.Add(failure);
                GD.Print("T087 ISOLATED FAILURE: "+failure);_index++;
                if(_smoke && _index>=_entries.Length){AutomatedSmokeExit.Finish(this,2);return;}
                _index%=_entries.Length;
            }
        }
        _status.Text="T087: немає готових моделей. Див. ізольовані помилки.";
        if(_smoke)AutomatedSmokeExit.Finish(this,2);
    }
    private void LoadCore()
    {
        if(_model is not null){if(_model.GetParent()==this)RemoveChild(_model);_model.Free();_model=null!;}
        _driver.Clear();_accumulator=0;_frames=0;_idleTicks=0;_moveSamples=0;_idleSamples=0;_sequence=0;
        _previewShots=0;_scripted=_smoke;_previewStage=0;_previewElapsed=0;_turnSamples=0;_movingPreview=false;
        _toolPreview=false;_decision="PENDING";_loading=true;_comment.Text="";
        T087ProductionView.Entry entry=_entries[_index];
        var restored=T087ReviewJournal.Latest(entry.Key,Version,_bindingHash);
        if(restored is not null){_decision=restored.Decision;_comment.Text=restored.Comment;}
        _loading=false;_draftIdle=0;
        _accept.Disabled=entry.Profile.Readiness!="READY";_robotOptions.Visible=entry.Number=="7302";
        _sawView.Visible=entry.Number=="1277";
        _saved.Text="Коментар зберігається автоматично; ПРОБЛЕМА записує рішення. Дванадцять прийнятих презентацій збережено окремо.";
        PrototypeContentCatalog catalog=PrototypeContentCodec.Read(Godot.FileAccess.GetFileAsBytes(RuntimeScenarioLoader.ContentPath));
        if(!catalog.TryGetEntity(entry.ContentKey,out PrototypeEntityDefinition definition) || !catalog.TryGetMovement(definition.MovementProfileKey,out PrototypeMovementProfile movement))
            throw new InvalidOperationException("Missing approved content: "+entry.Key);
        MapDefinition map=DevMapFactory.CreateDefinition();
        InitialEntitySpawn spawn=new(0,entry.ContentKey,FixVec2.FromInts(26,74),definition.Footprint,movement.Layer,definition.SelectableKind,definition.VisionRadius);
        _runner=new SimulationRunner(ScenarioFactory.CreateFirstControllable(new MapDefinition(map.Grid,map.Starts,new[]{spawn},Array.Empty<VisionTestRegion>()),catalog,1));
        _current=PresentationSnapshot.Capture(_runner.World,0).Entities.First(e=>e.Owner==0);_previous=_current;_start=_current.Position;
        _model=new T087ProductionView();_model.Configure(entry);AddChild(_model);
        _tools.Disabled=!(entry.HasTool||entry.HasSignal);_tools.Text=entry.HasTool?"Інструмент [Space]":"Постріл / імпульс [Space]";_lamps.Disabled=!entry.HasLamps;
        _ring.Scale=Vector3.One*(_current.Footprint switch {FootprintClass.Tiny=>.65f,FootprintClass.Medium=>1.5f,FootprintClass.Large=>2f,FootprintClass.Huge=>2.8f,_=>1f});
        if(_smoke){T087BatchChecks.Run(this,entry);T087BatchChecks.RunManager(this,entry,_runner.World);}
        Present(0);
    }

    private static string Version=>typeof(T087BatchReview).Assembly.ManifestModule.ModuleVersionId.ToString();
    private void SaveDraft()
    {
        if(_model is null || _loading)return;
        var last=T087ReviewJournal.Latest(_model.Profile.Key,Version,_bindingHash);
        if(last?.Comment==_comment.Text || last is null && _comment.Text.Length==0)return;
        RecordDecision("DRAFT");
    }
    private void RecordDecision(string decision)
    {
        if(decision=="ACCEPT" && _model.Profile.Profile.Readiness!="READY")return;
        try
        {
            T087ReviewJournal.Append(new T087ReviewJournal.Receipt {
                Scope="T087:"+_model.Profile.Key,PresentationRevision="7302-walk-v6",
                PresentationBuild=Version,GeometrySha256=_model.Profile.GlbSha256,BindingSha256=_bindingHash,
                Decision=decision,Comment=_comment.Text,Utc=DateTime.UtcNow.ToString("O"),
                Zoom=_zoom,LampPreview=_lampMode,ToolPreview=_toolPreview,GeometryAcceptance="UNCHANGED"},_model.Profile.Profile.Readiness=="READY");
            _decision=decision;
            _saved.Text=$"ЗБЕРЕЖЕНО · {_model.Profile.Number} · {(decision=="DRAFT"?"чернетка":decision=="PROBLEM"?"ПРОБЛЕМА":"ПРИЙНЯТО")} · {DateTime.Now:HH:mm:ss} · ця версія T087";
        }
        catch(Exception error){_saved.Text="ПОМИЛКА ЗАПИСУ: "+error.Message;GD.PushError(_saved.Text);}
    }
    public override void _Notification(int what)
    {if(what==NotificationWMCloseRequest){SaveDraft();GetTree().Quit();}}

    private void ToggleTools()
    {
        if(_model.Profile.HasSignal){_previewShots++;return;}
        if(!_model.Profile.HasTool)return;
        _toolPreview=!_toolPreview;if(_toolPreview)SetMovement(false);
    }

    private void SetMovement(bool enabled)
    {
        _movingPreview=enabled; _idleTicks=0;
        if(enabled){_toolPreview=false;SendMove(_current.Position+FixVec2.FromInts(12,0));}
        if(!enabled) _runner.World.Commands.Enqueue(new CommandEnvelope(_runner.World.Tick.Next(),0,++_sequence,
            SimCommandType.Stop,new[]{_current.EntityId},_current.Position));
    }

    private void SendMove(FixVec2 target)=>_runner.World.Commands.Enqueue(new CommandEnvelope(_runner.World.Tick.Next(),0,++_sequence,
        SimCommandType.Move,new[]{_current.EntityId},target));
    private void TurnMovement()
    {_movingPreview=true;_toolPreview=false;SendMove(_current.Position+FixVec2.FromInts(0,10));}
    private void StepSimulation()
    {
        _previous=_current; _runner.StepOneTick();
        _current=PresentationSnapshot.Capture(_runner.World,0).Entities.First(e=>e.EntityId==_current.EntityId);
        if(_current.Movement==MovementState.Moving) _moveSamples++; else _idleSamples++;
        if(_current.Orientation.Raw!=_previous.Orientation.Raw)_turnSamples++;
    }

    private void Present(double delta)
    {
        float alpha=(float)(_accumulator/.05);
        _model.Position=_previous.Position.ToWorld().Lerp(_current.Position.ToWorld(),alpha)-_start.ToWorld();
        float a=_previous.Orientation.Raw*(Mathf.Tau/65536f), b=_current.Orientation.Raw*(Mathf.Tau/65536f);
        _model.RotationDegrees=new(0,T087ProductionView.GameplayYawDegrees(_model.Profile,Mathf.RadToDeg(Mathf.LerpAngle(a,b,alpha))),0);
        PresentationAnimationInput input=PresentationAnimationInput.FromSnapshots(_previous,_current,.05f,true,_zoom);
        // Pose inspection exercises an existing operation contract, never a simulation command.
        if(_toolPreview)
            input=new PresentationAnimationInput(input.EntityKey,input.SpeedWorldPerSecond,input.IsMoving,true,input.IsRepairing,
                input.IsTransforming,input.TransformationProgress,input.HealthRatio,input.DestructionProgress,input.FireSequence,true,_zoom);
        if(_previewShots>0)
            input=new PresentationAnimationInput(input.EntityKey,input.SpeedWorldPerSecond,input.IsMoving,input.IsOperating,input.IsRepairing,
                input.IsTransforming,input.TransformationProgress,input.HealthRatio,input.DestructionProgress,input.FireSequence+(_previewShots>0?_previewShots:1),true,_zoom);
        _model.LampPreview=_lampMode==0?null:_lampMode==2;
        _model.Present(_current,_driver.Update(input,(float)delta,_tuning),(float)delta,_zoom);
        _ring.Position=_model.Position+new Vector3(0,.015f,0);
        Vector2 size=GetViewport().GetVisibleRect().Size;
        float distance=_zoom/(Mathf.Tan(Mathf.DegToRad(18))*size.X/size.Y);
        float yaw=Mathf.DegToRad(_orbit), pitch=Mathf.DegToRad(58);
        Vector3 focus=_model.Position+Vector3.Up*_model.RestBounds.GetCenter().Y;
        _camera.Position=focus+new Vector3(Mathf.Sin(yaw)*Mathf.Cos(pitch),Mathf.Sin(pitch),Mathf.Cos(yaw)*Mathf.Cos(pitch))*distance;
        _camera.LookAt(focus);
        // Keep the gameplay magnification, but frame the subject clear of the
        // review controls. Camera offsets do not move any geometry or contact.
        float halfHeight=distance*Mathf.Tan(Mathf.DegToRad(_camera.Fov/2));
        _camera.HOffset=-halfHeight*size.X/size.Y*.35f;
        _camera.VOffset=halfHeight*.24f;
        string lamps=!_model.Profile.HasLamps?"не застосовується":_lampMode switch {1=>"вимкнено",2=>"увімкнено (порівняння)",_=>"за станом юніта"};
        string decision=_decision switch {"PENDING"=>"очікує рішення","ACCEPT"=>"ПРИЙНЯТО","PROBLEM"=>"ПРОБЛЕМА","DRAFT"=>"коментар збережено; рішення очікується",_=>_decision};
        _status.Text=$"T087 · {_index+1}/{_entries.Length} · {_model.Profile.Number} {_model.Profile.Name} · {decision}\n"+
            $"Геометрію вже прийнято · Відстань {_zoom} · {new[]{"Зблизька","Бій","Огляд"}[_model.CurrentLod]}\n"+
            $"Стан: {(_current.Movement==MovementState.Moving?"рух":"спокій")} · Лампи: {lamps} · {(_paused?"ПАУЗА":"")}\n"+
            "Q / E — повернути · Z / X / C — 24 / 44 / 72 · R — повторити з початку\n"+
            _model.Profile.Description+(_toolPreview?" · ОГЛЯД МЕХАНІКИ":"");
    }

    public override void _Process(double delta)
    {
        _draftIdle+=delta;if(!_smoke && _draftIdle>=.8){SaveDraft();_draftIdle=0;}
        double step=_paused?0:_smoke?1.0/60:Math.Clamp(delta,0,.1);
        _accumulator+=step;
        while(_accumulator>=.05-1e-10) {StepSimulation();_accumulator=Math.Max(0,_accumulator-.05);}
        _previewElapsed+=step;
        if(_scripted)
        {
            if(_previewStage==0 && _previewElapsed>=2){SetMovement(true);_previewStage=1;}
            if(_previewStage==1 && _previewElapsed>=5){TurnMovement();_previewStage=2;}
            if(_previewStage==2 && _previewElapsed>=8){SetMovement(false);_previewStage=3;}
            if(_previewStage==3 && _previewElapsed>=9)
            {if(_smoke){_toolPreview=_model.Profile.HasTool;if(_model.Profile.HasSignal)_previewShots++;}_previewStage=4;}
            if(_previewElapsed>=11)_scripted=false;
        }
        if(_smoke && _frames==552){_lampMode=1;if(_model.Profile.HasSignal)_previewShots++;}
        if(_smoke && _frames==600){_lampMode=2;if(_model.Profile.HasSignal)_previewShots++;}
        if(_smoke && _frames==625)_lampMode=0;
        Present(step);
        if(_gaitCapture && _smoke && ((_model.Profile.Number=="4940" && _frames>=150 && _frames<270) || (_model.Profile.Number=="7302" && _frames>=110 && _frames<560)) && _capture is not null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(_capture)!);
            string image=_capture.Replace(".png","-"+_model.Profile.Number+"-gait-"+_frames+".png",StringComparison.Ordinal);
            if(SaveFreshRender(image)!=Error.Ok)_failures.Add("capture "+image);
            RenderEvidence(image,"gait-"+_frames);
        }
        if(_referenceCapture && ++_frames>=90 && _capture is not null)
        {Directory.CreateDirectory(Path.GetDirectoryName(_capture)!);if(SaveFreshRender(_capture)!=Error.Ok)throw new InvalidOperationException("7302 reference capture failed");GD.Print("T087 STATIC REFERENCE: source-locked7302 / no gait / not acceptance candidate");AutomatedSmokeExit.Finish(this,0);return;}
        if(_smoke && _capture is not null && new[]{45,90,110,125,180,330,450,510,540,543,545,549,555,558,603,660,690}.Contains(_frames))
        {
            Directory.CreateDirectory(Path.GetDirectoryName(_capture)!);
            string beat=_frames switch {45=>"idle-early",90=>"idle",110=>"idle-late",125=>"start-impulse",180=>"start",330=>"turn",450=>"travel",510=>"settle",540=>"mechanics-before",543=>"weapon-peak",545=>"weapon-recovery",549=>"weapon-rest",555=>"weapon-lamps-off",558=>"lamps-off",603=>"weapon-lamps-on",660=>"tool-active",690=>"tool-running",_=>"mechanics"};
            string file=_capture.Replace(".png","-"+_model.Profile.Number+"-"+beat+".png",StringComparison.Ordinal);
            if(SaveFreshRender(file)!=Error.Ok)_failures.Add("capture "+file);
            RenderEvidence(file,beat);
            if(_frames==690 && _model.Profile.Number=="1277")
            {
                //Identical pose/camera/time: prove the actual cutting-edge pixels
                //rather than attributing body settling to successful shader calls.
                var chain=_model.Mechanical.Where(m=>m.Group.Motion=="feed" && m.Pivot.IsVisibleInTree())
                    .SelectMany(m=>m.Pivot.GetChildren().OfType<MeshInstance3D>())
                    .SelectMany(m=>Enumerable.Range(0,m.Mesh!.GetSurfaceCount()).Select(i=>m.GetSurfaceOverrideMaterial(i)))
                    .OfType<ShaderMaterial>().Select(m=>(Material:m,Operation:m.GetShaderParameter("operation"))).ToArray();
                foreach(var m in chain)m.Material.SetShaderParameter("operation",0f);
                string control=file.Replace("tool-running","tool-shader-off",StringComparison.Ordinal);
                if(SaveFreshRender(control)!=Error.Ok)_failures.Add("capture "+control);
                RenderEvidence(control,"tool-shader-off");
                foreach(var m in chain)m.Material.SetShaderParameter("operation",m.Operation);
                float previousOrbit=_orbit;
                foreach(var angle in new[]{(Name:"orbit90",Orbit:previousOrbit+90f),(Name:"orbit180",Orbit:previousOrbit+180f),(Name:"orbit270",Orbit:previousOrbit+270f),
                    (Name:"working-view",Orbit:45-Mathf.RadToDeg(_current.Orientation.Raw*(Mathf.Tau/65536f)))})
                {
                    _orbit=angle.Orbit;Present(0);
                    string alternate=file.Replace("tool-running","tool-"+angle.Name,StringComparison.Ordinal);
                    if(SaveFreshRender(alternate)!=Error.Ok)_failures.Add("capture "+alternate);
                    RenderEvidence(alternate,"tool-"+angle.Name);
                    foreach(var m in chain)m.Material.SetShaderParameter("operation",0f);
                    string alternateControl=alternate.Replace(".png","-off.png",StringComparison.Ordinal);
                    if(SaveFreshRender(alternateControl)!=Error.Ok)_failures.Add("capture "+alternateControl);
                    RenderEvidence(alternateControl,"tool-"+angle.Name+"-off");
                    foreach(var m in chain)m.Material.SetShaderParameter("operation",m.Operation);
                }
                _orbit=previousOrbit;Present(0);
            }
        }
        if(!_smoke || ++_frames<720)return;
        bool legalSamples=_moveSamples>=20 && _idleSamples>=20 && _turnSamples>0;
        if(_smokeMoving && !legalSamples)
        {_failures.Add(_model.Profile.Number+": legal movement/idle missing");GD.PushError(_failures[^1]);}
        if(_capture is not null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(_capture)!);
            string target=_capture.Replace(".png","-"+_model.Profile.Number+".png",StringComparison.Ordinal);
            if(SaveFreshRender(target)!=Error.Ok)_failures.Add("capture "+target);
        }
        GD.Print($"T087 BATCH RUNTIME: {(!_smokeMoving||legalSamples?"PASS":"FAIL")} unit={_model.Profile.Number} zoom={_zoom} lod={_model.CurrentLod} movingTicks={_moveSamples} idleTicks={_idleSamples} turns={_turnSamples} transitions=idle/start/turn/stop presentation=PENDING");
        if(++_index<_entries.Length){LoadCurrent();return;}
        GD.Print($"T087 BATCH COMPLETE: ready={_entries.Length-_failures.Count}/{_entries.Length} failures={string.Join(";",_failures)}");
        AutomatedSmokeExit.Finish(this,_failures.Count==0?0:2);
    }

    private Error SaveFreshRender(string path)
    {
        // A minimized native window can suppress regular GPU draws even while
        // this offscreen viewport processes. Never pair current state with stale pixels.
        ForceUpdateTransform();_model.ForceUpdateTransform();_camera.ForceUpdateTransform();_ring.ForceUpdateTransform();
        RenderingServer.ForceSync();RenderingServer.ForceDraw(false,0);RenderingServer.ForceSync();
        return GetViewport().GetTexture().GetImage().SavePng(path);
    }
    private void RenderEvidence(string image,string beat)
    {
        var lights=_model.Body.GetChildren().OfType<OmniLight3D>().Select(n=>new {
            name=n.Name.ToString(),energy=n.LightEnergy,range=n.OmniRange,visible=n.IsVisibleInTree(),
            screen=new[]{_camera.UnprojectPosition(n.GlobalPosition).X,_camera.UnprojectPosition(n.GlobalPosition).Y}}).ToArray();
        File.WriteAllText(image.Replace(".png",".json",StringComparison.Ordinal),System.Text.Json.JsonSerializer.Serialize(new {
            unit=_model.Profile.Number,build=Version,binding=_bindingHash,beat,zoom=_zoom,lod=_model.CurrentLod,
            imageLagFrames=0,synchronizedRender=true,lampMode=_lampMode,shotSequence=_previewShots,lights,
            lampEmission=_model.LampMaterials.Select(m=>m.EmissionEnergyMultiplier).ToArray(),
            weaponEmission=_model.SignalMaterials.Select(m=>m.EmissionEnergyMultiplier).ToArray(),
            bodyHeight=_model.Height,bodyPosition=new[]{_model.Body.Position.X,_model.Body.Position.Y,_model.Body.Position.Z},travel=_model.Travel,
            walker=_model.Profile.Number=="7302"?new {swing=_model.Walker.Swing,progress=_model.Walker.Progress,planted=_model.Walker.Planted,feet=_model.Walker.Feet.Select(p=>new[]{p.X,p.Y,p.Z}).ToArray(),
                actualFeet=_model.Mechanical.Where(m=>m.Group.Motion.StartsWith("robotFoot",StringComparison.Ordinal) && m.Pivot.IsVisibleInTree()).Select(m=>new {
                    side=m.Group.Motion.EndsWith("Left",StringComparison.Ordinal)?0:1,
                    world=new[]{m.Pivot.GlobalPosition.X,m.Pivot.GlobalPosition.Y,m.Pivot.GlobalPosition.Z},
                    lowestVertex=m.Pivot.GetChildren().OfType<MeshInstance3D>().SelectMany(mesh=>Enumerable.Range(0,mesh.Mesh!.GetSurfaceCount()).SelectMany(i=>mesh.Mesh.SurfaceGetArrays(i)[(int)Mesh.ArrayType.Vertex].AsVector3Array().Select(v=>(mesh.GlobalTransform*v).Y))).Min()}).ToArray()}:null,
            legalMovement=_current.Movement.ToString(),headingDegrees=Mathf.RadToDeg(_current.Orientation.Raw*(Mathf.Tau/65536f)),
            chainParameters=_model.Mechanical.Where(m=>m.Group.Motion=="feed" && m.Pivot.IsVisibleInTree())
                .SelectMany(m=>m.Pivot.GetChildren().OfType<MeshInstance3D>())
                .SelectMany(m=>Enumerable.Range(0,m.Mesh!.GetSurfaceCount()).Select(i=>m.GetSurfaceOverrideMaterial(i)))
                .OfType<ShaderMaterial>().Select(m=>new{operation=m.GetShaderParameter("operation").AsSingle(),time=m.GetShaderParameter("feed_time").AsSingle()}).ToArray(),
            groups=_model.Mechanical.Where(m=>m.Pivot.IsVisibleInTree()).Select(m=>new {
                name=m.Group.Name,sourceParts=m.Group.SourceParts,
                pivot=new[]{m.Pivot.Position.X,m.Pivot.Position.Y,m.Pivot.Position.Z},
                basis=new[]{m.Pivot.Basis.X.X,m.Pivot.Basis.X.Y,m.Pivot.Basis.X.Z,m.Pivot.Basis.Y.X,m.Pivot.Basis.Y.Y,m.Pivot.Basis.Y.Z,m.Pivot.Basis.Z.X,m.Pivot.Basis.Z.Y,m.Pivot.Basis.Z.Z},
                screenCorners=m.Pivot.GetChildren().OfType<MeshInstance3D>().SelectMany(g=>Enumerable.Range(0,8).Select(i=>{
                    var r=g.GetAabb();Vector3 v=r.Position+new Vector3((i&1)>0?r.Size.X:0,(i&2)>0?r.Size.Y:0,(i&4)>0?r.Size.Z:0);
                    var s=_camera.UnprojectPosition(g.GlobalTransform*v);return new[]{s.X,s.Y};})).ToArray(),
                meshes=m.Pivot.GetChildren().OfType<MeshInstance3D>().Select(g=>new {surfaces=g.Mesh!.GetSurfaceCount(),vertices=Enumerable.Range(0,g.Mesh.GetSurfaceCount()).Sum(i=>g.Mesh.SurfaceGetArrays(i)[(int)Mesh.ArrayType.Vertex].AsVector3Array().Length)}).ToArray()}).ToArray()}));
    }

    public override void _UnhandledInput(InputEvent ev)
    {
        if(ev is not InputEventKey {Pressed:true,Echo:false} key) return;
        switch(key.Keycode)
        {
            case Key.Z:_zoom=24;break; case Key.X:_zoom=44;break; case Key.C:_zoom=72;break;
            case Key.Q:_orbit-=45;break;case Key.E:_orbit+=45;break;
            case Key.I:_scripted=false;SetMovement(false);break;case Key.M:_scripted=false;SetMovement(true);break;
            case Key.S:_scripted=false;SetMovement(false);break;
            case Key.T:_scripted=false;TurnMovement();break;
            case Key.A:LoadCurrent();_scripted=true;return;
            case Key.L:_lampMode=(_lampMode+1)%3;break;case Key.Space:ToggleTools();break;
            case Key.P:_paused=!_paused;break;case Key.R:LoadCurrent();return;
            case Key.Left:Change(-1);return;case Key.Right:Change(1);return;
            case Key.Escape:SaveDraft();GetTree().Quit();return;default:return;
        }
        Present(0);GetViewport().SetInputAsHandled();
    }
}

/// <summary>Append-only, exact-build presentation journal. Drafts never mean acceptance.</summary>
internal static class T087ReviewJournal
{
    internal sealed class Receipt
    {
        public string Scope {get;set;}="";
        public string PresentationRevision {get;set;}="";
        public string PresentationBuild {get;set;}="";
        public string GeometrySha256 {get;set;}="";
        public string BindingSha256 {get;set;}="";
        public string Decision {get;set;}="";
        public string Comment {get;set;}="";
        public string Utc {get;set;}="";
        public float Zoom {get;set;}
        public int LampPreview {get;set;}
        public bool ToolPreview {get;set;}
        public string GeometryAcceptance {get;set;}="UNCHANGED";
    }
    private static readonly System.Text.Json.JsonSerializerOptions Options=new() {
        PropertyNamingPolicy=System.Text.Json.JsonNamingPolicy.CamelCase,
        Encoder=System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping};
    private static string Journal=>ProjectSettings.GlobalizePath("user://t087-batch-presentation-review.jsonl");
    internal static Receipt? Latest(string key,string build,string binding,string? path=null)
    {
        path??=Journal;if(!File.Exists(path))return null;
        Receipt? result=null;
        foreach(string line in File.ReadLines(path))
        {
            try
            {
                Receipt? item=System.Text.Json.JsonSerializer.Deserialize<Receipt>(line,Options);
                if(item?.Scope=="T087:"+key && item.PresentationBuild==build && item.BindingSha256==binding)result=item;
            }
            catch(System.Text.Json.JsonException){GD.PushWarning("T087 journal: preserved unreadable historical line");}
        }
        return result;
    }
    internal static void Append(Receipt item,bool acceptanceEnabled=true,string? path=null)
    {
        if(item.Decision=="ACCEPT" && !acceptanceEnabled)throw new InvalidOperationException("Acceptance disabled for this candidate");
        path??=Journal;
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        using(var stream=new FileStream(path,FileMode.Append,System.IO.FileAccess.Write,FileShare.Read))
        {
            byte[] bytes=System.Text.Encoding.UTF8.GetBytes(System.Text.Json.JsonSerializer.Serialize(item,Options)+"\n");
            stream.Write(bytes);stream.Flush(true);
        }
        Receipt? saved=Latest(item.Scope[5..],item.PresentationBuild,item.BindingSha256,path);
        if(saved?.Comment!=item.Comment || saved.Decision!=item.Decision || saved.Utc!=item.Utc)
            throw new IOException("T087 receipt read-back failed");
    }
    internal static void Test()
    {
        string path=Path.Combine(Path.GetTempPath(),"t087-journal-test-"+Guid.NewGuid()+".jsonl");
        Receipt item=new(){Scope="T087:7302:unit.martians.worker_robot",PresentationBuild="test-build",BindingSha256="test-binding",Decision="PROBLEM",Comment="Ноги статичні. Точні слова\nДругий рядок",Utc=DateTime.UtcNow.ToString("O")};
        Append(item,false,path);byte[] first=File.ReadAllBytes(path);
        item.Decision="DRAFT";item.Comment="Змінений коментар";Append(item,false,path);
        if(!File.ReadAllBytes(path).AsSpan(0,first.Length).SequenceEqual(first) || Latest(item.Scope[5..],"test-build","test-binding",path)?.Comment!=item.Comment || Latest(item.Scope[5..],"other-build","test-binding",path) is not null)
            throw new InvalidOperationException("T087 journal history/exact-build restoration failed");
        item.Decision="ACCEPT";bool blocked=false;try{Append(item,false,path);}catch(InvalidOperationException){blocked=true;}
        if(!blocked)throw new InvalidOperationException("T087 blocked acceptance unexpectedly saved");
        GD.Print("T087 JOURNAL: PASS problem-with-disabled-acceptance unicode-exact durable-append reload version-isolation draft-not-acceptance");
    }
}
