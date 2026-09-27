"""T084 source-authored LEGO 4910 step-7 candidate. Blender 4.4.0 only.
No LDraw dependency. Dimensions are source-derived modelling measurements,
not a claim of an authenticated part-library reconstruction.
Usage: Blender --background --python this.py -- output.glb output.blend
"""
import bpy
import math
import sys
from mathutils import Vector
from pathlib import Path

STUD = .32
PARTS = []
LOD = ''
N = 20
ROOT = None
MATS = {}

def empty(name, parent=None, pos=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o)
    o.parent=parent; o.location=pos; return o

def material(name, rgb, alpha=1):
    m=bpy.data.materials.new(name); m.use_nodes=True
    c=tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in rgb)
    m.diffuse_color=(*c,alpha)
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*c,alpha)
    bs.inputs['Roughness'].default_value=.28 if alpha==1 else .15
    bs.inputs['Alpha'].default_value=alpha
    if alpha<1: m.surface_render_method='DITHERED'
    return m

def add(o, name, color, parent, pos):
    o.name=name+'_'+LOD; o.parent=parent; o.location=Vector(pos)*STUD
    o.data.materials.append(MATS[color]); PARTS.append(o); return o

def box(name, size, pos, color, parent, bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
    o.scale=Vector(size)*STUD; bpy.ops.object.transform_apply(location=False, rotation=False,scale=True)
    if bevel and LOD!='Strategic':
        b=o.modifiers.new('MoldedEdges','BEVEL'); b.width=bevel*STUD; b.segments=2 if LOD=='Close' else 1
        bpy.ops.object.modifier_apply(modifier=b.name)
    return add(o,name,color,parent,pos)

def cyl(name, radius, depth, pos, color, parent, axis='z', n=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n or N,radius=radius*STUD,depth=depth*STUD)
    o=bpy.context.object
    o.rotation_euler=(math.pi/2,0,0) if axis=='y' else ((0,math.pi/2,0) if axis=='x' else (0,0,0))
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    return add(o,name,color,parent,pos)

def mesh(name, verts, faces, color,parent,pos):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(Vector(v)*STUD) for v in verts],[],faces); m.update()
    o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o); return add(o,name,color,parent,pos)

def slope(name,width,length,height,pos,color,parent,reverse=False):
    # Visible source 2x2 roof-slope element: vertical rear, sloping front,
    # a flat stud-width land at the high end. Not a closed vehicle hull.
    w=width/2; l=length/2; t=.16
    verts=[(-w,-l,0),(w,-l,0),(w,l,0),(-w,l,0),(-w,-l,height),(w,-l,height),
           (w,-l+.5,height),(-w,-l+.5,height),(w,l,t),(-w,l,t)]
    faces=[(0,3,2,1),(0,1,5,4),(4,5,6,7),(7,6,8,9),(3,9,8,2),(0,4,7,9,3),(1,2,8,6,5)]
    if reverse:
        verts=[(x,-y,z) for x,y,z in verts]; faces=[tuple(reversed(f)) for f in faces]
    return mesh(name,verts,faces,color,parent,pos)

def rod(name,a,b,r,color,parent):
    a=Vector(a); b=Vector(b); o=cyl(name,r,(b-a).length,(a+b)/2,color,parent)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return o

def arc(name,radius,tube,angles,pos,color,parent,axis='y', rings=None):
    # Open C grip / collar / transparent curved visor, rather than solid blobs.
    seg=rings or N; sides=8 if LOD=='Close' else 5
    verts=[]; faces=[]
    for i in range(seg+1):
        a=angles[0]+(angles[1]-angles[0])*i/seg
        for j in range(sides):
            b=2*math.pi*j/sides; rr=radius+tube*math.cos(b)
            v=(rr*math.cos(a),tube*math.sin(b),rr*math.sin(a))
            if axis=='z': v=(v[0],v[2],v[1])
            verts.append(v)
    for i in range(seg):
        for j in range(sides):
            faces.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    faces += [tuple(reversed(range(sides))),tuple(seg*sides+j for j in range(sides))]
    return mesh(name,verts,faces,color,parent,pos)

def pilot(parent):
    # Standard minifigure proportions on the same stud grid as the model.
    # Standing, blue legs, forward hands on the yellow source levers.
    for x in [-.51,.51]:
        box('Body_Hero_Boot',(.92,.92,.45),(x,-.95,1.10),'Blue',parent)
        box('Body_Hero_Leg',(.90,.72,1.48),(x,-1.12,1.77),'Blue',parent)
        cyl('Body_Hero_Hip',.47,.86,(x,-1.12,2.35),'Blue',parent,'x')
    box('Body_Hero_Waist',(1.92,.78,.36),(0,-1.12,2.54),'Blue',parent)
    mesh('Body_Hero_Torso',[(-1,-.43,0),(1,-.43,0),(1,.43,0),(-1,.43,0),
         (-.77,-.38,1.5),(.77,-.38,1.5),(.77,.38,1.5),(-.77,.38,1.5)],
         [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Blue',parent,(0,-1.12,2.7))
    # Project-authored print interpretation from the instruction, no photo bake.
    box('Neutral_Support_ChestPanel',(1.3,.018,1.1),(0,-.681,3.45),'LightGray',parent,0)
    for x in [-.47,.47]:
        rod('Neutral_Support_Harness',(x,-.661,2.96),(x*.7,-.661,3.93),.07,'Black',parent)
        cyl('Accent_Support_Buckle',.09,.025,(x,-.643,3.12),'Yellow',parent,'y',8)
    box('Body_Support_Shirt',(.45,.025,.55),(0,-.645,3.8),'Blue',parent,0)
    box('Neutral_Support_Belt',(1.20,.024,.13),(0,-.64,3.02),'Black',parent,0)
    for x in [-1,1]:
        a=(x*.97,-1.12,3.97); b=(x*1.23,-.83,3.39); c=(x*1.0,-.21,3.18)
        rod('Body_Hero_UpperArm',a,b,.30,'Blue',parent)
        rod('Body_Hero_ForeArm',b,c,.25,'Blue',parent)
        arc('Accent_Hero_Hand',.19,.09,(-.4,math.pi*1.6),(x*1.0,-.10,3.16),'Yellow',parent)
    cyl('Accent_Hero_Neck',.25,.35,(0,-1.12,4.26),'Yellow',parent)
    cyl('Accent_Hero_Head',.49,1.03,(0,-1.12,4.78),'Yellow',parent)
    cyl('Accent_Support_HeadStud',.25,.18,(0,-1.12,5.37),'Yellow',parent)
    for x in [-.19,.19]:
        cyl('Neutral_Support_Eye',.052,.016,(x,-.659,4.85),'Black',parent,'y',8)
    rod('Neutral_Support_Mouth',(-.14,-.636,4.60),(.14,-.636,4.60),.027,'Black',parent)
    # Source gray rock-raider helmet, breathing collar and hinged lime visor.
    cyl('Neutral_Hero_HelmetRim',.65,.13,(0,-1.12,5.06),'DarkGray',parent)
    seg=N; verts=[(0,0,.52)]; faces=[]
    for ring in range(1,7):
        a=(math.pi/2)*ring/6
        for i in range(seg):
            b=2*math.pi*i/seg; verts.append((.64*math.sin(a)*math.cos(b),.64*math.sin(a)*math.sin(b),.52*math.cos(a)))
    for i in range(seg): faces.append((0,1+i,1+(i+1)%seg))
    for r in range(5):
        for i in range(seg):
            a=1+r*seg+i; b=1+r*seg+(i+1)%seg; faces.append((a+seg,b+seg,b,a))
    o=mesh('Neutral_Hero_HelmetDome',verts,faces,'DarkGray',parent,(0,-1.12,5.10))
    for p in o.data.polygons: p.use_smooth=True
    arc('Neutral_Hero_BreathingCollar',.65,.15,(math.pi,2*math.pi),(0,-1.12,4.38),'DarkGray',parent,axis='z')
    if LOD=='Close':
        for i in range(15):
            a=math.pi+math.pi*i/14
            cyl('Neutral_Micro_CollarRib',.17,.04,(.65*math.cos(a),-1.12+.65*math.sin(a),4.38),'LightGray',parent)
    # Thin cylindrical visor shell with open sides (transparent, never emissive).
    verts=[]; faces=[]
    for z in [4.43,5.08]:
        for i in range(N+1):
            a=math.pi*.09+math.pi*.82*i/N
            verts.append((.67*math.cos(a),.67*math.sin(a),z))
    for i in range(N): faces.append((i,i+1,N+2+i,N+1+i))
    mesh('Glass_Hero_Visor',verts,faces,'TransLime',parent,(0,-1.12,0))
    for x in [-.66,.66]: cyl('Neutral_Support_VisorHinge',.13,.08,(x,-1.12,5.04),'DarkGray',parent,'x')

def build_lod(root,lod,n):
    global LOD,N,PARTS
    LOD=lod; N=n; PARTS=[]
    lr=empty('LOD_'+lod,root)
    body=empty('Assembly_Chassis_'+lod,lr)
    # Central 2x4 upper deck on transverse exposed plates; dimensions follow
    # construction steps 1-6. Source-defined separate front/rear roof slopes.
    box('Neutral_Hero_CrossPlate',(6,2,.40),(0,0,.55),'LightGray',body)
    box('Neutral_Hero_Deck',(2,4,.40),(0,0,.95),'DarkGray',body)
    for y in [-2,2]:
        box('Neutral_Hero_EndPlate',(4,2,.40),(0,y,.55),'LightGray',body)
    for y in [-2.45,2.45]:
        box('Neutral_Hero_EndBar',(4,.85,.38),(0,y,.96),'Black',body)
    for x in [-1.55,1.55]:
        for y,col in [(2.42,'TransLime'),(-2.42,'TransOrange')]:
            cyl('Neutral_Hero_RoundMount',.43,.72,(x,y,.98),'DarkGray',body,'y')
            cyl('Glass_Hero_EndLens',.35,.19,(x,y+(.44 if y>0 else -.44),.98),col,body,'y')
            if lod=='Close':
                for off in [-.23,0,.23]:
                    cyl('Neutral_Micro_RoundRidge',.45,.065,(x,y+off,.98),'Black',body,'y')
    slope('Neutral_Hero_FrontSlope',2,2,1.20,(0,1.9,1.15),'LightGray',body)
    slope('Neutral_Hero_RearSlope',2,2,1.2,(0,-1.92,1.15),'LightGray',body,True)
    if lod!='Strategic':
        for x in [-2.5,2.5]:
            for y in [-.5,.5]: cyl('Neutral_Support_Stud',.30,.18,(x,y,.84),'LightGray',body)
        for x in [-.5,.5]:
            for y in [-1.5,-.5,.5,1.5]: cyl('Neutral_Support_DeckStud',.30,.18,(x,y,1.25),'DarkGray',body)
    # One logical API pivot per LOD (suffix after Close is an export uniqueness
    # detail). Runtime addresses the exact same path below each LOD root.
    yaw=empty('Pivot_ScannerYaw'+('' if lod=='Close' else '_'+lod),lr,(0,.40*STUD,1.2*STUD))
    pitch=empty('Pivot_ToolPitch'+('' if lod=='Close' else '_'+lod),yaw)
    slope('Body_Hero_ConsoleFoot',2,1,.30,(0,.1,.0),'Turquoise',pitch)
    box('Body_Hero_ConsoleStem',(1.8,.66,1.1),(0,-.15,.72),'Turquoise',pitch)
    slope('Body_Hero_ConsoleSlope',2,1,1.0,(0,-.1,1.15),'Turquoise',pitch)
    cyl('Body_Support_ConsoleStud',.3,.16,(0,-.33,2.25),'Turquoise',pitch)
    for x in [-1,1]:
        cyl('Neutral_Hero_LeverHinge',.42,.22,(x,0,1.08),'DarkGray',pitch,'x')
        rod('Accent_Hero_ControlLever',(x,0,1.08),(x,-.45,2.65),.085,'Yellow',pitch)
        cyl('Accent_Hero_LeverTip',.13,.18,(x,-.45,2.65),'Yellow',pitch)
    # Shoulder-height hand scanner/tool visible at step 7, pointing forward.
    box('Tool_Hero_ScannerGrip',(.26,.25,.8),(-.93,-.10,3.03),'DarkGray',pitch)
    box('Tool_Hero_ScannerBarrel',(.43,1.05,.40),(-.93,.52,3.47),'LightGray',pitch)
    slope('Tool_Hero_ScannerTip',.43,.50,.35,(-.93,1.29,3.26),'DarkGray',pitch)
    box('Tool_Support_ScannerBack',(.68,.53,.50),(-.93,-.08,3.43),'DarkGray',pitch)
    if lod=='Close':
        for y in [.42,.66,.9]: box('Tool_Micro_ScannerBand',(.47,.04,.45),(-.93,y,3.47),'DarkGray',pitch,0)
    pilot(body)
    for x in [-2.025,2.025]:
        box('Accent_Hero_TeamTile',(.025,.65,.24),(x,-1.86,1.34),'TeamTile',body,0)
    # Editable parts live in a source-only collection. Runtime is joined by
    # assembly AND material, never one draw per LEGO part.
    source=bpy.data.collections.new('EditableParts_'+lod); bpy.context.scene.collection.children.link(source)
    for o in list(PARTS):
        copy=o.copy(); copy.data=o.data.copy(); source.objects.link(copy); copy.hide_render=True; copy.hide_set(True)
    for parent in [body,pitch]:
        for color in MATS:
            group=[o for o in PARTS if o.parent==parent and o.data.materials[0]==MATS[color]]
            if not group: continue
            PARTS=[o for o in PARTS if o not in group]
            bpy.ops.object.select_all(action='DESELECT')
            for o in group: o.select_set(True)
            bpy.context.view_layer.objects.active=group[0]; bpy.ops.object.join(); o=bpy.context.object
            role=MATS[color].name.split('_')[0]
            o.name=f'{role}_Hero_{color}_{"Scanner" if parent==pitch else "Chassis"}_{lod}'
    return lr

def main():
    if bpy.app.version!=(4,4,0): raise RuntimeError('T084 locked Blender 4.4.0 required')
    args=sys.argv[sys.argv.index('--')+1:]; glb,blend=map(lambda p: str(Path(p).resolve()),args[:2])
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    colors={'LightGray':('Neutral',( .667,.690,.698),1),'DarkGray':('Neutral',(.243,.271,.286),1),
            'Black':('Neutral',(.067,.078,.086),1),'Turquoise':('Body',(.031,.498,.471),1),
            'Yellow':('Accent',(.96,.80,.08),1),'Blue':('Body',(.0,.36,.68),1),
            'TransLime':('Glass',(.68,1,.12),.58),'TransOrange':('Glass',(1,.34,.02),.72),
            'TeamTile':('Accent',(.12,.72,.94),1)}
    for key,(role,c,a) in colors.items(): MATS[key]=material(role+'_LEGO_'+key,c,a)
    root=empty('Asset_HoverScout'); root['stable_id']='unit.rock_raiders.hover_scout'
    root['production_status']='CANDIDATE_AWAITING_DIRECTOR'; root['source_set']='4910 step 7'
    for lod,n in [('Close',24),('Combat',12),('Strategic',8)]: build_lod(root,lod,n)
    for name,pos in {'Selection':(0,0,0),'Health':(0,-.35,1.95),'SurveyPulse':(-.30,.62,1.48),
                     'ScannerVfx':(-.30,.62,1.48),'Lamp':(0,.91,.32),'AudioHover':(0,0,.18)}.items():
        empty('Socket_'+name,root,pos)
    for path in [glb,blend]: Path(path).parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    for o in bpy.context.scene.objects:
        if o.name.endswith(('_Combat','_Strategic')): o.hide_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.object.select_all(action='DESELECT')
    def select(o):
        o.hide_set(False); o.select_set(True)
        for c in o.children:
            if not any(col.name.startswith('EditableParts') for col in c.users_collection): select(c)
    select(root)
    bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',use_selection=True,export_apply=True,
       export_yup=True,export_materials='EXPORT',export_cameras=False,export_lights=False,export_extras=True)
    print('T084 HOVER SCOUT: source and GLB generated; Blender='+bpy.app.version_string)
if __name__=='__main__': main()
