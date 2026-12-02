using System;

namespace LegoSpaceRTS.SimCore
{
/// <summary>Small internal RR mirror match. Only initial setup writes state;
/// every subsequent bot action is a normal player command.</summary>
public static class T075MatchScenario
{
    public const string MapKey = "map.dev.t075_basic_ai";
    public static readonly FixVec2 HumanStart = FixVec2.FromInts(57, 78);
    public static readonly FixVec2 BotStart = FixVec2.FromInts(105, 78);
    public static readonly FixVec2 Assembly = FixVec2.FromInts(83, 92);
    // Public authored attack/search destination, not a hidden entity handle.
    public static readonly FixVec2 AttackArea = FixVec2.FromInts(61, 85);

    public static SimulationWorld Create(PrototypeContentCatalog? content = null)
    {
        PrototypeContentCatalog catalog = content ?? PrototypeContentFactory.CreateM2Catalog();
        MapGrid map = new(MapKey);
        // Keep the existing 160-cell map format; the playable interior is 64x48.
        map.SetFlagsRect(new IntRect(0, 0, 320, 320), MapCellFlags.Impassable | MapCellFlags.GroundOccluder, MapCellFlags.Buildable);
        map.SetFlagsRect(new IntRect(96, 112, 128, 96), MapCellFlags.Ground | MapCellFlags.Buildable, MapCellFlags.Impassable | MapCellFlags.GroundOccluder);
        const string crewKey = "unit.rock_raiders.crew";
        if (!catalog.TryGetEntity(crewKey, out PrototypeEntityDefinition crew) ||
            !catalog.TryGetMovement(crew.MovementProfileKey, out PrototypeMovementProfile movement))
            throw new InvalidOperationException("Canonical Crew missing.");
        InitialEntitySpawn[] workers = new InitialEntitySpawn[12];
        for (byte player = 0; player < 2; player++)
        for (int i = 0; i < 6; i++)
        {
            int[] botX = { 90, 90, 98, 100, 98, 100 };
            int[] botY = { 81, 92, 84, 75, 88, 88 };
            int x = player == 0 ? 162 - botX[i] : botX[i];
            workers[player * 6 + i] = new InitialEntitySpawn(player, crewKey, FixVec2.FromInts(x, botY[i]),
                crew.Footprint, movement.Layer, crew.SelectableKind, crew.VisionRadius);
        }
        MapDefinition definition = new(map,
            new[] { new MapStart(0, HumanStart), new MapStart(1, BotStart) }, workers, Array.Empty<VisionTestRegion>(),
            new[] {
                new InitialResourceNodeSpawn("resource.ore.standard", FixVec2.FromInts(64, 73)),
                new InitialResourceNodeSpawn("resource.ore.standard", FixVec2.FromInts(56, 91)),
                new InitialResourceNodeSpawn("resource.ore.standard", FixVec2.FromInts(98, 73)),
                new InitialResourceNodeSpawn("resource.ore.standard", FixVec2.FromInts(106, 91)) },
            new[] {
                new InitialResourceReceiverSpawn(0, "building.rock_raiders.hq", HumanStart),
                new InitialResourceReceiverSpawn(1, "building.rock_raiders.hq", BotStart) });
        return ScenarioFactory.CreateCanonicalOpening(definition, catalog);
    }
}
}
