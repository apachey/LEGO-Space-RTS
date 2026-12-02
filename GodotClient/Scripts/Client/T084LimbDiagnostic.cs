using Godot;
namespace LegoSpaceRTS.Client;
/// <summary>Explicit internal opaque isolation; never the director review default.</summary>
public partial class T084LimbDiagnostic : Node3D
{
    private string _capture=""; private int _frames;
    public override void _Ready()
    {
        string[] args=OS.GetCmdlineUserArgs();
        string path=T084HoverScoutReview.Argument(args,"--t084-limb-glb") ?? throw new InvalidOperationException("Missing diagnostic GLB");
        _capture=T084HoverScoutReview.Argument(args,"--capture-path") ?? "";
        float yaw=float.Parse(T084HoverScoutReview.Argument(args,"--t084-yaw") ?? "90");
        GltfDocument doc=new(); GltfState state=new();
        if(doc.AppendFromFile(path,state)!=Error.Ok) throw new InvalidOperationException("Diagnostic GLB import failed");
        Node3D model=(Node3D)doc.GenerateScene(state);AddChild(model);
        if(args.Contains("--t084-import-only"))
        {
            GltfState second=new();
            if(doc.AppendFromFile(path,second)!=Error.Ok) throw new InvalidOperationException("Repeated import failed");
            Node3D repeat=(Node3D)doc.GenerateScene(second);AddChild(repeat);
            string firstHash=GeometryFingerprint(model),secondHash=GeometryFingerprint(repeat);
            if(firstHash!=secondHash) throw new InvalidOperationException("Nondeterministic GLB import geometry");
            GD.Print($"T084 IMPORT DETERMINISM: PASS sha256={firstHash} parses=2");
            AutomatedSmokeExit.Finish(this,0);return;
        }

        List<MeshInstance3D> meshes=new();
        void Collect(Node n) {if(n is MeshInstance3D mi) meshes.Add(mi);foreach(Node child in n.GetChildren()) Collect(child);}
        Collect(model);
        int expected=path.Contains("torso-legs",StringComparison.Ordinal)?4:2;
        if(meshes.Count!=expected || meshes.Select(m=>m.Name).Distinct().Count()!=expected)
            throw new InvalidOperationException("Duplicate/missing isolated source component");
        Aabb all=new();bool first=true;
        foreach(MeshInstance3D mesh in meshes)
        {
            if(Math.Abs(mesh.GlobalBasis.Determinant()-1)>1e-5) throw new InvalidOperationException("Negative/nonunit imported frame");
            Aabb b=mesh.GlobalTransform*mesh.GetAabb();all=first?b:all.Merge(b);first=false;
            mesh.MaterialOverride=new StandardMaterial3D {AlbedoColor=new Color(.45f,.45f,.45f),Roughness=.7f,CullMode=BaseMaterial3D.CullModeEnum.Back};
            if(mesh.Mesh!.GetSurfaceCount()!=1) throw new InvalidOperationException("Opaque isolation duplicated surfaces");
            var arrays=mesh.Mesh.SurfaceGetArrays(0);
            Vector3[] v=arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array(),n=arrays[(int)Mesh.ArrayType.Normal].AsVector3Array();
            int[] indices=arrays[(int)Mesh.ArrayType.Index].AsInt32Array();int negative=0,positive=0;
            for(int i=0;i<indices.Length;i+=3)
            {
                int a=indices[i],c=indices[i+1],d=indices[i+2];
                float facing=(v[c]-v[a]).Cross(v[d]-v[a]).Dot(n[a]+n[c]+n[d]);
                if(facing< -1e-8) negative++;if(facing>1e-8) positive++;
            }
            if(args.Contains("--t084-check-facing") && positive!=0)
                throw new InvalidOperationException("Imported reflected limb has reversed winding");
            GD.Print($"T084 ISOLATION NODE: {mesh.Name} surfaces=1 triangles={indices.Length/3} determinant={mesh.GlobalBasis.Determinant()} winding-normal-positive={positive} negative={negative} opaque-depth=default");
        }
        Vector3 centre=all.GetCenter();float size=Math.Max(all.Size.X,Math.Max(all.Size.Y,all.Size.Z));
        Camera3D camera=new() {Current=true,Projection=Camera3D.ProjectionType.Orthogonal,Size=size*1.35f,Near=.01f,Far=100};AddChild(camera);
        float y=Mathf.DegToRad(yaw),pitch=Mathf.DegToRad(25);
        camera.Position=centre+new Vector3(Mathf.Sin(y)*Mathf.Cos(pitch),Mathf.Sin(pitch),-Mathf.Cos(y)*Mathf.Cos(pitch))*size*3;
        camera.LookAt(centre);
        AddChild(new DirectionalLight3D {RotationDegrees=new Vector3(-35,-30,0),LightEnergy=1.2f});
        AddChild(new DirectionalLight3D {RotationDegrees=new Vector3(-25,150,0),LightEnergy=.65f});
        AddChild(new WorldEnvironment {Environment=new Godot.Environment {BackgroundMode=Godot.Environment.BGMode.Color,BackgroundColor=new Color(.13f,.13f,.13f),AmbientLightSource=Godot.Environment.AmbientSource.Color,AmbientLightColor=Colors.White,AmbientLightEnergy=.25f}});
    }
    private static string GeometryFingerprint(Node root)
    {
        List<MeshInstance3D> meshes=new();
        void Collect(Node n) {if(n is MeshInstance3D mi) meshes.Add(mi);foreach(Node child in n.GetChildren()) Collect(child);}
        Collect(root);
        if(meshes.Count!=21 || meshes.Select(m=>m.Name).Distinct().Count()!=21)
            throw new InvalidOperationException("Production import duplicated/missed limb shell");
        using MemoryStream bytes=new();using BinaryWriter writer=new(bytes);
        foreach(MeshInstance3D m in meshes.OrderBy(m=>m.Name.ToString(),StringComparer.Ordinal))
        {
            if(Math.Abs(m.GlobalBasis.Determinant()-1)>1e-5) throw new InvalidOperationException("Imported negative/nonunit transform");
            writer.Write(m.Name.ToString());writer.Write(m.Mesh!.GetSurfaceCount());
            for(int surface=0;surface<m.Mesh.GetSurfaceCount();surface++)
            {
                var a=m.Mesh.SurfaceGetArrays(surface);Vector3[] v=a[(int)Mesh.ArrayType.Vertex].AsVector3Array(),n=a[(int)Mesh.ArrayType.Normal].AsVector3Array();int[] index=a[(int)Mesh.ArrayType.Index].AsInt32Array();
                writer.Write(v.Length);writer.Write(index.Length);
                foreach(Vector3 p in v) {writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);}
                foreach(Vector3 p in n) {writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);}
                foreach(int i in index) writer.Write(i);
                for(int i=0;i<index.Length;i+=3)
                {
                    int x=index[i],y=index[i+1],z=index[i+2];
                    if((v[y]-v[x]).Cross(v[z]-v[x]).Dot(n[x]+n[y]+n[z])>1e-7)
                        throw new InvalidOperationException("Imported winding opposes Godot clockwise/outward normals");
                }
            }
        }
        writer.Flush();return Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(bytes.ToArray()));
    }
    public override void _Process(double delta)
    {
        if(++_frames<30) return;
        if(_capture.Length>0 && GetViewport().GetTexture().GetImage().SavePng(_capture)!=Error.Ok) {AutomatedSmokeExit.Finish(this,2);return;}
        GD.Print("T084 ISOLATION: PASS imported exact component count, positive unit frames, one opaque surface each; no overlays");
        AutomatedSmokeExit.Finish(this,0);
    }
}
