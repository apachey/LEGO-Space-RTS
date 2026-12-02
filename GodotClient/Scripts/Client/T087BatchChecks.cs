using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Client;

internal static class T087BatchChecks
{
    public static void Run(Node parent,T087ProductionView.Entry entry)
    {
        T087ProductionView a=new(),b=new();a.Configure(entry);b.Configure(entry);a.Visible=false;b.Visible=false;parent.AddChild(a);parent.AddChild(b);
        try
        {
            Require(a.Lods.Length==3,"three real LODs");
            Require(a.Mechanical.Count==entry.Groups.Length*3,"each rig group binds all LODs");
            Require(a.Mechanical.All(g=>g.Pivot.GetChildren().OfType<MeshInstance3D>().Any(m=>m.Mesh!.GetSurfaceCount()>0)),"actual moving meshes");
            foreach(float zoom in new[]{24f,44f,72f})
            {a.SetLod(zoom);Require(a.Lods.Count(l=>l.Visible)==1 && a.Lods[zoom==24?0:zoom==44?1:2].Visible,"LOD switching");}
            Require(entry.Profile.Readiness=="READY","presentation candidate has an approved implementation scope");
            if(entry.Number=="7302")Require(entry.Profile.Locomotion=="articulated-walker" && entry.Profile.StepHeight>.15f,"director-approved stylized leg-driven gait, not old sliding/hop options");
            if(entry.Number=="4940")Require(entry.Profile.Stride>=1.6f,"director: slower deliberate gait, legal speed unchanged");
            // Independent asset contract, not the implementation's former7694 exception.
            // Exported builds instead carry the hash-verified coordinate evidence in bindings.
            Require(entry.Profile.Forward=="-Z" && entry.Profile.Up=="+Y","accepted asset forward/up");
            foreach(float angle in new[]{0f,90f,180f,270f})
            {
                Basis basis=new(Vector3.Up,Mathf.DegToRad(T087ProductionView.GameplayYawDegrees(entry,angle)));
                Vector3 expected=new(MathF.Cos(Mathf.DegToRad(angle)),0,MathF.Sin(Mathf.DegToRad(angle)));
                Require((basis*Vector3.Forward).IsEqualApprox(expected) && (basis*Vector3.Up).IsEqualApprox(Vector3.Up),"canonical forward/up follows legal heading");
                Require(T087ProductionView.WorldForward(entry,basis).IsEqualApprox(expected),"existing feedback uses authored forward");
            }
            PresentationAnimationDriver da=new(),db=new();PresentationAnimationTuning tuning=new();
            Transform3D idle=default;Transform3D[] idleRig=Array.Empty<Transform3D>();bool liveIdle=false;
            float start=0,stop=0,turn=0;float travel=0;
            var stance=new Dictionary<string,(Vector3 Position,bool Supports)>();int plantedSamples=0;float maxGlide=0;
            for(int i=0;i<720;i++)
            {
                bool moving=i>=120 && i<480,operation=entry.HasTool && i>=600;
                if(moving)travel+=1.85f/60;
                PresentationEntity state=State(entry,moving,i>=300 && i<420?Angle16.Quarter:Angle16.Zero);
                a.Position=b.Position=Vector3.Forward*travel;
                PresentationAnimationInput input=new(91,moving?1.85f:0,moving,operation,false,false,0,1,0,0,true,44);
                a.Present(state,da.Update(input,1f/60,tuning),1f/60,44);b.Present(state,db.Update(input,1f/60,tuning),1f/60,44);
                Require(a.Body.Transform==b.Body.Transform && a.Travel==b.Travel,"repeatable presentation clock");
                Require(a.SelectionSocket.Transform==Transform3D.Identity,"selection anchor stable");
                Require(a.RestBounds==b.RestBounds,"immutable source bounds");
                for(int group=0;group<a.Mechanical.Count;group++)Require(a.Mechanical[group].Pivot.Transform==b.Mechanical[group].Pivot.Transform,"repeatable rig transforms");
                if(i==20){idle=a.Body.Transform;idleRig=a.Mechanical.Select(m=>m.Pivot.Transform).ToArray();}
                if(i==80)liveIdle=idle!=a.Body.Transform || !idleRig.SequenceEqual(a.Mechanical.Select(m=>m.Pivot.Transform));
                if(i<240)start=Math.Max(start,a.Response.Impulse);
                if(i>=480)stop=Math.Min(stop,a.Response.Impulse);
                turn=Math.Max(turn,Math.Abs(a.Response.Turn));
                if(i%60==0)CheckGround(a);
                if(entry.Number=="7311" && moving)maxGlide=Math.Max(maxGlide,a.Height);
                if(entry.Number=="7311")
                    foreach(var leg in a.Mechanical.Where(g=>g.Group.Motion=="hopLeg"))
                    {
                        Vector3 sourcePin=new(.1597425f,1.4102463f,.2864376f);
                        Require(leg.Group.Center.DistanceTo(new Vector3(-.0002575f,1.4102384f,.2865089f))<.000002f,"7311 actual30387 upper hinge centre, not body-height estimate");
                        Require((leg.Pivot.Transform*(sourcePin-leg.Group.Center)).DistanceTo(sourcePin)<.00002f,"7311 moving hinge stays on fixed30554a lower pin at every LOD");
                    }
                foreach(var rotor in a.Mechanical.Where(g=>g.Group.Motion=="propeller"))
                {
                    Vector3 axis=new(rotor.Group.Axis[0],rotor.Group.Axis[1],rotor.Group.Axis[2]);
                    Require(axis.IsEqualApprox(Vector3.Up),"actual1195 source peghole axis, independent of mesh bounds");
                    Require((rotor.Pivot.Basis*axis).IsEqualApprox(axis),"actual propeller axis remains fixed through rotation at every LOD");
                    Require(rotor.Pivot.Position.IsEqualApprox(rotor.Group.Center),"actual propeller installation never orbits its hub");
                }
                if(entry.Number is "4940" or "7302")
                {
                    CheckLinks(a);
                    foreach(var foot in a.Mechanical.Where(g=>g.Group.Motion is "skiLeft" or "skiRight" or "robotFootLeft" or "robotFootRight").Take(2))
                    {
                        bool left=foot.Group.Motion.EndsWith("Left",StringComparison.Ordinal);
                        bool supports=entry.Number=="4940"?T087MotionResponse.MechanicalSupport(a.Travel,entry.Profile.Stride,left):a.Walker.Planted[left?0:1];
                        string key=foot.Group.Name;
                        if(i>240 && i<480 && supports && stance.TryGetValue(key,out var previous) && previous.Supports)
                        {Require(entry.Number=="7302"?foot.Pivot.GlobalPosition.DistanceTo(previous.Position)<.00002f:Math.Abs(foot.Pivot.GlobalPosition.Z-previous.Position.Z)<.002f,"fore/aft support conserved; sliding skis follow the source transverse pin arc");plantedSamples++;}
                        stance[key]=(foot.Pivot.GlobalPosition,supports);
                    }
                }
            }
            if(entry.Number=="7311")Require(maxGlide>.8f && entry.Profile.HopTravel>=3,"director:7311 higher, longer hop/glide affects actual body");
            Require(liveIdle,"unit-appropriate idle is visibly live");
            Require(start>.5f && stop<-.5f && turn>.05f,"readable start/stop/turn response from legal state");
            if(entry.Number is "4940" or "7302")Require(plantedSamples>10,"planted support sampled independently");
            if(entry.Number=="4940")CheckGrinderReversals(a);
            if(entry.Number=="7302")CheckRobotWalk(a);
            foreach(var light in entry.Profile.Lights)
            {
                Require(entry.Groups.Any(g=>g.Name==light.Group && g.SourceParts.Length>0),"physical light geometry map");
                Require(light.LocalRange==0 || light.Positions.Length>0,"local light has physical installation points");
            }
            if(entry.HasLamps)
            {
                a.LampPreview=false;a.Present(State(entry,false,Angle16.Zero),default,0,24);
                Require(a.LampMaterials.Any() && a.LampMaterials.All(m=>m.EmissionEnergyMultiplier==0),"mapped physical lamps off across LODs");
                a.LampPreview=true;a.Present(State(entry,false,Angle16.Zero),default,0,24);
                Require(a.LampMaterials.All(m=>m.EmissionEnergyMultiplier>0),"mapped physical lamps on across LODs");
            }
            int expectedLights=entry.Profile.Lights.Where(l=>l.LocalRange>0).Sum(l=>l.Positions.Length);
            Require(a.LocalLampCount==expectedLights,"one local light per physical installation, no LOD duplicates");
            a.Visible=true;
            foreach(float zoom in new[]{24f,44f,72f})
            {
                a.Present(State(entry,false,Angle16.Zero),default,0,zoom);
                foreach(OmniLight3D light in a.Body.GetChildren().OfType<OmniLight3D>())
                    Require(light.IsVisibleInTree(),"local lighting survives actual LOD visibility switching");
            }
            a.Visible=false;
            if(entry.HasSignal)
            {
                foreach(bool? lampMode in new bool?[]{null,false,true})
                {
                    a.LampPreview=lampMode;PresentationAnimationDriver driver=new();
                    PresentationAnimationInput first=new(93,0,false,false,false,false,0,1,0,0,true,44);
                    a.Present(State(entry,false,Angle16.Zero),driver.Update(first,0,tuning),0,44);
                    Require(a.SignalMaterials.All(m=>m.EmissionEnergyMultiplier==0),"weapon tips never become lamps in any lamp comparison mode");
                    PresentationAnimationInput fired=new(93,0,false,false,false,false,0,1,0,1,true,44);
                    Transform3D beforeShot=a.Body.Transform;
                    a.Present(State(entry,false,Angle16.Zero),driver.Update(fired,0,tuning),0,44);
                    Require(a.SignalMaterials.All(m=>m.EmissionEnergyMultiplier>.5f),"legal shot remains visible with lamps ON or OFF, all LODs");
                    foreach(var mapped in entry.Profile.Lights.Where(l=>l.LocalRange>0))
                        foreach(OmniLight3D node in a.Body.GetChildren().OfType<OmniLight3D>().Where(n=>n.Name.ToString().StartsWith("Light_"+mapped.Group+"_",StringComparison.Ordinal)))
                            Require(mapped.Kind=="weapon"?node.LightEnergy>.2f:lampMode==false?node.LightEnergy==0:node.LightEnergy>0,"actual local light role follows firing independently of lamp switch");
                    Require(a.SignalMaterials.Count>=3 || entry.Number=="7311" && a.Body.Transform!=beforeShot,"existing physical emitters or restrained body impulse actually respond");
                    a.Present(State(entry,false,Angle16.Zero),driver.Update(fired,.25f,tuning),.25f,44);
                    Require(a.SignalMaterials.All(m=>m.EmissionEnergyMultiplier==0),"weapon impulse recovers");
                }
            }
            a.LampPreview=null;
            if(entry.Number=="7695")Require(!entry.HasLamps && entry.Profile.Lights.All(l=>l.Kind=="weapon"),"director:7695 has weapons, no lamps");
            if(entry.Number=="7694")Require(entry.Profile.Lights.Single(l=>l.Group=="LowBlueLenses").Kind=="lamp" && entry.Profile.Lights.Single(l=>l.Group=="UpperWeapons").Kind=="weapon","director:lower chin lamps / upper weapons");
            float? referenceTravel=null,referenceHeight=null;
            foreach(int rate in new[]{30,60,144})
            {
                T087ProductionView sample=new();sample.Configure(entry);sample.Visible=false;parent.AddChild(sample);PresentationAnimationDriver driver=new();
                float sampleTravel=0;
                for(int i=0;i<rate*6;i++)
                {
                    bool moving=i>=rate && i<rate*5;
                    if(moving)sampleTravel+=1.85f/rate;
                    sample.Position=Vector3.Forward*sampleTravel;
                    PresentationAnimationInput input=new(92,moving?1.85f:0,moving,false,false,false,0,1,0,0,true,44);
                    sample.Present(State(entry,moving,Angle16.Zero),driver.Update(input,1f/rate,tuning),1f/rate,44);
                }
                referenceTravel??=sample.Travel;referenceHeight??=sample.Height;
                if(entry.Number is "4940" or "7302")Require(Math.Abs(sample.Travel-7.4f)<.001f,"4940 gait follows actual legal view travel at every frame rate");
                Require(Math.Abs(sample.Travel-referenceTravel.Value)<.001f,"travel stable at30/60/144Hz");
                Require(Math.Abs(sample.Height-referenceHeight.Value)<.006f,"settling stable at30/60/144Hz");sample.Free();
            }
            GD.Print($"T087 BATCH CONTRACT: PASS unit={entry.Number} class={entry.Profile.Locomotion} realGroups={entry.Groups.Length} lods=3 idle=live transitions=start/stop/turn supportSamples={plantedSamples} mappedLights={entry.Profile.Lights.Length}");
        }
        finally {a.Free();b.Free();}
    }
    private static PresentationEntity State(T087ProductionView.Entry e,bool moving,Angle16 yaw)=>new(new EntityId(91),StableId.FromKey(e.ContentKey),0,FixVec2.Zero,yaw,
        moving?MovementState.Moving:MovementState.Idle,VisibilityState.Visible,FootprintClass.Small,SelectableKind.CombatSupport);
    private static void CheckLinks(T087ProductionView a)
    {
        foreach(var foot in a.Mechanical.Where(g=>g.Group.Motion is "skiLeft" or "skiRight"))
        {
            float sign=foot.Group.Motion=="skiLeft"?-1:1;
            foreach(var beam in a.Mechanical.Where(g=>g.Group.Motion=="slideBeam" && g.Pivot.GetParent()==foot.Pivot.GetParent()))
            {
                Require((beam.Pivot.Basis*Vector3.Up).IsEqualApprox(Vector3.Up),"actual32065 peghole /2460 pin axes remain vertical");
                Vector3 hole=beam.Pivot.Transform*new Vector3(sign*.96f,0,0);
                Vector3 pin=foot.Pivot.Position+new Vector3(0,beam.Group.Center.Y-foot.Group.Center.Y,beam.Group.Center.Z-foot.Group.Center.Z);
                Require(hole.DistanceTo(pin)<.00001f,"actual beam endpoint holes stay on installed foot pins at every LOD");
            }
            Require(foot.Pivot.Basis==Basis.Identity,"installed2460 pin tiles stay rigidly attached to flat skis");
        }
        foreach(var foot in a.Mechanical.Where(g=>g.Group.Motion is "robotFootLeft" or "robotFootRight"))
        {
            bool left=foot.Group.Motion.EndsWith("Left",StringComparison.Ordinal);
            var link=a.Mechanical.Single(g=>g.Group.Motion==(left?"robotLinkLeft":"robotLinkRight") && g.Pivot.GetParent()==foot.Pivot.GetParent());
            Require(foot.Pivot.GlobalBasis.Y.DistanceTo(Vector3.Up)<.12f,"7302 real foot remains near level with restrained swing toe articulation");
            Require(link.Pivot.Position==link.Group.Center,"7302 actual hip remains attached to installed body at every LOD");
            Vector3 sourceVector=foot.Group.Center-link.Group.Center;
            Require(Math.Abs(sourceVector.Length()-.64f)<.000001f,"7302 independently recovered actual640mm rigid link");
            Vector3 ankle=link.Pivot.GlobalTransform*sourceVector;
            Require(ankle.DistanceTo(foot.Pivot.GlobalPosition)<.0001f,"actual articulated ankle remains connected to flat foot: "+ankle+" vs "+foot.Pivot.GlobalPosition+" quaternion="+link.Pivot.Quaternion);
        }
    }
    private static void CheckGrinderReversals(T087ProductionView a)
    {
        // Actual installed geometry, including both reversal seams. The old
        // interior-only 3D support assertion missed the 174mm body teleport.
        T087ProductionView sample=new();sample.Configure(a.Profile);a.GetParent().AddChild(sample);
        try
        {
            PresentationAnimationDriver driver=new();PresentationAnimationTuning tuning=new();
            var vertices=sample.Mechanical.SelectMany(m=>m.Pivot.GetChildren().OfType<MeshInstance3D>().Select(g=>
                (Pivot:m.Pivot,Vertex:g.Mesh!.SurfaceGetArrays(0)[(int)Mesh.ArrayType.Vertex].AsVector3Array()[0]))).ToArray();
            Vector3[]? previous=null;float greatestStep=0,greatestChange=0;Vector3[]? previousVelocity=null;
            for(int i=0;i<2400;i++)
            {
                sample.Position=Vector3.Forward*(i*1.85f/240);
                var frame=driver.Update(new(91,1.85f,true,false,false,false,0,1,0,0,true,44),1f/240,tuning);
                sample.Present(State(a.Profile,true,Angle16.Zero),frame,1f/240,44);
                Require(sample.Body.Transform==Transform3D.Identity,"4940 level bridge; no abrupt body support transfer");
                CheckLinks(sample);if(i%60==0)CheckGround(sample);
                Vector3[] points=vertices.Select(v=>v.Pivot.Transform*v.Vertex).ToArray();
                if(previous is not null && i>480)
                {
                    var velocity=points.Zip(previous,(p,q)=>p-q).ToArray();greatestStep=Math.Max(greatestStep,velocity.Max(v=>v.Length()));
                    if(previousVelocity is not null)greatestChange=Math.Max(greatestChange,velocity.Zip(previousVelocity,(p,q)=>(p-q).Length()).Max());
                    previousVelocity=velocity;
                }
                previous=points;
            }
            GD.Print($"T0874940 REVERSAL MEASURE: vertex-step={greatestStep} step-change={greatestChange}");
            Require(greatestStep<.03f,"actual meshes have no positional jumps through full repeated support cycles");
            Require(greatestChange<.003f,"actual mesh reversal velocity changes remain bounded");
            GD.Print($"T0874940 REVERSALS: PASS actual lods=3 vertex-step={greatestStep} step-change={greatestChange} bridge=level pin-links=connected ground=flat");
        }
        finally {sample.Free();}
    }
    private static void CheckRobotWalk(T087ProductionView original)
    {
        T087ProductionView sample=new();sample.Configure(original.Profile);original.GetParent().AddChild(sample);
        try
        {
            foreach(float degrees in new[]{0f,90f,180f,270f})
            {
                T087ProductionView cardinal=new();cardinal.Configure(original.Profile);original.GetParent().AddChild(cardinal);
                cardinal.RotationDegrees=new(0,T087ProductionView.GameplayYawDegrees(original.Profile,degrees),0);
                cardinal.Present(State(original.Profile,false,Angle16.Zero),default,1f/60,24);
                cardinal.Present(State(original.Profile,false,Angle16.Zero),default,1f/60,72);
                Require(Math.Abs(cardinal.Walker.YawOffset)<.00001f,"7302 full-circle authored forward, no Euler yaw folding at90/270");
                CheckLinks(cardinal);CheckGround(cardinal);cardinal.Free();
            }
            var feet=sample.Mechanical.Where(m=>m.Group.Motion.StartsWith("robotFoot",StringComparison.Ordinal)).ToArray();
            var contact=new Dictionary<Node3D,Vector3>();
            var vertices=feet.SelectMany(f=>f.Pivot.GetChildren().OfType<MeshInstance3D>()).SelectMany(mesh=>
                Enumerable.Range(0,mesh.Mesh!.GetSurfaceCount()).SelectMany(surface=>{
                    var v=mesh.Mesh.SurfaceGetArrays(surface)[(int)Mesh.ArrayType.Vertex].AsVector3Array();
                    return new[]{v[0],v[v.Length/2],v[^1]}.Select(vertex=>(Mesh:mesh,Vertex:vertex));})).ToArray();
            int samples=0,lifted=0,maxFrame=0;float maxStep=0,maxScale=0,maxChange=0;Vector3[]? previous=null,priorVelocity=null;
            PresentationAnimationDriver driver=new();PresentationAnimationTuning tuning=new();
            for(int i=0;i<2400;i++)
            {
                float time=i/240f;bool moving=time>=1 && time<7;
                float heading=time<3?0:Math.Min(1,(time-3)/2)*Mathf.Pi*.5f;
                if(moving)sample.Position+=new Vector3(MathF.Sin(heading),0,-MathF.Cos(heading))*1.85f/240;
                sample.Rotation=new(0,-heading,0);
                var state=State(original.Profile,moving,new Angle16((ushort)(heading/Mathf.Tau*65536)));
                sample.Present(state,driver.Update(new(91,moving?1.85f:0,moving,false,false,false,0,1,0,0,true,44),1f/240,tuning),1f/240,i%3==0?24:i%3==1?44:72);
                CheckLinks(sample);if(i%12==0)CheckGround(sample);
                Vector3[] points=vertices.Select(v=>v.Mesh.GlobalTransform*v.Vertex).ToArray();
                if(previous is not null){var velocity=points.Zip(previous,(p,q)=>p-q).ToArray();float step=velocity.Max(v=>v.Length());if(step>maxStep){maxStep=step;maxFrame=i;}if(priorVelocity is not null)maxChange=Math.Max(maxChange,velocity.Zip(priorVelocity,(p,q)=>p.DistanceTo(q)).Max());priorVelocity=velocity;}
                previous=points;
                foreach(var foot in feet)
                {
                    int side=foot.Group.Motion.EndsWith("Left",StringComparison.Ordinal)?0:1;
                    if(sample.Walker.Planted[side])
                    {
                        if(contact.TryGetValue(foot.Pivot,out var pinned))
                        {Require(foot.Pivot.GlobalPosition.DistanceTo(pinned)<.00003f,"7302 actual planted foot never skates in translation/turn/start/stop at all LODs");samples++;}
                        contact[foot.Pivot]=foot.Pivot.GlobalPosition;
                    }
                    else {contact.Remove(foot.Pivot);if(foot.Pivot.GlobalPosition.Y-foot.Group.Center.Y>.13f)lifted++;}
                }
                maxScale=Math.Max(maxScale,sample.Mechanical.Where(m=>m.Group.Motion.StartsWith("robotLink",StringComparison.Ordinal)).Max(m=>m.Pivot.Basis.Scale.Length()/MathF.Sqrt(3)));
                Require(sample.Walker.Planted.Any(p=>p),"7302 retains at least one real ground contact, no paired hops");
            }
            Require(samples>3000 && lifted>100,"7302 actual alternating lift and planted contacts sampled");
            GD.Print($"T0877302 WALK MEASURE: step={maxStep} change={maxChange} frame={maxFrame} span={maxScale}");
            Require(maxStep<.055f && maxChange<.008f,"7302 no discontinuous actual foot mesh movement through start/turn/stop");
            foreach(var foot in feet)Require(foot.Pivot.GlobalPosition.DistanceTo(sample.GlobalTransform*foot.Group.Center)<.065f,"7302 stop completes steps and settles both installed feet");
            GD.Print($"T0877302 WALK: PASS actual-lods=3 contactSamples={samples} liftedSamples={lifted} maximumVertexStep={maxStep} maximumSpanScale={maxScale} smooth-start/stop/turn operator=rigid-installed");
        }
        finally{sample.Free();}
    }
    public static void RunManager(Node parent,T087ProductionView.Entry entry,SimulationWorld original)
    {
        SimulationWorld world=SnapshotSerializer.Deserialize(SnapshotSerializer.Serialize(original),original.Content);
        ulong before=StateHasher.Hash(world);
        Node3D hidden=new() {Visible=false};parent.AddChild(hidden);
        GodotSimBridge bridge=new();bridge.Configure(world,world.Content.ContentHash);bridge.SetProcess(false);hidden.AddChild(bridge);
        SelectionController selection=new();UnitViewManager manager=new();manager.Configure(bridge,selection,new ControlGroups());
        hidden.AddChild(manager);manager.SetProcess(false);manager._Process(.05);
        MeshInstance3D actor=manager.GetChildren().OfType<MeshInstance3D>().Single(n=>n.Name.ToString().StartsWith("SimEntity_",StringComparison.Ordinal));
        T087ProductionView model=actor.GetNode<T087ProductionView>("T087Production");
        MeshInstance3D ring=actor.GetNode<MeshInstance3D>("SelectionRing");Vector3 ringScale=ring.GlobalBasis.Scale;float ringY=ring.GlobalPosition.Y;
        if(entry.Number=="7694")
        {
            Require(!model.Visible && actor.Mesh is not null,"Survey geometry excluded from authoritative Escort");
            EntityId id=world.Entities.Alive.First();
            // Isolated fixture only: existing legal MissionRefit configurations exercise
            // read-only presentation routing. No speed/command/state behavior is added.
            world.Entities.MissionRefitState.Get(id).CurrentConfiguration=MissionConfiguration.T3Survey;
            bridge.Configure(world,world.Content.ContentHash);manager._Process(.05);
            Require(model.Visible && actor.Mesh is null && actor.Scale==Vector3.One,"local authoritative Survey appearance routing");
            Require(ring.GlobalBasis.Scale.IsEqualApprox(ringScale) && Math.Abs(ring.GlobalPosition.Y-ringY)<1e-5,"selection size/contact stable through role appearance switch");
            world.Entities.MissionRefitState.Get(id).CurrentConfiguration=MissionConfiguration.T3Escort;
            bridge.Configure(world,world.Content.ContentHash);manager._Process(.05);
            Require(!model.Visible && actor.Mesh is not null,"Escort fallback restored");
            Require(ring.GlobalBasis.Scale.IsEqualApprox(ringScale),"selection restored");
        }
        else Require(model.Visible && actor.Mesh is null && actor.Scale==Vector3.One,"normal gameplay uses accepted source scale");
        Require(StateHasher.Hash(world)==before,"presentation manager leaves simulation byte-identical");
        hidden.Free();selection.Free();GD.Print("T087 BATCH GAMEPLAY: PASS unit="+entry.Number);
    }
    private static void CheckGround(T087ProductionView model)
    {
        foreach(var binding in model.Mechanical.Where(g=>g.Group.Motion is "robotFootLeft" or "robotFootRight" or "skiLeft" or "skiRight" or "wheel" or "feed" or "hopLeg"))
            foreach(MeshInstance3D mesh in binding.Pivot.GetChildren().OfType<MeshInstance3D>())
                for(int surface=0;surface<mesh.Mesh!.GetSurfaceCount();surface++)
                    foreach(Vector3 vertex in mesh.Mesh.SurfaceGetArrays(surface)[(int)Mesh.ArrayType.Vertex].AsVector3Array())
                        Require((mesh.GlobalTransform*vertex).Y>=-.009f,"moving source geometry penetrates ground");
    }
    private static void Require(bool condition,string message)
    {if(!condition)throw new InvalidOperationException("T087 batch contract: "+message);}
}
