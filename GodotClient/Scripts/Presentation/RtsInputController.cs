using Godot;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Presentation;

public partial class RtsInputController : Node
{
    private GodotSimBridge? _bridge;
    private SelectionController? _selection;
    private RtsCameraController? _camera;
    private readonly ControlGroups _groups = new();
    private readonly double[] _lastGroupTap = new double[10];
    private readonly List<Node3D> _movePreviewMarkers = new(16);
    private EntityId[] _previewEntities = Array.Empty<EntityId>();
    private static readonly string[] BuildKeys =
    {
        "building.rock_raiders.ore_processing_plant",
        "building.rock_raiders.power_station",
        "building.rock_raiders.vehicle_service_bay",
        "building.rock_raiders.hq"
    };
    private enum TargetMode { None, Move, Attack, Gather, Interact }
    private TargetMode _targetMode;
    public string TargetPrompt => _buildMode ? BuildStatus : _targetMode switch
    { TargetMode.Move => "РУХ: ЛКМ по землі • Esc — скасувати", TargetMode.Attack => "АТАКА: ЛКМ по ворогу або землі • Esc — скасувати",
      TargetMode.Gather => "ЗБІР: ЛКМ по родовищу • Esc — скасувати", TargetMode.Interact => "ВЗАЄМОДІЯ: ЛКМ по об'єкту • Esc — скасувати",
      _ => "M: рух • G: збір • A: атака → ЛКМ • E: взаємодія • B: будувати" };
    public string Feedback { get; private set; } = "";
    public bool FeedbackAccepted { get; private set; } = true;
    public IReadOnlyList<string> BuildingKeys => BuildKeys;
    public bool HasSelectedBuilder => _selection != null && _selection.Selected.Any(id => _bridge!.World.Entities.Builder.Has(id));
    private bool _buildMode;
    private int _buildIndex;
    private byte _buildOrientation;
    private MeshInstance3D? _buildGhost;
    private StandardMaterial3D? _buildGhostMaterial;
    private string _buildStatus = "Off";
    private uint _sequence = 1;
    private readonly Dictionary<uint, uint> _productionRoundRobin = new();
    private DebugFocusKind _pendingDebugFocus;
    private int _pendingDebugTick;

    public ControlGroups Groups => _groups;
    public bool BuildModeActive => _buildMode;
    public string BuildStatus => _buildStatus;
    public string DebugTestStatus { get; private set; } = "No prepared playtest scene.";

    public void Configure(GodotSimBridge bridge, SelectionController selection, RtsCameraController camera)
    {
        _bridge = bridge; _selection = selection; _camera = camera;
        ProcessPriority = 10;
        bridge.CommandQueued += command => { if (command.PlayerSlot == 0) Notify($"{CommandName(command.Type)}: наказ прийнято"); };
        bridge.CommandRejected += (command, reason) => { if (command.PlayerSlot == 0) Notify($"{CommandName(command.Type)}: {RejectionText(reason)}", false); };
    }

    public override void _Process(double delta)
    {
        if (_bridge is null || _selection is null || _camera is null) return;
        ResolvePendingDebugFocus();
        double now = Time.GetTicksMsec() / 1000.0;
        if (_movePreviewMarkers.Count > 0 && PreviewGroupFinished()) ClearMovePreviews();

        if (Input.IsActionJustPressed("build_toggle")) { if (_buildMode) ExitBuildMode(); else EnterBuildMode(); }
        if (_buildMode && Input.IsActionJustPressed("build_cycle")) CycleBuilding();
        if (_buildMode && Input.IsActionJustPressed("build_rotate")) RotateBuilding();
        if (Input.IsActionJustPressed("build_cancel_recent") && Input.IsKeyPressed(Key.Ctrl)) CancelMostRecentSite();
        if (_buildMode) UpdateBuildPreview();

        if (Input.IsActionJustPressed("command_move")) BeginMove();
        if (Input.IsActionJustPressed("command_attack")) BeginAttack();
        if (Input.IsActionJustPressed("command_gather")) BeginGather();
        if (Input.IsActionJustPressed("command_interact")) BeginInteract();
        if (Input.IsActionJustPressed("command_cancel")) CancelAction();
        if (Input.IsActionJustPressed("selection_center") && _selection.Selected.Count > 0 && TryGetCameraPosition(_selection.Selected[0], out FixVec2 focus)) _camera.CenterOn(focus.ToWorld());
        if (Input.IsActionJustPressed("command_stop") && _selection.Selected.Count > 0 && !Input.IsKeyPressed(Key.Ctrl)) { IssueSimple(SimCommandType.Stop); ClearMovePreviews(); }
        if (Input.IsActionJustPressed("command_hold") && _selection.Selected.Count > 0) { IssueSimple(SimCommandType.HoldPosition); ClearMovePreviews(); }
        if (Input.IsActionJustPressed("command_load") && _selection.Selected.Count > 0) IssueLoadSelected();
        if (Input.IsActionJustPressed("command_unload") && _selection.Selected.Count > 0 && _camera.TryProjectToGround(_camera.PointerPosition, out Vector3 unloadPoint)) IssueUnload(unloadPoint);
        if (Input.IsActionJustPressed("command_state_change") && _selection.Selected.Count > 0) IssueSimple(SimCommandType.StateChange);
        if (Input.IsActionJustPressed("debug_open_excavatable"))
            _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.DebugOpenExcavatable, Array.Empty<EntityId>(), FixVec2.Zero, debugFeatureId: DevMapFactory.ExcavatableFeatureId));

        if (_buildMode) return;
        for (int i = 0; i < 10; i++)
        {
            if (!Input.IsActionJustPressed($"group_{i}")) continue;
            if (Input.IsKeyPressed(Key.Ctrl)) _groups.Assign(i, _selection.Selected);
            else if (Input.IsKeyPressed(Key.Shift)) _groups.Add(i, _selection.Selected);
            else if (Input.IsKeyPressed(Key.Alt)) _groups.Remove(i, _selection.Selected);
            else
            {
                IReadOnlyList<EntityId> recalled = _groups.Recall(i, _bridge.World);
                _selection.SetSelection(recalled);
                if (now - _lastGroupTap[i] <= 0.35 && recalled.Count > 0)
                {
                    FixVec2 sum = FixVec2.Zero; int count = 0;
                    for (int e = 0; e < recalled.Count; e++) if (TryGetCameraPosition(recalled[e], out FixVec2 position)) { sum += position; count++; }
                    if (count > 0) _camera.CenterOn((sum / Fix32.FromInt(count)).ToWorld());
                }
                _lastGroupTap[i] = now;
            }
        }
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (_bridge is null || _selection is null || _camera is null) return;
        if (_targetMode != TargetMode.None && @event is InputEventMouseButton targetMouse && targetMouse.Pressed)
        {
            if (targetMouse.ButtonIndex == MouseButton.Right) { _targetMode = TargetMode.None; }
            else if (targetMouse.ButtonIndex == MouseButton.Left)
            {
                TargetMode mode = _targetMode; _targetMode = TargetMode.None;
                EntityId enemy = _selection.FindVisibleEnemyAtScreen(targetMouse.Position);
                if (mode == TargetMode.Gather)
                {
                    EntityId resource = _selection.FindResourceAtScreen(targetMouse.Position);
                    if (resource != EntityId.None) IssueHarvest(resource);
                    else { _targetMode = mode; Notify("Оберіть видиме родовище", false); }
                }
                else if (mode == TargetMode.Interact) IssueContext(targetMouse.Position);
                else if (mode == TargetMode.Attack && enemy != EntityId.None) IssueAttack(enemy);
                else if (_camera.TryProjectToGround(targetMouse.Position, out Vector3 point))
                {
                    if (mode == TargetMode.Move && HasSelectedProduction()) IssueRally(point, _selection.FindResourceAtScreen(targetMouse.Position));
                    else if (mode == TargetMode.Move) IssueMove(point);
                    else IssueAttackMove(point);
                }
            }
            else return;
            GetViewport().SetInputAsHandled(); return;
        }
        if (_buildMode && @event is InputEventMouseButton buildMouse && buildMouse.Pressed)
        {
            if (buildMouse.ButtonIndex == MouseButton.Left) ConfirmBuildPlacement(buildMouse.Position);
            else if (buildMouse.ButtonIndex == MouseButton.Right) ExitBuildMode();
            else return;
            GetViewport().SetInputAsHandled();
            return;
        }
        if (@event is InputEventMouseButton mouse && mouse.Pressed && mouse.ButtonIndex == MouseButton.Right && _selection.Selected.Count > 0)
        {
            IssueContext(mouse.Position);
            GetViewport().SetInputAsHandled();
        }
    }

    private void IssueContext(Vector2 position)
    {
        if (_bridge is null || _selection is null || _camera is null || _selection.Selected.Count == 0) return;
        EntityId enemy = _selection.FindVisibleEnemyAtScreen(position);
        EntityId damagedFriendly = _selection.FindDamagedFriendlyAtScreen(position);
        EntityId friendlyTransport = _selection.FindFriendlyTransportAtScreen(position);
        EntityId constructionSite = _selection.FindConstructionSiteAtScreen(position);
        EntityId resource = _selection.FindResourceAtScreen(position);
        if (enemy != EntityId.None) IssueAttack(enemy);
        else if (damagedFriendly != EntityId.None && HasSelectedRepairer()) IssueRepair(damagedFriendly);
        else if (friendlyTransport != EntityId.None && HasSelectedLoadablePassenger()) IssueLoad(friendlyTransport);
        else if (HasSelectedProduction() && _camera.TryProjectToGround(position, out Vector3 rallyPoint)) IssueRally(rallyPoint, resource);
        else if (constructionSite != EntityId.None && HasSelectedBuilder) IssueAssistConstruction(constructionSite);
        else if (resource != EntityId.None && _selection.Selected.Any(id => _bridge.World.Entities.Worker.Has(id))) IssueHarvest(resource);
        else if (_camera.TryProjectToGround(position, out Vector3 point)) IssueMove(point);
    }

    public bool CanQueueProduction(string unitKey) => ProductionAvailability(unitKey) == NetworkCommandRejection.None;

    public NetworkCommandRejection ProductionAvailability(string unitKey)
    {
        if (_bridge is null || _selection is null || !_bridge.World.Content.TryGetEntity(unitKey, out PrototypeEntityDefinition unit) ||
            !_bridge.World.Content.TryGetProduction(unit.Id, out UnitProductionDefinition definition)) return NetworkCommandRejection.CommandIneligible;
        NetworkCommandRejection reason = NetworkCommandRejection.CommandIneligible;
        foreach (EntityId id in _selection.Selected)
        {
            if (!_bridge.World.Entities.Building.TryGet(id, out Building building) || !definition.CanProduceAt(building.Type)) continue;
            reason = ServerCommandValidator.Validate(_bridge.World, 0, new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence,
                SimCommandType.QueueProduction, Array.Empty<EntityId>(), FixVec2.Zero, targetEntity: id, contentType: unit.Id));
            if (reason == NetworkCommandRejection.None) return reason;
        }
        return reason;
    }

    public void QueueProduction(string unitKey, bool fiveCopies = false)
    {
        if (_bridge is null || _selection is null || !_bridge.World.Content.TryGetEntity(unitKey, out PrototypeEntityDefinition unit) ||
            !ProductionSystem.IsRuntimeEnabledUnit(unit.Id) ||
            !_bridge.World.Content.TryGetProduction(unit.Id, out UnitProductionDefinition definition)) return;
        Dictionary<uint, int> projected = new();
        Dictionary<uint, int> queuedNow = new();
        List<EntityId> candidates = new();
        for (int i = 0; i < _selection.Selected.Count; i++)
        {
            EntityId id = _selection.Selected[i];
            if (!_bridge.World.Entities.Production.TryGet(id, out Production production) || production.Count >= Production.Capacity ||
                !_bridge.World.Entities.Building.TryGet(id, out Building building) || building.State != BuildingState.Completed || !definition.CanProduceAt(building.Type)) continue;
            candidates.Add(id); projected[id.Value] = production.ProjectedTicks; queuedNow[id.Value] = 0;
        }
        candidates.Sort(static (a, b) => a.Value.CompareTo(b.Value));
        int copies = fiveCopies ? 5 : 1;
        for (int copy = 0; copy < copies; copy++)
        {
            EntityId chosen = EntityId.None; int bestTicks = int.MaxValue;
            for (int i = 0; i < candidates.Count; i++)
            {
                EntityId candidate = candidates[i];
                Production production = _bridge.World.Entities.Production.Get(candidate);
                if (production.Count + queuedNow[candidate.Value] >= Production.Capacity) continue;
                int ticks = projected[candidate.Value];
                if (ticks < bestTicks) { bestTicks = ticks; chosen = candidate; }
                else if (ticks == bestTicks && PreferRoundRobin(unit.Id, candidate, chosen)) chosen = candidate;
            }
            if (chosen == EntityId.None) break;
            _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.QueueProduction,
                Array.Empty<EntityId>(), FixVec2.Zero, targetEntity: chosen, contentType: unit.Id));
            projected[chosen.Value] = checked(projected[chosen.Value] + definition.BuildTicks);
            queuedNow[chosen.Value]++;
            _productionRoundRobin[unit.Id.Value] = chosen.Value;
        }
    }

    public void SetSelectedEnergyPriority(EnergyPriority priority)
    {
        if (_bridge is null || _selection is null) return;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.SetEnergyPriority,
            SelectionArray(), FixVec2.Zero, energyPriority: priority));
    }

    public void DebugDrainEnergy()
    {
        if (_bridge is null) return;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.DebugDrainEnergy,
            Array.Empty<EntityId>(), FixVec2.Zero));
    }

    public void DebugPrepareConstructionPlaytest()
    {
        if (_bridge is null) return;
        SimTick execution = _bridge.World.Tick.Next();
        _bridge.Enqueue(new CommandEnvelope(execution, 0, _sequence++, SimCommandType.DebugPrepareConstructionTest,
            Array.Empty<EntityId>(), FixVec2.Zero));
        _pendingDebugFocus = DebugFocusKind.Construction;
        _pendingDebugTick = execution.Value;
        DebugTestStatus = "Preparing construction bar test…";
    }

    public void DebugPrepareDestructionPlaytest()
    {
        if (_bridge is null) return;
        SimTick execution = _bridge.World.Tick.Next();
        _bridge.Enqueue(new CommandEnvelope(execution, 0, _sequence++, SimCommandType.DebugPrepareDestructionTest,
            Array.Empty<EntityId>(), FixVec2.Zero));
        _pendingDebugFocus = DebugFocusKind.Destruction;
        _pendingDebugTick = execution.Value;
        DebugTestStatus = "Preparing T045 arena…";
    }

    public void DebugPrepareRepairPlaytest()
    {
        if (_bridge is null) return;
        SimTick execution = _bridge.World.Tick.Next();
        _bridge.Enqueue(new CommandEnvelope(execution, 0, _sequence++, SimCommandType.DebugPrepareRepairTest,
            Array.Empty<EntityId>(), FixVec2.Zero));
        _pendingDebugFocus = DebugFocusKind.Repair;
        _pendingDebugTick = execution.Value;
        DebugTestStatus = "Preparing T046 repair arena…";
    }

    public void DebugPrepareTransportPlaytest()
    {
        if (_bridge is null) return;
        SimTick execution = _bridge.World.Tick.Next();
        _bridge.Enqueue(new CommandEnvelope(execution, 0, _sequence++, SimCommandType.DebugPrepareTransportTest,
            Array.Empty<EntityId>(), FixVec2.Zero));
        _pendingDebugFocus = DebugFocusKind.Transport;
        _pendingDebugTick = execution.Value;
        DebugTestStatus = "Preparing T047 transport arena…";
    }

    public void DebugDestroyPreparedTransport()
    {
        if (_bridge is null) return;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.DebugDestroyPreparedTransport,
            Array.Empty<EntityId>(), FixVec2.Zero));
        DebugTestStatus = "Destroying prepared Rapid Rider; loaded Crew must emergency-deploy.";
    }

    public void DebugPrepareTransformationPlaytest()
    {
        if (_bridge is null) return;
        SimTick execution = _bridge.World.Tick.Next();
        _bridge.Enqueue(new CommandEnvelope(execution, 0, _sequence++, SimCommandType.DebugPrepareTransformationTest,
            Array.Empty<EntityId>(), FixVec2.Zero));
        _pendingDebugFocus = DebugFocusKind.Transformation;
        _pendingDebugTick = execution.Value;
        DebugTestStatus = "Preparing T048 MX-41 transformation arena…";
    }

    public void StateChangeSelected() => IssueSimple(SimCommandType.StateChange);
    public void StopSelected() => IssueSimple(SimCommandType.Stop);

    public void IssueMinimapGroundCommand(Vector2I cell, bool queued)
    {
        if (_bridge is null || _selection is null || _buildMode || _selection.Selected.Count == 0) return;
        FixVec2 target = MinimapBuildCellCenter(cell);
        if (HasSelectedProduction()) IssueRally(target, EntityId.None);
        else IssueMove(target, queued);
    }

    public static FixVec2 MinimapBuildCellCenter(Vector2I cell) => new(
            Fix32.FromRatio(cell.X * 2 + 1, 2),
            Fix32.FromRatio(cell.Y * 2 + 1, 2));

    public void DebugMoveVisibleEnemies()
    {
        if (_bridge is null) return;
        List<EntityId> enemies = new();
        FixVec2 sum = FixVec2.Zero; FootprintClass largest = FootprintClass.Tiny;
        IReadOnlyList<EntityId> alive = _bridge.World.Entities.Alive;
        for (int i = 0; i < alive.Count; i++)
        {
            EntityId id = alive[i];
            if (!_bridge.World.Entities.Ownership.TryGet(id, out Ownership ownership) || ownership.PlayerSlot != 1 ||
                !_bridge.World.Entities.Transform.TryGet(id, out SimTransform transform) ||
                !_bridge.World.Entities.Navigation.TryGet(id, out NavigationAgent navigation) ||
                !_bridge.World.Entities.Movement.Has(id) ||
                (_bridge.World.Entities.Health.TryGet(id, out Health health) && health.IsDepleted) ||
                !_bridge.World.Fog.IsVisible(0, transform.Position.X.FloorToInt(), transform.Position.Y.FloorToInt())) continue;
            enemies.Add(id); sum += transform.Position;
            if (navigation.Footprint > largest) largest = navigation.Footprint;
        }
        if (enemies.Count == 0) return;
        FixVec2 center = sum / Fix32.FromInt(enemies.Count);
        Fix32 verticalOffset = center.Y < Fix32.FromInt(MapGrid.BuildHeight - 8) ? Fix32.FromInt(6) : Fix32.FromInt(-6);
        FixVec2 desired = new(center.X, center.Y + verticalOffset);
        FixVec2 target = FormationPlanner.ResolvePassableSlot(_bridge.World, desired, largest);
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 1, _sequence++, SimCommandType.Move, enemies.ToArray(), target));
    }

    public void DebugDestroyPreparedCrew() => DebugDestroyPrepared(DebugPlaytestScenario.CrewKey);
    public void DebugDestroyPreparedChrome() => DebugDestroyPrepared(DebugPlaytestScenario.ChromeCrusherKey);
    public void DebugDestroyPreparedBuilding() => DebugDestroyPrepared(DebugPlaytestScenario.DestructionBuildingKey);

    private void DebugDestroyPrepared(string contentKey)
    {
        if (_bridge is null) return;
        ContentId content = StableId.FromKey(contentKey);
        EntityId target = EntityId.None;
        IReadOnlyList<EntityId> alive = _bridge.World.Entities.Alive;
        for (int i = 0; i < alive.Count; i++)
        {
            EntityId id = alive[i];
            if (!_bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) || owner.PlayerSlot == 0 ||
                !_bridge.World.Entities.Selectable.TryGet(id, out Selectable selectable) || selectable.ContentType != content ||
                !_bridge.World.Entities.Health.TryGet(id, out Health health) || health.IsDepleted ||
                !_bridge.World.Entities.Transform.TryGet(id, out SimTransform transform) ||
                !_bridge.World.Fog.IsVisible(0, transform.Position.X.FloorToInt(), transform.Position.Y.FloorToInt())) continue;
            target = id;
        }
        if (target == EntityId.None)
        {
            DebugTestStatus = $"No prepared {contentKey} target — press Prepare T045 arena.";
            return;
        }
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.DebugDestroyVisibleEnemy,
            Array.Empty<EntityId>(), FixVec2.Zero, targetEntity: target));
        DebugTestStatus = $"Destroying prepared {contentKey}.";
    }

    private void ResolvePendingDebugFocus()
    {
        if (_bridge is null || _selection is null || _camera is null || _pendingDebugFocus == DebugFocusKind.None ||
            _bridge.World.Tick.Value < _pendingDebugTick) return;
        if (_pendingDebugFocus == DebugFocusKind.Construction)
        {
            EntityId site = EntityId.None;
            IReadOnlyList<EntityId> alive = _bridge.World.Entities.Alive;
            for (int i = 0; i < alive.Count; i++)
            {
                EntityId id = alive[i];
                if (_bridge.World.Entities.ConstructionSite.Has(id) &&
                    _bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) && owner.PlayerSlot == 0) site = id;
            }
            if (site != EntityId.None && _bridge.World.Entities.Transform.TryGet(site, out SimTransform transform))
            {
                _selection.SetSelection(new[] { site });
                _camera.CenterOn(transform.Position.ToWorld());
                DebugTestStatus = "READY: construction site selected; resources supplied; health bar must stay hidden.";
                _pendingDebugFocus = DebugFocusKind.None;
            }
            return;
        }

        if (_pendingDebugFocus == DebugFocusKind.Repair)
        {
            EntityId hover = EntityId.None; ContentId hoverType = StableId.FromKey(DebugPlaytestScenario.HoverScoutKey);
            IReadOnlyList<EntityId> repairEntities = _bridge.World.Entities.Alive;
            for (int i = 0; i < repairEntities.Count; i++)
            {
                EntityId id = repairEntities[i];
                if (_bridge.World.Entities.Selectable.TryGet(id, out Selectable selectable) && selectable.ContentType == hoverType &&
                    _bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) && owner.PlayerSlot == 0 &&
                    _bridge.World.Entities.Health.TryGet(id, out Health health) && health.Current < health.Maximum) { hover = id; break; }
            }
            EntityId crew = FindClosestOwnedContent(StableId.FromKey(DebugPlaytestScenario.CrewKey), hover);
            if (hover != EntityId.None && crew != EntityId.None && _bridge.World.Entities.Transform.TryGet(hover, out SimTransform hoverTransform))
            {
                _selection.SetSelection(new[] { crew }); _camera.CenterOn(hoverTransform.Position.ToWorld());
                DebugTestStatus = "READY: Crew selected; RMB the damaged Hover Scout to repair it; resources supplied.";
                _pendingDebugFocus = DebugFocusKind.None;
            }
            return;
        }

        if (_pendingDebugFocus == DebugFocusKind.Transport)
        {
            EntityId rider = EntityId.None; List<EntityId> crews = new();
            IReadOnlyList<EntityId> transportEntities = _bridge.World.Entities.Alive;
            for (int i = 0; i < transportEntities.Count; i++)
            {
                EntityId id = transportEntities[i];
                if (!_bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) || owner.PlayerSlot != 0) continue;
                if (_bridge.World.Entities.Transport.Has(id) && _bridge.World.Entities.Transform.TryGet(id, out SimTransform riderTransform) &&
                    FixVec2.Distance(riderTransform.Position, DebugPlaytestScenario.TransportArenaCenter) <= Fix32.FromInt(20)) rider = id;
                if (_bridge.World.Entities.Passenger.TryGet(id, out Passenger passenger) && passenger.State == PassengerState.Grounded &&
                    _bridge.World.Entities.Transform.TryGet(id, out SimTransform crewTransform) &&
                    FixVec2.Distance(crewTransform.Position, DebugPlaytestScenario.TransportArenaCenter) <= Fix32.FromInt(20)) crews.Add(id);
            }
            crews.Sort(static (a, b) => a.Value.CompareTo(b.Value));
            if (rider != EntityId.None && crews.Count >= 4 && _bridge.World.Entities.Transform.TryGet(rider, out SimTransform focusTransform))
            {
                _selection.SetSelection(crews.Take(4)); _camera.CenterOn(focusTransform.Position.ToWorld());
                DebugTestStatus = "READY: four Crew selected; RMB Rapid Rider to load. Then select Rider, point at ground and press U. Re-prepare/load and use Kill loaded Rider for emergency deployment.";
                _pendingDebugFocus = DebugFocusKind.None;
            }
            return;
        }

        if (_pendingDebugFocus == DebugFocusKind.Transformation)
        {
            ContentId mx41Type = StableId.FromKey(DebugPlaytestScenario.Mx41Key);
            IReadOnlyList<EntityId> transformEntities = _bridge.World.Entities.Alive;
            for (int i = 0; i < transformEntities.Count; i++)
            {
                EntityId id = transformEntities[i];
                if (!_bridge.World.Entities.Selectable.TryGet(id, out Selectable selectable) || selectable.ContentType != mx41Type ||
                    !_bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) || owner.PlayerSlot != 0 ||
                    !_bridge.World.Entities.Transformation.Has(id) || !_bridge.World.Entities.Transform.TryGet(id, out SimTransform transform)) continue;
                _selection.SetSelection(new[] { id }); _camera.CenterOn(transform.Position.ToWorld());
                DebugTestStatus = "READY: MX-41 selected in Ground mode. Press Q to transform; S before 40% cancels.";
                _pendingDebugFocus = DebugFocusKind.None;
                return;
            }
            return;
        }

        EntityId building = EntityId.None;
        ContentId buildingType = StableId.FromKey(DebugPlaytestScenario.DestructionBuildingKey);
        IReadOnlyList<EntityId> entities = _bridge.World.Entities.Alive;
        for (int i = 0; i < entities.Count; i++)
        {
            EntityId id = entities[i];
            if (_bridge.World.Entities.Selectable.TryGet(id, out Selectable selectable) && selectable.ContentType == buildingType &&
                _bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) && owner.PlayerSlot != 0 &&
                _bridge.World.Entities.Building.Has(id)) building = id;
        }
        EntityId chrome = FindClosestOwnedContent(StableId.FromKey(DebugPlaytestScenario.ChromeCrusherKey), building);
        if (building != EntityId.None && chrome != EntityId.None && _bridge.World.Entities.Transform.TryGet(building, out SimTransform buildingTransform))
        {
            _selection.SetSelection(new[] { chrome });
            _camera.CenterOn(buildingTransform.Position.ToWorld());
            DebugTestStatus = "READY: your Chrome selected; damaged Crew/Chrome and enemy building are in frame.";
            _pendingDebugFocus = DebugFocusKind.None;
        }
    }

    private EntityId FindClosestOwnedContent(ContentId content, EntityId reference)
    {
        if (_bridge is null) return EntityId.None;
        FixVec2 referencePosition = reference != EntityId.None && _bridge.World.Entities.Transform.TryGet(reference, out SimTransform transform)
            ? transform.Position : FixVec2.Zero;
        EntityId best = EntityId.None;
        Fix32 bestDistance = Fix32.MaxValue;
        IReadOnlyList<EntityId> alive = _bridge.World.Entities.Alive;
        for (int i = 0; i < alive.Count; i++)
        {
            EntityId id = alive[i];
            if (!_bridge.World.Entities.Selectable.TryGet(id, out Selectable selectable) || selectable.ContentType != content ||
                !_bridge.World.Entities.Ownership.TryGet(id, out Ownership owner) || owner.PlayerSlot != 0 ||
                !_bridge.World.Entities.Transform.TryGet(id, out SimTransform candidateTransform)) continue;
            Fix32 distance = FixVec2.Distance(referencePosition, candidateTransform.Position);
            if (best == EntityId.None || distance < bestDistance) { best = id; bestDistance = distance; }
        }
        return best;
    }

    private bool PreferRoundRobin(ContentId unitType, EntityId candidate, EntityId current)
    {
        if (current == EntityId.None) return true;
        if (!_productionRoundRobin.TryGetValue(unitType.Value, out uint last)) return candidate.Value < current.Value;
        bool candidateAfter = candidate.Value > last, currentAfter = current.Value > last;
        return candidateAfter != currentAfter ? candidateAfter : candidate.Value < current.Value;
    }

    private enum DebugFocusKind : byte { None = 0, Construction = 1, Destruction = 2, Repair = 3, Transport = 4, Transformation = 5 }

    private bool TryGetCameraPosition(EntityId id, out FixVec2 position)
    {
        if (_bridge is not null && _bridge.World.Entities.Transform.TryGet(id, out SimTransform transform)) { position = transform.Position; return true; }
        if (_bridge is not null && _bridge.World.Entities.Passenger.TryGet(id, out Passenger passenger) && passenger.Transport != EntityId.None &&
            _bridge.World.Entities.Transform.TryGet(passenger.Transport, out SimTransform carrierTransform)) { position = carrierTransform.Position; return true; }
        position = default; return false;
    }

    private bool HasSelectedLoadablePassenger()
    {
        if (_bridge is null || _selection is null) return false;
        for (int i = 0; i < _selection.Selected.Count; i++)
            if (_bridge.World.Entities.Passenger.TryGet(_selection.Selected[i], out Passenger passenger) && passenger.State == PassengerState.Grounded) return true;
        return false;
    }

    private void IssueLoad(EntityId transport)
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> passengers = new();
        for (int i = 0; i < _selection.Selected.Count; i++)
            if (_bridge.World.Entities.Passenger.TryGet(_selection.Selected[i], out Passenger passenger) && passenger.State == PassengerState.Grounded)
                passengers.Add(_selection.Selected[i]);
        if (passengers.Count == 0) return;
        CommandModifiers modifiers = Input.IsKeyPressed(Key.Shift) ? CommandModifiers.Queue : CommandModifiers.None;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Load,
            passengers.ToArray(), FixVec2.Zero, modifiers, transport));
        if (modifiers == CommandModifiers.None) ClearMovePreviews();
    }

    private void IssueLoadSelected()
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> transports = new(); List<EntityId> passengers = new();
        for (int i = 0; i < _selection.Selected.Count; i++)
        {
            EntityId id = _selection.Selected[i];
            if (_bridge.World.Entities.Transport.Has(id)) transports.Add(id);
            else if (_bridge.World.Entities.Passenger.TryGet(id, out Passenger passenger) && passenger.State == PassengerState.Grounded) passengers.Add(id);
        }
        transports.Sort(static (a, b) => a.Value.CompareTo(b.Value)); passengers.Sort(static (a, b) => a.Value.CompareTo(b.Value));
        Dictionary<uint, int> available = new(); Dictionary<uint, List<EntityId>> assigned = new();
        for (int i = 0; i < transports.Count; i++)
        {
            Transport transport = _bridge.World.Entities.Transport.Get(transports[i]);
            available[transports[i].Value] = transport.CapacityPoints - transport.OccupiedPoints;
            assigned[transports[i].Value] = new List<EntityId>();
        }
        for (int p = 0; p < passengers.Count; p++)
        {
            Passenger passenger = _bridge.World.Entities.Passenger.Get(passengers[p]);
            if (!TryGetCameraPosition(passengers[p], out FixVec2 passengerPosition)) continue;
            EntityId best = EntityId.None; Fix32 bestDistance = Fix32.MaxValue;
            for (int i = 0; i < transports.Count; i++)
            {
                EntityId candidate = transports[i];
                if (available[candidate.Value] < passenger.SizePoints || !TryGetCameraPosition(candidate, out FixVec2 carrierPosition)) continue;
                Fix32 distance = FixVec2.Distance(passengerPosition, carrierPosition);
                if (best == EntityId.None || distance < bestDistance || (distance == bestDistance && candidate.Value < best.Value))
                { best = candidate; bestDistance = distance; }
            }
            if (best == EntityId.None) continue;
            assigned[best.Value].Add(passengers[p]); available[best.Value] -= passenger.SizePoints;
        }
        for (int i = 0; i < transports.Count; i++)
        {
            List<EntityId> load = assigned[transports[i].Value];
            if (load.Count > 0)
                _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Load,
                    load.ToArray(), FixVec2.Zero, targetEntity: transports[i]));
        }
    }

    private void IssueUnload(Vector3 worldPoint)
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> transports = new();
        for (int i = 0; i < _selection.Selected.Count; i++)
            if (_bridge.World.Entities.Transport.TryGet(_selection.Selected[i], out Transport transport) && transport.PassengerCount > 0)
                transports.Add(_selection.Selected[i]);
        if (transports.Count == 0) return;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Unload,
            transports.ToArray(), worldPoint.ToFixedBuild()));
        ClearMovePreviews();
    }

    private bool HasSelectedProduction()
    {
        if (_bridge is null || _selection is null) return false;
        for (int i = 0; i < _selection.Selected.Count; i++) if (_bridge.World.Entities.Production.Has(_selection.Selected[i])) return true;
        return false;
    }

    private void IssueRally(Vector3 worldPoint, EntityId resource)
        => IssueRally(worldPoint.ToFixedBuild(), resource);

    private void IssueRally(FixVec2 groundTarget, EntityId resource)
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> facilities = new();
        for (int i = 0; i < _selection.Selected.Count; i++) if (_bridge.World.Entities.Production.Has(_selection.Selected[i])) facilities.Add(_selection.Selected[i]);
        if (facilities.Count == 0) return;
        FixVec2 target = resource != EntityId.None && _bridge.World.Entities.Transform.TryGet(resource, out SimTransform resourceTransform)
            ? resourceTransform.Position : groundTarget;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.SetRallyPoint,
            facilities.ToArray(), target, targetEntity: resource));
        ClearMovePreviews();
    }

    private void IssueAssistConstruction(EntityId site)
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> builders = new(_selection.Selected.Count);
        for (int i = 0; i < _selection.Selected.Count; i++)
        {
            EntityId id = _selection.Selected[i];
            if (_bridge.World.Entities.Builder.Has(id)) builders.Add(id);
        }
        if (builders.Count == 0) return;
        CommandModifiers modifiers = Input.IsKeyPressed(Key.Shift) ? CommandModifiers.Queue : CommandModifiers.None;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.AssistConstruction,
            builders.ToArray(), FixVec2.Zero, modifiers, site));
        if (modifiers == CommandModifiers.None) ClearMovePreviews();
    }

    private void IssueHarvest(EntityId resource)
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> workers = new(_selection.Selected.Count);
        for (int i = 0; i < _selection.Selected.Count; i++)
        {
            EntityId id = _selection.Selected[i];
            if (_bridge.World.Entities.Worker.Has(id)) workers.Add(id);
        }
        if (workers.Count == 0) return;
        CommandModifiers modifiers = Input.IsKeyPressed(Key.Shift) ? CommandModifiers.Queue : CommandModifiers.None;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Harvest, workers.ToArray(), FixVec2.Zero, modifiers, resource));
        if (modifiers == CommandModifiers.None) ClearMovePreviews();
    }

    private void IssueAttack(EntityId target)
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> attackers = new(_selection.Selected.Count);
        for (int i = 0; i < _selection.Selected.Count; i++)
        {
            EntityId id = _selection.Selected[i];
            if (TargetingSystem.IsLegalTarget(_bridge.World, id, target, requireVisible: true)) attackers.Add(id);
        }
        if (attackers.Count == 0) { Notify("Вибрані юніти не можуть атакувати цю ціль", false); return; }
        CommandModifiers modifiers = Input.IsKeyPressed(Key.Shift) ? CommandModifiers.Queue : CommandModifiers.None;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Attack,
            attackers.ToArray(), FixVec2.Zero, modifiers, target));
        if (modifiers == CommandModifiers.None) ClearMovePreviews();
    }

    private bool HasSelectedRepairer()
    {
        if (_bridge is null || _selection is null) return false;
        for (int i = 0; i < _selection.Selected.Count; i++) if (_bridge.World.Entities.Builder.Has(_selection.Selected[i])) return true;
        return false;
    }

    private void IssueRepair(EntityId target)
    {
        if (_bridge is null || _selection is null) return;
        List<EntityId> repairers = new();
        for (int i = 0; i < _selection.Selected.Count; i++)
        {
            EntityId id = _selection.Selected[i];
            if (id != target && _bridge.World.Entities.Builder.Has(id)) repairers.Add(id);
        }
        if (repairers.Count == 0) return;
        CommandModifiers modifiers = Input.IsKeyPressed(Key.Shift) ? CommandModifiers.Queue : CommandModifiers.None;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Repair,
            repairers.ToArray(), FixVec2.Zero, modifiers, target));
        if (modifiers == CommandModifiers.None) ClearMovePreviews();
    }

    private void IssueMove(Vector3 world) => IssueMove(world.ToFixedBuild(), Input.IsKeyPressed(Key.Shift));

    private void IssueMove(FixVec2 target, bool queued)
    {
        if (_bridge is null || _selection is null) return;
        if (target.X < Fix32.Zero || target.Y < Fix32.Zero || target.X >= Fix32.FromInt(MapGrid.BuildWidth) || target.Y >= Fix32.FromInt(MapGrid.BuildHeight)) return;
        EntityId[] ids = SelectionArray();
        FootprintClass largest = FootprintClass.Tiny; bool hasGround = false;
        for (int i = 0; i < ids.Length; i++)
            if (_bridge.World.Entities.Navigation.TryGet(ids[i], out NavigationAgent nav) && nav.Layer != MovementLayer.TrueAir)
            { hasGround = true; if (nav.Footprint > largest) largest = nav.Footprint; }
        if (hasGround && !_bridge.World.Pathfinder.IsPassable(MapGrid.BuildToNav(target), largest)) { Notify("Рух неможливий: місце заблоковане", false); return; }
        CommandModifiers modifiers = queued ? CommandModifiers.Queue : CommandModifiers.None;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Move, ids, target, modifiers));

        if (!queued)
        {
            ClearMovePreviews();
            _previewEntities = ids;
        }
        else if (_movePreviewMarkers.Count == 0)
        {
            // Queueing onto a pre-existing order that predates the visual preview still gets a clear first marker.
            _previewEntities = ids;
        }
        AddMovePreview(target, queued);
    }

    private EntityId[] SelectionArray()
    {
        if (_selection is null) return Array.Empty<EntityId>();
        EntityId[] ids = new EntityId[_selection.Selected.Count];
        for (int i = 0; i < ids.Length; i++) ids[i] = _selection.Selected[i];
        return ids;
    }

    private void IssueSimple(SimCommandType type) => _bridge!.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, type, SelectionArray(), FixVec2.Zero));

    public void BeginMove() { ExitBuildMode(); _selection?.CancelDrag(); _targetMode = TargetMode.Move; }
    public void BeginAttack() { ExitBuildMode(); _selection?.CancelDrag(); _targetMode = TargetMode.Attack; }
    public void BeginGather() { ExitBuildMode(); _selection?.CancelDrag(); _targetMode = TargetMode.Gather; }
    public void BeginInteract() { ExitBuildMode(); _selection?.CancelDrag(); _targetMode = TargetMode.Interact; }
    public void BeginBuild(string? key = null)
    {
        EnterBuildMode();
        if (key != null) { int index = Array.IndexOf(BuildKeys, key); if (index >= 0) _buildIndex = index; }
    }
    public void CancelAction()
    {
        if (_buildMode) ExitBuildMode();
        else if (_targetMode != TargetMode.None) _targetMode = TargetMode.None;
        else _selection?.SetSelection(Array.Empty<EntityId>());
        _selection?.CancelDrag();
    }
    public void SuspendInput() { ExitBuildMode(); _targetMode = TargetMode.None; _selection?.CancelDrag(); }
    public void HoldSelected() => IssueSimple(SimCommandType.HoldPosition);
    public void Notify(string text, bool accepted = true) { Feedback = text; FeedbackAccepted = accepted; }
    public static string RejectionText(NetworkCommandRejection reason) => reason switch
    {
        NetworkCommandRejection.None => "Доступно",
        NetworkCommandRejection.InsufficientResources => "Недостатньо руди або кристалів",
        NetworkCommandRejection.InsufficientEnergyOrCharge => "Недостатньо енергії",
        NetworkCommandRejection.TechnologyLocked => "Потрібні споруда або дослідження",
        NetworkCommandRejection.InvalidPlacement => "Недопустиме місце будівництва",
        NetworkCommandRejection.TargetNotVisible => "Ціль прихована туманом",
        NetworkCommandRejection.EntityNotOwned => "Це не ваш юніт",
        NetworkCommandRejection.StateBlocked => "Черга заповнена або споруда недоступна",
        NetworkCommandRejection.DebugCommandForbidden => "Команда розробника вимкнена в матчі",
        _ => "Команда недоступна для вибраних юнітів / цілі"
    };
    private static string CommandName(SimCommandType type) => type switch
    { SimCommandType.Move => "Рух", SimCommandType.Attack => "Атака", SimCommandType.AttackMove => "Рух з атакою",
      SimCommandType.Harvest => "Збір руди", SimCommandType.Build => "Будівництво", SimCommandType.QueueProduction => "Виробництво", _ => type.ToString() };
    private void IssueAttackMove(Vector3 point)
    {
        if (_bridge == null || _selection == null || _selection.Selected.Count == 0) return;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.AttackMove, SelectionArray(), point.ToFixedBuild()));
    }

    private void EnterBuildMode()
    {
        _targetMode = TargetMode.None; _selection?.CancelDrag();
        _buildMode = true; _buildIndex = 0; _buildOrientation = 0; ClearMovePreviews();
        if (_buildGhost is null)
        {
            _buildGhostMaterial = new StandardMaterial3D
            {
                AlbedoColor = new Color(0.18f, 0.92f, 0.55f, 0.55f),
                Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
                ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
                NoDepthTest = true
            };
            BoxMesh mesh = new() { Size = Vector3.One, Material = _buildGhostMaterial };
            _buildGhost = new MeshInstance3D { Name = "ConstructionGhost", Mesh = mesh };
            AddChild(_buildGhost);
        }
        _buildGhost.Visible = true;
    }

    private void ExitBuildMode()
    {
        _buildMode = false; _buildStatus = "Off";
        if (_buildGhost is not null) _buildGhost.Visible = false;
    }

    private void CycleBuilding()
    {
        _buildIndex = (_buildIndex + 1) % BuildKeys.Length;
        _buildOrientation = 0;
    }

    private void RotateBuilding()
    {
        if (_bridge is null || !_bridge.World.Content.TryGetBuilding(BuildKeys[_buildIndex], out BuildingDefinition definition) || !definition.Rotatable) return;
        _buildOrientation = (byte)((_buildOrientation + 1) & 3);
    }

    private void UpdateBuildPreview()
    {
        if (_bridge is null || _camera is null || _buildGhost is null || _buildGhostMaterial is null ||
            !_bridge.World.Content.TryGetBuilding(BuildKeys[_buildIndex], out BuildingDefinition definition) ||
            !_camera.TryProjectToGround(_camera.PointerPosition, out Vector3 point))
        {
            if (_buildGhost is not null) _buildGhost.Visible = false;
            return;
        }
        GetBuildAnchor(point, definition, out short anchorX, out short anchorY);
        byte width = definition.RotatedWidth(_buildOrientation), height = definition.RotatedHeight(_buildOrientation);
        FixVec2 center = new(Fix32.FromRatio(anchorX * 2 + width, 2), Fix32.FromRatio(anchorY * 2 + height, 2));
        _buildGhost.Visible = true;
        _buildGhost.GlobalPosition = center.ToWorld(0.22f);
        _buildGhost.Scale = new Vector3(width * GodotConversions.WorldUnitsPerBuildCell, 0.35f, height * GodotConversions.WorldUnitsPerBuildCell);
        PlacementValidation validation = ConstructionPlacement.Validate(_bridge.World, 0, SelectionArray(), definition.Id, anchorX, anchorY, _buildOrientation);
        NetworkCommandRejection rejection = ValidateBuildCommand(definition.Id, anchorX, anchorY);
        bool valid = validation.IsValid && rejection == NetworkCommandRejection.None;
        _buildGhostMaterial.AlbedoColor = valid ? new Color(0.18f, 0.92f, 0.55f, 0.55f) : new Color(1f, 0.20f, 0.12f, 0.58f);
        string reason = rejection == NetworkCommandRejection.TargetNotVisible ? RejectionText(rejection) : !validation.IsValid ? PlacementFailureText(validation.Failure) : rejection != NetworkCommandRejection.None ? RejectionText(rejection) : PlacementFailureText(PlacementFailure.None);
        _buildStatus = $"{DisplayName(definition.StableKey)} — {definition.OreCost} Ore + {definition.EnergyCost} Energy / {reason}";
    }

    private void ConfirmBuildPlacement(Vector2 mousePosition)
    {
        if (_bridge is null || _camera is null || !_bridge.World.Content.TryGetBuilding(BuildKeys[_buildIndex], out BuildingDefinition definition) ||
            !_camera.TryProjectToGround(mousePosition, out Vector3 point)) return;
        GetBuildAnchor(point, definition, out short anchorX, out short anchorY);
        EntityId[] builders = SelectionArray();
        if (ValidateBuildCommand(definition.Id, anchorX, anchorY) == NetworkCommandRejection.TargetNotVisible)
        { Notify(RejectionText(NetworkCommandRejection.TargetNotVisible), false); return; }
        PlacementValidation validation = ConstructionPlacement.Validate(_bridge.World, 0, builders, definition.Id, anchorX, anchorY, _buildOrientation);
        if (!validation.IsValid) { _buildStatus = $"{DisplayName(definition.StableKey)} — {PlacementFailureText(validation.Failure)}"; Notify(_buildStatus, false); return; }
        NetworkCommandRejection rejection = ValidateBuildCommand(definition.Id, anchorX, anchorY);
        if (rejection != NetworkCommandRejection.None) { Notify(RejectionText(rejection), false); return; }
        CommandModifiers modifiers = Input.IsKeyPressed(Key.Shift) ? CommandModifiers.Queue : CommandModifiers.None;
        _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.Build, builders,
            FixVec2.FromInts(anchorX, anchorY), modifiers, contentType: definition.Id, orientation: _buildOrientation));
        if (!Input.IsKeyPressed(Key.Shift)) ExitBuildMode();
    }

    private NetworkCommandRejection ValidateBuildCommand(ContentId type, short x, short y)
        => ServerCommandValidator.Validate(_bridge!.World, 0, new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence,
            SimCommandType.Build, SelectionArray(), FixVec2.FromInts(x,y), contentType:type, orientation:_buildOrientation));

    private void CancelMostRecentSite()
    {
        if (_bridge is null) return;
        IReadOnlyList<EntityId> alive = _bridge.World.Entities.Alive;
        for (int i = alive.Count - 1; i >= 0; i--)
        {
            EntityId id = alive[i];
            if (!_bridge.World.Entities.ConstructionSite.TryGet(id, out ConstructionSite site) || site.ProgressTicks != 0 ||
                !_bridge.World.Entities.Ownership.TryGet(id, out Ownership ownership) || ownership.PlayerSlot != 0) continue;
            _bridge.Enqueue(new CommandEnvelope(_bridge.World.Tick.Next(), 0, _sequence++, SimCommandType.CancelConstruction, Array.Empty<EntityId>(), FixVec2.Zero, targetEntity: id));
            return;
        }
    }

    private void GetBuildAnchor(Vector3 point, BuildingDefinition definition, out short anchorX, out short anchorY)
    {
        Vector2 build = point.ToBuildXZ();
        int width = definition.RotatedWidth(_buildOrientation), height = definition.RotatedHeight(_buildOrientation);
        anchorX = checked((short)(Mathf.FloorToInt(build.X) - width / 2));
        anchorY = checked((short)(Mathf.FloorToInt(build.Y) - height / 2));
    }

    private static string DisplayName(string key) => key switch
    {
        "building.rock_raiders.hq" => "Rock Raiders HQ",
        "building.rock_raiders.ore_processing_plant" => "Ore Processing Plant",
        "building.rock_raiders.power_station" => "Power Station",
        "building.rock_raiders.vehicle_service_bay" => "Vehicle Service Bay",
        _ => key
    };

    private static string PlacementFailureText(PlacementFailure failure) => failure switch
    {
        PlacementFailure.None => "Вільно — ЛКМ розмістити",
        PlacementFailure.CommandUnavailable => "Споруда недоступна",
        PlacementFailure.NoEligibleBuilder => "Виберіть Crew-будівельника",
        PlacementFailure.MissingPrerequisite => "Потрібен готовий HQ",
        PlacementFailure.OutsideMap => "Поза картою",
        PlacementFailure.FootprintOccupied => "Ділянка зайнята",
        PlacementFailure.ResourceAccessBlocked => "Блокує доступ до руди",
        PlacementFailure.NonBuildableTerrain => "Тут не можна будувати",
        PlacementFailure.TerrainFeature => "Перешкода на ділянці",
        PlacementFailure.NoLegalProductionExit => "No legal production exit",
        PlacementFailure.InsufficientOre => "Insufficient processed Ore",
        PlacementFailure.NoEnergyDomain => "No connected Energy Domain",
        PlacementFailure.InsufficientEnergy => "Insufficient Energy reserve",
        _ => "Invalid placement"
    };

    private void AddMovePreview(FixVec2 target, bool queued)
    {
        Node3D marker = CreateMoveMarker(queued);
        AddChild(marker);
        marker.GlobalPosition = target.ToWorld(0.09f);
        _movePreviewMarkers.Add(marker);
        SceneTreeTimer lifetime = GetTree().CreateTimer(queued ? 0.9 : 0.65);
        lifetime.Timeout += () => RemoveMovePreview(marker);
    }

    private void RemoveMovePreview(Node3D marker)
    {
        _movePreviewMarkers.Remove(marker);
        if (GodotObject.IsInstanceValid(marker)) marker.QueueFree();
        if (_movePreviewMarkers.Count == 0) _previewEntities = Array.Empty<EntityId>();
    }

    private void ClearMovePreviews()
    {
        for (int i = 0; i < _movePreviewMarkers.Count; i++) _movePreviewMarkers[i].QueueFree();
        _movePreviewMarkers.Clear();
        _previewEntities = Array.Empty<EntityId>();
    }

    private bool PreviewGroupFinished()
    {
        if (_bridge is null || _previewEntities.Length == 0) return true;
        for (int i = 0; i < _previewEntities.Length; i++)
        {
            EntityId id = _previewEntities[i];
            if (!_bridge.World.Entities.Exists(id)) continue;
            if (_bridge.World.Entities.Navigation.TryGet(id, out NavigationAgent nav) && nav.HasTarget) return false;
            if (_bridge.World.GetQueue(id).Count > 0) return false;
        }
        return true;
    }

    private static Node3D CreateMoveMarker(bool queued)
    {
        Node3D root = new() { Name = "MoveOrderPreview" };
        TorusMesh mesh = new() { InnerRadius = 0.38f, OuterRadius = 0.52f, Rings = 12, RingSegments = 24 };
        StandardMaterial3D material = new()
        {
            AlbedoColor = queued ? new Color(0.35f, 0.68f, 0.92f, 0.62f) : new Color(0.45f, 0.82f, 0.68f, 0.58f),
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            NoDepthTest = true
        };
        mesh.Material = material;
        root.AddChild(new MeshInstance3D { Name = "DestinationRing", Mesh = mesh });
        return root;
    }
}
