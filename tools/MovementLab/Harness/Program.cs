using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using LegoSpaceRTS.SimCore;

string root=Directory.GetCurrentDirectory();
while(!Directory.Exists(Path.Combine(root,"SimCore")))root=Directory.GetParent(root)?.FullName??throw new InvalidOperationException("Repository root missing");
Directory.SetCurrentDirectory(root);
if(args.Length>0&&args[0]=="--visuals") { VisualExport.Run(Path.GetFullPath(args[1])); return; }
if(args.Length>0&&args[0]=="--benchmark") { LabBenchmark.Run(Path.GetFullPath(args[1])); return; }
string output=args.Length>0?Path.GetFullPath(args[0]):Path.Combine(root,"Artifacts/T075-MovementLab-2026-11-05");
Directory.CreateDirectory(output);
string selection=args.Length>1?args[1]:"all";
string modeSelection=args.Length>2?args[2]:"all";
var options=new JsonSerializerOptions{WriteIndented=true};
List<object> summary=new();
foreach(string name in new[]{"single","single-open","six","retarget","close","occupied","cross","late","harvest","stationary","representative24","loaders","attack","attack-complete","worker7","contact-corner","contact-occupied"})
{
    if(selection!="all"&&!selection.Split(',').Contains(name))continue;
    MovementLabConfig.Mode=MovementLabMode.Baseline;
    Fixture fixture=Fixtures.Create(name);byte[] initial=SnapshotSerializer.Serialize(fixture.World);
    string casePath=Path.Combine(output,"Inputs",name);Directory.CreateDirectory(casePath);
    File.WriteAllBytes(Path.Combine(casePath,"initial.snapshot"),initial);
    ReplayLog inputTape=new(initial);inputTape.Commands.AddRange(fixture.Commands);
    byte[] inputBytes=inputTape.Serialize();File.WriteAllBytes(Path.Combine(casePath,"commands.replay"),inputBytes);
    string inputHash=Convert.ToHexString(SHA256.HashData(inputBytes));
    foreach(MovementLabMode mode in new[]{MovementLabMode.Baseline,MovementLabMode.A,MovementLabMode.B})
    {
        if(modeSelection!="all"&&mode.ToString()!=modeSelection)continue;
        MovementLabConfig.Mode=mode;MovementLabConfig.ResetCounters();
        string dir=Path.Combine(output,mode.ToString(),name);Directory.CreateDirectory(dir);
        try
        {
            SimulationWorld w=SnapshotSerializer.Deserialize(initial);SimulationRunner runner=new(w);
            ReplayLog tape=new(initial);
            Dictionary<uint,UnitMetric> metrics=fixture.Subjects.ToDictionary(id=>id.Value,id=>new UnitMetric(w,id));
            Dictionary<uint,FixVec2> requested=new();List<object> frames=new();List<long> times=new();
            List<object> intentProof=new();
            Dictionary<ulong,int> compressed=new();int hardOverlaps=0,terrainViolations=0,expiredCompression=0,rejected=0,cancels=0;
            double minRatio=double.MaxValue;byte[]? middle=null;int middleTick=0;
            int[] initialProduced=CountProduced(w);long[] resourceStart=Measure(w);
            int conservationFailures=0,stagingSamples=0;
            using StreamWriter trace=new(Path.Combine(dir,"positions.jsonl"));
            w.MovementTrace=s=>{if(s.Stage=="safety-cancel"&&metrics.ContainsKey(s.Entity.Value))cancels++;};
            var map=Fixtures.MapDescription(w);
            for(int tick=0;tick<fixture.Ticks;tick++)
            {
                foreach(CommandEnvelope command in fixture.Commands.Where(c=>c.ExecutionTick.Value==w.Tick.Next().Value))
                {
                    NetworkCommandRejection reason=ServerCommandValidator.Validate(w,command.PlayerSlot,command);
                    if(reason!=NetworkCommandRejection.None){rejected++;trace.WriteLine(JsonSerializer.Serialize(new{kind="rejection",tick=w.Tick.Value,type=command.Type.ToString(),reason=reason.ToString()}));continue;}
                    if(command.Type==SimCommandType.Move)
                        foreach(EntityId id in command.Entities)
                        {
                            if(!metrics.TryGetValue(id.Value,out UnitMetric? metric))continue;
                            requested[id.Value]=command.TargetPosition;metric.DirectLowerBound+=Number(FixVec2.Distance(w.Entities.Transform.Get(id).Position,command.TargetPosition));
                            metric.LastDelta=FixVec2.Zero;metric.Checkpoint=w.Entities.Transform.Get(id).Position;metric.StillTicks=0;
                        }
                    w.Commands.Enqueue(command);
                    tape.Commands.Add(command);
                }
                List<object> proofTick=new();
                long begin=Stopwatch.GetTimestamp();runner.StepOneTick((stage,state)=>
                {
                    if(stage!=nameof(CommandExecutionSystem))return;
                    foreach(CommandEnvelope command in fixture.Commands.Where(c=>c.Type==SimCommandType.Move&&c.ExecutionTick.Value==state.Tick.Value))
                    {
                        var members=command.Entities.Where(state.Entities.Navigation.Has).Select(id=>
                        {
                            NavigationAgent nav=state.Entities.Navigation.Get(id);
                            return new{id=id.Value,nav.HasTarget,shared=nav.Target.Equals(command.TargetPosition),anchor=nav.Formation.Anchor.Equals(command.TargetPosition),
                                targetX=nav.Target.X.Raw,targetY=nav.Target.Y.Raw};
                        }).ToArray();
                        proofTick.Add(new{tick=state.Tick.Value,command=command.Sequence,x=command.TargetPosition.X.Raw,y=command.TargetPosition.Y.Raw,members});
                    }
                });times.Add(Stopwatch.GetTimestamp()-begin);
                intentProof.AddRange(proofTick);
                if(tick==fixture.Ticks/2){middle=SnapshotSerializer.Serialize(w);middleTick=w.Tick.Value;}
                foreach(EntityId id in fixture.Subjects)
                {
                    if(!w.Entities.Transform.TryGet(id,out SimTransform t))continue;
                    UnitMetric m=metrics[id.Value];NavigationAgent nav=w.Entities.Navigation.Get(id);Movement movement=w.Entities.Movement.Get(id);
                    FixVec2 delta=t.Position-m.Previous;double travel=Number(delta.Length());m.Travel+=travel;
                    if(!m.PreviousTarget&&!nav.HasTarget)m.SettledTravel+=travel;
                    int task=w.Entities.Worker.TryGet(id,out Worker worker)?(int)worker.TaskState:-1;
                    if(!delta.Equals(FixVec2.Zero))
                    {
                        if(m.StoppedTicks>=3&&nav.HasTarget)m.Restarts++;
                        long dot=(long)m.LastDelta.X.Raw*delta.X.Raw+(long)m.LastDelta.Y.Raw*delta.Y.Raw;
                        if(dot<0&&task==m.PreviousTask)m.Reversals++;
                        m.ConsecutiveReversals=dot<0?m.ConsecutiveReversals+1:0;
                        m.MaxConsecutiveReversals=Math.Max(m.MaxConsecutiveReversals,m.ConsecutiveReversals);
                        m.LastDelta=delta;m.StoppedTicks=0;
                    }
                    else {if(nav.HasTarget)m.StoppedTicks++;m.ConsecutiveReversals=0;}
                    if(nav.HasTarget&&FixVec2.Distance(t.Position,m.Checkpoint)<Fix32.FromRatio(1,4))m.StillTicks++;
                    else{m.Checkpoint=t.Position;m.StillTicks=0;}
                    m.PeakLocalStall=Math.Max(m.PeakLocalStall,m.StillTicks);m.PeakStuck=Math.Max(m.PeakStuck,movement.StuckTicks);
                    if(w.Entities.ResourceCarrier.TryGet(id,out ResourceCarrier cargo)){if(cargo.Amount<m.PreviousCargo)m.Delivered+=m.PreviousCargo-cargo.Amount;m.PreviousCargo=cargo.Amount;}
                    if(w.Entities.Weapon.TryGet(id,out WeaponState weapon))m.Shots=(int)weapon.FireSequence;
                    m.Unfinished=nav.HasTarget;m.X=Number(t.Position.X);m.Y=Number(t.Position.Y);
                    if(requested.TryGetValue(id.Value,out FixVec2 goal))m.Distance=Number(FixVec2.Distance(t.Position,goal));
                    m.Previous=t.Position;m.PreviousTarget=nav.HasTarget;m.PreviousTask=task;
                    if(nav.HasTarget&&nav.Formation.IsActive&&nav.Formation.LastReflowTick>=0&&mode==MovementLabMode.Baseline&&fixture.Subjects.Any(other=>w.Entities.Navigation.TryGet(other,out NavigationAgent n)&&n.HasTarget&&n.Formation.IsActive&&n.Formation.CohortId==nav.Formation.CohortId&&n.Formation.SlotIndex/n.Formation.Columns<nav.Formation.SlotIndex/nav.Formation.Columns))stagingSamples++;
                }
                var live=w.Entities.Alive.Where(id=>w.Entities.Transform.Has(id)&&w.Entities.Navigation.TryGet(id,out NavigationAgent n)&&n.Layer!=MovementLayer.TrueAir).ToArray();
                foreach(EntityId id in live)
                    if(!w.Pathfinder.IsPassable(MapGrid.BuildToNav(w.Entities.Transform.Get(id).Position),w.Entities.Navigation.Get(id).Footprint))terrainViolations++;
                for(int i=0;i<live.Length;i++)for(int j=i+1;j<live.Length;j++)
                {
                    EntityId a=live[i],b=live[j];
                    Fix32 nominal=FootprintRules.CollisionRadiusBuild(w.Entities.Navigation.Get(a).Footprint)+FootprintRules.CollisionRadiusBuild(w.Entities.Navigation.Get(b).Footprint);
                    Fix32 distance=FixVec2.Distance(w.Entities.Transform.Get(a).Position,w.Entities.Transform.Get(b).Position);
                    bool friendly=w.Entities.Ownership.Get(a).PlayerSlot==w.Entities.Ownership.Get(b).PlayerSlot;
                    minRatio=Math.Min(minRatio,Number(distance)/Number(nominal));
                    Fix32 allowed=friendly?nominal*Fix32.FromRatio(85,100):nominal;
                    if(distance.Raw<allowed.Raw-3)hardOverlaps++;
                    ulong key=((ulong)a.Value<<32)|b.Value;
                    if(friendly&&distance.Raw<nominal.Raw-3){compressed[key]=compressed.GetValueOrDefault(key)+1;if(compressed[key]>30)expiredCompression++;}
                    else compressed[key]=0;
                }
                long[] current=Measure(w);int[] produced=CountProduced(w);
                for(int k=0;k<2;k++)if(current[k]+(produced[k]-initialProduced[k])!=resourceStart[k])conservationFailures++;
                object[] units=fixture.Subjects.Where(w.Entities.Transform.Has).Select(id=>Pose(w,id,requested)).ToArray();
                trace.WriteLine(JsonSerializer.Serialize(new{kind="tick",tick=w.Tick.Value,units}));
                if(tick%5==0||tick==fixture.Ticks-1)frames.Add(new{tick=w.Tick.Value,units});
            }
            long infeasibleLive=MovementLabConfig.InfeasibleSets,candidatesLive=MovementLabConfig.ConstraintCandidates,goalsLive=MovementLabConfig.GoalChanges;
            ulong finalHash=StateHasher.Hash(w);tape.FinalTick=w.Tick.Value;tape.ExpectedFinalHash=finalHash;
            File.WriteAllBytes(Path.Combine(dir,"run.replay"),tape.Serialize());File.WriteAllBytes(Path.Combine(dir,"final.snapshot"),SnapshotSerializer.Serialize(w));
            SimulationRunner replay=tape.CreateRunner();replay.StepTicks(tape.FinalTick-replay.World.Tick.Value);
            bool replayMatches=StateHasher.Hash(replay.World)==finalHash;
            SimulationRunner continuation=new(SnapshotSerializer.Deserialize(middle!));
            foreach(CommandEnvelope command in tape.Commands.Where(c=>c.ExecutionTick.Value>middleTick))continuation.World.Commands.Enqueue(command);
            continuation.StepTicks(tape.FinalTick-middleTick);bool snapshotMatches=StateHasher.Hash(continuation.World)==finalHash;
            bool repeatMatches=replayMatches&&snapshotMatches;
            times.Sort();double scale=1000.0/Stopwatch.Frequency;
            var result=new{mode=mode.ToString(),name,inputHash,initialHash=Convert.ToHexString(SHA256.HashData(initial)),ticks=fixture.Ticks,finalTick=w.Tick.Value,hash=finalHash.ToString("X16"),replayMatches,snapshotMatches,repeatMatches,
                rejected,hardOverlaps,terrainViolations,expiredCompression,minSeparationRatio=minRatio==double.MaxValue?(double?)null:minRatio,conservationFailures,stagingSamples,safetyCancels=cancels,
                infeasibleSets=infeasibleLive,constraintCandidates=candidatesLive,goalChanges=goalsLive,
                meanMs=times.Average()*scale,p95Ms=times[(int)(times.Count*.95)]*scale,maxMs=times[^1]*scale,
                units=metrics.Values.Select(m=>m.Report()).ToArray(),lateLarge14=metrics.TryGetValue(14,out UnitMetric? large)?large.Report():null};
            File.WriteAllText(Path.Combine(dir,"metrics.json"),JsonSerializer.Serialize(result,options));
            File.WriteAllText(Path.Combine(dir,"shared-intent-proof.json"),JsonSerializer.Serialize(intentProof,options));
            File.WriteAllText(Path.Combine(dir,"frames.json"),JsonSerializer.Serialize(new{mode=mode.ToString(),name,map,frames}));
            summary.Add(result);
            Console.WriteLine($"{mode}/{name}: unfinished={metrics.Values.Count(m=>m.Unfinished)} travel={metrics.Values.Sum(m=>m.Travel):F2} reversals={metrics.Values.Sum(m=>m.Reversals)} delivered={metrics.Values.Sum(m=>m.Delivered)} collision={hardOverlaps} replay={replayMatches}/{snapshotMatches} p95={times[(int)(times.Count*.95)]*scale:F3}ms");
        }
        catch(Exception e)
        {
            File.WriteAllText(Path.Combine(dir,"error.txt"),e.ToString());summary.Add(new{mode=mode.ToString(),name,inputHash,error=e.ToString()});
            Console.WriteLine($"{mode}/{name}: ERROR {e.Message}");
        }
    }
}
File.WriteAllText(Path.Combine(output,$"summary-{selection}-{modeSelection}.json"),JsonSerializer.Serialize(summary,options));

static double Number(Fix32 x)=>x.Raw/65536.0;
static long[] Measure(SimulationWorld w)=>new[]{ResourceConservation.Measure(w,ResourceType.Ore).Total,ResourceConservation.Measure(w,ResourceType.Crystal).Total};
static int[] CountProduced(SimulationWorld w)
{
    int[] cost=new int[2];
    foreach(EntityId id in w.Entities.Alive)
        if(w.Entities.Selectable.TryGet(id,out Selectable s)&&w.Content.TryGetProduction(s.ContentType,out UnitProductionDefinition p))
        {cost[0]+=p.OreCost;cost[1]+=p.CrystalCost;}
    return cost;
}
static object Pose(SimulationWorld w,EntityId id,Dictionary<uint,FixVec2> requested)
{
    SimTransform t=w.Entities.Transform.Get(id);NavigationAgent n=w.Entities.Navigation.Get(id);Movement m=w.Entities.Movement.Get(id);
    return new{id=id.Value,x=t.Position.X.Raw,y=t.Position.Y.Raw,r=FootprintRules.CollisionRadiusBuild(n.Footprint).Raw,tx=n.Target.X.Raw,ty=n.Target.Y.Raw,n.HasTarget,
        gx=requested.TryGetValue(id.Value,out FixVec2 g)?(int?)g.X.Raw:null,gy=requested.ContainsKey(id.Value)?(int?)g.Y.Raw:null,stuck=m.StuckTicks,vx=m.CurrentVelocity.X.Raw,vy=m.CurrentVelocity.Y.Raw};
}

sealed class UnitMetric
{
    public uint Id;public double Travel,SettledTravel,DirectLowerBound,X,Y;public double? Distance;
    public int Restarts,Reversals,ConsecutiveReversals,MaxConsecutiveReversals,PeakStuck,StillTicks,PeakLocalStall,StoppedTicks,Delivered,Shots,PreviousTask;
    public bool Unfinished,PreviousTarget;public byte PreviousCargo;public FixVec2 Previous,LastDelta,Checkpoint;
    public UnitMetric(SimulationWorld w,EntityId id){Id=id.Value;Previous=Checkpoint=w.Entities.Transform.Get(id).Position;PreviousTarget=w.Entities.Navigation.Get(id).HasTarget;PreviousCargo=w.Entities.ResourceCarrier.TryGet(id,out ResourceCarrier c)?c.Amount:(byte)0;PreviousTask=w.Entities.Worker.TryGet(id,out Worker worker)?(int)worker.TaskState:-1;}
    public object Report()=>new{Id,Travel,SettledTravel,DirectLowerBound,Distance,X,Y,Restarts,Reversals,MaxConsecutiveReversals,PeakStuck,PeakLocalStall,Delivered,Shots,Unfinished};
}
sealed record Fixture(SimulationWorld World,EntityId[] Subjects,List<CommandEnvelope> Commands,int Ticks);
static class Fixtures
{
    public static Fixture Create(string name)
    {
        SimulationWorld w=name switch
        {
            "harvest" or "stationary"=>Load("MovementQuality/six-harvest-congestion"),
            "worker7"=>Load("original-tick-1425"),
            "contact-corner"=>Load("MovementQuality/contact-corner"),
            "contact-occupied"=>Load("MovementQuality/before-occupied-contact"),
            "representative24"=>ScenarioFactory.CreateRepresentative24(),
            _=>T075MovementPlaygroundScenario.Create()
        };
        EntityId[] ids=name switch
        {
            "single" or "single-open"=>new[]{new EntityId(1)},"occupied"=>new[]{new EntityId(2)},
            "loaders" or "attack" or "attack-complete"=>new[]{new EntityId(7),new EntityId(8),new EntityId(9)},
            "worker7"=>Enumerable.Range(7,6).Select(i=>new EntityId((uint)i)).ToArray(),
            "contact-corner"=>new[]{new EntityId(26)},
            "contact-occupied"=>new[]{new EntityId(22),new EntityId(24),new EntityId(26)},
            "representative24"=>ScenarioFactory.OwnedIds(w,0),
            "late"=>Enumerable.Range(1,7).Select(i=>new EntityId((uint)i)).ToArray(),
            _=>Enumerable.Range(1,6).Select(i=>new EntityId((uint)i)).ToArray()
        };
        FixVec2 goal=FixVec2.FromInts(72,94);
        // The retained original 'single' has five idle bystanders. This additional
        // fixture is genuinely one Crew on a free route, not a renamed receipt.
        if(name=="single-open")
        {
            foreach(EntityId id in w.Entities.Alive.Where(id=>id.Value!=1&&w.Entities.Navigation.Has(id)).ToArray())w.Entities.Destroy(id);
            w.Entities.Transform.Get(ids[0]).Position=FixVec2.FromInts(65,90);
        }
        if(name is "single" or "six" or "retarget" or "close" or "occupied" or "cross" or "late")
        {
            for(int i=0;i<6;i++)w.Entities.Transform.Get(new EntityId((uint)i+1)).Position=FixVec2.FromInts(65+i%3*2,90+i/3*2);
            if(name=="close")w.Entities.Transform.Get(new EntityId(1)).Position=goal+new FixVec2(Fix32.FromRatio(1,5),Fix32.Zero);
            if(name=="occupied")w.Entities.Transform.Get(new EntityId(1)).Position=goal;
            if(name=="cross")for(int i=0;i<6;i++)w.Entities.Transform.Get(ids[i]).Position=FixVec2.FromInts(i<3?65:74,90+i%3*2);
            if(name=="late")w.Entities.Transform.Get(new EntityId(7)).Position=FixVec2.FromInts(65,99);
        }
        SimulationRunner r=new(w);if(name is "attack" or "attack-complete")r.StepOneTick();
        int start=w.Tick.Value;uint sequence=40000;List<CommandEnvelope> commands=new();
        void Move(int offset,EntityId[] members,FixVec2 point)=>commands.Add(new CommandEnvelope(new SimTick(start+offset),0,sequence++,SimCommandType.Move,members,point));
        switch(name)
        {
            case "single":case "single-open":case "six":case "close":case "occupied":Move(1,ids,goal);break;
            case "retarget":Move(1,ids,goal);for(int i=1;i<=3;i++)Move(120*i+1,ids,goal+new FixVec2(Fix32.FromRatio(i,2),Fix32.Zero));break;
            case "cross":Move(1,ids.Take(3).ToArray(),FixVec2.FromInts(74,92));Move(1,ids.Skip(3).ToArray(),FixVec2.FromInts(65,92));break;
            case "late":Move(1,ids.Take(6).ToArray(),goal);Move(501,new[]{ids[6]},goal);break;
            case "stationary":commands.Add(new CommandEnvelope(w.Tick.Next(),0,sequence++,SimCommandType.Stop,ids,FixVec2.Zero));Move(81,new[]{ids[5]},FixVec2.FromInts(65,75));break;
            case "representative24":Move(1,ids.Take(10).ToArray(),FixVec2.FromInts(118,68));Move(1,ids.Skip(10).Take(10).ToArray(),FixVec2.FromInts(42,107));break;
            case "loaders":Move(1,ids,FixVec2.FromInts(72,66));break;
            case "attack":case "attack-complete":
                EntityId target=w.Entities.Alive.Single(id=>w.Entities.Selectable.TryGet(id,out Selectable s)&&s.ContentType==RockRaiderBasicAi.HqType&&w.Entities.Ownership.Get(id).PlayerSlot==1);
                commands.Add(new CommandEnvelope(w.Tick.Next(),0,sequence++,SimCommandType.Attack,ids,FixVec2.Zero,targetEntity:target));break;
            case "contact-occupied":Move(1,ids,FixVec2.FromInts(99,69));commands.Add(new CommandEnvelope(new SimTick(start+401),0,sequence++,SimCommandType.Attack,ids,FixVec2.Zero,targetEntity:new EntityId(18)));break;
        }
        int ticks=name switch{"representative24"=>5001,"harvest"=>1800,"stationary"=>800,"worker7"=>600,"loaders"=>1500,"contact-corner"=>1200,"contact-occupied"=>1200,"late"=>1500,"attack-complete"=>4000,_=>1000};
        return new(w,ids,commands,ticks);
    }
    private static SimulationWorld Load(string name)=>SnapshotSerializer.Deserialize(File.ReadAllBytes("Tests/Fixtures/T075/"+name+".snapshot"));
    public static object MapDescription(SimulationWorld w)
    {
        var buildings=w.Entities.Alive.Where(w.Entities.Building.Has).Select(id=>{Building b=w.Entities.Building.Get(id);return new{x=b.AnchorX,y=b.AnchorY,width=b.FootprintWidth,height=b.FootprintHeight};}).ToArray();
        var resources=w.Entities.Alive.Where(w.Entities.ResourceNode.Has).Select(id=>new{x=w.Entities.Transform.Get(id).Position.X.Raw,y=w.Entities.Transform.Get(id).Position.Y.Raw}).ToArray();
        return new{key=w.Map.StableKey,buildings,resources};
    }
}
