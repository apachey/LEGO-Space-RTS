using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;
namespace LegoSpaceRTS.Client;
public partial class T084GameSmoke : Node
{
    private UnitViewManager _views=null!; private EntityId _id; private int _frames;
    private GodotSimBridge _bridge=null!;
    private bool _headingSmoke; private int _headingSamples; private int _xSamples; private int _zSamples; private int _lastTick; private int _moveLeg;
    private double _elapsed;
    public void Configure(UnitViewManager views,EntityId id,GodotSimBridge bridge)
    {
        _views=views;_id=id;_bridge=bridge;ProcessPriority=1000;
        _headingSmoke=OS.GetCmdlineUserArgs().Contains("--t084-heading-smoke");
    }
    private void CheckMovingHeading()
    {
        if(!_views.TryGetEntityView(_id,out MeshInstance3D view)) return;
        PresentationEntity c=_bridge.Current!.Entities.First(e=>e.EntityId==_id);
        if(_moveLeg==0)
        {
            _moveLeg=1;_bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(),0,0xfffffff0,SimCommandType.Move,
                new[]{_id},c.Position+FixVec2.FromInts(6,0)));
        }
        int tick=_bridge.Current.Tick.Value;
        if(tick==_lastTick) return;
        _lastTick=tick;
        PresentationEntity p=_bridge.Previous!.Entities.First(e=>e.EntityId==_id);
        Vector3 displacement=c.Position.ToWorld(0)-p.Position.ToWorld(0);
        float a=p.Orientation.Raw*(360f/65536f),b=c.Orientation.Raw*(360f/65536f);
        float angle=c.Snap?Mathf.DegToRad(b):Mathf.LerpAngle(Mathf.DegToRad(a),Mathf.DegToRad(b),_bridge.InterpolationAlpha);
        Vector3 forward=view.GlobalBasis*Vector3.Forward;
        if(forward.Dot(new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle)))<.9999f)
            throw new InvalidOperationException("Rendered Hover Scout forward differs from interpolated simulation orientation");
        // Check actual straight movement after the existing turn has settled.
        if(displacement.Length()>.01f && Angle16.ShortestDelta(p.Orientation,c.Orientation)==0)
        {
            if(forward.Dot(displacement.Normalized())<.99f)
                throw new InvalidOperationException("Hover Scout travels sideways/backwards");
            _headingSamples++;
            if(_moveLeg==1 && Math.Abs(displacement.X)>Math.Abs(displacement.Z)) _xSamples++;
            if(_moveLeg==2 && Math.Abs(displacement.Z)>Math.Abs(displacement.X)) _zSamples++;
            if(_moveLeg==1 && _xSamples>=5)
            {
                _moveLeg=2;_bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(),0,0xfffffff1,SimCommandType.Move,
                    new[]{_id},c.Position+FixVec2.FromInts(0,6)));
            }
        }
    }
    public override void _Process(double delta)
    {
        _frames++;_elapsed+=delta;
        if(_headingSmoke)
        {
            CheckMovingHeading();
            if(_elapsed>20 && (_xSamples<5 || _zSamples<5)) throw new InvalidOperationException("Heading smoke did not witness both movement axes");
            if(_moveLeg<2 || _xSamples<5 || _zSamples<5) return;
        }
        else if(_frames!=90) return;
        if(!_views.TryGetEntityView(_id,out MeshInstance3D view) || view.GetNodeOrNull<HoverScoutProductionView>("HoverScoutProduction") is not { } model || view.Mesh is not null || !view.Scale.IsEqualApprox(Vector3.One))
            throw new InvalidOperationException("T084 ordinary game did not bind production asset");
        if(!view.GetNode<Node3D>("HealthBar").Visible || !view.GetNode<Node3D>("SelectionRing").Visible)
            throw new InvalidOperationException("T084 selection/health coexistence regression");
        Camera3D camera=GetViewport().GetCamera3D();
        if(!camera.IsPositionInFrustum(model.HealthSocket.GlobalPosition))
            throw new InvalidOperationException("Prepared subject is outside camera view");
        if(_headingSmoke) GD.Print($"T084 HEADING: PASS actual-moving-samples={_headingSamples} axis-samples=+X:{_xSamples},+Z:{_zSamples} root-scale=1");
        GD.Print($"T084 GAME: PASS normal-UnitViewManager GLB stableId selected health={view.GetNode<Node3D>("HealthBar").Visible} lod={model.CurrentLod}");
        string[] args=OS.GetCmdlineUserArgs();
        string? path=T084HoverScoutReview.Argument(args,"--capture-path");
        if(path is not null)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            if(GetViewport().GetTexture().GetImage().SavePng(path)!=Error.Ok) {AutomatedSmokeExit.Finish(this,2);return;}
        }
        if(args.Contains("--t084-smoke")) AutomatedSmokeExit.Finish(this,0);
    }
}
