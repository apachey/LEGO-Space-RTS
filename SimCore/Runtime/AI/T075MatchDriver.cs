using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
/// <summary>Local-match command adapter and inspectable evidence. Diagnostic
/// observations may inspect both sides; none feeds back into the bot policy.</summary>
public sealed class T075MatchDriver
{
    public RockRaiderBasicAi Bot { get; } = new();
    public ReplayLog Replay { get; }
    public EntityId HumanHq { get; }
    public EntityId BotHq { get; }
    public List<string> Events { get; } = new();
    public List<ReplayHashCheckpoint> LiveHashes { get; } = new();
    public int HarvestTick { get; private set; } = -1;
    public int BuildTick { get; private set; } = -1;
    public int ProductionTick { get; private set; } = -1;
    public int ArmyTick { get; private set; } = -1;
    public int DamageTick { get; private set; } = -1;
    public int VictoryTick { get; private set; } = -1;
    public int DefeatTick { get; private set; } = -1;
    public int RejectedCommands { get; private set; }
    public NetworkCommandRejection LastRejection { get; private set; }
    public bool Complete => VictoryTick >= 0 || DefeatTick >= 0;
    public T075MatchDriver(SimulationWorld world)
    {
        Replay = new ReplayLog(SnapshotSerializer.Serialize(world)) { GameplayContentHash = world.Content.ContentHash,
            MapHash = NetworkMatchManifest.ComputeMapHash(world.Map) };
        foreach (EntityId id in world.Entities.Alive)
            if (world.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.HqType)
            {
                if (world.Entities.Ownership.Get(id).PlayerSlot == 0) HumanHq = id; else BotHq = id;
            }
    }
    public void BeforeTick(SimulationWorld world, Action<CommandEnvelope>? submit = null)
    {
        if (Complete || world.Tick.Value % RockRaiderBasicAi.DecisionInterval != 0) return;
        foreach (CommandEnvelope command in Bot.Decide(T075PlayerKnowledge.Capture(world, 1)))
        {
            LastRejection = ServerCommandValidator.Validate(world, 1, command);
            if (LastRejection != NetworkCommandRejection.None)
            { RejectedCommands++; Events.Add(world.Tick.Value + ": AI command unavailable: " + command.Type + " / " + LastRejection); continue; }
            if (submit != null) submit(command);
            else { world.Commands.Enqueue(command); RecordCommand(command); }
        }
    }
    public void RecordCommand(CommandEnvelope command) => Replay.Commands.Add(command);
    public void AfterTick(SimulationWorld world)
    {
        int tick = world.Tick.Value;
        void Event(string name) => Events.Add(tick + ": " + name);
        int army = 0;
        foreach (EntityId id in world.Entities.Alive)
        {
            if (!world.Entities.Ownership.TryGet(id, out Ownership o) || o.PlayerSlot != 1) continue;
            if (HarvestTick < 0 && world.Entities.ResourceCarrier.TryGet(id, out ResourceCarrier carrier) && carrier.Amount > 0)
            { HarvestTick = tick; Event("Ore extracted through HarvestSystem"); }
            if (BuildTick < 0 && world.Entities.Building.TryGet(id, out Building b) && b.Type == RockRaiderBasicAi.BayType && b.State == BuildingState.Completed)
            { BuildTick = tick; Event("Service Bay completed with canonical cost/timing"); }
            if (world.Entities.Selectable.TryGet(id, out Selectable s) && s.ContentType == RockRaiderBasicAi.ArmyType && !world.Entities.Destruction.Has(id)) army++;
        }
        if (army > 0 && ProductionTick < 0) { ProductionTick = tick; Event("First paid Loader Dozer spawned"); }
        if (army >= 3 && ArmyTick < 0) { ArmyTick = tick; Event("Three-unit offensive group ready"); }
        if (world.Entities.Health.TryGet(HumanHq, out Health health))
        {
            if (health.Current < health.Maximum && DamageTick < 0) { DamageTick = tick; Event("Player HQ damaged by actual combat"); }
            if (health.IsDepleted && VictoryTick < 0) { VictoryTick = tick; Event("AI objective destroyed"); }
        }
        else if (VictoryTick < 0) { VictoryTick = tick; Event("AI objective removed by destruction system"); }
        if ((!world.Entities.Health.TryGet(BotHq, out Health botHealth) || botHealth.IsDepleted) && DefeatTick < 0)
        { DefeatTick = tick; Event("Player destroyed AI HQ"); }
        // StateHasher includes pending future commands. Ordinary ReplayLog playback
        // preloads its entire command tape, unlike live one-tick input. Keep live
        // boundary evidence separate; the replay's final hash is directly comparable.
        if (tick % 200 == 0) LiveHashes.Add(new ReplayHashCheckpoint(world.Tick, StateHasher.Hash(world)));
    }
    public byte[] FinishReplay(SimulationWorld world)
    {
        Replay.FinalTick = world.Tick.Value; Replay.ExpectedFinalHash = StateHasher.Hash(world);
        return Replay.Serialize();
    }
}
}
