using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Client;

/// <summary>Fresh ordinary game fixture from existing authored scenario. No content edits.</summary>
public partial class T084HoverScoutGame : RtsCompositionRoot
{
    public override void _Ready() { T084PreparedGame=true; base._Ready(); }
}
