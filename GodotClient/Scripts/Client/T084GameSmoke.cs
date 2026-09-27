using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;
namespace LegoSpaceRTS.Client;
public partial class T084GameSmoke : Node
{
    private UnitViewManager _views=null!; private EntityId _id; private int _frames;
    public void Configure(UnitViewManager views,EntityId id) {_views=views;_id=id;}
    public override void _Process(double delta)
    {
        if(++_frames!=90) return;
        if(!_views.TryGetEntityView(_id,out MeshInstance3D view) || view.GetNodeOrNull<HoverScoutProductionView>("HoverScoutProduction") is not { } model || view.Mesh is not null || !view.Scale.IsEqualApprox(Vector3.One))
            throw new InvalidOperationException("T084 ordinary game did not bind production asset");
        if(!view.GetNode<Node3D>("HealthBar").Visible || !view.GetNode<Node3D>("SelectionRing").Visible)
            throw new InvalidOperationException("T084 selection/health coexistence regression");
        Camera3D camera=GetViewport().GetCamera3D();
        if(!camera.IsPositionInFrustum(model.HealthSocket.GlobalPosition))
            throw new InvalidOperationException("Prepared subject is outside camera view");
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
