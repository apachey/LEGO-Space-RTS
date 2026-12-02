using System.Text.Json;
using Godot;
using LegoSpaceRTS.Presentation;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Client;

/// <summary>Opt-in observation only. Never submits commands or changes the world.</summary>
public partial class T075ClientProbe : Node
{
    private GodotSimBridge _bridge = null!;
    private SelectionController _selection = null!;
    private RtsInputController _input = null!;
    private RtsCameraController _camera = null!;
    private Func<bool> _observing = null!;
    private System.IO.StreamWriter _log = null!;
    private string _last = "";
    private bool _closed;
    public void Configure(string directory, GodotSimBridge bridge, SelectionController selection, RtsInputController input, RtsCameraController camera, Func<bool> observing)
    {
        System.IO.Directory.CreateDirectory(directory);
        _log = new(System.IO.Path.Combine(directory, "input.jsonl"), true) { AutoFlush = true };
        _bridge = bridge; _selection = selection; _input = input; _camera = camera; _observing = observing;
        ProcessPriority = 500;
        bridge.CommandQueued += command => Write(new { stage = "command", tick = bridge.World.Tick.Value, type = command.Type.ToString(),
            player = command.PlayerSlot, entities = command.Entities.Select(id => id.Value), target = command.TargetEntity.Value,
            x = command.TargetPosition.X.Raw, y = command.TargetPosition.Y.Raw });
        bridge.CommandRejected += (command, rejection) => Write(new { stage = "rejected", tick = bridge.World.Tick.Value, type = command.Type.ToString(), reason = rejection.ToString() });
    }
    private void Write(object value) => _log.WriteLine(JsonSerializer.Serialize(value));
    public override void _Input(InputEvent ev)
    {
        if (ev is not InputEventMouseButton && ev is not InputEventKey) return;
        Write(new { stage = "input", tick = _bridge.World.Tick.Value, ev = ev.AsText(), pointer = GetViewport().GetMousePosition().ToString(),
            eventPosition = ev is InputEventMouse mouse ? mouse.Position.ToString() : "key",
            cameraPointer = _camera.PointerPosition.ToString(),
            hovered = GetViewport().GuiGetHoveredControl()?.GetPath().ToString(), observing = _observing(),
            selectionEnabled = _selection.IsProcessing(), inputEnabled = _input.IsProcessingUnhandledInput() });
        Callable.From(() =>
        {
            if (_closed || !IsInsideTree()) return;
            Write(new { stage = "after-input", tick = _bridge.World.Tick.Value, selected = _selection.Selected.Select(id => id.Value),
                build = _input.BuildStatus, buildMode = _input.BuildModeActive, feedback = _input.Feedback,
                hovered = GetViewport().GuiGetHoveredControl()?.GetPath().ToString(),
                entities = _bridge.Current!.Entities.Where(e => e.Owner == 0 || e.SelectableKind == SelectableKind.ResourceNode)
                    .Select(e => new { id = e.EntityId.Value, owner = e.Owner, kind = e.SelectableKind.ToString(),
                        screen = _camera.UnprojectPosition(e.Position.ToWorld(.5f)).ToString() }) });
        }).CallDeferred();
    }
    public override void _Process(double delta)
    {
        string signature = string.Join(',', _selection.Selected.Select(id => id.Value)) + "/" + _observing();
        if (signature == _last) return; _last = signature;
        Write(new { stage = "selection", tick = _bridge.World.Tick.Value, selected = signature });
    }
    public override void _ExitTree() { _closed = true; _log?.Dispose(); }
}
