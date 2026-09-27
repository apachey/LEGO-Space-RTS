using Godot;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Presentation;

/// <summary>T084 presentation-only binding. No content or simulation changes.</summary>
public partial class HoverScoutProductionView : Node3D
{
    public const string AssetPath = "res://Assets/M85/unit.rock_raiders.hover_scout/unit.rock_raiders.hover_scout.glb";
    public static readonly ContentId ContentType = StableId.FromKey("unit.rock_raiders.hover_scout");
    public static readonly string[] Lods = { "Close", "Combat", "Strategic" };
    private readonly List<Node3D> _lods = new();
    private readonly List<(Node3D Yaw, Node3D Pitch)> _pivots = new();
    private readonly List<ShaderMaterial> _team = new();
    private Node3D _model = null!;
    private double _signalSeconds;
    private double _hoverTime;
    private MeshInstance3D _pulse=null!;
    private Transform3D _surveyRestRelative;
    private Node3D _scannerVfx=null!;
    public string CurrentLod { get; private set; } = "Combat";
    public Node3D SurveySocket => (Node3D)_model.FindChild("Socket_SurveyPulse", true, false)!;
    public Node3D HealthSocket => (Node3D)_model.FindChild("Socket_Health", true, false)!;
    public Node3D Model => _model;

    public override void _Ready()
    {
        Name = "HoverScoutProduction";
        _model = GD.Load<PackedScene>(AssetPath).Instantiate<Node3D>();
        AddChild(_model);
        Dictionary<M7LookMaterialRole, Material> master = M7LookMaterialFactory.BuildSharedMaterials(M7LookProfile.CreateDefault());
        foreach (string lod in Lods)
        {
            Node3D lr = (Node3D)_model.FindChild("LOD_" + lod, true, false)!;
            _lods.Add(lr);
            string suffix = lod == "Close" ? "" : "_" + lod;
            _pivots.Add(((Node3D)lr.FindChild("Pivot_ScannerYaw" + suffix,true,false)!,
                (Node3D)lr.FindChild("Pivot_ToolPitch" + suffix,true,false)!));
            BindMaterials(lr,master);
        }
        _surveyRestRelative=_pivots[0].Pitch.GlobalTransform.AffineInverse()*SurveySocket.GlobalTransform;
        _scannerVfx=(Node3D)_model.FindChild("Socket_ScannerVfx",true,false)!;
        _pulse=new MeshInstance3D { Name="SurveySignal", Mesh=new SphereMesh {Radius=.055f,Height=.11f,RadialSegments=12,Rings=6},
            MaterialOverride=M7LookMaterialFactory.Emissive(new Color("aaff30"),2f,1f,.3f),Visible=false };
        SurveySocket.AddChild(_pulse);
        SetLod("Combat");
    }

    private void BindMaterials(Node node, Dictionary<M7LookMaterialRole,Material> master)
    {
        if (node is MeshInstance3D { Mesh: Mesh mesh } mi)
        {
            for (int s = 0; s < mesh.GetSurfaceCount(); s++)
            {
                StandardMaterial3D? source = mesh.SurfaceGetMaterial(s) as StandardMaterial3D;
                if (source is null) throw new InvalidOperationException("Missing authored LEGO material");
                string name = source.ResourceName;
                bool team = name.Contains("TeamTile",StringComparison.Ordinal);
                Material bound;
                if (name.StartsWith("Glass_",StringComparison.Ordinal))
                {
                    // Non-emissive saturated polymer, preserve authored transparency.
                    bound = (StandardMaterial3D)source.Duplicate();
                    ((StandardMaterial3D)bound).CullMode = BaseMaterial3D.CullModeEnum.Disabled;
                }
                else
                {
                    M7LookMaterialRole role = M7LookMaterialFactory.InferRole(mi.Name);
                    ShaderMaterial shader = (ShaderMaterial)master[role].Duplicate();
                    shader.SetShaderParameter("base_color",source.AlbedoColor);
                    // Small molded LEGO parts keep restrained relief, no steel recolor.
                    shader.SetShaderParameter("metallic_value",0f);
                    shader.SetShaderParameter("roughness_value",.30f);
                    shader.SetShaderParameter("brushed_amount",0f);
                    shader.SetShaderParameter("texture_strength",.025f);
                    shader.SetShaderParameter("relief_strength",.0005f);
                    shader.SetShaderParameter("roughness_variation",.015f);
                    bound=shader;
                    if (team) _team.Add(shader);
                }
                mi.SetSurfaceOverrideMaterial(s,bound);
            }
        }
        foreach (Node child in node.GetChildren()) BindMaterials(child,master);
    }

    public bool VerifyTeamIsolation()
    {
        List<(ShaderMaterial Material, Color Color)> fixedColors = new();
        void Collect(Node n)
        {
            if(n is MeshInstance3D {Mesh:Mesh m} mi) for(int i=0;i<m.GetSurfaceCount();i++)
            {
                if(mi.GetSurfaceOverrideMaterial(i) is ShaderMaterial sm && !_team.Contains(sm))
                    fixedColors.Add((sm,sm.GetShaderParameter("base_color").AsColor()));
            }
            foreach(Node c in n.GetChildren()) Collect(c);
        }
        Collect(_model);
        SetTeam(0); Color first=_team[0].GetShaderParameter("base_color").AsColor();
        SetTeam(1); bool changed=first!=_team[0].GetShaderParameter("base_color").AsColor();
        bool valid=changed && _team.Count==3 && fixedColors.All(x=>x.Color==x.Material.GetShaderParameter("base_color").AsColor());
        SetTeam(0); return valid;
    }

    public void SetTeam(byte owner)
    {
        foreach (ShaderMaterial material in _team)
            material.SetShaderParameter("base_color", owner==0 ? new Color("27b8f0") : new Color("ed5437"));
    }

    public void SetLod(string lod)
    {
        if (!Lods.Contains(lod)) throw new ArgumentException("Unknown LOD",nameof(lod));
        CurrentLod=lod;
        for (int i=0;i<Lods.Length;i++) _lods[i].Visible=Lods[i]==lod;
        UpdateScannerSockets();
    }

    public void UpdateFromState(PresentationEntity entity, double delta, float zoomCells)
    {
        SetTeam(entity.Owner);
        // Bounded zoom hysteresis, matched to exact 24/44/72 review bands.
        string desired = CurrentLod switch
        {
            "Close" => zoomCells>34 ? "Combat" : "Close",
            "Strategic" => zoomCells<58 ? "Combat" : "Strategic",
            _ => zoomCells<30 ? "Close" : zoomCells>62 ? "Strategic" : "Combat"
        };
        SetLod(desired);
        AdvancePresentation(delta);
        // Scanner pivots remain source-locked at rest in ordinary gameplay.
        SetDiagnosticPose(0,0);
    }

    public void AdvancePresentation(double delta)
    {
        _hoverTime+=Math.Min(delta,.1);
        _model.Position = new Vector3(0,(float)Math.Sin(_hoverTime*2.1)*.016f,0);
        _signalSeconds=Math.Max(0,_signalSeconds-delta);
        _pulse.Visible=_signalSeconds>0;
    }

    public void TriggerSignal() => _signalSeconds=.18;

    public void SetDiagnosticPose(float yaw, float pitch)
    {
        foreach ((Node3D y, Node3D p) in _pivots)
        {
            y.Rotation=new Vector3(0,yaw,0); p.Rotation=new Vector3(pitch,0,0);
        }
        UpdateScannerSockets();
    }

    private void UpdateScannerSockets()
    {
        SurveySocket.GlobalTransform=_pivots[Array.IndexOf(Lods,CurrentLod)].Pitch.GlobalTransform*_surveyRestRelative;
        _scannerVfx.GlobalTransform=SurveySocket.GlobalTransform;
    }

    public (int Meshes, int Surfaces, int Triangles) LodStats(string lod)
    {
        int meshes=0,surfaces=0,triangles=0;
        void Count(Node node)
        {
            if (node is MeshInstance3D { Mesh: Mesh m }) { meshes++; surfaces+=m.GetSurfaceCount(); triangles+=m.GetFaces().Length/3; }
            foreach (Node c in node.GetChildren()) Count(c);
        }
        Count(_lods[Array.IndexOf(Lods,lod)]); return (meshes,surfaces,triangles);
    }
}
