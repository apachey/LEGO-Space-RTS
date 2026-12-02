using Godot;
using System.Security.Cryptography;
using System.Text.Json;
using FileAccess=Godot.FileAccess;

namespace LegoSpaceRTS.Client;

/// <summary>Explicit isolated batch gate; never changes normal unit bindings.</summary>
public partial class T084BatchReview : Node3D
{
    public sealed record Entry(string Key,string Name,string Glb,string RawGlb,string GlbSha256,bool Ready,string Message,bool ReviewEligible=true);
    private Entry[] _entries=Array.Empty<Entry>(),_allEntries=Array.Empty<Entry>();
    private readonly Dictionary<string,string> _decisions=new(StringComparer.Ordinal);
    private Node3D? _model;
    private Camera3D _camera=null!;
    private Label _title=null!,_status=null!;
    private Button _accept=null!;
    private LineEdit _problem=null!;
    private float _zoom=24,_yaw=216,_detailZoom=5,_focusHeight=1;
    private int _index,_frames;
    private bool _smoke,_orientationPreview,_detailMode=true;
    private bool _single7694;
    private double _previewTime;
    private bool _verifiedImports;
    private int _importFailures;
    private string? _capture;
    public override void _Ready()
    {
        string[] args=OS.GetCmdlineUserArgs();
        _single7694=args.Contains("--t084-7694-review");
        _smoke=args.Contains("--t084-batch-smoke");_capture=T084HoverScoutReview.Argument(args,"--capture-path");
        _allEntries=JsonSerializer.Deserialize<Entry[]>(FileAccess.GetFileAsString(_single7694 ? "res://Assets/T084Batch/review-7694.json" : "res://Assets/T084Batch/review-ledger.json"))
            ?? throw new InvalidOperationException("Missing batch ledger");
        if(_single7694)
        {
            if(_allEntries.Length!=1 || _allEntries[0].Key!="7694:unit.astronauts.t3_trike" || !_allEntries[0].Ready || !_allEntries[0].ReviewEligible)
                throw new InvalidOperationException("7694 review must contain only the complete authorized T3 Trike");
            _entries=_allEntries;
        }
        else
        {
            if(_allEntries.Length!=13 || _allEntries.Select(e=>e.Key).Distinct(StringComparer.Ordinal).Count()!=13)
                throw new InvalidOperationException("Batch scope must contain exactly13 remaining authorized manifests");
            _entries=_allEntries.Where(e=>e.Ready).Where(e=>e.ReviewEligible).ToArray();
            if(_entries.Length!=3 || !_entries.Select(e=>e.Key.Split(':')[0]).ToHashSet(StringComparer.Ordinal).SetEquals(new[]{"4940","7303","7695"}))
                throw new InvalidOperationException("Final review scope must contain exactly4940,7303,7695");
        }
        if(_allEntries.Any(e=>!e.Ready && (e.Glb.Length!=0||e.RawGlb.Length!=0)))throw new InvalidOperationException("Incomplete asset exposed to review");
        string? selected=T084HoverScoutReview.Argument(args,"--t084-batch-set");
        if(selected!=null) _index=Array.FindIndex(_entries,e=>e.Key.StartsWith(selected+":",StringComparison.Ordinal));
        if(_entries.Length>0 && _index<0)throw new InvalidOperationException("Set outside authorized batch");
        if(FileAccess.FileExists("user://t084-complete-production-visual-review.json"))
        {
            var saved=JsonSerializer.Deserialize<Dictionary<string,string>>(FileAccess.GetFileAsString("user://t084-complete-production-visual-review.json"));
            if(saved!=null)foreach(var pair in saved)_decisions[pair.Key]=pair.Value;
        }
        _camera=new Camera3D {Current=true,Fov=36,Near=.1f,Far=400};AddChild(_camera);
        AddChild(new DirectionalLight3D {RotationDegrees=new Vector3(-48,-30,0),LightEnergy=1.15f,ShadowEnabled=true});
        AddChild(new DirectionalLight3D {RotationDegrees=new Vector3(-30,140,0),LightEnergy=.5f});
        AddChild(new WorldEnvironment {Environment=new Godot.Environment {
            BackgroundMode=Godot.Environment.BGMode.Color,BackgroundColor=new Color("414b50"),
            AmbientLightSource=Godot.Environment.AmbientSource.Color,AmbientLightColor=new Color("e1e8ed"),AmbientLightEnergy=.4f,
            // A metallic visor needs neutral environment reflections. Keep the
            // clean solid background; this sky supplies reflections only.
            ReflectedLightSource=Godot.Environment.ReflectionSource.Sky,
            Sky=new Sky {SkyMaterial=new ProceduralSkyMaterial {
                SkyTopColor=new Color("bac4ca"),SkyHorizonColor=new Color("d9dfe2"),
                GroundBottomColor=new Color("77858a"),GroundHorizonColor=new Color("c2cbcf"),
                SunAngleMax=0,UseDebanding=true}}}});
        AddChild(new MeshInstance3D {Mesh=new BoxMesh {Size=new Vector3(60,.1f,60)},Position=new Vector3(0,-.06f,0),
            MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color("52605b"),Roughness=.9f}});
        CanvasLayer canvas=new();AddChild(canvas);
        PanelContainer panel=new() {Position=new Vector2(16,16),CustomMinimumSize=new Vector2(540,0)};canvas.AddChild(panel);
        VBoxContainer column=new();panel.AddChild(column);
        column.AddChild(new Label {Text=_single7694 ? "Перевірка 7694: T3 Trike" : "Повторна перевірка: 3 моделі"});
        _title=new Label {AutowrapMode=TextServer.AutowrapMode.WordSmart,CustomMinimumSize=new Vector2(520,0)};_title.AddThemeFontSizeOverride("font_size",24);column.AddChild(_title);
        _status=new Label {AutowrapMode=TextServer.AutowrapMode.WordSmart,CustomMinimumSize=new Vector2(520,90)};column.AddChild(_status);
        HBoxContainer nav=new();column.AddChild(nav);
        AddButton(nav,"← Попередня",()=>Change(-1));AddButton(nav,"Наступна →",()=>Change(1));
        AddButton(nav,"Повернути ↶",()=> {_yaw-=45;Camera();});AddButton(nav,"Повернути ↷",()=> {_yaw+=45;Camera();});
        HBoxContainer distance=new();column.AddChild(distance);
        foreach(float zoom in new[]{24f,44f,72f}) {float z=zoom;AddButton(distance,$"Відстань {z:0}",()=> {_detailMode=false;_zoom=z;Camera();});}
        AddButton(distance,"Детально",()=> {_detailMode=true;_zoom=_detailZoom;Camera();});
        AddButton(distance,"Вигляд спереду",()=> {_yaw=180;Camera();});
        AddButton(column,"Показати напрямок руху",()=> {_orientationPreview=!_orientationPreview;_previewTime=0;});
        var incomplete=_allEntries.Where(e=>!e.Ready).ToArray();
        if(incomplete.Length>0)column.AddChild(new Label {Text="Очікують завершення (поза переглядом):\n"+string.Join("\n",incomplete.Select(e=>e.Key.Split(':')[0]+" · "+e.Message)),AutowrapMode=TextServer.AutowrapMode.WordSmart,CustomMinimumSize=new Vector2(520,0)});
        _problem=new LineEdit {PlaceholderText="Якщо є проблема — коротко опишіть її"};column.AddChild(_problem);
        HBoxContainer decisions=new();column.AddChild(decisions);
        _accept=AddButton(decisions,"Виглядає правильно",()=>Record("ACCEPT"));
        AddButton(decisions,"Є проблема",()=>Record("PROBLEM"));
        column.AddChild(new Label {Text=_single7694 ? "4910 і 12 моделей уже прийняті та поза переглядом.\nТут лише новий 7694; прийняття прив’язане до хешу моделі." : "4910 і 9 моделей уже прийняті та поза повторним переглядом. Ідентифікаційних маркерів немає.\nРух, VFX і динамічне освітлення перевіряються окремо."});
        if(_smoke) {VerifyImports();VerifyReviewRouting();_verifiedImports=true;}
        ShowCurrent();GD.Print("T084 BATCH REVIEW: ready; complete assets only; incomplete assets have no preview resource");
    }
    private static Button AddButton(Node parent,string text,Action action)
    {
        Button b=new() {Text=text};b.Pressed+=action;parent.AddChild(b);return b;
    }
    private void Change(int delta) {if(_entries.Length==0)return;_index=(_index+delta+_entries.Length)%_entries.Length;_orientationPreview=false;_problem.Text="";ShowCurrent();}
    private void ShowCurrent()
    {
        if(_model!=null) {RemoveChild(_model);_model.QueueFree();_model=null;}
        if(_entries.Length==0){_title.Text="Немає завершених кандидатів";_status.Text="Неповні моделі не показуються як готові юніти.";_accept.Disabled=true;Camera();return;}
        Entry e=_entries[_index];_title.Text=$"{_index+1}/{_entries.Length} · {e.Key.Split(':')[0]} · {e.Name}";
        _status.Text=e.Ready ? "Готово до перевірки зовнішнього вигляду. Обертайте модель і перевірте три відстані." : "Модель ще не готова до прийняття.\n"+e.Message;
        if(_decisions.TryGetValue(e.Key+"@"+e.GlbSha256,out string? decision))_status.Text+="\nВаша позначка: "+(decision=="ACCEPT"?"виглядає правильно":decision.Replace("PROBLEM","є проблема",StringComparison.Ordinal));
        _accept.Disabled=!e.Ready;
        if(e.Ready && e.Glb.Length>0)
        {
            PackedScene scene=GD.Load<PackedScene>(e.Glb) ?? throw new InvalidOperationException("Missing imported review model");
            _model=scene.Instantiate<Node3D>();AddChild(_model);
            foreach(Node3D n in Nodes(_model).OfType<Node3D>())
                if(n.Name.ToString().StartsWith("LOD_",StringComparison.Ordinal))n.Visible=n.Name=="LOD_Close";
            var visibleMeshes=Nodes(_model).OfType<MeshInstance3D>().Where(n=>n.IsVisibleInTree() && n.Mesh!=null).ToArray();
            if(visibleMeshes.Length>0)
            {
                Aabb box=visibleMeshes[0].GlobalTransform*visibleMeshes[0].Mesh.GetAabb();
                foreach(var mesh in visibleMeshes.Skip(1))box=box.Merge(mesh.GlobalTransform*mesh.Mesh.GetAabb());
                _focusHeight=box.GetCenter().Y;
                _detailZoom=Mathf.Clamp(Mathf.Max(box.Size.X,Mathf.Max(box.Size.Y,box.Size.Z))*(_single7694?1.6f:1.25f),5,24);
                if(_detailMode)_zoom=_detailZoom;
            }

        }
        Camera();
    }
    private static IEnumerable<Node> Nodes(Node root)
    {yield return root;foreach(Node child in root.GetChildren())foreach(Node n in Nodes(child))yield return n;}
    private void Camera()
    {
        if(_model!=null)
            foreach(Node3D n in Nodes(_model).OfType<Node3D>())
                if(n.Name.ToString().StartsWith("LOD_",StringComparison.Ordinal))n.Visible=n.Name==(_zoom<30?"LOD_Close":_zoom>62?"LOD_Strategic":"LOD_Combat");
        Vector2 size=GetViewport().GetVisibleRect().Size;
        float distance=_zoom/(Mathf.Tan(Mathf.DegToRad(18))*size.X/size.Y),yaw=Mathf.DegToRad(_yaw),pitch=Mathf.DegToRad(_detailMode?40:58);
        Vector3 focus=new(0,_focusHeight,0);
        _camera.Position=focus+new Vector3(Mathf.Sin(yaw)*Mathf.Cos(pitch),Mathf.Sin(pitch),Mathf.Cos(yaw)*Mathf.Cos(pitch))*distance;
        _camera.LookAt(focus);
        _camera.HOffset=-_zoom*(_single7694?.30f:.45f);
    }
    private void Record(string choice)
    {
        if(_entries.Length==0 || !_entries[_index].Ready)return;
        _decisions[_entries[_index].Key+"@"+_entries[_index].GlbSha256]=choice=="PROBLEM" && _problem.Text.Length>0 ? choice+": "+_problem.Text : choice;
        using FileAccess file=FileAccess.Open("user://t084-complete-production-visual-review.json",FileAccess.ModeFlags.Write);
        file.StoreString(JsonSerializer.Serialize(_decisions));ShowCurrent();
    }
    private void VerifyImports()
    {
        foreach(Entry e in _allEntries.Where(e=>e.Ready))
        {
            if(e.Glb.Length==0) {GD.Print($"T084 BATCH IMPORT: {e.Key} NOT_RUN_BUILD_FAILED");continue;}
            try
            {
            byte[] raw=FileAccess.GetFileAsBytes(e.RawGlb);
            if(raw.Length==0 || !Convert.ToHexString(SHA256.HashData(raw)).Equals(e.GlbSha256,StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Packaged canonical GLB bytes missing/changed: "+e.Key);
            GltfDocument document=new();GltfState a=new(),b=new();
            uint flags=(uint)GltfDocument.ImportFlags.ForceDisableMeshCompression;
            if(document.AppendFromBuffer(raw,"res://Assets/T084Batch",a,flags)!=Error.Ok || document.AppendFromBuffer(raw,"res://Assets/T084Batch",b,flags)!=Error.Ok)
                throw new InvalidOperationException("GLB parse failed: "+e.Key);
            Node3D first=(Node3D)document.GenerateScene(a),second=(Node3D)document.GenerateScene(b);AddChild(first);AddChild(second);
            string x=Fingerprint(first),y=Fingerprint(second);
            if(x!=y)throw new InvalidOperationException("Nondeterministic imported geometry: "+e.Key);
            PackedScene packed=GD.Load<PackedScene>(e.Glb) ?? throw new InvalidOperationException("Godot editor import failed: "+e.Key);
            Node3D imported=packed.Instantiate<Node3D>();AddChild(imported);
            Node3D importedAgain=packed.Instantiate<Node3D>();AddChild(importedAgain);
            if(Fingerprint(imported)!=Fingerprint(importedAgain))throw new InvalidOperationException("Nondeterministic editor import: "+e.Key);
            if(CanonicalFingerprint(imported)!=CanonicalFingerprint(first))
            {
                GD.Print("T084 IMPORT DIFFERENCE direct="+CanonicalTriangles(first).Except(CanonicalTriangles(imported)).FirstOrDefault());
                GD.Print("T084 IMPORT DIFFERENCE editor="+CanonicalTriangles(imported).Except(CanonicalTriangles(first)).FirstOrDefault());
                throw new InvalidOperationException("Editor import changes oriented geometry/materials: "+e.Key);
            }
            if(e.Key.StartsWith("5617:",StringComparison.Ordinal)||e.Key.StartsWith("7691:",StringComparison.Ordinal))
            {
                var green=Nodes(imported).OfType<MeshInstance3D>().SelectMany(m=>Enumerable.Range(0,m.Mesh!.GetSurfaceCount()).Select(i=>m.Mesh.SurfaceGetMaterial(i)))
                    .Where(m=>m.ResourceName.Contains("_LEGO_TransGreen",StringComparison.Ordinal)).OfType<StandardMaterial3D>().ToArray();
                if(green.Length==0 || green.Any(m=>m.Transparency==BaseMaterial3D.TransparencyEnum.Disabled || Math.Abs(m.AlbedoColor.A-128f/255)>.001f || m.AlbedoColor.G<=m.AlbedoColor.R))
                    throw new InvalidOperationException("Transparent green alien material did not survive Godot import");
            }
            GD.Print($"T084 BATCH IMPORT: {e.Key} PASS parses=2 editor=identical sha256={x} glbSha256={e.GlbSha256}");
            RemoveChild(first);first.QueueFree();RemoveChild(second);second.QueueFree();RemoveChild(imported);imported.QueueFree();RemoveChild(importedAgain);importedAgain.QueueFree();
            }
            catch(Exception error) {_importFailures++;GD.Print($"T084 BATCH IMPORT: {e.Key} FAIL {error.Message}");}
        }
    }
    private void VerifyReviewRouting()
    {
        int selected=_index;
        if(_allEntries.Where(e=>!e.Ready).Any(e=>e.Glb.Length!=0||e.RawGlb.Length!=0))throw new InvalidOperationException("Incomplete review resource leak");
        for(int i=0;i<_entries.Length;i++)
        {
            _index=i;ShowCurrent();
            if(_model==null || _accept.Disabled || !_title.Text.Contains(_entries[i].Key.Split(':')[0],StringComparison.Ordinal))throw new InvalidOperationException("Complete asset routing failed");
            Change(1);Change(-1);if(_index!=i)throw new InvalidOperationException("Previous/next navigation mismatch");
        }
        foreach(float distance in new[]{24f,44f,72f})
        {
            _detailMode=false;_zoom=distance;_yaw+=45;Camera();
            string expected=distance<30?"LOD_Close":distance>62?"LOD_Strategic":"LOD_Combat";
            if(_model==null || !Nodes(_model).OfType<Node3D>().Any(n=>n.Name==expected && n.IsVisibleInTree()))throw new InvalidOperationException("Gameplay-distance LOD routing mismatch");
            if(!_camera.Position.IsFinite())throw new InvalidOperationException("Invalid gameplay-distance camera");
        }
        _index=selected;_detailMode=true;_zoom=24;_yaw=216;
        GD.Print("T084 BATCH REVIEW ROUTING: PASS complete-only carousel; incomplete status-only; previous/next rotation24/44/72; decisions unchanged");
    }
    private static List<string> CanonicalTriangles(Node root)
    {
        // Godot's editor importer may reorder a vertex cache. Compare oriented
        // triangles/materials, not incidental vertex-buffer ordering. Direct
        // parses and repeated packed imports still get separate exact hashes.
        List<string> triangles=new();
        foreach(MeshInstance3D mesh in Nodes(root).OfType<MeshInstance3D>())
            for(int s=0;s<mesh.Mesh!.GetSurfaceCount();s++)
            {
                var a=mesh.Mesh.SurfaceGetArrays(s);Vector3[] v=a[(int)Mesh.ArrayType.Vertex].AsVector3Array();int[] indices=a[(int)Mesh.ArrayType.Index].AsInt32Array();
                string material=mesh.Mesh.SurfaceGetMaterial(s).ResourceName;
                string Point(Vector3 p)=>$"{p.X:R},{p.Y:R},{p.Z:R}";
                for(int i=0;i<indices.Length;i+=3)
                {
                    string[] corners={Point(v[indices[i]]),Point(v[indices[i+1]]),Point(v[indices[i+2]])};
                    string signature=Enumerable.Range(0,3).Select(k=>string.Join(";",Enumerable.Range(0,3).Select(j=>corners[(j+k)%3]))).OrderBy(x=>x,StringComparer.Ordinal).First();
                    triangles.Add(mesh.Name+"|"+material+"|"+signature);
                }
            }
        return triangles;
    }
    private static string CanonicalFingerprint(Node root)=>Convert.ToHexString(SHA256.HashData(System.Text.Encoding.UTF8.GetBytes(string.Join("\n",CanonicalTriangles(root).OrderBy(x=>x,StringComparer.Ordinal)))));
    private static string Fingerprint(Node3D root)
    {
        var meshes=Nodes(root).OfType<MeshInstance3D>().OrderBy(n=>n.Name.ToString(),StringComparer.Ordinal).ToArray();
        if(meshes.Length!=3 || meshes.Select(m=>m.Name).Distinct().Count()!=3)throw new InvalidOperationException("Duplicate/missing runtime component shell");
        using MemoryStream bytes=new();using BinaryWriter writer=new(bytes);
        foreach(MeshInstance3D mesh in meshes)
        {
            if(Math.Abs(mesh.GlobalBasis.Determinant()-1)>1e-5)throw new InvalidOperationException("Negative/singular or scaled imported frame");
            writer.Write(mesh.Name.ToString());writer.Write(mesh.Mesh!.GetSurfaceCount());
            for(int s=0;s<mesh.Mesh.GetSurfaceCount();s++)
            {
                var arrays=mesh.Mesh.SurfaceGetArrays(s);
                Vector3[] v=arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array(),n=arrays[(int)Mesh.ArrayType.Normal].AsVector3Array();
                Vector2[] uv=arrays[(int)Mesh.ArrayType.TexUV].AsVector2Array();
                int[] indices=arrays[(int)Mesh.ArrayType.Index].AsInt32Array();
                if(v.Length==0 || v.Length!=n.Length || indices.Length%3!=0)throw new InvalidOperationException("Missing imported surfaces/normals");
                if(uv.Length!=v.Length)throw new InvalidOperationException("Missing print UVs");
                writer.Write(v.Length);writer.Write(indices.Length);
                foreach(Vector2 p in uv){if(!p.IsFinite())throw new InvalidOperationException("Invalid print UV");writer.Write(p.X);writer.Write(p.Y);}
                foreach(Vector3 p in v) {if(!p.IsFinite())throw new InvalidOperationException("Nonfinite vertices");writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);}
                foreach(Vector3 p in n) {if(!p.IsFinite()||Math.Abs(p.LengthSquared()-1)>.02f)throw new InvalidOperationException("Invalid normals");writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);}
                foreach(int i in indices)writer.Write(i);
                for(int i=0;i<indices.Length;i+=3)
                {
                    int x=indices[i],y=indices[i+1],z=indices[i+2];
                    if((v[y]-v[x]).Cross(v[z]-v[x]).Dot(n[x]+n[y]+n[z])>1e-7)
                        throw new InvalidOperationException($"Imported winding opposes outward normals: {mesh.Name} surface={s} triangle={i/3}");
                }
            }
        }
        writer.Flush();return Convert.ToHexString(SHA256.HashData(bytes.ToArray()));
    }
    public override void _Process(double delta)
    {
        if(_orientationPreview && _model!=null){_previewTime+=delta;_model.Position=Vector3.Forward*(float)(Math.Sin(_previewTime*.7)*2);}
        else if(_model!=null)_model.Position=Vector3.Zero;
        if(!_smoke||++_frames<30)return;
        if(!_verifiedImports || _importFailures>0)
        {
            GD.Print($"T084 BATCH SMOKE: FAIL importFailures={_importFailures} importsCompleted={_verifiedImports}");
            AutomatedSmokeExit.Finish(this,1);return;
        }
        if(_capture!=null && GetViewport().GetTexture().GetImage().SavePng(_capture)!=Error.Ok) {AutomatedSmokeExit.Finish(this,2);return;}
        GD.Print("T084 BATCH SMOKE: PASS scope, fail-closed review, complete production imports; production acceptance remains separate");
        AutomatedSmokeExit.Finish(this,0);
    }
}
