using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
public readonly struct T075KnownEntity
{
    public readonly EntityId Id;
    public readonly ContentId Type;
    public readonly FixVec2 Position;
    public readonly bool Worker, Army, Completed, HasMove, Constructing, ReturningCargo;
    public readonly EntityId ResourceTarget, ConstructionTarget, AttackTarget, AssignedBuilder;
    public readonly FixVec2 MoveTarget;
    public readonly int QueueCount, ConstructionProgress, RemainingResource, StuckTicks;
    public readonly bool CanProduce, SpawnBlocked;
    internal T075KnownEntity(SimulationWorld w, EntityId id, bool own)
    {
        Id = id; Type = w.Entities.Selectable.Get(id).ContentType; Position = w.Entities.Transform.Get(id).Position;
        Worker = own && w.Entities.Worker.Has(id); Army = own && Type == RockRaiderBasicAi.ArmyType;
        w.Entities.Building.TryGet(id, out Building b); Completed = own && b.State == BuildingState.Completed;
        w.Entities.Navigation.TryGet(id, out NavigationAgent nav); HasMove = own && nav.HasTarget; MoveTarget = own ? nav.Target : default;
        w.Entities.Worker.TryGet(id, out Worker worker); ResourceTarget = own ? worker.ResourceTarget : default;
        ReturningCargo = own && (worker.TaskState == WorkerTaskState.ReturningToReceiver || worker.TaskState == WorkerTaskState.AwaitingDelivery);
        w.Entities.Builder.TryGet(id, out Builder builder); ConstructionTarget = own ? builder.ConstructionTarget : default;
        w.Entities.Targeting.TryGet(id, out Targeting targeting); AttackTarget = own ? targeting.CurrentTarget : default;
        w.Entities.ConstructionSite.TryGet(id, out ConstructionSite site); Constructing = own && w.Entities.ConstructionSite.Has(id);
        AssignedBuilder = own ? site.AssignedBuilder : default; ConstructionProgress = own ? site.ProgressTicks : 0;
        w.Entities.Production.TryGet(id, out Production production); QueueCount = own ? production.Count : 0;
        SpawnBlocked = own && production.SpawnBlocked;
        w.Entities.ResourceNode.TryGet(id, out ResourceNode resource); RemainingResource = resource.Remaining;
        w.Entities.Movement.TryGet(id, out Movement movement); StuckTicks = own ? movement.StuckTicks : 0;
        CanProduce = own && T075PlayerKnowledge.CanQueue(w, id);
    }
}

/// <summary>Read boundary: decision code receives copied own state and currently
/// visible entities only. Never exposes SimulationWorld or hidden enemy handles.
/// Public scenario geography is supplied identically to the human match briefing.</summary>
public sealed class T075PlayerKnowledge
{
    public readonly int Tick, Ore;
    public readonly byte Player;
    public readonly T075KnownEntity[] Own, VisibleEnemies, VisibleOre;
    public readonly FixVec2? BuildPosition;
    public readonly PlacementFailure BuildFailure;
    public readonly int PlacementChecks;
    private T075PlayerKnowledge(SimulationWorld w, byte player, T075KnownEntity[] own,
        T075KnownEntity[] enemies, T075KnownEntity[] resources, FixVec2? buildPosition, PlacementFailure failure, int checks)
    {
        Tick = w.Tick.Value; Player = player; Ore = w.GetProcessedResourceTotal(player, ResourceType.Ore);
        Own = own; VisibleEnemies = enemies; VisibleOre = resources;
        BuildPosition = buildPosition; BuildFailure = failure; PlacementChecks = checks;
    }

    public static T075PlayerKnowledge Capture(SimulationWorld w, byte player)
    {
        List<T075KnownEntity> own = new(), enemies = new(), resources = new();
        foreach (EntityId id in w.Entities.Alive)
        {
            if (!w.Entities.Transform.TryGet(id, out SimTransform tr) || !w.Entities.Selectable.Has(id) ||
                w.Entities.Destruction.Has(id) || (w.Entities.Health.TryGet(id, out Health health) && health.IsDepleted)) continue;
            bool owned = w.Entities.Ownership.TryGet(id, out Ownership owner) && owner.PlayerSlot == player;
            // No hidden record is copied, including dead/depleted hidden resources.
            if (owned) own.Add(new T075KnownEntity(w, id, true));
            else if (EntityVisibility.IsVisible(w, player, id))
            {
                if (w.Entities.ResourceNode.TryGet(id, out ResourceNode node) && node.Type == ResourceType.Ore)
                    resources.Add(new T075KnownEntity(w, id, false));
                else if (w.Entities.Ownership.Has(id)) enemies.Add(new T075KnownEntity(w, id, false));
            }
        }
        EntityId builder = EntityId.None;
        bool hasBay = false;
        foreach (T075KnownEntity e in own)
        {
            if (e.Worker && e.ConstructionTarget == EntityId.None && builder == EntityId.None) builder = e.Id;
            if (e.Type == RockRaiderBasicAi.BayType) hasBay = true;
        }
        FixVec2? position = null; PlacementFailure failure = PlacementFailure.NoEligibleBuilder; int checks = 0;
        if (!hasBay && builder != EntityId.None)
        {
            // Six authored site choices, no search graph or hidden-state placement oracle.
            short[,] sites = { {88,83}, {88,90}, {90,66}, {99,91}, {90,59}, {100,60} };
            for (int i = 0; i < sites.GetLength(0); i++)
            {
                short x = sites[i,0], y = sites[i,1]; bool visible = true;
                // Includes the whole 8x6 mask AND 3-cell exit apron.
                for (int yy = y; yy < y + 9 && visible; yy++)
                for (int xx = x; xx < x + 8; xx++)
                    if (!Visible(w, player, xx, yy)) { visible = false; break; }
                if (!visible) continue;
                checks++;
                PlacementValidation validation = ConstructionPlacement.Validate(w, player, new[] { builder }, RockRaiderBasicAi.BayType, x, y, 0);
                failure = validation.Failure;
                if (validation.IsValid) { position = FixVec2.FromInts(x, y); break; }
            }
        }
        return new T075PlayerKnowledge(w, player, own.ToArray(), enemies.ToArray(), resources.ToArray(), position, failure, checks);
    }

    private static bool Visible(SimulationWorld w, byte player, int x, int y)
        => (uint)x < FogState.Width && (uint)y < FogState.Height && w.Fog.IsVisible(player, x, y);

    internal static bool CanQueue(SimulationWorld w, EntityId facility)
    {
        if (!w.Entities.Production.TryGet(facility, out Production p) || p.Count >= Production.Capacity ||
            !w.Entities.Building.TryGet(facility, out Building b) || b.State != BuildingState.Completed ||
            !w.Entities.Ownership.TryGet(facility, out Ownership owner) ||
            !w.Content.TryGetProduction(RockRaiderBasicAi.ArmyType, out UnitProductionDefinition d) ||
            !d.CanProduceAt(b.Type) || !ActionPrerequisites.AreMet(w, owner.PlayerSlot, d.PrerequisiteGroups) ||
            !OperationsCapacitySystem.CanReserve(w, owner.PlayerSlot, d.OperationsCapacity) ||
            !EnergyDomainSystem.TryResolveForEntity(w, facility, owner.PlayerSlot, out EntityId energy) ||
            !EnergyDomainSystem.CanSpend(w, energy, d.EnergyCost)) return false;
        EntityId component = WorksiteGraphSystem.TryGetComponentForEntity(w, facility, out EntityId c) ? c : EntityId.None;
        return ProductionSystem.TryFindFundingBank(w, owner.PlayerSlot, component, ResourceType.Ore, d.OreCost, facility, out _) &&
            ProductionSystem.TryFindFundingBank(w, owner.PlayerSlot, component, ResourceType.Crystal, d.CrystalCost, facility, out _);
    }
}
}
