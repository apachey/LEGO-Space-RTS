using System.Text.Json;
using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;
namespace LegoSpaceRTS.Client;

/// <summary>Opt-in evidence recorder: real GUI input, ordinary opening and paid
/// production. No authoritative writes other than the normal fixed clock.</summary>
public partial class T075MovementReview : Node
{
    private T075MatchRoot _root = null!;
    private string _output = "", _stage = "setup";
    private System.IO.StreamWriter _trace = null!;
    private uint[] _focus = Array.Empty<uint>();
    private static readonly List<object> Results = new();
    private static bool _heavyPhase;
    private bool _closed;
    private int _cancels, _peakStuck, _startRequests, _startOscillation, _startTick;
    private GodotSimBridge Bridge => _root.Bridge;
    private SimulationWorld World => Bridge.World;
    public void Configure(T075MatchRoot root, string output)
    {
        _root = root; _output = output;
        if(OS.GetEnvironment("T075_MOVEMENT_PHASE")=="heavy")_heavyPhase=true; System.IO.Directory.CreateDirectory(output);
        root.GetWindow().SetFlag(Window.Flags.NoFocus,true);
        _trace = new(System.IO.Path.Combine(output,"movement.jsonl"),true) { AutoFlush=true };
        World.MovementTrace = s => { if (_focus.Contains(s.Entity.Value) && s.Stage != "candidate")
        { if(s.Stage=="safety-cancel")_cancels++; Write(new{stage=_stage,tick=World.Tick.Value,decision=s.Stage,id=s.Entity.Value,other=s.Other.Value,step=Point(s.Step)}); } };
        Bridge.AfterSimulationTick += Observe;
        Bridge.CommandQueued += c => Write(new{stage=_stage,tick=World.Tick.Value,command=c.Type.ToString(),player=c.PlayerSlot,entities=c.Entities.Select(id=>id.Value),target=Point(c.TargetPosition)});
        Callable.From(Begin).CallDeferred();
    }
    private static object Point(FixVec2 p)=>new {x=p.X.Raw,y=p.Y.Raw};
    private void Write(object row) { if(!_closed)_trace.WriteLine(JsonSerializer.Serialize(row)); }
    public override void _ExitTree(){_closed=true;_trace?.Dispose();}
    private async Task Frames(int n=2) {for(int i=0;i<n;i++)await ToSignal(GetTree(),SceneTree.SignalName.ProcessFrame);}
    private void Send(InputEvent e)=>GetViewport().PushInput(e,true);
    private async Task Click(Vector2 p,MouseButton button=MouseButton.Left,bool shift=false)
    {
        Send(new InputEventMouseMotion{Position=p,GlobalPosition=p}); await Frames();
        Send(new InputEventMouseButton{Position=p,GlobalPosition=p,ButtonIndex=button,Pressed=true,ShiftPressed=shift});
        Send(new InputEventMouseButton{Position=p,GlobalPosition=p,ButtonIndex=button,Pressed=false,ShiftPressed=shift}); await Frames(12);
    }
    private Control Control(string name)=>(Control)(_root.FindChild(name,true,false)??throw new Exception(name));
    private Task Button(string name)=>Click(Control(name).GetGlobalRect().GetCenter());
    private async Task Key(Key k)
    {
        Input.ParseInputEvent(new InputEventKey{Keycode=k,PhysicalKeycode=k,Pressed=true});await Frames();
        Input.ParseInputEvent(new InputEventKey{Keycode=k,PhysicalKeycode=k,Pressed=false});await Frames();
    }
    private async Task Frame(FixVec2 p)
    {
        Control m=Control("MinimapSlot");await Click(m.GlobalPosition+new Vector2(p.X.ToPresentationFloat()/160*m.Size.X,p.Y.ToPresentationFloat()/160*m.Size.Y));
    }
    private Task Ground(FixVec2 p,MouseButton b=MouseButton.Left,bool shift=false,float height=0)
        =>Click(_root.Camera.UnprojectPosition(p.ToWorld(height)),b,shift);
    private async Task Select(params uint[] ids)
    {
        await Key(Godot.Key.Escape);
        foreach(uint id in ids)
        {
            FixVec2 p=World.Entities.Transform.Get(new EntityId(id)).Position;
            await Frame(p);await Ground(p,shift:_root.Selection.Selected.Count>0,height:.5f);
        }
        await Frames(12);
        if(!_root.Selection.Selected.Select(id=>id.Value).Order().SequenceEqual(ids.Order()))throw new Exception("Selection input mismatch: "+string.Join(',',ids));
    }
    private async Task Move(FixVec2 p,params uint[] ids)
    {await Select(ids);await Frame(p);await Ground(p,MouseButton.Right);}
    private void Start(string name,params uint[] ids)
    {
        _stage=name;_focus=ids;_cancels=_peakStuck=0;_startRequests=World.PathRequestsProcessed;_startOscillation=World.OscillationDiagnostics;_startTick=World.Tick.Value;
        Write(new{stage=name,tick=_startTick,begin=true});
    }
    private void Observe(SimulationWorld w)
    {
        foreach(uint raw in _focus)
        {
            EntityId id=new(raw);if(!w.Entities.Navigation.Has(id))continue;
            NavigationAgent n=w.Entities.Navigation.Get(id);Movement m=w.Entities.Movement.Get(id);RouteCorridor? c=w.GetCorridor(id);
            _peakStuck=Math.Max(_peakStuck,m.StuckTicks);
            Write(new{stage=_stage,tick=w.Tick.Value,id=raw,pos=Point(w.Entities.Transform.Get(id).Position),target=Point(n.Target),n.HasTarget,n.PathDirty,m.PathIndex,m.StuckTicks,m.CompressionTicks,state=m.State.ToString(),velocity=Point(m.CurrentVelocity),desired=Point(m.DesiredMovement),path=c?.Cells.Select(p=>new{x=p.X,y=p.Y}).ToArray(),maxSpeed=m.MaxSpeed.Raw,cargo=w.Entities.ResourceCarrier.TryGet(id,out ResourceCarrier cargo)?cargo.Amount:0,worker=w.Entities.Worker.TryGet(id,out Worker worker)?worker.TaskState.ToString():"unit"});
        }
    }
    private async Task Capture(string suffix)
    {
        await ToSignal(RenderingServer.Singleton,RenderingServer.SignalName.FramePostDraw);
        GetViewport().GetTexture().GetImage().SavePng(System.IO.Path.Combine(_output,$"{_stage}-{suffix}.png"));
    }
    private async Task Ticks(int count,bool capture=false)
    {
        for(int i=0;i<count;i+=4)
        {
            for(int j=0;j<Math.Min(4,count-i);j++)Bridge.AdvanceOneTick();
            await Frames(1);if(capture&&i%40==0)await Capture((World.Tick.Value-_startTick).ToString("D4"));
        }
    }
    private void Finish()
    {
        object row=new{stage=_stage,ticks=World.Tick.Value-_startTick,peakStuck=_peakStuck,safetyCancels=_cancels,replans=World.PathRequestsProcessed-_startRequests,oscillations=World.OscillationDiagnostics-_startOscillation,
            units=_focus.Select(raw=>{EntityId id=new(raw);NavigationAgent n=World.Entities.Navigation.Get(id);return new{id=raw,n.HasTarget,pos=Point(World.Entities.Transform.Get(id).Position),target=Point(n.Target)};}).ToArray()};
        System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output,_stage+".snapshot"),SnapshotSerializer.Serialize(World));
        System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output,_stage+".replay"),_root.Match.FinishReplay(World));
        Results.Add(row);Write(row);GD.Print("MOVEMENT REVIEW "+JsonSerializer.Serialize(row));
    }
    private uint[] Loaders()=>World.Entities.Alive.Where(id=>World.Entities.Ownership.TryGet(id,out Ownership o)&&o.PlayerSlot==0&&World.Entities.Selectable.TryGet(id,out Selectable s)&&s.ContentType==RockRaiderBasicAi.ArmyType).Select(id=>id.Value).ToArray();
    private async void Begin()
    {
        try {await Run();}
        catch(Exception e){System.IO.File.WriteAllText(System.IO.Path.Combine(_output,"failure-state.txt"),AuthoritativeStateDumper.Dump(World));GD.PushError("MOVEMENT REVIEW FAIL "+e);System.IO.File.WriteAllText(System.IO.Path.Combine(_output,"failure.txt"),e.ToString());AutomatedSmokeExit.Finish(this,1);}
    }
    private async Task Run()
    {
        Bridge.SimulationPaused=true;await Frames(3);await Button("T075Help");
        if(_heavyPhase){await Heavy();return;}
        Start("01-single",4);await Move(FixVec2.FromInts(71,76),4);await Ticks(180,true);Finish();
        Start("09-retarget",4);await Move(FixVec2.FromInts(75,85),4);await Ticks(20,true);await Move(FixVec2.FromInts(67,82),4);await Ticks(180,true);Finish();
        Start("03-crossing",3,4,5);
        await Move(FixVec2.FromInts(62,84),3);await Move(FixVec2.FromInts(74,81),4);await Move(FixVec2.FromInts(69,79),5);await Ticks(260,true);Finish();
        Start("04-six",1,2,3,4,5,6);await Move(FixVec2.FromInts(73,88),1,2,3,4,5,6);await Ticks(340,true);Finish();
        Start("05-building",1,2,3,4,5,6);await Move(FixVec2.FromInts(57,68),1,2,3,4,5,6);await Ticks(400,true);Finish();
        Start("02-harvest",1,2,3,4,5,6);
        foreach(uint id in new uint[]{1,2,3,4,5,6})
        {await Select(id);FixVec2 ore=World.Entities.Transform.Get(new EntityId(13u)).Position;await Frame(ore);await Ground(ore,MouseButton.Right,height:.5f);}
        await Ticks(640,true);Finish();
        // Restart the SAME match through its actual button, so heavy-unit review
        // has its own ordinary economy and completes before normal victory.
        _heavyPhase=true;_trace.Flush();await Button("T075Restart");
    }
    private async Task Heavy()
    {
        foreach(uint id in new uint[]{1,2,3,5})
        {await Select(id);FixVec2 ore=World.Entities.Transform.Get(new EntityId(id%2==0?13u:14u)).Position;await Frame(ore);await Ground(ore,MouseButton.Right,height:.5f);}
        await Select(4);await Key(Godot.Key.B);await Button("Command2");
        FixVec2 site=FixVec2.FromInts(69,85)+new FixVec2(Fix32.FromRatio(1,10),Fix32.FromRatio(1,10));
        await Frame(site);await Ground(site);await Ticks(1);
        EntityId bay=World.Entities.Alive.FirstOrDefault(id=>World.Entities.ConstructionSite.Has(id)&&World.Entities.Ownership.Get(id).PlayerSlot==0);
        if(bay==EntityId.None)throw new Exception("Legal review Bay was not placed: "+_root.PlayerInput.Feedback);
        Start("10-exit",4);await Ticks(800,true);Finish();
        for(int i=0;i<1000&&World.GetProcessedResourceTotal(0,ResourceType.Ore)<375;i+=20)await Ticks(20);
        if(World.GetProcessedResourceTotal(0,ResourceType.Ore)<375)throw new Exception("Not enough legally gathered Ore for three Loaders");
        for(int i=0;i<800&&World.Entities.Building.Get(bay).State!=BuildingState.Completed;i+=20)await Ticks(20);
        if(World.Entities.Building.Get(bay).State!=BuildingState.Completed)throw new Exception("Builder did not finish legal Bay");
        await Select(bay.Value);await Button("Command3");await Button("Command3");await Button("Command3");await Ticks(1);
        if(World.Entities.Production.Get(bay).Count!=3)throw new Exception("Three paid production UI items required");
        await Frame(FixVec2.FromInts(76,84));await Ground(FixVec2.FromInts(76,84),MouseButton.Right);
        Start("10-paid-exit",4);await Ticks(2250,true);Finish();
        uint[] army=Loaders();if(army.Length!=3)throw new Exception("Three paid Loaders required; got "+army.Length);
        Start("06-loader-obstacle",army[0]);await Move(FixVec2.FromInts(61,70),army[0]);await Ticks(350,true);await Ticks(650);
        if(World.Entities.Navigation.Get(new EntityId(army[0])).HasTarget)throw new Exception("Loader did not complete obstacle route");Finish();
        Start("07-three-loaders",army);await Move(FixVec2.FromInts(82,65),army);await Ticks(520,true);
        if(army.Any(id=>World.Entities.Navigation.Get(new EntityId(id)).HasTarget))throw new Exception("Group did not arrive");Finish();
        Start("08-group-attack",army);await Move(FixVec2.FromInts(99,69),army);await Ticks(400,true);
        await Select(army);await Frame(T075MatchScenario.BotStart);await Key(Godot.Key.A);int hp=World.Entities.Health.Get(_root.Match.BotHq).Current.Raw;
        await Ground(T075MatchScenario.BotStart);await Ticks(400,true);
        if(World.Entities.Health.Get(_root.Match.BotHq).Current.Raw>=hp)throw new Exception("Attack did not damage HQ");
        if(army.Any(id=>World.Entities.Navigation.Get(new EntityId(id)).HasTarget))throw new Exception("Contact attackers retained unfinished approach");
        if(army.Any(id=>World.Entities.Weapon.Get(new EntityId(id)).LastFiredTarget!=_root.Match.BotHq))throw new Exception("Every selected attacker must strike the ordered HQ");Finish();
        byte[] bytes=_root.Match.FinishReplay(World);ReplayLog replay=ReplayLog.Deserialize(bytes);string hash=StateHasher.HashHex(World);
        bool matched=StateHasher.HashHex(replay.CreateRunnerAtTick(World.Tick.Value).World)==hash;
        System.IO.File.WriteAllBytes(System.IO.Path.Combine(_output,"movement.replay"),bytes);
        System.IO.File.WriteAllText(System.IO.Path.Combine(_output,"result.json"),JsonSerializer.Serialize(new{status="RECORDED",tick=World.Tick.Value,hash,replayMatched=matched,scenarios=Results},new JsonSerializerOptions{WriteIndented=true}));
        if(!matched)throw new Exception("Replay mismatch");_heavyPhase=false;_trace.Dispose();GD.Print("T075 MOVEMENT REVIEW RECORDED "+hash);AutomatedSmokeExit.Finish(this,0);
    }
}
