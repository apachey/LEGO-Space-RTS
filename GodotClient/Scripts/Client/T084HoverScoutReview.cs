using Godot;
using LegoSpaceRTS.Presentation;

namespace LegoSpaceRTS.Client;

/// <summary>Director review, using the shipped GLB and runtime binding.</summary>
public partial class T084HoverScoutReview : Node3D
{
    private readonly List<HoverScoutProductionView> _models=new();
    private Camera3D _camera=null!;
    private Label _status=null!;
    private float _zoom=24, _yaw=216;
    private bool _motion;
    private bool _smoke;
    private string? _capture;
    private double _time;
    private int _frames;
    private bool _cohort;
    private bool _captureSignal;
    private bool _diagnostics;
    private MeshInstance3D _selectionRing=null!;
    private readonly List<double> _frameMs=new();
    public static string? Argument(string[] args,string key)
    {
        int i=Array.IndexOf(args,key); return i>=0 && i+1<args.Length?args[i+1]:null;
    }
    public override void _Ready()
    {
        string[] args=OS.GetCmdlineUserArgs();
        _smoke=args.Contains("--t084-smoke"); _capture=Argument(args,"--capture-path");
        if(float.TryParse(Argument(args,"--t084-zoom"),out float z)) _zoom=z;
        if(float.TryParse(Argument(args,"--t084-yaw"),out float y)) _yaw=y;
        _motion=args.Contains("--t084-pivots"); _cohort=args.Contains("--t084-45"); _captureSignal=args.Contains("--t084-signal");
        _diagnostics=args.Contains("--t084-diagnostics");
        _camera=new Camera3D { Current=true,Fov=36,Near=.1f,Far=400 }; AddChild(_camera);
        M7LookProfile look=M7LookProfile.CreateDefault(); look.Outline.Enabled=true; look.WorldCycle.Enabled=true; look.WorldCycle.AnimatePreview=false;
        look.WorldCycle.Environment=(int)M7WorldEnvironment.Earth; look.WorldCycle.LocalTimeHours=14;
        look.Post.FilmGrain=0; look.Normalize();
        M7WorldLightingFrame light=M7WorldLightingEvaluator.Evaluate(look.WorldCycle);
        AddChild(new DirectionalLight3D { RotationDegrees=new Vector3(-light.KeyElevation,light.KeyAzimuth,0),
            LightColor=light.KeyColor,LightEnergy=light.KeyEnergy,ShadowEnabled=true,ShadowOpacity=light.ShadowOpacity });
        AddChild(new DirectionalLight3D { RotationDegrees=new Vector3(-light.FillElevation,light.FillAzimuth,0),
            LightColor=light.FillColor,LightEnergy=light.FillEnergy });
        AddChild(new WorldEnvironment { Environment=new Godot.Environment {
            BackgroundMode=Godot.Environment.BGMode.Color,BackgroundColor=light.BackgroundColor,
            AmbientLightSource=Godot.Environment.AmbientSource.Color,AmbientLightColor=light.AmbientColor,
            AmbientLightEnergy=light.AmbientEnergy,TonemapMode=(Godot.Environment.ToneMapper)look.Post.Tonemapper,
            TonemapExposure=Mathf.Pow(2,look.Post.Exposure) } });
        ShaderMaterial post=new() { Shader=new Shader {Code=M7LookLab.PostShader}, RenderPriority=-128 };
        M7LookLab.ApplyScreenCompositeParameters(post,look);
        AddChild(new MeshInstance3D {Mesh=new QuadMesh {Size=new Vector2(2,2),FlipFaces=true},MaterialOverride=post,
            ExtraCullMargin=16384,CastShadow=GeometryInstance3D.ShadowCastingSetting.Off});
        AddChild(new MeshInstance3D {Mesh=new BoxMesh {Size=new Vector3(22,.15f,12)},Position=new Vector3(0,-.08f,0),
            MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color("52605b"),Roughness=.92f} });
        for(int i=0;i<3;i++)
        {
            HoverScoutProductionView model=new() {Position=_diagnostics ? new Vector3((i-1)*3.2f,0,0) : Vector3.Zero};
            AddChild(model); model.SetLod(HoverScoutProductionView.Lods[i]); model.SetTeam((byte)(i==1?1:0));
            _models.Add(model);
            if(_diagnostics) AddLabel(HoverScoutProductionView.Lods[i]+" · "+model.LodStats(HoverScoutProductionView.Lods[i]).Triangles+" tris",
                model.Position+new Vector3(0,2.25f,0));
        }
        // Existing Crew proxy: no second production unit is authored here.
        if(_diagnostics) AddChild(new MeshInstance3D {Mesh=new CapsuleMesh {Radius=.35f,Height=1,RadialSegments=16,Rings=8},
            Scale=new Vector3(2,1.45f,2),Position=new Vector3(-5.8f,.725f,0),
            MaterialOverride=LegoMaterialLibrary.MoldedPolymer(new Color("19d1a8"))});
        if(_diagnostics) AddLabel("Crew · current game proxy\n1.45 world units",new Vector3(-5.8f,2.25f,0));
        _selectionRing=new MeshInstance3D {Name="PilotSelection",Mesh=new TorusMesh {InnerRadius=1.12f,OuterRadius=1.15f,Rings=48,RingSegments=6},
            Position=new Vector3(0,.015f,0),MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color("f1da4a"),ShadingMode=BaseMaterial3D.ShadingModeEnum.Unshaded}};
        AddChild(_selectionRing);
        CanvasLayer ui=new(); AddChild(ui);
        _status=new Label {Position=new Vector2(20,20)}; _status.AddThemeFontSizeOverride("font_size",18); ui.AddChild(_status);
        UpdateCamera();
        Verify();
        UpdateCamera();
        GD.Print("T084 MODE: Hover Scout review ready; controls=Z/X/C,Q/E,D,P,Space,Esc");
        if(_cohort)
        {
            foreach(var m in _models) m.Visible=false;
            for(int i=0;i<45;i++)
            {
                HoverScoutProductionView unit=new() {Position=new Vector3((i%9-4)*2.5f,0,(i/9-2)*2.5f)};
                AddChild(unit); unit.SetLod("Combat");
            }
        }
    }
    private void AddLabel(string text,Vector3 pos)
    {
        AddChild(new Label3D {Text=text,Position=pos,FontSize=30,PixelSize=.008f,Billboard=BaseMaterial3D.BillboardModeEnum.Enabled});
    }
    private void UpdateCamera()
    {
        Vector2 size=GetViewport().GetVisibleRect().Size;
        float distance=_zoom*2*.5f/(Mathf.Tan(Mathf.DegToRad(18))*size.X/size.Y);
        bool detail=_zoom<24;
        float yaw=Mathf.DegToRad(_yaw),pitch=Mathf.DegToRad(detail?38:58);
        Vector3 focus=_diagnostics ? (detail?new(-3.2f,.9f,0):new(-1.2f,.8f,0)) : new(0,1,0);
        for(int i=0;i<_models.Count;i++) _models[i].Visible=(_diagnostics && !detail) || i==0;
        _selectionRing.Visible=!_diagnostics;
        if(!_diagnostics) _models[0].SetLod(_zoom<30?"Close":_zoom>62?"Strategic":"Combat");
        foreach(Node child in GetChildren())
        {
            if(child is Label3D label) label.Visible=!detail;
            if(child is MeshInstance3D {Mesh:CapsuleMesh} crew) crew.Visible=!detail;
        }
        _camera.Position=focus+new Vector3(Mathf.Sin(yaw)*Mathf.Cos(pitch),Mathf.Sin(pitch),Mathf.Cos(yaw)*Mathf.Cos(pitch))*distance;
        _camera.LookAt(focus);
        _status.Text=_diagnostics ? $"T084 · HOVER SCOUT 4910 · CANDIDATE, NOT ACCEPTED\n"+
            $"Z/X/C: 24/44/72 cells · Q/E: orbit · D: detail · P: diagnostic pivots · Space: short signal · Esc: ordinary game\n"+
            $"Zoom {_zoom} · scanner pivots {(_motion?"DIAGNOSTIC MOTION":"source rest")}; gameplay uses brief signal only" :
            "Hover Scout · 4910\nQ / E — повернути · Z / X / C — відстань · D — деталі · Space — сигнал\nEsc — підготовлена гра";
    }
    private void Verify()
    {
        foreach(HoverScoutProductionView model in _models)
        {
            if(!model.VerifyTeamIsolation()) throw new InvalidOperationException("Clean review contains team marker or source recoloring");
            int previous=int.MaxValue;
            foreach(string lod in HoverScoutProductionView.Lods)
            {
                var stats=model.LodStats(lod);
                if(stats.Triangles>=previous || stats.Meshes>16 || stats.Surfaces>16)
                    throw new InvalidOperationException("T084 LOD/batching regression");
                previous=stats.Triangles;
                Node3D lr=(Node3D)model.Model.FindChild("LOD_"+lod,true,false)!;
                string[] limbs={"ArmRight","ArmLeft","HandRight","HandLeft","LegRight","LegLeft"};
                var limbNodes=lr.FindChildren("Body_Minifig_*_"+lod,"MeshInstance3D",true,false);
                if(limbNodes.Count!=6) throw new InvalidOperationException("Duplicate/missing imported source/replacement limb");
                foreach(string name in limbs)
                {
                    var found=limbNodes.OfType<MeshInstance3D>().Where(n=>n.Name=="Body_Minifig_"+name+"_"+lod).ToArray();
                    if(found.Length!=1 || found[0].Mesh!.GetSurfaceCount()!=1 || Math.Abs(found[0].GlobalBasis.Determinant()-1)>1e-5)
                        throw new InvalidOperationException("Imported limb frame/surface/count regression: "+name);
                }
                string suffix=lod=="Close"?"":"_"+lod;
                Node3D pivot=(Node3D)lr.FindChild("Pivot_ToolPitch"+suffix,true,false)!;
                if(pivot.GetChildren().Any(n=>n is MeshInstance3D))
                    throw new InvalidOperationException("Removed binocular geometry reappeared");
                model.SetLod(lod);
                Vector3 socketPoint=model.SurveySocket.GlobalPosition;
                model.SetDiagnosticPose(.13f,.11f);
                if(!pivot.Rotation.IsEqualApprox(Vector3.Zero) || socketPoint.DistanceTo(model.SurveySocket.GlobalPosition)>.00001f)
                    throw new InvalidOperationException("Neutral pilot/socket moved with retired tool pivot");
            }
            model.SetLod("Combat");
            var state=new LegoSpaceRTS.SimCore.PresentationEntity();
            foreach((float zoom,string expected) in new[]{(24f,"Close"),(44f,"Combat"),(72f,"Strategic"),(44f,"Combat"),(24f,"Close")})
            {
                model.UpdateFromState(state,0,zoom);
                if(model.CurrentLod!=expected) throw new InvalidOperationException("LOD switching regression");
            }
        }
        foreach(float angle in new[]{0f,90f,180f,270f})
        {
            Vector3 forward=new Basis(Vector3.Up,Mathf.DegToRad(HoverScoutProductionView.GameplayYawDegrees(angle)))*Vector3.Forward;
            Vector3 expected=new(Mathf.Cos(Mathf.DegToRad(angle)),0,Mathf.Sin(Mathf.DegToRad(angle)));
            if(forward.Dot(expected)<.99999f) throw new InvalidOperationException("Hover Scout gameplay forward mismatch");
        }
        for(int i=0;i<3;i++) { _models[i].SetLod(HoverScoutProductionView.Lods[i]); _models[i].SetTeam((byte)(i==1?1:0)); }
        GD.Print("T084 CONTRACT: PASS imported geometry neutral-pilot=all-3-LODs no-marker no-binoculars lod-switch=24/44/72 scale=1 sockets=source names=bound");
    }
    public override void _Process(double delta)
    {
        _time+=Math.Min(delta,.1);
        foreach(var m in _models) m.AdvancePresentation(delta);
        if(_captureSignal && _frames==58) _models[0].TriggerSignal();
        if(_motion) foreach(var m in _models) m.SetDiagnosticPose((float)Math.Sin(_time*2)*.12f,(float)Math.Sin(_time*2)*.10f);
        if(_cohort && _frames>=60) _frameMs.Add(delta*1000);
        if(!_smoke || ++_frames<(_cohort?360:60)) return;
        if(_capture is not null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(_capture)!);
            if(GetViewport().GetTexture().GetImage().SavePng(_capture)!=Error.Ok) {AutomatedSmokeExit.Finish(this,2);return;}
        }
        if(_cohort)
        {
            _frameMs.Sort();
            GD.Print($"T084 45-MODEL DIAGNOSTIC: count=45 lod=Combat meanMs={_frameMs.Average():F2} p95Ms={_frameMs[(int)(_frameMs.Count*.95)]:F2} fps={Engine.GetFramesPerSecond()} draws={RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalDrawCallsInFrame)} battle-simulation=not-measured");
        }
        foreach(var model in _models.Take(1)) foreach(string lod in HoverScoutProductionView.Lods)
            GD.Print($"T084 TELEMETRY: {lod} {model.LodStats(lod)}");
        GD.Print($"T084 REVIEW: PASS zoom={_zoom} yaw={_yaw} draw_calls={RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalDrawCallsInFrame)}");
        AutomatedSmokeExit.Finish(this,0);
    }
    public override void _UnhandledInput(InputEvent ev)
    {
        if(ev is not InputEventKey {Pressed:true,Echo:false} k) return;
        switch(k.Keycode)
        {
            case Key.Z:_zoom=24;break;case Key.X:_zoom=44;break;case Key.C:_zoom=72;break;
            case Key.D:_zoom=6;break;case Key.Q:_yaw-=45;break;case Key.E:_yaw+=45;break;
            case Key.Space:foreach(var m in _models) m.TriggerSignal();break;
            case Key.P:_motion=!_motion; foreach(var m in _models) m.SetDiagnosticPose(0,0);break;
            case Key.Escape:
                Error result=GetTree().ChangeSceneToFile("res://Scenes/T084HoverScoutGame.tscn");
                GD.Print($"T084 REVIEW INPUT: key=Escape target=prepared ordinary game result={result}");return;
            default:return;
        }
        UpdateCamera();GetViewport().SetInputAsHandled();
        GD.Print($"T084 REVIEW INPUT: key={k.Keycode} zoom={_zoom} yaw={_yaw} diagnosticMotion={_motion} signal={(k.Keycode==Key.Space ? "triggered" : "unchanged")}");
    }
}
