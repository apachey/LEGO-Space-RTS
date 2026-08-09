using System;
using System.Collections.Generic;

namespace LegoSpaceRTS.SimCore
{
public static class ScenarioFactory
{
    public static SimulationWorld CreateFirstControllable(int count = 18)
        => CreateFirstControllable(DevMapFactory.CreateDefinition(), PrototypeContentFactory.CreateM2Catalog(), count);

    public static SimulationWorld CreateFirstControllable(MapDefinition definition, PrototypeContentCatalog content, int count = 18)
    {
        if (definition == null) throw new ArgumentNullException(nameof(definition));
        if (content == null) throw new ArgumentNullException(nameof(content));
        SimulationWorld world = new(definition.Grid, 2);
        int player0Remaining = count;
        int player1Remaining = Math.Min(8, count);
        for (int i = 0; i < definition.InitialEntities.Length; i++)
        {
            InitialEntitySpawn spawn = definition.InitialEntities[i];
            if (spawn.PlayerSlot == 0 && player0Remaining <= 0) continue;
            if (spawn.PlayerSlot == 1 && player1Remaining <= 0) continue;
            SpawnAuthored(world, spawn, content);
            if (spawn.PlayerSlot == 0) player0Remaining--; else if (spawn.PlayerSlot == 1) player1Remaining--;
        }
        world.Spatial.Rebuild(world.Entities);
        new VisionSystem().Step(world);
        return world;
    }

    public static SimulationWorld CreateStress60()
    {
        SimulationWorld world = new(DevMapFactory.Create(), 2);
        PrototypeContentCatalog content = PrototypeContentFactory.CreateM2Catalog();
        SpawnGrid(world, content, 0, 12, 52, 100, 3, new[] { FootprintClass.Large, FootprintClass.Huge });
        SpawnGrid(world, content, 0, 12, 100, 100, 3, new[] { FootprintClass.Large, FootprintClass.Huge });
        SpawnGrid(world, content, 0, 18, 52, 62, 6, new[] { FootprintClass.Tiny, FootprintClass.Small, FootprintClass.Medium });
        SpawnGrid(world, content, 0, 18, 88, 62, 6, new[] { FootprintClass.Tiny, FootprintClass.Small, FootprintClass.Medium });
        world.Spatial.Rebuild(world.Entities); new VisionSystem().Step(world);
        EntityId[] ids = OwnedIds(world, 0);
        EntityId[] heavyWest = Slice(ids, 0, 12); EntityId[] heavyEast = Slice(ids, 12, 12);
        EntityId[] lightWest = Slice(ids, 24, 18); EntityId[] lightEast = Slice(ids, 42, 18);
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1), 0, 1, SimCommandType.Move, heavyWest, FixVec2.FromInts(90, 106)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1), 0, 2, SimCommandType.Move, heavyEast, FixVec2.FromInts(70, 106)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1), 0, 3, SimCommandType.Move, lightWest, FixVec2.FromInts(90, 68)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1), 0, 4, SimCommandType.Move, lightEast, FixVec2.FromInts(70, 68)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(901), 0, 5, SimCommandType.Move, lightWest, FixVec2.FromInts(96, 100)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(901), 0, 6, SimCommandType.Move, lightEast, FixVec2.FromInts(64, 100)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1701), 0, 7, SimCommandType.Move, lightWest, FixVec2.FromInts(96, 124)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1701), 0, 8, SimCommandType.Move, lightEast, FixVec2.FromInts(64, 124)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(1800), 0, 9, SimCommandType.DebugOpenExcavatable, Array.Empty<EntityId>(), FixVec2.Zero, debugFeatureId: DevMapFactory.ExcavatableFeatureId));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(2201), 0, 10, SimCommandType.Move, lightWest, FixVec2.FromInts(70, 134)));
        world.Commands.Enqueue(new CommandEnvelope(new SimTick(2201), 0, 11, SimCommandType.Move, lightEast, FixVec2.FromInts(90, 134)));
        return world;
    }

    private static EntityId[] Slice(EntityId[] source, int start, int count)
    {
        EntityId[] result = new EntityId[count]; Array.Copy(source, start, result, 0, count); return result;
    }

    public static ReplayLog CreateGoldenReplay()
    {
        SimulationWorld initial = CreateFirstControllable(12); ReplayLog replay = new(SnapshotSerializer.Serialize(initial)); EntityId[] ids = OwnedIds(initial, 0);
        replay.Commands.Add(new CommandEnvelope(new SimTick(1), 0, 1, SimCommandType.Move, ids, FixVec2.FromInts(132, 30)));
        replay.Commands.Add(new CommandEnvelope(new SimTick(450), 0, 2, SimCommandType.Move, ids, FixVec2.FromInts(132, 68), CommandModifiers.Queue));
        replay.Commands.Add(new CommandEnvelope(new SimTick(900), 0, 3, SimCommandType.Move, ids, FixVec2.FromInts(24, 105)));
        replay.Commands.Add(new CommandEnvelope(new SimTick(1400), 0, 4, SimCommandType.DebugOpenExcavatable, Array.Empty<EntityId>(), FixVec2.Zero, debugFeatureId: DevMapFactory.ExcavatableFeatureId));
        replay.Commands.Add(new CommandEnvelope(new SimTick(1401), 0, 5, SimCommandType.Move, ids, FixVec2.FromInts(132, 135)));
        replay.Commands.Add(new CommandEnvelope(new SimTick(2300), 0, 6, SimCommandType.Stop, new[] { ids[0], ids[1] }, FixVec2.Zero));
        replay.Commands.Add(new CommandEnvelope(new SimTick(2400), 0, 7, SimCommandType.HoldPosition, new[] { ids[2], ids[3] }, FixVec2.Zero));
        return replay;
    }

    public static EntityId[] OwnedIds(SimulationWorld world, byte player)
    {
        List<EntityId> ids = new(); IReadOnlyList<EntityId> alive = world.Entities.Alive;
        for (int i = 0; i < alive.Count; i++) if (world.Entities.Ownership.TryGet(alive[i], out Ownership o) && o.PlayerSlot == player) ids.Add(alive[i]);
        return ids.ToArray();
    }

    private static void SpawnAuthored(SimulationWorld world, InitialEntitySpawn spawn, PrototypeContentCatalog content)
    {
        if(!content.TryGetEntity(spawn.ContentKey,out PrototypeEntityDefinition definition)) throw new InvalidOperationException($"Missing prototype content {spawn.ContentKey}.");
        if(!content.TryGetMovement(definition.MovementProfileKey,out PrototypeMovementProfile profile)) throw new InvalidOperationException($"Missing movement profile {definition.MovementProfileKey}.");
        if(definition.Footprint!=spawn.Footprint||definition.SelectableKind!=spawn.SelectableKind||definition.VisionRadius!=spawn.VisionRadius||profile.Layer!=spawn.Layer) throw new InvalidOperationException($"Authored spawn {spawn.ContentKey} disagrees with compiled content.");
        EntityId id = world.Entities.Create();
        Movement movement = CreateMovement(profile, spawn.Position);
        world.Entities.Ownership.Set(id, new Ownership { PlayerSlot = spawn.PlayerSlot });
        world.Entities.Transform.Set(id, new SimTransform { Position = spawn.Position, Orientation = Angle16.Zero });
        world.Entities.Movement.Set(id, movement);
        world.Entities.Navigation.Set(id, new NavigationAgent { Footprint = spawn.Footprint, Layer = spawn.Layer, Target = spawn.Position, PathTopologyVersion = world.Map.TopologyVersion });
        world.Entities.Selectable.Set(id, new Selectable { IsSelectable = true, ContentType = StableId.FromKey(spawn.ContentKey), Kind = spawn.SelectableKind });
        world.Entities.Vision.Set(id, new Vision { RadiusBuildCells = spawn.VisionRadius, LastFogX = -1, LastFogY = -1 });
        world.GetQueue(id);
    }

    private static Movement CreateMovement(PrototypeMovementProfile profile, FixVec2 position)
    {
        return new Movement
        {
            MaxSpeed=profile.MaxSpeed, Acceleration=profile.Acceleration, Deceleration=profile.Deceleration, TurnRatePerTick=profile.TurnRatePerTick, ReversePolicy=profile.ReversePolicy,
            CurrentSpeed=Fix32.Zero, CurrentVelocity=FixVec2.Zero, DesiredMovement=FixVec2.Zero, PathIndex=0, State=MovementState.Idle, StuckTicks=0, CompressionTicks=0, LastPosition=position
        };
    }

    private static void SpawnGrid(SimulationWorld world, PrototypeContentCatalog content, byte player, int count, int originX, int originY, int columns, FootprintClass[] footprints)
    {
        const int SpacingBuildCells = 4;
        for (int i = 0; i < count; i++)
        {
            int x = originX + (i % columns) * SpacingBuildCells; int y = originY + (i / columns) * SpacingBuildCells;
            FootprintClass fp = footprints[i % footprints.Length]; EntityId id = world.Entities.Create(); FixVec2 pos = FixVec2.FromInts(x, y);
            string contentKey = fp switch
            {
                FootprintClass.Tiny => "unit.rock_raiders.crew",
                FootprintClass.Small => "unit.rock_raiders.hover_scout",
                FootprintClass.Medium => "unit.rock_raiders.loader_dozer",
                FootprintClass.Large => "unit.rock_raiders.chrome_crusher",
                FootprintClass.Huge => "prototype.nav.huge",
                _ => "prototype.nav.huge"
            };
            if(!content.TryGetEntity(contentKey,out PrototypeEntityDefinition definition)||!content.TryGetMovement(definition.MovementProfileKey,out PrototypeMovementProfile profile)) throw new InvalidOperationException($"Stress content missing {contentKey}.");
            world.Entities.Ownership.Set(id, new Ownership { PlayerSlot = player });
            world.Entities.Transform.Set(id, new SimTransform { Position = pos, Orientation = Angle16.Zero });
            world.Entities.Movement.Set(id, CreateMovement(profile, pos));
            world.Entities.Navigation.Set(id, new NavigationAgent { Footprint = definition.Footprint, Layer = profile.Layer, Target = pos, PathTopologyVersion = world.Map.TopologyVersion });
            world.Entities.Selectable.Set(id, new Selectable { IsSelectable = true, ContentType = definition.Id, Kind = definition.SelectableKind });
            world.Entities.Vision.Set(id, new Vision { RadiusBuildCells = definition.VisionRadius, LastFogX = -1, LastFogY = -1 });
            world.GetQueue(id);
        }
    }
}
}
