namespace LegoSpaceRTS.SimCore
{
/// <summary>Director-authorized T075 correction: a structure is visible when an
/// occupied footprint cell is visible. Occlusion and fog cells are unchanged.</summary>
public static class EntityVisibility
{
    public static bool IsVisible(SimulationWorld world, byte player, EntityId entity)
    {
        if (world.Entities.Building.TryGet(entity, out Building building) &&
            world.Content.TryGetBuilding(building.Type, out BuildingDefinition definition))
        {
            for (byte y = 0; y < building.FootprintHeight; y++)
            for (byte x = 0; x < building.FootprintWidth; x++)
                if (definition.Occupies(x, y, building.Orientation) && CellVisible(world, player, building.AnchorX + x, building.AnchorY + y)) return true;
            return false;
        }
        return world.Entities.Transform.TryGet(entity, out SimTransform transform) &&
            CellVisible(world, player, transform.Position.X.FloorToInt(), transform.Position.Y.FloorToInt());
    }
    private static bool CellVisible(SimulationWorld world, byte player, int x, int y)
        => (uint)x < FogState.Width && (uint)y < FogState.Height && world.Fog.IsVisible(player, x, y);
}
}
