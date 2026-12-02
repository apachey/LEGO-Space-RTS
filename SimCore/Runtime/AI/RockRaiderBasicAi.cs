using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
/// <summary>Bounded T075 opening profile, not a general strategy planner.
/// Stateless policy: tick + player knowledge fully determine commands. Thus a
/// restored snapshot needs no new AI save format or mutable controller state.</summary>
public sealed class RockRaiderBasicAi
{
    public const int DecisionInterval = 10; // 2Hz at authoritative 20Hz
    public const int RetryInterval = 200; // failed/unavailable work cannot spam commands
    public const int MaximumCommandsPerDecision = 8;
    public static readonly ContentId BayType = StableId.FromKey("building.rock_raiders.vehicle_service_bay");
    public static readonly ContentId ArmyType = StableId.FromKey("unit.rock_raiders.loader_dozer");
    public static readonly ContentId HqType = StableId.FromKey("building.rock_raiders.hq");
    public string Status { get; private set; } = "Збір руди";
    public int Decisions { get; private set; }
    public int IssuedCommands { get; private set; }
    public IReadOnlyList<CommandEnvelope> Decide(T075PlayerKnowledge view)
    {
        List<CommandEnvelope> commands = new();
        if (view.Tick % DecisionInterval != 0) return commands;
        Decisions++;
        void Issue(SimCommandType type, EntityId[] entities, FixVec2 position, EntityId target = default, ContentId content = default)
        {
            if (commands.Count >= MaximumCommandsPerDecision) return;
            if (type != SimCommandType.Move && type != SimCommandType.AttackMove && type != SimCommandType.Build)
                position = FixVec2.Zero; // canonical M8 payload shape, including network validation
            uint sequence = checked((uint)(view.Tick / DecisionInterval * MaximumCommandsPerDecision + commands.Count + 1));
            commands.Add(new CommandEnvelope(new SimTick(view.Tick + 1), view.Player, sequence, type, entities, position, targetEntity: target, contentType: content));
        }
        bool retry = view.Tick % RetryInterval == 0;
        T075KnownEntity? builder = null, bay = null;
        List<T075KnownEntity> army = new();
        bool hasHq = false;
        foreach (T075KnownEntity e in view.Own)
        {
            if (e.Type == HqType) hasHq = true;
            if (e.Type == BayType) bay = e;
            if (e.Worker && e.ConstructionTarget == EntityId.None && !builder.HasValue) builder = e;
            if (e.Army) army.Add(e);
        }
        Status = hasHq ? "Збір руди; підготовка виробництва" : "HQ втрачено; дії доступними силами";
        bool assigningBuilder = false;
        FixVec2? pendingBuild = null;
        if (!bay.HasValue && builder.HasValue)
        {
            Status = "Очікую доступний майданчик / кошти: " + view.BuildFailure;
            if (retry && view.BuildPosition.HasValue)
            {
                pendingBuild = view.BuildPosition.Value;
                assigningBuilder = true; Status = "Будую Vehicle Service Bay";
            }
        }
        else if (bay.HasValue && bay.Value.Constructing)
        {
            Status = "Будую Service Bay: " + bay.Value.ConstructionProgress + " / 800 тактів";
            bool assignedAlive = false;
            // Inspect actual owned assignments: the site's primary-builder handle
            // can temporarily name a dead entity. Do not keep adding assistants.
            foreach (T075KnownEntity e in view.Own)
                if (e.Worker && e.ConstructionTarget == bay.Value.Id) assignedAlive = true;
            if (!assignedAlive && retry && builder.HasValue)
            {
                Issue(SimCommandType.AssistConstruction, new[] { builder.Value.Id }, bay.Value.Position, bay.Value.Id);
                assigningBuilder = true;
            }
        }
        else if (bay.HasValue && bay.Value.Completed)
        {
            Status = bay.Value.SpawnBlocked ? "Вихід виробництва заблокований; звільняю його" : "Збираю 3 Loader Dozer: " + army.Count + " готово, " + bay.Value.QueueCount + " у черзі";
            // One request per second; read-only legality preview prevents unaffordable retries.
            if (view.Tick % 20 == 0 && army.Count + bay.Value.QueueCount < 3 && bay.Value.CanProduce)
                Issue(SimCommandType.QueueProduction, Array.Empty<EntityId>(), FixVec2.Zero, bay.Value.Id, ArmyType);
        }
        // Economy module: never overwrite construction, cargo return, or an existing harvest job.
        Dictionary<EntityId, int> assigned = new();
        foreach (T075KnownEntity resource in view.VisibleOre)
        {
            int count = 0;
            foreach (T075KnownEntity worker in view.Own) if (worker.ResourceTarget == resource.Id) count++;
            assigned[resource.Id] = count;
        }
        if (retry)
        foreach (T075KnownEntity worker in view.Own)
        {
            if (!worker.Worker || worker.ReturningCargo || worker.ConstructionTarget != EntityId.None || (assigningBuilder && builder.HasValue && worker.Id == builder.Value.Id)) continue;
            bool resourceValid = false;
            foreach (T075KnownEntity r in view.VisibleOre) if (r.Id == worker.ResourceTarget && r.RemainingResource > 0) resourceValid = true;
            if (resourceValid) continue;
            T075KnownEntity? closest = null; Fix32 distance = Fix32.MaxValue; int load = int.MaxValue;
            foreach (T075KnownEntity r in view.VisibleOre)
            {
                Fix32 d = (r.Position - worker.Position).LengthSquared();
                int candidates = assigned[r.Id];
                if (r.RemainingResource > 0 && (candidates < load || (candidates == load && d < distance)))
                { closest = r; distance = d; load = candidates; }
            }
            if (closest.HasValue)
            { Issue(SimCommandType.Harvest, new[] { worker.Id }, closest.Value.Position, closest.Value.Id); assigned[closest.Value.Id]++; }
            else Status = "Немає видимої доступної руди; очікую розвідку гравцем/військом";
        }
        // Gather orders precede the construction order through the same tick buffer.
        if (pendingBuild.HasValue && builder.HasValue)
            Issue(SimCommandType.Build, new[] { builder.Value.Id }, pendingBuild.Value, content: BayType);
        // Tactical module: common movement/combat owns all individual execution.
        bool assault = army.Count >= 3;
        foreach (T075KnownEntity e in army) if (e.Position.X < Fix32.FromInt(78)) assault = true;
        T075KnownEntity? enemy = null;
        foreach (T075KnownEntity e in view.VisibleEnemies)
            if (!enemy.HasValue || (e.Type == HqType && enemy.Value.Type != HqType)) enemy = e;
        foreach (T075KnownEntity unit in army)
        {
            if (assault && enemy.HasValue)
            {
                Status = "Наступ: атакую виявлену ціль " + enemy.Value.Id.Value;
                if (unit.AttackTarget != enemy.Value.Id) Issue(SimCommandType.Attack, new[] { unit.Id }, enemy.Value.Position, enemy.Value.Id);
            }
            else
            {
                FixVec2 destination = assault ? T075MatchScenario.AttackArea : T075MatchScenario.Assembly;
                if (assault) Status = "Наступ / розвідка стартової області суперника";
                if (unit.AttackTarget == EntityId.None && (!unit.HasMove || !unit.MoveTarget.Equals(destination)) &&
                    (unit.Position - destination).LengthSquared() > Fix32.FromInt(4) && retry)
                    Issue(assault ? SimCommandType.AttackMove : SimCommandType.Move, new[] { unit.Id }, destination);
            }
            if (unit.HasMove && unit.StuckTicks > 100) Status += " | РУХ: затримка симуляції, перевірити шлях";
        }
        foreach (T075KnownEntity worker in view.Own)
            if (worker.Worker && worker.HasMove && worker.StuckTicks > 100)
            { Status += " | ЗБІР/БУДІВНИЦТВО: затримка шляху симуляції"; break; }
        bool availableOre = false;
        foreach (T075KnownEntity resource in view.VisibleOre) if (resource.RemainingResource > 0) availableOre = true;
        if (!availableOre) Status += " | Немає видимої доступної руди";
        IssuedCommands += commands.Count;
        return commands;
    }
}
}
