using LegoSpaceRTS.SimCore;
using NUnit.Framework;

[SetUpFixture]
public sealed class LabMode
{
    [OneTimeSetUp]
    public void ReportMode() => TestContext.Progress.WriteLine("ISOLATED MOVEMENT LAB MODE: "+MovementLabConfig.Mode+"; original test source/deadlines unchanged");
}
