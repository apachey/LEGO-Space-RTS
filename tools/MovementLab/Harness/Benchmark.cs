using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.Json;
using LegoSpaceRTS.SimCore;

static class LabBenchmark
{
    public static void Run(string output)
    {
        List<object> results=new();
        foreach(string name in new[]{"six","harvest","representative24"})
        {
            // Untimed complete warmup for all three. Then rotate mode order.
            for(int round=-1;round<3;round++)for(int index=0;index<3;index++)
            {
                MovementLabMode mode=(MovementLabMode)((index+Math.Max(0,round))%3);MovementLabConfig.Mode=mode;
                string dir=Path.Combine(output,mode.ToString(),name);
                ReplayLog tape=ReplayLog.Deserialize(File.ReadAllBytes(Path.Combine(dir,"run.replay")));
                SimulationRunner runner=tape.CreateRunner();List<long> times=new();
                long allocated=GC.GetAllocatedBytesForCurrentThread();
                while(runner.World.Tick.Value<tape.FinalTick)
                {
                    long start=Stopwatch.GetTimestamp();runner.StepOneTick();times.Add(Stopwatch.GetTimestamp()-start);
                }
                allocated=GC.GetAllocatedBytesForCurrentThread()-allocated;
                if(StateHasher.Hash(runner.World)!=tape.ExpectedFinalHash)throw new InvalidOperationException("Benchmark changed state: "+name+"/"+mode);
                if(round<0)continue;
                times.Sort();double factor=1000.0/Stopwatch.Frequency;
                results.Add(new{name,mode=mode.ToString(),round,meanMs=times.Average()*factor,p95Ms=times[(int)(times.Count*.95)]*factor,maxMs=times[^1]*factor,allocatedBytes=allocated,hashMatches=true});
            }
        }
        File.WriteAllText(Path.Combine(Path.GetDirectoryName(output)!,"benchmark.json"),JsonSerializer.Serialize(new{platform=RuntimeInformation.OSDescription,architecture=RuntimeInformation.ProcessArchitecture.ToString(),runtime=RuntimeInformation.FrameworkDescription,
            note="One complete warmup, three timed runs, rotating mode order; no metric callbacks, file IO or renderer inside measured tick. Same-machine diagnostic, not cross-platform acceptance.",results},new JsonSerializerOptions{WriteIndented=true}));
        Console.WriteLine("27 warmed comparative timing runs; all final hashes match measured traces.");
    }
}
