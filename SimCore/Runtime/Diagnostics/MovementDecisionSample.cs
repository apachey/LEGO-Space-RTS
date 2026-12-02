namespace LegoSpaceRTS.SimCore
{
public readonly struct MovementDecisionSample
{
    public readonly string Stage;
    public readonly EntityId Entity, Other;
    public readonly int CandidateIndex;
    public readonly FixVec2 Step;
    public readonly long Score;
    public MovementDecisionSample(string stage, EntityId entity, EntityId other, int candidateIndex, FixVec2 step, long score)
    { Stage = stage; Entity = entity; Other = other; CandidateIndex = candidateIndex; Step = step; Score = score; }
}
}
