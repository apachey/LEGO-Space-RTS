using System;

namespace LegoSpaceRTS.SimCore
{
/// <summary>Explicit TEST ONLY opening. Never called by a normal match or production.</summary>
public static class T075MovementPlaygroundScenario
{
    public const string MapKey = "map.dev.t075_movement_playground";
    public static readonly FixVec2 Focus = FixVec2.FromInts(78, 82);
    public static SimulationWorld Create(PrototypeContentCatalog? content = null)
    {
        PrototypeContentCatalog catalog = content ?? PrototypeContentFactory.CreateM2Catalog();
        MapGrid map = new(MapKey);
        map.SetFlagsRect(new IntRect(0, 0, 320, 320), MapCellFlags.Impassable | MapCellFlags.GroundOccluder, MapCellFlags.Buildable);
        map.SetFlagsRect(new IntRect(96, 112, 128, 96), MapCellFlags.Ground | MapCellFlags.Buildable, MapCellFlags.Impassable | MapCellFlags.GroundOccluder);
        // Authored obstacles, with a 12-cell central passage and a separate narrow Crew lane.
        map.SetFlagsRect(new IntRect(154, 116, 8, 20), MapCellFlags.Impassable | MapCellFlags.GroundOccluder, MapCellFlags.Buildable);
        map.SetFlagsRect(new IntRect(154, 160, 8, 14), MapCellFlags.Impassable | MapCellFlags.GroundOccluder, MapCellFlags.Buildable);
        map.SetFlagsRect(new IntRect(176, 184, 4, 20), MapCellFlags.Impassable | MapCellFlags.GroundOccluder, MapCellFlags.Buildable);
        map.SetFlagsRect(new IntRect(188, 184, 4, 20), MapCellFlags.Impassable | MapCellFlags.GroundOccluder, MapCellFlags.Buildable);
        InitialEntitySpawn Spawn(string key, int x, int y)
        {
            if (!catalog.TryGetEntity(key, out PrototypeEntityDefinition unit) || !catalog.TryGetMovement(unit.MovementProfileKey, out PrototypeMovementProfile movement))
                throw new InvalidOperationException("Canonical playground unit missing: " + key);
            return new InitialEntitySpawn(0, key, FixVec2.FromInts(x, y), unit.Footprint, movement.Layer, unit.SelectableKind, unit.VisionRadius);
        }
        InitialEntitySpawn[] units = new InitialEntitySpawn[9];
        for (int i = 0; i < 6; i++) units[i] = Spawn("unit.rock_raiders.crew", 68 + i % 3 * 2, 82 + i / 3 * 2);
        for (int i = 0; i < 3; i++) units[6 + i] = Spawn("unit.rock_raiders.loader_dozer", 85, 77 + i * 4);
        MapDefinition definition = new(map,
            new[] { new MapStart(0, T075MatchScenario.HumanStart), new MapStart(1, FixVec2.FromInts(96, 82)) },
            units, Array.Empty<VisionTestRegion>(),
            new[] { new InitialResourceNodeSpawn("resource.ore.standard", FixVec2.FromInts(64, 73)) },
            new[] { new InitialResourceReceiverSpawn(0, "building.rock_raiders.hq", T075MatchScenario.HumanStart),
                new InitialResourceReceiverSpawn(1, "building.rock_raiders.hq", FixVec2.FromInts(96, 82)) });
        return ScenarioFactory.CreateFirstControllable(definition, catalog, 9);
    }
}
}
