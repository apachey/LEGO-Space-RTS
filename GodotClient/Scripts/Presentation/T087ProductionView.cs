using Godot;
using System.Security.Cryptography;
using System.Text.Json;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Presentation;

/// <summary>Finite T087 batch: existing T065 frames drive immutable source-backed triangle groups.</summary>
public partial class T087ProductionView : Node3D
{
    public sealed class Group
    {
        public string Name { get; set; } = "";
        public string[] SourceParts { get; set; } = Array.Empty<string>();
        public float[] Pivot { get; set; } = Array.Empty<float>();
        public string Motion { get; set; } = "";
        public string Parent {get;set;}="";
        public float[] Axis {get;set;}=Array.Empty<float>();
        public float[] Minimum {get;set;}=Array.Empty<float>();
        public float[] Maximum {get;set;}=Array.Empty<float>();
        public Vector3 Center => new(Pivot[0],Pivot[1],Pivot[2]);
    }
    public sealed class Entry
    {
        public string Key { get; set; } = "";
        public string Name { get; set; } = "";
        public string RawGlb { get; set; } = "";
        public string GlbSha256 { get; set; } = "";
        public Group[] Groups { get; set; } = Array.Empty<Group>();
        public int[][][] Bindings { get; set; } = Array.Empty<int[][]>();
        public string Number => Key.Split(':')[0];
        public string ContentKey => Key.Split(':')[1];
        public T087MotionProfile Profile {get;set;}=new();
        public string Motion => Profile.Locomotion.Contains("hover")?"hover":Profile.Locomotion.Contains("air")?"air":Profile.Locomotion=="wheeled"?"wheels":Profile.Locomotion=="single-leg-glide"?"hop":"walker";
        public bool HasTool => Number is "1277" or "4940";
        public bool HasLamps => Profile.Lights.Any(l=>l.Kind=="lamp");
        public bool HasSignal => Profile.RecoilDegrees>0 || Profile.Lights.Any(l=>l.Kind=="weapon");
        public float Radius => Profile.WheelRadius;
        public string Description => Number switch {
            "1195"=>"Пропелер на власній осі; реакція старту, зупинки й повороту; три зелені ліхтарі",
            "1277"=>"Подача обох пил донизу; видимий рух різальних країв; жорсткий каркас і бокові вузли нерухомі",
            "4920"=>"Низьке зависання й осідання; зовнішні циліндри нерухомі",
            "4940"=>"Почергове ковзання лиж та опора; поперечні балки на вертикальних пальцях; лампи на стопах; подача бура",
            "5617"=>"Мала реакція на поворот; короткий імпульс наявних емітерів від пострілу",
            "7300"=>"Низьке рівне зависання; бігунки й оператор залишаються разом",
            "7301"=>"Чотири колеса котяться від пройденого шляху; низьке шасі без підстрибування",
            "7302"=>"Механічна хода: опорна стопа тримає землю, друга переставляється; перенесення ваги й плавне завершення кроку",
            "7303"=>"Низьке зависання з реакцією; імпульс носової зброї від пострілу",
            "7311"=>"Вищий довший підскок і ковзання на наявній одній нозі; руки нерухомі",
            "7691"=>"Повільна стримана реакція на поворот; усі кораблі залишаються зібраними",
            "7694"=>"Три колеса котяться від пройденого шляху; розвідувальний вигляд без нової трансформації",
            _=>"Повітряний апарат: стримана реакція корпусу на фактичний поворот; крила цілі"};
    }
    private sealed record Geometry(ArrayMesh[][] Meshes, Material[][] Materials, Vector3 Health, Aabb Bounds, int Triangles);
    private static Entry[]? _entries;
    private static readonly Dictionary<string,Geometry> Cache=new();
    public static Entry[] Entries => _entries ??= JsonSerializer.Deserialize<Entry[]>(Godot.FileAccess.GetFileAsString("res://Assets/T084Batch/t087-bindings.json"))!;
    public static bool Supports(ContentId id)=>Entries.Any(e=>StableId.FromKey(e.ContentKey)==id);
    public static Entry For(ContentId id)=>Entries.First(e=>StableId.FromKey(e.ContentKey)==id);
    public static float GameplayYawDegrees(Entry entry,float simDegrees)=>-90f-simDegrees;
    public static Vector3 WorldForward(Entry entry,Basis basis)=>(-basis.Z).Normalized();
    public Entry Profile { get; private set; }=null!;
    public Node3D HealthSocket { get; private set; }=null!;
    public Node3D SelectionSocket { get; private set; }=null!;
    public Node3D Body { get; private set; }=null!;
    public Node3D[] Lods { get; private set; }=Array.Empty<Node3D>();
    public List<(Group Group,Node3D Pivot)> Mechanical { get; }=new();
    public List<StandardMaterial3D> LampMaterials { get; }=new();
    public List<StandardMaterial3D> SignalMaterials { get; }=new();
    public Aabb RestBounds { get; private set; }
    public int SourceTriangleCount { get; private set; }
    public int CurrentLod { get; private set; }
    public bool? LampPreview { get; set; }
    public float Travel { get; private set; }
    public float Height => Body.Position.Y;
    private float _time,_lastWheel;
    private Vector3 _lastLegalPosition;
    private bool _legalPositionInitialized;
    public T087MotionResponse Response {get;}=new();
    public T087WalkerMotion Walker {get;}=new();
    private readonly List<(T087LightProfile Profile,StandardMaterial3D Material)> _emissions=new();
    private readonly List<(T087LightProfile Profile,OmniLight3D Light,Group Group,Vector3 Point)> _localLights=new();
    public int LocalLampCount=>_localLights.Count;
    private readonly Dictionary<Node3D,Transform3D> _restPivots=new();
    private Vector3[] _hopVertices=Array.Empty<Vector3>();
    private readonly List<ShaderMaterial> _chains=new();
    public void Configure(Entry entry)
    {
        Name="T087Production";Profile=entry;Initialize();
    }
    private void Initialize()
    {
        if(Profile is null)throw new InvalidOperationException("Missing finite T087 profile");
        if(Profile.Profile.Forward!="-Z" || Profile.Profile.Up!="+Y")throw new InvalidOperationException("Accepted orientation contract missing");
        Geometry geometry=LoadGeometry(Profile);RestBounds=geometry.Bounds;SourceTriangleCount=geometry.Triangles;
        Body=new Node3D {Name="PresentedBody"};AddChild(Body);
        HealthSocket=new Node3D {Name="Socket_Health",Position=geometry.Health};Body.AddChild(HealthSocket);
        SelectionSocket=new Node3D {Name="Socket_Selection"};AddChild(SelectionSocket);
        Lods=new Node3D[3];
        for(int lod=0;lod<3;lod++)
        {
            Node3D level=new() {Name=new[]{"LOD_Close","LOD_Combat","LOD_Strategic"}[lod]};Body.AddChild(level);Lods[lod]=level;
            for(int group=0;group<=Profile.Groups.Length;group++)
            {
                if(geometry.Meshes[lod][group].GetSurfaceCount()==0)continue;
                Node3D pivot=new() {Name=group==0?"StaticAssembly":Profile.Groups[group-1].Name};level.AddChild(pivot);
                Vector3 center=group==0?Vector3.Zero:Profile.Groups[group-1].Center;pivot.Position=center;
                MeshInstance3D mesh=new() {Mesh=geometry.Meshes[lod][group],Position=-center};pivot.AddChild(mesh);
                if(group>0)
                {
                    Group contract=Profile.Groups[group-1];Mechanical.Add((contract,pivot));
                    T087LightProfile? lighting=Profile.Profile.Lights.FirstOrDefault(l=>l.Group==contract.Name);
                    for(int surface=0;surface<mesh.Mesh.GetSurfaceCount();surface++)
                    {
                        if(lighting is not null)
                        {
                            StandardMaterial3D authored=(StandardMaterial3D)mesh.Mesh.SurfaceGetMaterial(surface);
                            string token=authored.ResourceName.Split("_LEGO_").Last();
                            if(lighting.MaterialTokens.Length>0 && !lighting.MaterialTokens.Contains(token))continue;
                            StandardMaterial3D material=(StandardMaterial3D)authored.Duplicate();
                            material.EmissionEnabled=true;material.Emission=new Color(lighting.Colour);material.EmissionEnergyMultiplier=0;
                            mesh.SetSurfaceOverrideMaterial(surface,material);_emissions.Add((lighting,material));
                            if(lighting.Kind=="weapon")SignalMaterials.Add(material);else LampMaterials.Add(material);
                        }
                        else if(contract.Motion=="feed")
                        {
                            StandardMaterial3D authored=(StandardMaterial3D)mesh.Mesh.SurfaceGetMaterial(surface);
                            ShaderMaterial material=new() {Shader=new Shader {Code=ChainShader}};
                            material.SetShaderParameter("authored_color",authored.AlbedoColor);material.SetShaderParameter("roughness",authored.Roughness);
                            mesh.SetSurfaceOverrideMaterial(surface,material);_chains.Add(material);
                        }
                    }
                    if(lighting is not null && lod==0)
                        foreach(float[] point in lighting.Positions)
                        {
                            OmniLight3D light=new() {Name="Light_"+lighting.Group+"_"+_localLights.Count,Position=new Vector3(point[0],point[1],point[2])-center,
                                LightColor=new Color(lighting.Colour),LightEnergy=0,OmniRange=lighting.LocalRange,OmniAttenuation=2,ShadowEnabled=false};
                            Body.AddChild(light);_localLights.Add((lighting,light,contract,new Vector3(point[0],point[1],point[2])-center));
                        }
                    if(contract.Motion=="hopLeg" && lod==0)
                        _hopVertices=Enumerable.Range(0,mesh.Mesh.GetSurfaceCount()).SelectMany(i=>mesh.Mesh.SurfaceGetArrays(i)[(int)Mesh.ArrayType.Vertex].AsVector3Array()).ToArray();
                }
            }
            foreach(var binding in Mechanical.Where(m=>m.Pivot.GetParent()==level && m.Group.Parent.Length>0))
            {
                var ancestor=Mechanical.Single(m=>m.Pivot.GetParent()==level && m.Group.Name==binding.Group.Parent);
                binding.Pivot.Reparent(ancestor.Pivot,false);binding.Pivot.Position=binding.Group.Center-ancestor.Group.Center;
            }
        }
        foreach(var binding in Mechanical)_restPivots[binding.Pivot]=binding.Pivot.Transform;
        SetLod(24);
    }
    public void SetLod(float zoom)
    {
        CurrentLod=zoom<30?0:zoom>62?2:1;
        for(int i=0;i<Lods.Length;i++)Lods[i].Visible=i==CurrentLod;
    }
    public void Present(PresentationEntity entity,PresentationAnimationFrame frame,float delta,float zoom)
    {
        delta=Math.Clamp(delta,0,.1f);Response.Update(entity,delta);_time=Response.Time;SetLod(zoom);
        float phase=frame.WheelPhaseRadians-_lastWheel;if(phase<0)phase+=Mathf.Tau;_lastWheel=frame.WheelPhaseRadians;
        if(Profile.Number is "4940" or "7302")
        {
            // T065 intentionally throttles distant wheel parameters. Its held
            // phase made this exposed linkage jump even at high render FPS.
            // Read the existing legally interpolated view transform instead.
            Vector3 legal=GlobalPosition;
            if(_legalPositionInitialized)
            {Vector3 displacement=legal-_lastLegalPosition;Travel+=new Vector2(displacement.X,displacement.Z).Length();}
            _lastLegalPosition=legal;_legalPositionInitialized=true;
        }
        else Travel+=phase/(.34f*Mathf.Tau);
        T087MotionProfile p=Profile.Profile;
        float active=Response.Active,impulse=Response.Impulse,turn=Math.Clamp(Response.Turn,-1,1);
        float t=_time*p.Frequency;
        float idle=(MathF.Sin(t*2.3f)+.35f*MathF.Sin(t*3.71f+.8f))*(1-.45f*active);
        float pitch=Mathf.DegToRad(p.ImpulseDegrees)*impulse+Mathf.DegToRad(p.RecoilDegrees)*frame.Recoil;
        float yaw=-Mathf.DegToRad(p.TurnDegrees)*turn;
        float roll=-Mathf.DegToRad(p.BankDegrees)*turn;
        float height=0;
        if(Profile.Motion=="hover")
        {
            height=p.Lift+p.IdleAmplitude*idle+.028f*impulse;
            pitch+=Mathf.DegToRad(.22f)*MathF.Sin(t*1.7f);roll=0;
        }
        else if(Profile.Motion=="air")
        {
            height=p.Lift+p.IdleAmplitude*idle+.045f*impulse;
            pitch+=Mathf.DegToRad(.35f)*MathF.Sin(t*1.9f);
            roll+=Mathf.DegToRad(.22f)*MathF.Sin(t*1.23f+.5f);
        }
        else if(Profile.Motion=="wheels")
        {
            pitch+=Mathf.DegToRad(.12f)*MathF.Sin(t*7);
            // Body rocks on its existing contacts; wheel transforms counter it below.
        }
        else {pitch=0;yaw=0;roll=0;}
        Body.Position=Vector3.Up*height;Body.Rotation=new(pitch,yaw,roll);
        foreach(var binding in Mechanical)binding.Pivot.Transform=_restPivots[binding.Pivot];
        if(p.Locomotion=="articulated-walker")PresentWalker(entity,delta);
        float gaitWeight=active*(1-frame.OperationBlend);
        if(p.Locomotion=="parallel-slide")
        {
            // Three paired 32065 cross-beams pivot about the vertical2460 pins.
            // The previous rig mistakenly animated those fixed pin tiles as X-axis links.
            float slide=T087MotionResponse.MechanicalSlide(Travel,p.Stride)*gaitWeight+.006f*MathF.Sin(t)*(1-active)*(1-frame.OperationBlend)+.025f*impulse;
            float angle=MathF.Asin(Math.Clamp(slide/.96f,-1,1));
            float x=.96f*(1-MathF.Cos(angle));
            // The old support-sign flip jumped the entire cockpit sideways by
            // 174mm at each reversal. Keep the bridge level: these are sliding
            // skis, whose small transverse arc follows the actual vertical pins.
            // There is no invented lift, whole-body hop or discontinuous transfer.
            Body.Position=Vector3.Zero;
            foreach(var (group,pivot) in Mechanical)
            {
                if(group.Motion is "skiLeft" or "skiRight")
                {bool left=group.Motion=="skiLeft";pivot.Position+=new Vector3(left?x:-x,0,left?slide:-slide);}
                if(group.Motion=="slideBeam")pivot.Basis=new Basis(Vector3.Up,angle);
            }
        }
        if(p.Locomotion=="single-leg-glide")
        {
            float cycle=Mathf.PosMod(Travel/p.HopTravel,1);
            float glide=cycle<.25f?0:MathF.Sin((cycle-.25f)/.75f*Mathf.Pi)*p.HopHeight*active;
            float legAngle=(.09f*MathF.Sin(cycle*Mathf.Tau)*active+.004f*MathF.Sin(t)+.065f*impulse);
            foreach(var (group,pivot) in Mechanical.Where(m=>m.Group.Motion=="hopLeg"))pivot.Rotation=new(legAngle,0,0);
            var leg=Mechanical.First(m=>m.Group.Motion=="hopLeg");
            float low=_hopVertices.Min(v=>(leg.Pivot.Transform*(v-leg.Group.Center)).Y);
            Body.Position=new(0,-low+glide,0);
            Body.Rotation=new(Mathf.DegToRad(p.RecoilDegrees)*frame.Recoil,0,0);
            // Rotate about the actual supporting foot, conserving its ground height.
            float bodyLow=_hopVertices.Min(v=>(Body.Basis*(leg.Pivot.Transform*(v-leg.Group.Center))).Y);
            Body.Position=new(0,-bodyLow+glide,0);
        }
        foreach(var (group,pivot) in Mechanical)
        {
            switch(group.Motion)
            {
                case "wheel":
                    Transform3D rest=_restPivots[pivot];
                    rest.Basis=new Basis(Vector3.Right,-Travel/p.WheelRadius);
                    pivot.Transform=Body.Transform.AffineInverse()*rest;break;
                case "propeller":pivot.Basis=new Basis(new Vector3(group.Axis[0],group.Axis[1],group.Axis[2]),_time*(12+18*active));break;
                case "feed":pivot.Rotation=new(-Mathf.DegToRad(11f+.7f*MathF.Sin(_time*11))*frame.OperationBlend+.002f*impulse,0,0);break;
                case "drill":pivot.Rotation=new(0,0,frame.DrillPhaseRadians);pivot.Position+=new Vector3(0,0,-.018f*frame.OperationBlend+.003f*impulse+.004f*MathF.Sin(t));break;
            }
        }
        foreach(var (light,material) in _emissions)material.EmissionEnergyMultiplier=Emission(light,entity,frame);
        foreach(var (light,node,group,point) in _localLights)
        {
            int index=CurrentLod*Profile.Groups.Length+Array.FindIndex(Profile.Groups,g=>g.Name==group.Name);
            node.GlobalPosition=Mechanical[index].Pivot.GlobalTransform*point;
            node.LightEnergy=Emission(light,entity,frame)*.24f;
        }
        foreach(ShaderMaterial chain in _chains){chain.SetShaderParameter("feed_time",_time);chain.SetShaderParameter("operation",frame.OperationBlend);}
    }
    private void PresentWalker(PresentationEntity entity,float delta)
    {
        Group[] feet=new[]{"robotFootLeft","robotFootRight"}.Select(name=>Profile.Groups.Single(g=>g.Motion==name)).ToArray();
        T087MotionProfile p=Profile.Profile;
        Walker.Update(GlobalTransform,feet.Select(f=>f.Center).ToArray(),delta,p,entity.Movement==MovementState.Moving && !entity.IsDestroyed);
        float breathing=MathF.Sin(_time*2.1f);
        float idle=1-Response.Active;
        Body.Position=new(Walker.Weight*p.WeightShift+.018f*MathF.Sin(_time*1.2f)*idle,.012f*breathing-.018f*Math.Abs(Walker.Weight),0);
        Body.Rotation=new(Mathf.DegToRad(p.ImpulseDegrees)*Response.Impulse+.008f*MathF.Sin(_time*1.7f),
            Walker.YawOffset-Mathf.DegToRad(p.TurnDegrees)*Math.Clamp(Response.Turn,-1,1),-.012f*Walker.Weight+.006f*MathF.Sin(_time*1.2f)*idle);
        Transform3D inverse=Body.GlobalTransform.AffineInverse();
        for(int side=0;side<2;side++)
        {
            string suffix=side==0?"Left":"Right";
            foreach(var foot in Mechanical.Where(m=>m.Group.Motion=="robotFoot"+suffix))
            {
                foot.Pivot.Transform=inverse*new Transform3D(Walker.FootBases[side],Walker.Feet[side]);
                var link=Mechanical.Single(m=>m.Group.Motion=="robotLink"+suffix && m.Pivot.GetParent()==foot.Pivot.GetParent());
                Vector3 rest=foot.Group.Center-link.Group.Center,target=foot.Pivot.Position-link.Group.Center;
                // The director explicitly permits stylized LEGO joint physics.
                // Align the real rigid link and stretch only along its own span:
                // both actual attachment centres stay joined, without new geometry.
                Vector3 u=rest.Normalized();float extension=target.Length()/rest.Length()-1;
                Basis axial=new(Vector3.Right+u*(extension*u.X),Vector3.Up+u*(extension*u.Y),Vector3.Back+u*(extension*u.Z));
                link.Pivot.Basis=new Basis(AlignLink(rest,target))*axial;
            }
        }
    }
    private static Quaternion AlignLink(Vector3 from,Vector3 to)
    {
        // Standard shortest-arc quaternion. Retain small nonzero joint motion:
        // use the basis directly instead of converting a tiny angle through Euler editing.
        from=from.Normalized();to=to.Normalized();Vector3 cross=from.Cross(to);
        return new Quaternion(cross.X,cross.Y,cross.Z,1+from.Dot(to)).Normalized();
    }
    private float Emission(T087LightProfile light,PresentationEntity entity,PresentationAnimationFrame frame)
    {
        if(entity.IsDestroyed)return 0;
        // Lamp comparison never masks or manufactures an existing weapon-fire pulse.
        if(light.Kind=="lamp")
        {if(LampPreview==false)return 0;if(LampPreview==true)return light.Energy;}
        return light.Energy*(light.State switch {"fire"=>frame.Recoil,"pressure-fire"=>Math.Max(frame.Recoil,.075f+.02f*MathF.Sin(_time*2.4f)),"drive"=>.22f+.78f*Response.Active,_=>1});
    }
    private static IEnumerable<Node> Nodes(Node root)
    {yield return root;foreach(Node child in root.GetChildren())foreach(Node item in Nodes(child))yield return item;}
    private static Geometry LoadGeometry(Entry entry)
    {
        if(Cache.TryGetValue(entry.Key,out Geometry? cached))return cached;
        byte[] raw=Godot.FileAccess.GetFileAsBytes(entry.RawGlb);
        if(!Convert.ToHexString(SHA256.HashData(raw)).Equals(entry.GlbSha256,StringComparison.OrdinalIgnoreCase))throw new InvalidOperationException("Accepted GLB changed: "+entry.Key);
        GltfDocument document=new();GltfState state=new();
        if(document.AppendFromBuffer(raw,"res://Assets/T084Batch",state,(uint)GltfDocument.ImportFlags.ForceDisableMeshCompression)!=Error.Ok)throw new InvalidOperationException("Accepted GLB parse failed");
        Node3D source=(Node3D)document.GenerateScene(state);
        MeshInstance3D[] meshes=Nodes(source).OfType<MeshInstance3D>().ToArray();
        if(meshes.Length!=3)throw new InvalidOperationException("Expected all three accepted LODs");
        if(entry.Groups.Length==0)
        {
            // Static assemblies use the complete accepted ArrayMesh directly.
            // Only the common body transform moves; no unnecessary mesh copies.
            ArrayMesh[][] unchanged=meshes.Select(m=>new[]{(ArrayMesh)m.Mesh!}).ToArray();
            Vector3 socket=Nodes(source).OfType<Node3D>().First(n=>n.Name=="Socket_Health").Position;
            int count=Enumerable.Range(0,unchanged[0][0].GetSurfaceCount()).Sum(i=>unchanged[0][0].SurfaceGetArrayIndexLen(i)/3);
            Geometry original=new(unchanged,Array.Empty<Material[]>(),socket,unchanged[0][0].GetAabb(),count);
            Cache.Add(entry.Key,original);source.Free();return original;
        }
        ArrayMesh[][] split=new ArrayMesh[3][];Material[][] materials=new Material[3][];int triangles=0;Aabb bounds=meshes[0].Mesh!.GetAabb();
        for(int lod=0;lod<3;lod++)
        {
            Mesh mesh=meshes[lod].Mesh!;split[lod]=Enumerable.Range(0,entry.Groups.Length+1).Select(_=>new ArrayMesh()).ToArray();materials[lod]=Array.Empty<Material>();
            for(int surface=0;surface<mesh.GetSurfaceCount();surface++)
            {
                Godot.Collections.Array arrays=mesh.SurfaceGetArrays(surface);int[] indices=arrays[(int)Mesh.ArrayType.Index].AsInt32Array();
                if(indices.Length%3!=0)throw new InvalidOperationException("Non-triangle source");
                int[] labels=entry.Groups.Length==0?new int[indices.Length/3]:entry.Bindings[lod][surface];
                if(labels.Length*3!=indices.Length)throw new InvalidOperationException("Source triangle binding count differs: "+entry.Key);
                if(lod==0)triangles+=labels.Length;
                List<int>[] groups=Enumerable.Range(0,split[lod].Length).Select(_=>new List<int>()).ToArray();
                for(int t=0;t<labels.Length;t++)for(int k=0;k<3;k++)groups[labels[t]].Add(indices[t*3+k]);
                for(int group=0;group<groups.Length;group++)
                {
                    if(groups[group].Count==0)continue;
                    Godot.Collections.Array compact=Compact(arrays,groups[group]);
                    if(group>0)
                    {
                        Group contract=entry.Groups[group-1];
                        Vector3 low=new(contract.Minimum[0]-.009f,contract.Minimum[1]-.009f,contract.Minimum[2]-.009f);
                        Vector3 high=new(contract.Maximum[0]+.009f,contract.Maximum[1]+.009f,contract.Maximum[2]+.009f);
                        foreach(Vector3 point in compact[(int)Mesh.ArrayType.Vertex].AsVector3Array())
                            if(point.X<low.X||point.Y<low.Y||point.Z<low.Z||point.X>high.X||point.Y>high.Y||point.Z>high.Z)
                                throw new InvalidOperationException("Moving geometry outside source-part bounds: "+entry.Key+":"+contract.Name);
                    }
                    split[lod][group].AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles,compact);
                    split[lod][group].SurfaceSetMaterial(split[lod][group].GetSurfaceCount()-1,mesh.SurfaceGetMaterial(surface));
                }
                if(groups.Sum(g=>g.Count)!=indices.Length)throw new InvalidOperationException("Lost/duplicated accepted triangle");
            }
            if(entry.Groups.Length>0 && split[lod].Skip(1).Any(m=>m.GetSurfaceCount()==0))throw new InvalidOperationException("Empty mechanical group in LOD");
            Aabb rebuilt=split[lod][0].GetAabb();foreach(ArrayMesh part in split[lod].Skip(1))rebuilt=rebuilt.Merge(part.GetAabb());
            if(!rebuilt.Position.IsEqualApprox(mesh.GetAabb().Position)||!rebuilt.Size.IsEqualApprox(mesh.GetAabb().Size))throw new InvalidOperationException("Rest bounds changed");
        }
        Vector3 health=Nodes(source).OfType<Node3D>().First(n=>n.Name=="Socket_Health").Position;source.Free();
        Geometry result=new(split,materials,health,bounds,triangles);Cache.Add(entry.Key,result);return result;
    }
    private static Godot.Collections.Array Compact(Godot.Collections.Array original,List<int> indices)
    {
        int[] used=indices.Distinct().ToArray();Dictionary<int,int> map=used.Select((old,index)=>(old,index)).ToDictionary(p=>p.old,p=>p.index);
        Godot.Collections.Array result=new();result.Resize((int)Mesh.ArrayType.Max);
        for(int slot=0;slot<(int)Mesh.ArrayType.Max;slot++)
        {
            if(original[slot].VariantType==Variant.Type.Nil || slot==(int)Mesh.ArrayType.Index)continue;
            switch((Mesh.ArrayType)slot)
            {
                case Mesh.ArrayType.Vertex:case Mesh.ArrayType.Normal:
                    Vector3[] v=original[slot].AsVector3Array();result[slot]=used.Select(i=>v[i]).ToArray();break;
                case Mesh.ArrayType.TexUV:case Mesh.ArrayType.TexUV2:
                    Vector2[] uv=original[slot].AsVector2Array();result[slot]=used.Select(i=>uv[i]).ToArray();break;
                case Mesh.ArrayType.Color:
                    Color[] colors=original[slot].AsColorArray();result[slot]=used.Select(i=>colors[i]).ToArray();break;
                case Mesh.ArrayType.Tangent:
                    float[] tangent=original[slot].AsFloat32Array();result[slot]=used.SelectMany(i=>tangent.Skip(i*4).Take(4)).ToArray();break;
                default:throw new InvalidOperationException("Unsupported accepted vertex channel: "+slot);
            }
        }
        result[(int)Mesh.ArrayType.Index]=indices.Select(i=>map[i]).ToArray();return result;
    }
    private const string ChainShader="""
        shader_type spatial;
        render_mode cull_back;
        uniform vec4 authored_color : source_color;
        uniform float roughness=0.7;
        uniform float feed_time=0.0;
        uniform float operation=0.0;
        varying vec3 original_position;
        void vertex(){
          original_position=VERTEX;
          float edge=1.0-smoothstep(0.022,0.085,min(abs(VERTEX.y-0.176),abs(VERTEX.y-0.528)));
          float cutting=1.0-smoothstep(-0.65,-0.45,VERTEX.z);
          //Existing tooth vertices vibrate tangentially; the spine/mount stay fixed.
          float side=VERTEX.y>0.352?1.0:-1.0;
          VERTEX.z+=0.009*sin(VERTEX.z*24.0-side*feed_time*10.0)*edge*cutting*operation;
        }
        void fragment(){
          float edge=1.0-smoothstep(0.028,0.11,min(abs(original_position.y-0.176),abs(original_position.y-0.528)));
          float side=original_position.y>0.352?1.0:-1.0;
          float tooth=smoothstep(-0.25,0.25,sin(original_position.z*19.0-side*feed_time*10.0));
          //Dark LEGO saws cannot show a darkening-only feed. A restrained
          //moving grey tooth highlight is reflectance, never lamp emission.
          ALBEDO=authored_color.rgb*(1.0-0.6*operation*edge*(1.0-tooth))+vec3(0.22,0.24,0.26)*operation*edge*tooth;
          ROUGHNESS=roughness;
        }
        """;
}
