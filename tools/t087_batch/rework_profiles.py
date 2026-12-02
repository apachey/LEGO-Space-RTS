"""Finite, source-audited T087 profiles. No source/GLB generation or simulation writes."""
# World coordinates are accepted Godot coordinates (+Y up / -Z forward).
PARAMETERS={
 '1195':('propeller-air',.64,.018,1.3,1.4,2.0,2.5),
 '1277':('tool-hover',.115,.011,2.0,2.3,1.0,0),
 '4920':('transport-hover',.14,.014,1.15,1.4,.8,0),
 '4940':('parallel-slide',0,0,.8,1.0,.3,0),
 '5617':('free-air',.72,.023,1.8,2.2,3.2,4),
 '7300':('runner-hover',.12,.016,1.55,1.8,1.1,0),
 '7301':('wheeled',0,0,2.8,1.2,.4,.35),
 '7302':('articulated-walker',0,0,1.1,2.8,1.8,0),
 '7303':('pulse-hover',.095,.012,2.5,2.8,1.6,0),
 '7311':('single-leg-glide',0,0,1.1,1.4,.6,.45),
 '7691':('carrier-air',1.25,.035,.65,.65,1.2,1.5),
 '7694':('wheeled',0,0,1.3,.85,.3,.25),
 '7695':('fighter-air',.80,.020,2.1,2.5,3.8,4.5),
}

def configure(n,groups,surface,origin):
 import math
 parts={p['sourcePart'].split(':part:')[-1]:p for p in surface['parts']}
 def group(name,ids,pivot,motion,parent=''):
  return dict(Name=name,SourceParts=[n+':part:'+str(i) for i in ids],Pivot=pivot,Motion=motion,Parent=parent)
 def center(i):
  v=[sf['vertices'][j:j+3] for sf in parts[str(i)]['surfaces'] for j in range(0,len(sf['vertices']),3)]
  return [((min(p[k] for p in v)+max(p[k] for p in v))/2-origin[k])*[-.016,-.016,.016][k] for k in range(3)]
 def installation(i):
  row=parts[str(i)]['row'].split();scale=[-.016,-.016,.016]
  pivot=[(float(row[k+2])-origin[k])*scale[k] for k in range(3)]
  #4617b's peghole is local Z, explicitly defined by its LDraw cylinders.
  direction=[float(row[7+3*k])*scale[k] for k in range(3)]
  length=math.sqrt(sum(v*v for v in direction))
  return pivot,[v/length for v in direction]
 lights=[]
 def light(name,ids,colour,state='alive',energy=.45,radius=0,parent='',inks=None):
  groups.append(group(name,ids,[0,0,0],'light',parent))
  lights.append(dict(Group=name,Colour=colour,State=state,Energy=energy,LocalRange=radius,Positions=[center(i) for i in ids] if radius else [],MaterialTokens=inks or [],Kind='weapon' if state=='fire' else 'lamp'))
 # Old emission groups become explicit functional maps, never transparency tests.
 groups=[g for g in groups if g['Motion'] not in ['lamp','emitter']]
 if n=='1195':
  light('GreenLamps',[2,3,12],'45d42c',energy=.65,radius=.65)
  pivot,axis=installation(14)
  rotor=group('Propeller',[14],pivot,'propeller');rotor['Axis']=axis;groups.append(rotor)
 if n=='1277':light('GreenWorkLenses',[27,32],'45d42c',energy=.48,radius=.45)
 if n=='4920':light('GreenFrontLenses',[35,42],'45d42c',energy=.5,radius=.5)
 if n=='4940':
  light('CabWorkLamps',[61,62],'45d42c',energy=.55,radius=.65)
  light('LeftGreenLenses',[79,80],'45d42c',energy=.4,radius=.35,parent='FootLeft')
  light('RightGreenLenses',[102,103],'45d42c',energy=.4,radius=.35,parent='FootRight')
  light('LeftRearLenses',[87,88],'f89327',energy=.35,parent='FootLeft')
  light('RightRearLenses',[110,111],'f89327',energy=.35,parent='FootRight')
  #2460 tiles carry vertical pins and stay rigidly installed on each ski.
  groups=[g for g in groups if not g['Motion'].startswith('link')]
  for g in groups:
   if g['Motion'].startswith('ski'):
    side='Left' if g['Motion']=='skiLeft' else 'Right'
    g['SourceParts'] += [n+':part:'+str(i) for i in (range(96,99) if side=='Left' else range(119,122))]
    removed={p for l in groups if l.get('Parent')==g['Name'] for p in l['SourceParts']}
    g['SourceParts']=[p for p in g['SourceParts'] if p not in removed]
 if n=='4940':
  for i in [77,100,122,123,124,125]:
   row=parts[str(i)]['row'].split();pivot=[(float(row[k+2])-origin[k])*[-.016,-.016,.016][k] for k in range(3)]
   beam=group('CrossBeam'+str(i),[i],pivot,'slideBeam');beam['Axis']=[0,1,0];groups.append(beam)
 if n=='5617':
  light('FrontWeapons',[3,19],'95e83a','fire',1,.55)
  light('RedMarkers',[10,13],'ed4032',energy=.28)
 if n in ['7300','7302']:
  light('ConsoleDisplay',[16 if n=='7300' else 17],'6abe66','alive',.22,inks=['Lime','BrightLightBlue','Red'])
 if n=='7302':
  groups=[g for g in groups if g['Motion'] not in ['legLeft','legRight']]
  def source_point(i,point):
   row=parts[str(i)]['row'].split()
   return [(float(row[k+2])+sum(float(row[5+3*k+j])*point[j] for j in range(3))-origin[k])*[-.016,-.016,.016][k] for k in range(3)]
  for side,link,foot in [('Left',20,list(range(21,25))),('Right',25,list(range(26,30)))]:
   pivot=source_point(link,[0,0,-20])
   groups.append(group('LegLink'+side,[link],pivot,'robotLink'+side))
   groups.append(group('Foot'+side,foot,source_point(link,[0,0,20]),'robotFoot'+side))
 if n=='7303':light('NoseWeapons',[17,19],'ff8b25','fire',1,.55)
 if n=='7311':
  #30387 upper clh1 at(40,10,0), pin centre localZ=-10 =>(50,10,0).
  #Use the actual two coaxial pins, not the former approximate body-height pivot.
  hips=[]
  for i in [36,38]:
   row=parts[str(i)]['row'].split()
   hips.append([(float(row[k+2])+50*float(row[5+3*k])+10*float(row[6+3*k])-origin[k])*[-.016,-.016,.016][k] for k in range(3)])
  groups.append(group('SupportLeg',list(range(36,43))+list(range(60,69)),[sum(h[k] for h in hips)/2 for k in range(3)],'hopLeg'))
  # T083 explicitly leaves arm-tip function unresolved: those stay nonemissive.
  light('UpperOrangeMarkers',[5,6,27,31],'f89327',energy=.28)
 if n=='7691':
  light('FrontWeapons',[544,553,555,561,563,566],'95e83a','fire',1,.45)
  light('CannonTips',[589,591,606,608,645,649,696,702],'ed4032','fire',1,.4)
  light('ControlIndicators',[588,605],'95e83a',energy=.3)
 if n=='7694':
  light('LowBlueLenses',[84,86],'407cdd',energy=.48,radius=.7)
  light('UpperWeapons',[68,74],'407cdd','fire',1,.65)
 if n=='7695':
  light('WeaponTip',[32],'407cdd','fire',1,.5)
 used=[p for g in groups for p in g['SourceParts']]
 assert len(set(used))==len(used),(n,'overlapping groups')
 kind,lift,idle,freq,impulse,turn,bank=PARAMETERS[n]
 profile=dict(Locomotion=kind,Lift=lift,IdleAmplitude=idle,Frequency=freq,ImpulseDegrees=impulse,TurnDegrees=turn,BankDegrees=bank,
              Forward='-Z',Up='+Y',WheelRadius=1.12 if n=='7694' else .32,Stride=1.6 if n=='4940' else .92 if n=='7302' else .56,Lights=lights,
              NonEmissive='Operators, glazing, transparent housings/conduits, unknown arm tips;7301 has no physical lamps')
 profile['HopHeight']=.95 if n=='7311' else 0
 profile['HopTravel']=3.2 if n=='7311' else 0
 profile['RecoilDegrees']=1.2 if n=='7311' else .8 if n in ['5617','7303','7691','7694','7695'] else 0
 profile['Readiness']='READY'
 if n=='7302':profile.update(StepHeight=.19,WeightShift=.075)
 return groups,profile
