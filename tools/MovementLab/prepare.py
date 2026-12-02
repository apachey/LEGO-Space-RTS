"""Generate an isolated overlay; never write production runtime sources."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
LAB = Path(__file__).resolve().parent
ART = ROOT / 'Artifacts/T075-MovementLab-2026-11-05'
source = ROOT / 'SimCore/Runtime/Simulation/SimulationSystems.cs'
baseline = json.loads((ART / 'source-start.json').read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest() == baseline[str(source.relative_to(ROOT))]
s = source.read_text()

def replace(old, new):
    global s
    assert s.count(old) == 1, old[:100]
    s = s.replace(old, new)

replace('            int columns = FormationPlanner.EstimateColumns(world, command.TargetPosition, world.ScratchEntities.Count, spacingClass);',
'''            bool labPoint = MovementLabConfig.Mode != MovementLabMode.Baseline && command.Type == SimCommandType.Move;
            int columns = labPoint ? Math.Max(1, world.ScratchEntities.Count) : FormationPlanner.EstimateColumns(world, command.TargetPosition, world.ScratchEntities.Count, spacingClass);''')
replace('            FixVec2[] slotCloud = FormationPlanner.GetSlotCloud(world, command.TargetPosition, world.ScratchEntities.Count, spacingClass, heading, columns, world.ScratchEntities);',
'''            FixVec2[] slotCloud;
            if (labPoint) { slotCloud = new FixVec2[world.ScratchEntities.Count]; for (int k=0;k<slotCloud.Length;k++) slotCloud[k]=command.TargetPosition; }
            else slotCloud = FormationPlanner.GetSlotCloud(world, command.TargetPosition, world.ScratchEntities.Count, spacingClass, heading, columns, world.ScratchEntities);''')
replace('            int[] assignedSlots = FormationPlanner.AssignSlots(world, world.ScratchEntities, slotCloud);',
'''            int[] assignedSlots;
            if (labPoint) { assignedSlots=new int[world.ScratchEntities.Count];for(int k=0;k<assignedSlots.Length;k++)assignedSlots[k]=k; }
            else assignedSlots = FormationPlanner.AssignSlots(world, world.ScratchEntities, slotCloud);''')
replace('                    SetMove(world, id, slotTarget, formation);',
'''                    SetMove(world, id, slotTarget, formation);
                    if (labPoint && FixVec2.Distance(world.Entities.Transform.Get(id).Position, command.TargetPosition) <= Fix32.FromRatio(2,5) && LabArrival.HasNominalClearance(world,id,world.Entities.Transform.Get(id).Position))
                    { ref NavigationAgent near=ref world.Entities.Navigation.Get(id);ref Movement motion=ref world.Entities.Movement.Get(id);StopMovement(world,id,ref near,ref motion); }''')
replace('''            EnsureRouteGoal(world, id, routeTarget);
        }
    }

    private static void EnsureRouteGoal''','''            EnsureRouteGoal(world, id, routeTarget);
        }
        if (MovementLabConfig.Mode != MovementLabMode.Baseline) LabArrival.Step(world);
    }

    private static void EnsureRouteGoal''')
replace('''            if (world.FormationArrivalTargets.ContainsKey(id.Value) &&
                FixVec2.Distance(transform.Position, routeTarget) <= Fix32.FromRatio(2, 5))''','''            if (world.FormationArrivalTargets.ContainsKey(id.Value) && !LabArrival.IsPointMove(world,id) &&
                FixVec2.Distance(transform.Position, routeTarget) <= Fix32.FromRatio(2, 5))''')
replace('''            world.PendingVelocity[id.Value] = move.DesiredMovement * SimClock.TickSeconds;
        }
    }
}

public sealed class LocalSeparationSystem''','''            FixVec2 step=move.DesiredMovement*SimClock.TickSeconds;
            world.PendingVelocity[id.Value] = LabArrival.IsPointMove(world,id) && terminalLeg && step.Length()>distance ? delta : step;
        }
    }
}

public sealed class LocalSeparationSystem''')
replace('''        world.CompressionUsed.Clear();
        IReadOnlyList<EntityId> alive = world.Entities.Alive;''','''        world.CompressionUsed.Clear();
        if (MovementLabConfig.Mode == MovementLabMode.B)
        { LabVelocityConstraints.Step(world); EnforceFinalSafety(world); UpdateFriendlyCompression(world); return; }
        IReadOnlyList<EntityId> alive = world.Entities.Alive;''')
replace('''bool intentionalArrivalHold=hasArrivalTarget&&FixVec2.Distance(transform.Position,arrivalTarget)<=Fix32.FromRatio(2,5);''','''bool intentionalArrivalHold=hasArrivalTarget&&!LabArrival.IsPointMove(world,id)&&FixVec2.Distance(transform.Position,arrivalTarget)<=Fix32.FromRatio(2,5);''')
replace('''            if (nav.HasTarget && FixVec2.Distance(transform.Position, nav.Target) <= Fix32.FromRatio(2, 5)) CompleteOrder(world, id, ref nav, ref move);''','''            bool labPoint=LabArrival.IsPointMove(world,id);
            FixVec2 finalGoal=hasArrivalTarget?arrivalTarget:nav.Target;
            if (nav.HasTarget && (labPoint ? FixVec2.Distance(transform.Position,finalGoal)<=Fix32.FromRatio(1,40)&&LabArrival.HasNominalClearance(world,id,transform.Position) : FixVec2.Distance(transform.Position,nav.Target)<=Fix32.FromRatio(2,5))) CompleteOrder(world,id,ref nav,ref move);''')
out=LAB/'Generated';out.mkdir(exist_ok=True)
(out/'SimulationSystems.cs').write_text(s)
(ART/'overlay.json').write_text(json.dumps({'productionSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'overlaySha256':hashlib.sha256(s.encode()).hexdigest(),'normalSourceUnmodified':True},indent=2)+'\n')
print('Isolated overlay generated; production source unchanged.')
