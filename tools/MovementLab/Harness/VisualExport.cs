using System.Text.Json;
using LegoSpaceRTS.SimCore;

// Replays existing measured runs. This adds presentation evidence only, never
// changes the measured inputs, algorithm, metrics or ordinary game projects.
static class VisualExport
{
    public static void Run(string output)
    {
        foreach(MovementLabMode mode in Enum.GetValues<MovementLabMode>())
        foreach(string dir in Directory.GetDirectories(Path.Combine(output,mode.ToString())).Order())
        {
            if(!File.Exists(Path.Combine(dir,"run.replay")))continue;
            if(File.Exists(Path.Combine(dir,"visual.json")))continue;
            MovementLabConfig.Mode=mode;
            ReplayLog log=ReplayLog.Deserialize(File.ReadAllBytes(Path.Combine(dir,"run.replay")));
            SimulationRunner runner=log.CreateRunner();SimulationWorld w=runner.World;
            object map=Fixtures.MapDescription(w);
            EntityId target=log.Commands.LastOrDefault(c=>c.Type==SimCommandType.Attack).TargetEntity;
            int? initialTargetHealth=w.Entities.Health.TryGet(target,out Health ih)?ih.Current.Raw:null;
            long oreStart=ResourceConservation.Measure(w,ResourceType.Ore).Total;
            long crystalStart=ResourceConservation.Measure(w,ResourceType.Crystal).Total;
            List<object> resourceChanges=new();long lastOre=oreStart,lastCrystal=crystalStart;
            List<int[]> terrain=new();
            for(int y=0;y<MapGrid.NavHeight;y++)for(int x=0;x<MapGrid.NavWidth;)
            {
                if((w.Map.GetFlags(x,y)&MapCellFlags.Impassable)==0){x++;continue;}
                int begin=x;while(x<MapGrid.NavWidth&&(w.Map.GetFlags(x,y)&MapCellFlags.Impassable)!=0)x++;
                terrain.Add(new[]{begin,y,x-begin});
            }
            List<object> frames=new();Dictionary<uint,FixVec2> intent=new();
            void Frame()
            {
                object[] units=w.Entities.Alive.Where(w.Entities.Navigation.Has).Select(id=>
                {
                    NavigationAgent n=w.Entities.Navigation.Get(id);SimTransform p=w.Entities.Transform.Get(id);
                    return (object)new{id=id.Value,x=p.Position.X.Raw,y=p.Position.Y.Raw,r=FootprintRules.CollisionRadiusBuild(n.Footprint).Raw,
                        tx=n.Target.X.Raw,ty=n.Target.Y.Raw,n.HasTarget,gx=intent.TryGetValue(id.Value,out FixVec2 g)?(int?)g.X.Raw:null,gy=intent.ContainsKey(id.Value)?(int?)g.Y.Raw:null};
                }).ToArray();
                frames.Add(new{tick=w.Tick.Value,units});
            }
            Frame();
            while(w.Tick.Value<log.FinalTick)
            {
                foreach(CommandEnvelope c in log.Commands.Where(c=>c.ExecutionTick.Value==w.Tick.Next().Value&&c.Type==SimCommandType.Move))foreach(EntityId id in c.Entities)intent[id.Value]=c.TargetPosition;
                runner.StepOneTick();if(w.Tick.Value%5==0||w.Tick.Value==log.FinalTick)Frame();
                long ore=ResourceConservation.Measure(w,ResourceType.Ore).Total,crystal=ResourceConservation.Measure(w,ResourceType.Crystal).Total;
                if((ore!=lastOre||crystal!=lastCrystal)&&resourceChanges.Count<20)
                    resourceChanges.Add(new{tick=w.Tick.Value,oreDelta=ore-lastOre,crystalDelta=crystal-lastCrystal,
                        construction=w.Entities.Alive.Where(w.Entities.ConstructionSite.Has).Select(id=>new{id=id.Value,ore=w.Entities.ConstructionSite.Get(id).ConsumedOre}).ToArray(),
                        health=w.Entities.Alive.Where(w.Entities.Health.Has).Select(id=>new{id=id.Value,hp=w.Entities.Health.Get(id).Current.Raw}).ToArray()});
                lastOre=ore;lastCrystal=crystal;
            }
            string hash=StateHasher.Hash(w).ToString("X16");
            using JsonDocument measured=JsonDocument.Parse(File.ReadAllText(Path.Combine(dir,"metrics.json")));
            if(hash!=measured.RootElement.GetProperty("hash").GetString())throw new InvalidOperationException("Visual replay hash mismatch: "+dir);
            File.WriteAllText(Path.Combine(dir,"visual.json"),JsonSerializer.Serialize(new{mode=mode.ToString(),name=Path.GetFileName(dir),map,terrain,frames,hash,verified=true}));
            File.WriteAllText(Path.Combine(dir,"lifecycle-audit.json"),JsonSerializer.Serialize(new{target=target.Value,initialTargetHealth,finalTargetHealth=w.Entities.Health.TryGet(target,out Health fh)?(int?)fh.Current.Raw:null,
                targetAlive=w.Entities.Exists(target),oreStart,oreEnd=lastOre,crystalStart,crystalEnd=lastCrystal,resourceChanges}));
            Console.WriteLine($"Visual trace {mode}/{Path.GetFileName(dir)} verified {hash}");
        }
    }
}
