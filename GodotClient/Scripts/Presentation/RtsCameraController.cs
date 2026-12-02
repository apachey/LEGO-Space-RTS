using Godot;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Presentation;

public partial class RtsCameraController : Camera3D
{
    private Vector3 _focus = new(160f, 0f, 160f);
    private float _zoomCells = 44f;
    private float _targetZoomCells = 44f;
    private Vector2? _zoomPointer;
    // Presentation-only settings. A wheel notch now changes distance by ~2%.
    [Export(PropertyHint.Range, "0.05,1,0.05")] public float ZoomSensitivity { get; set; } = .25f;
    [Export(PropertyHint.Range, "0.1,3,0.1")] public float PanSensitivity { get; set; } = 1f;
    public event Action? CameraGesture;
    public float ZoomCells => _zoomCells;
    public Vector2 PointerPosition { get; private set; } = new(960, 540);
    private bool _pointerKnown;
    private float _pitch = 58f;
    private float _yaw = 45f;
    private Vector2? _middleDragStart;
    private readonly Vector2[] _groundViewportPolygon = new Vector2[4];

    public override void _Ready()
    {
        Fov = 36f;
        Current = true;
        ProcessPriority = -50;
        GetWindow().FocusExited += () => { _pointerKnown = false; _middleDragStart = null; };
        ApplyTransform();
    }

    public override void _Process(double delta)
    {
        float dt = (float)delta;
        if (Input.IsActionJustPressed("camera_zoom_in")) ZoomIncrement(1f);
        if (Input.IsActionJustPressed("camera_zoom_out")) ZoomIncrement(-1f);
        if (!Mathf.IsEqualApprox(_zoomCells, _targetZoomCells))
        {
            Vector3 before = default;
            bool anchor = _zoomPointer.HasValue && TryProjectToGround(_zoomPointer.Value, out before);
            _zoomCells = Mathf.Lerp(_zoomCells, _targetZoomCells, 1f - Mathf.Exp(-dt / .12f));
            if (Mathf.Abs(_zoomCells - _targetZoomCells) < .001f) _zoomCells = _targetZoomCells;
            ApplyTransform();
            if (anchor && TryProjectToGround(_zoomPointer!.Value, out Vector3 after)) _focus += before - after;
        }
        float yawRad = Mathf.DegToRad(_yaw);
        // Screen-up on the ground points from the camera toward the focus.
        // Godot's camera looks down local -Z, so this is the inverse of the
        // camera offset's horizontal direction.
        Vector3 screenForward = new(-Mathf.Sin(yawRad), 0f, -Mathf.Cos(yawRad));
        Vector3 right = new(Mathf.Cos(yawRad), 0f, -Mathf.Sin(yawRad));
        Vector3 pan = Vector3.Zero;
        if (Input.IsActionPressed("camera_pan_left")) pan -= right;
        if (Input.IsActionPressed("camera_pan_right")) pan += right;
        if (Input.IsActionPressed("camera_pan_up")) pan += screenForward;
        if (Input.IsActionPressed("camera_pan_down")) pan -= screenForward;

        Vector2 mouse = PointerPosition;
        Vector2 size = GetViewport().GetVisibleRect().Size;
        const float edge = 8f;
        if (_pointerKnown && GetWindow().HasFocus() && GetViewport().GuiGetHoveredControl() is null)
        {
        if (mouse.X <= edge) pan -= right; else if (mouse.X >= size.X - edge) pan += right;
        if (mouse.Y <= edge) pan += screenForward; else if (mouse.Y >= size.Y - edge) pan -= screenForward;

        }
        float speed = Mathf.Lerp(18f, 46f, Mathf.InverseLerp(24f, 72f, _zoomCells)) * GodotConversions.WorldUnitsPerBuildCell;
        if (pan.LengthSquared() > 0.0001f) _focus += pan.Normalized() * speed * dt;

        if (Input.IsActionJustPressed("camera_rotate_left")) _yaw = Mathf.PosMod(_yaw - 90f, 360f);
        if (Input.IsActionJustPressed("camera_rotate_right")) _yaw = Mathf.PosMod(_yaw + 90f, 360f);
        if (Input.IsActionJustPressed("camera_reset")) { _yaw = 45f; _pitch = 58f; }

        if (_middleDragStart.HasValue)
        {
            Vector2 now = mouse;
            Vector2 drag = now - _middleDragStart.Value;
            _middleDragStart = now;
            _focus += (-right * drag.X + screenForward * drag.Y) * (0.03f * _zoomCells / 44f);
        }


        _focus.X = Mathf.Clamp(_focus.X, -16f, 336f);
        _focus.Z = Mathf.Clamp(_focus.Z, -16f, 336f);
        ApplyTransform();
    }

    public override void _Input(InputEvent ev)
    {
        if (ev is InputEventMouseButton button && button.ButtonIndex == MouseButton.Middle && !button.Pressed) _middleDragStart = null;
        if (ev is InputEventMouse mouse)
        {
            PointerPosition = mouse.Position;
            Vector2 size = GetViewport().GetVisibleRect().Size;
            _pointerKnown = mouse.Position.X >= 0 && mouse.Position.Y >= 0 && mouse.Position.X < size.X && mouse.Position.Y < size.Y;
        }
        if (ev is InputEventGesture gesture)
        {
            PointerPosition = gesture.Position;
            _pointerKnown = GetViewport().GetVisibleRect().HasPoint(gesture.Position);
            _middleDragStart = null;
            CameraGesture?.Invoke();
        }
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        // GUI gets first refusal. This also guards containers that ignore a
        // gesture themselves (e.g. a panel surrounding a scrollable menu).
        if (GetViewport().GuiGetHoveredControl() is not null) return;
        if (@event is InputEventPanGesture pan)
        {
            float yaw = Mathf.DegToRad(_yaw);
            Vector3 right = new(Mathf.Cos(yaw), 0, -Mathf.Sin(yaw));
            Vector3 forward = new(-Mathf.Sin(yaw), 0, -Mathf.Cos(yaw));
            _focus += (right * pan.Delta.X - forward * pan.Delta.Y) * (.7f * _zoomCells / 44f * PanSensitivity);
            ApplyTransform(); GetViewport().SetInputAsHandled(); return;
        }
        if (@event is InputEventMagnifyGesture magnify)
        {
            if (magnify.Factor > 0 && float.IsFinite(magnify.Factor))
                SetZoomTarget(_targetZoomCells / Mathf.Pow(magnify.Factor, ZoomSensitivity), magnify.Position);
            GetViewport().SetInputAsHandled(); return;
        }
        if (@event is InputEventMouseButton mouse)
        {
            if (mouse.ButtonIndex == MouseButton.Middle)
            {
                if (mouse.Pressed) _middleDragStart = mouse.Position;
                else _middleDragStart = null;
            }
            if (mouse.Pressed && mouse.ButtonIndex is MouseButton.WheelUp or MouseButton.WheelDown)
            {
                float direction = mouse.ButtonIndex == MouseButton.WheelUp ? 1 : -1;
                if (mouse.AltPressed) _pitch = Mathf.Clamp(_pitch + direction * 2f * mouse.Factor, 52f, 64f);
                else SetZoomTarget(_targetZoomCells * Mathf.Exp(-.08f * ZoomSensitivity * direction * mouse.Factor), mouse.Position);
                GetViewport().SetInputAsHandled();
            }
        }
    }

    public void ZoomIncrement(float direction)
    {
        SetZoomTarget(_targetZoomCells * Mathf.Exp(-.08f * ZoomSensitivity * direction), null);
    }

    private void SetZoomTarget(float cells, Vector2? pointer)
    { _targetZoomCells = Mathf.Clamp(cells, 24f, 72f); _zoomPointer = pointer; }

    public void CenterOn(Vector3 world)
    {
        _focus = new Vector3(world.X, 0f, world.Z);
        ApplyTransform();
    }

    public void SetZoomCells(float cells)
    {
        _zoomCells = Mathf.Clamp(cells, 24f, 72f);
        _targetZoomCells = _zoomCells; _zoomPointer = null;
        ApplyTransform();
    }

    public void FrameGroundPointAtViewport(Vector3 world, Vector2 normalizedViewportPosition, float zoomCells)
    {
        _zoomCells = Mathf.Clamp(zoomCells, 24f, 72f);
        _targetZoomCells = _zoomCells; _zoomPointer = null;
        _focus = new Vector3(world.X, 0f, world.Z);
        ApplyTransform();

        Vector2 viewportSize = GetViewport().GetVisibleRect().Size;
        Vector2 desiredScreenPoint = new(
            viewportSize.X * Mathf.Clamp(normalizedViewportPosition.X, 0f, 1f),
            viewportSize.Y * Mathf.Clamp(normalizedViewportPosition.Y, 0f, 1f));
        if (!TryProjectToGround(desiredScreenPoint, out Vector3 groundAtDesiredPoint)) return;

        Vector3 translation = world - groundAtDesiredPoint;
        _focus += new Vector3(translation.X, 0f, translation.Z);
        ApplyTransform();
    }

    public bool TryProjectToGround(Vector2 screen, out Vector3 point)
    {
        Vector3 origin = ProjectRayOrigin(screen);
        Vector3 direction = ProjectRayNormal(screen);
        if (Mathf.Abs(direction.Y) < 0.0001f) { point = default; return false; }
        float t = -origin.Y / direction.Y;
        if (t < 0f) { point = default; return false; }
        point = origin + direction * t;
        return true;
    }

    public IReadOnlyList<Vector2> GetGroundViewportPolygon()
    {
        Vector2 size = GetViewport().GetVisibleRect().Size;
        float scale = GodotConversions.WorldUnitsPerBuildCell;
        for (int i = 0; i < _groundViewportPolygon.Length; i++)
        {
            Vector2 screen = i switch
            {
                0 => Vector2.Zero,
                1 => new Vector2(size.X, 0f),
                2 => size,
                _ => new Vector2(0f, size.Y)
            };
            if (!TryProjectToGround(screen, out Vector3 ground)) ground = _focus;
            _groundViewportPolygon[i] = new Vector2(
                Mathf.Clamp(ground.X / scale, 0f, MapGrid.BuildWidth),
                Mathf.Clamp(ground.Z / scale, 0f, MapGrid.BuildHeight));
        }
        return _groundViewportPolygon;
    }

    private void ApplyTransform()
    {
        Vector2 size = GetViewport()?.GetVisibleRect().Size ?? new Vector2(1920f, 1080f);
        float aspect = size.Y <= 1f ? 16f / 9f : size.X / size.Y;
        float halfWidthWorld = _zoomCells * GodotConversions.WorldUnitsPerBuildCell * 0.5f;
        float halfVerticalFov = Mathf.DegToRad(Fov * 0.5f);
        float distance = halfWidthWorld / Mathf.Max(0.1f, Mathf.Tan(halfVerticalFov) * aspect);
        float yawRad = Mathf.DegToRad(_yaw);
        float pitchRad = Mathf.DegToRad(_pitch);
        Vector3 offsetDirection = new(Mathf.Sin(yawRad) * Mathf.Cos(pitchRad), Mathf.Sin(pitchRad), Mathf.Cos(yawRad) * Mathf.Cos(pitchRad));
        GlobalPosition = _focus + offsetDirection * distance;
        LookAt(_focus, Vector3.Up);
    }
}
