using Godot;
using LegoSpaceRTS.Presentation;

namespace LegoSpaceRTS.Client;

/// <summary>Executed imported-mesh regression checks, separate from human acceptance.</summary>
internal static class T087HoverScoutChecks
{
    public static void Run(Node parent)
    {
        HoverScoutProductionView first=new() {Visible=false};
        parent.AddChild(first);
        Require(first.LampSurfaceCount==6,"both physical lamp surfaces in all three LODs");
        foreach(string lod in HoverScoutProductionView.Lods)
        {
            first.SetLod(lod);
            Node3D root=(Node3D)first.Model.FindChild("LOD_"+lod,true,false)!;
            MeshInstance3D[] meshes=root.FindChildren("*","MeshInstance3D",true,false).OfType<MeshInstance3D>().ToArray();
            Require(meshes.Length>6,"actual chassis and seated operator meshes");
            Vector3[] positions=meshes.Select(m=>m.GlobalPosition).ToArray();
            Vector3[] scales=meshes.Select(m=>m.Scale).ToArray();
            Aabb[] bounds=meshes.Select(m=>m.GetAabb()).ToArray();
            float before=first.HoverHeight;
            first.AdvancePresentation(.05);
            float offset=first.HoverHeight-before;
            Require(Math.Abs(offset)>.00001,"visible bob moves geometry");
            for(int i=0;i<meshes.Length;i++)
            {
                Require((meshes[i].GlobalPosition-positions[i]).IsEqualApprox(new Vector3(0,offset,0)),"same translation for actual meshes/contacts");
                Require(meshes[i].Scale==scales[i],"mesh scale unchanged");
                Require(meshes[i].GetAabb()==bounds[i],"imported mesh bounds unchanged");
            }
            string suffix=lod=="Close"?"":"_"+lod;
            foreach(string pivotName in new[]{"Pivot_ScannerYaw","Pivot_ToolPitch"})
            {
                Node3D pivot=(Node3D)root.FindChild(pivotName+suffix,true,false)!;
                Require(pivot.Rotation==Vector3.Zero && !pivot.GetChildren().Any(n=>n is MeshInstance3D),"retired pivots stay at rest");
            }
            VerifyLampRegions(meshes);
        }
        first.LampPreview=false;first.AdvancePresentation(0);Require(!first.LampsLit,"lamps off");
        first.LampPreview=true;first.AdvancePresentation(0);Require(first.LampsLit,"explicit lamp preview on");
        first.LampPreview=null;first.TriggerSignal();first.AdvancePresentation(.05);Require(first.LampsLit,"existing signal lights lamps");
        first.AdvancePresentation(.1);first.AdvancePresentation(.1);Require(!first.LampsLit,"signal ends, no permanent glass glow");
        first.QueueFree();

        float at30=Sample(parent,30), at60=Sample(parent,60), at144=Sample(parent,144);
        Require(Math.Abs(at30-at60)<.004f && Math.Abs(at144-at60)<.004f,"30/60/144Hz bounded presentation variation");
        GD.Print("T087 CONTRACT: PASS actual-geometry=3-LODs contacts=rigid scanner=rest green-goggles=nonemissive lamps=signal/off/on repeatable=yes fps=30/60/144 hover-envelope=0.09..0.15");
    }

    private static float Sample(Node parent,int hz)
    {
        HoverScoutProductionView a=new() {Visible=false}, b=new() {Visible=false};
        parent.AddChild(a);parent.AddChild(b);
        PresentationAnimationDriver da=new(), db=new();
        PresentationAnimationTuning tuning=new();
        float minIdle=float.MaxValue,maxIdle=float.MinValue,minMoving=float.MaxValue,maxMoving=float.MinValue;
        for(int i=0;i<8*hz;i++)
        {
            double time=i/(double)hz;
            bool moving=time>=2 && time<6;
            PresentationAnimationInput input=new(1,moving?3:0,moving,false,false,false,0,1,0,0,true,24);
            float dt=1f/hz;
            a.ApplyAnimationFrame(da.Update(input,dt,tuning));b.ApplyAnimationFrame(db.Update(input,dt,tuning));
            a.AdvancePresentation(1.0/hz);b.AdvancePresentation(1.0/hz);
            Require(a.HoverHeight==b.HoverHeight,"same input/delta repeats exactly");
            Require(a.HoverHeight>=.09f && a.HoverHeight<=.15f,"restrained low-hover envelope");
            Require(a.Model.Rotation==Vector3.Zero,"no banking/pitch/nose rotation");
            if(time<2) {minIdle=Math.Min(minIdle,a.HoverHeight);maxIdle=Math.Max(maxIdle,a.HoverHeight);}
            if(time>=3 && time<6) {minMoving=Math.Min(minMoving,a.HoverHeight);maxMoving=Math.Max(maxMoving,a.HoverHeight);}
        }
        Require(maxIdle-minIdle>.008f && maxMoving-minMoving>.008f,"idle/moving bob is visible");
        Require(Math.Abs((maxIdle+minIdle)-(maxMoving+minMoving))>.005f,"idle/moving differ");
        float result=a.HoverHeight;a.QueueFree();b.QueueFree();return result;
    }

    private static void VerifyLampRegions(IEnumerable<MeshInstance3D> meshes)
    {
        int front=0,rear=0,goggles=0;
        foreach(MeshInstance3D mesh in meshes)
        for(int surface=0;surface<mesh.Mesh!.GetSurfaceCount();surface++)
        {
            string name=mesh.Mesh.SurfaceGetMaterial(surface).ResourceName;
            if(name is not ("Glass_LEGO_TransNeonGreen" or "Glass_LEGO_TransNeonOrange")) continue;
            Require(mesh.GetSurfaceOverrideMaterial(surface) is ShaderMaterial,"explicit lamp shader bound");
            Vector3[] vertices=mesh.Mesh.SurfaceGetArrays(surface)[(int)Mesh.ArrayType.Vertex].AsVector3Array();
            foreach(Vector3 v in vertices)
            {
                if(name=="Glass_LEGO_TransNeonOrange") {Require(v.Y<.5f && v.Z>.7f,"rear orange is physical lamp only");rear++;}
                else if(v.Y<.5f && v.Z<-.7f) front++;
                else {Require(v.Y>1f,"nonlamp green belongs to operator goggles");goggles++;}
            }
        }
        Require(front>0 && rear>0 && goggles>0,"physical lamps and excluded goggles verified per LOD");
    }

    private static void Require(bool ok,string message)
    {
        if(!ok) throw new InvalidOperationException("T087 regression: "+message);
    }
}
