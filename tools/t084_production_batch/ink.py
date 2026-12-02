"""Director correction: supersampled flat ink, traced from sealed catalog references.

Finite authored marks, not generated redesigns or lit photo textures. Coordinates
are normalized front views; physical cylindrical/sloped UVs live in paint.py.
"""
from PIL import Image,ImageDraw
import math

SIZE=1024
def authored(cid,palette):
    if cid not in ['3626bpr0312','30529pr0004','30529pr0005','30529pr0010','4150pr0042','4150pr0031','973c27h27pr1317','3960pr9974']:return None
    base='Yellow' if cid.startswith('3626') else 'DarkTurquoise' if cid.startswith('30529') else 'Blue' if cid=='4150pr0042' else 'LightGrey' if cid=='4150pr0031' else 'LightGrey' if cid=='3960pr9974' else 'White'
    im=Image.new('RGB',(SIZE,SIZE),palette[base]);d=ImageDraw.Draw(im)
    def pts(p):return [(round(x*SIZE),round(y*SIZE)) for x,y in p]
    def poly(c,p):d.polygon(pts(p),fill=palette[c])
    def line(c,p,w=.012):d.line(pts(p),fill=palette[c],width=max(1,round(w*SIZE)),joint='curve')
    def ellipse(c,b):d.ellipse(tuple(round(x*SIZE) for x in b),fill=palette[c])
    def rect(c,b):d.rectangle(tuple(round(x*SIZE) for x in b),fill=palette[c])
    if cid=='3626bpr0312':
        # Bandit: blue bandana, paired angry eyes, brown outlined beard.
        poly('Blue',[(0,0),(1,0),(1,.13),(.92,.16),(.84,.13),(.74,.16),(.5,.12),(.27,.16),(.12,.12),(0,.16)])
        line('Black',[(0,.15),(.12,.14),(.27,.18),(.5,.145),(.74,.18),(.91,.16),(1,.17)],.012)
        poly('Black',[(.10,.25),(.15,.24),(.20,.66),(.29,.73),(.40,.76),(.5,.73),(.6,.76),(.72,.73),(.80,.66),(.85,.24),(.9,.25),(.92,.8),(.78,.96),(.23,.96),(.08,.8)])
        poly('DarkOrange',[(.13,.3),(.16,.31),(.19,.7),(.32,.79),(.45,.81),(.5,.78),(.55,.81),(.7,.79),(.81,.7),(.85,.31),(.87,.3),(.88,.78),(.76,.92),(.25,.92),(.12,.78)])
        for x in [.40,.60]:ellipse('Black',(x-.025,.35,x+.025,.44))
        line('Black',[(.34,.30),(.44,.34)],.018);line('Black',[(.56,.34),(.66,.30)],.018)
        poly('Black',[(.35,.59),(.43,.57),(.5,.60),(.57,.57),(.65,.59),(.63,.65),(.52,.64),(.5,.67),(.47,.64),(.37,.65)])
        line('Black',[(.4,.73),(.5,.75),(.6,.73)],.012)
    elif cid.startswith('30529'):
        # Martian face outline landmarks align to the native p01 front crown.
        if cid=='30529pr0004':
            poly('DarkOrange',[(.21,.13),(.3,.03),(.36,.08),(.42,.0),(.5,.05),(.59,.0),(.64,.1),(.71,.07),(.76,.18),(.66,.15),(.62,.26),(.54,.19),(.45,.25),(.38,.16),(.29,.22)])
            for x in [.28,.72]:
                ellipse('Black',(x-.10,.28,x+.10,.44));ellipse('White',(x-.025,.30,x+.02,.34))
                line('Black',[(x-.10,.28),(x,.32),(x+.09,.34)],.018)
            for x,y in [(.30,.61),(.37,.65),(.34,.72),(.66,.64),(.71,.68),(.65,.74)]:ellipse('White',(x-.013,y-.013,x+.013,y+.013))
        elif cid=='30529pr0010':
            ellipse('LightGrey',(.31,.07,.69,.29));ellipse('DarkBluishGrey',(.34,.1,.66,.25));ellipse('Lime',(.36,.13,.64,.23))
            ellipse('Black',(.42,.15,.46,.20));ellipse('Black',(.53,.15,.57,.20))
            for x in [.25,.75]:
                rect('LightGrey',(x-.04,.28,x+.04,.37));ellipse('Black',(x-.10,.42,x+.10,.60));ellipse('White',(x-.04,.43,x+.04,.47))
                line('Black',[(x-.11,.41),(x,.44),(x+.10,.42)],.014)
            for x,y in [(.36,.69),(.40,.76),(.64,.69),(.60,.76)]:ellipse('DarkOrange',(x-.018,y-.018,x+.018,y+.018))
        else:
            for x in [.28,.72]:
                ellipse('Black',(x-.1,.29,x+.1,.48));ellipse('White',(x-.024,.32,x+.025,.38))
            for x in [.40,.50,.60]:ellipse('LightGrey',(x-.012,.14,x+.012,.18))
            for sign in [-1,1]:
                path=[(.5+sign*.37,.49),(.5+sign*.39,.65),(.5+sign*.23,.69)]
                line('Black',path,.050);line('LightGrey',path,.030)
            rect('Black',(.34,.55,.66,.78));rect('LightGrey',(.36,.57,.64,.76))
            rect('DarkBluishGrey',(.40,.60,.60,.63));rect('DarkBluishGrey',(.40,.70,.60,.73))
    elif cid=='3960pr9974':
        # Trace the exact two opposed mechanical faces and toothed ring.
        # The central physical stud remains undecorated; no photo relief,
        # background, moulded LEGO lettering or lighting is drawn into ink.
        for angle in list(range(168,277,12))+list(range(-12,97,12)):
            a=math.radians(angle);centre=(.5+.444*math.cos(a),.5+.444*math.sin(a))
            tangent=(-math.sin(a),math.cos(a));radial=(math.cos(a),math.sin(a))
            corners=[(centre[0]+u*tangent[0]+v*radial[0],centre[1]+u*tangent[1]+v*radial[1]) for u,v in [(-.024,-.028),(.024,-.028),(.024,.028),(-.024,.028)]]
            line('DarkBluishGrey',corners+[corners[0]],.007)
        ellipse('Black',(.15,.15,.85,.85));ellipse('DarkBluishGrey',(.162,.162,.838,.838))
        ellipse('Black',(.31,.31,.69,.69));ellipse('LightGrey',(.322,.322,.678,.678))
        for angle in list(range(205,298,12))+list(range(25,118,12)):
            a=math.radians(angle);centre=(.5+.296*math.cos(a),.5+.296*math.sin(a));t=(-math.sin(a),math.cos(a));n=(math.cos(a),math.sin(a))
            corners=[(centre[0]+u*t[0]+v*n[0],centre[1]+u*t[1]+v*n[1]) for u,v in [(-.022,-.058),(.022,-.058),(.022,.058),(-.022,.058)]]
            poly('Black',corners)
            line('LightGrey',[(centre[0]-.042*n[0],centre[1]-.042*n[1]),(centre[0]+.042*n[0],centre[1]+.042*n[1])],.004)
        # Lower-left face, and its physical180-degree counterpart.
        def face(turn):
            def trans(p):return [(1-x,1-y) if turn else (x,y) for x,y in p]
            outline=[(.07,.36),(.10,.30),(.20,.27),(.27,.33),(.31,.42),(.38,.46),(.42,.57),(.38,.63),(.29,.71),(.21,.73),(.16,.78),(.09,.73),(.09,.64),(.06,.57)]
            poly('Black',trans(outline));inner=[(.086,.37),(.12,.32),(.19,.29),(.25,.34),(.29,.44),(.36,.48),(.40,.57),(.36,.62),(.27,.69),(.19,.71),(.16,.75),(.11,.71),(.11,.63),(.08,.57)]
            poly('Lime',trans(inner))
            poly('Black',trans([(.08,.37),(.16,.34),(.19,.38),(.17,.43),(.14,.48),(.07,.52)]))
            poly('LightGrey',trans([(.093,.375),(.154,.36),(.174,.384),(.156,.43),(.138,.462),(.085,.49)]))
            for path in [[(.15,.48),(.20,.50),(.23,.48)],[ (.16,.54),(.22,.57),(.28,.55)],[(.19,.61),(.25,.65),(.30,.61)]]:
                line('Black',trans(path),.023);line('DarkBluishGrey',trans(path),.011)
            for centre,radius in [((.15,.45),.029),((.34,.65),.06)]:
                x,y=(1-centre[0],1-centre[1]) if turn else centre
                ellipse('Black',(x-radius,y-radius,x+radius,y+radius));ellipse('DarkBluishGrey',(x-radius+.009,y-radius+.009,x+radius-.009,y+radius-.009));ellipse('Lime',(x-.018,y-.018,x+.018,y+.018))
            line('Black',trans([(.29,.56),(.32,.53),(.34,.55),(.37,.54)]),.012)
            for x,y in trans([(.32,.54),(.37,.54)]):ellipse('Red',(x-.008,y-.008,x+.008,y+.008))
            fin=[(.32,.73),(.41,.73),(.40,.80),(.28,.88),(.23,.88)]
            poly('Black',trans(fin));poly('Lime',trans([(.33,.74),(.395,.745),(.39,.795),(.28,.862),(.25,.864)]))
        face(False);face(True)
    elif cid.startswith('4150'):
        # Four mechanical ring sections; centered circular artwork, no photo rim.
        ellipse('Black',(.02,.02,.98,.98));ellipse('LightGrey' if cid.endswith('0042') else 'SandGreen',(.04,.04,.96,.96));ellipse('Black',(.13,.13,.87,.87));ellipse(base,(.155,.155,.845,.845))
        for angle in [45,135,225,315]:
            a=math.radians(angle);cx=.5+.425*math.cos(a);cy=.5+.425*math.sin(a)
            dx=.10*math.cos(a+math.pi/2);dy=.10*math.sin(a+math.pi/2)
            line('Black',[(cx-dx,cy-dy),(cx+dx,cy+dy)],.095)
            for i in range(9):
                offset=(i-4)*.023;line('LightGrey',[(cx+offset*math.cos(a+math.pi/2)-.03*math.cos(a),cy+offset*math.sin(a+math.pi/2)-.03*math.sin(a)),(cx+offset*math.cos(a+math.pi/2)+.03*math.cos(a),cy+offset*math.sin(a+math.pi/2)+.03*math.sin(a))],.004)
        if cid=='4150pr0042':
            d.ellipse((.38*SIZE,.38*SIZE,.62*SIZE,.62*SIZE),outline=palette['Lime'],width=10)
            for p in [[(.5,.15),(.5,.24)],[(.5,.76),(.5,.85)],[(.15,.5),(.24,.5)],[(.76,.5),(.85,.5)],[(.5,.31),(.5,.47),(.57,.54),(.7,.54)],[(.5,.58),(.5,.70)]]:line('Lime',p,.019)
        else:
            poly('Yellow',[(.46,.24),(.58,.26),(.64,.34),(.66,.46),(.62,.59),(.57,.68),(.52,.84),(.42,.84),(.35,.68),(.33,.57),(.35,.44),(.32,.35),(.38,.31),(.4,.25)])
            poly('Red',[(.43,.30),(.54,.29),(.60,.37),(.60,.48),(.56,.6),(.49,.73),(.39,.58),(.37,.48),(.40,.38)])
    else:
        # Official Mars Mission torso front: orange armour / planet emblem.
        poly('Black',[(.15,.06),(.25,.03),(.35,.44),(.65,.44),(.76,.04),(.86,.09),(.68,.97),(.30,.97)])
        poly('DarkOrange',[(.19,.09),(.23,.09),(.31,.55),(.69,.55),(.79,.09),(.82,.13),(.66,.93),(.32,.93)])
        for x in [.13,.87]:
            rect('Black',(x-.065,.51,x+.065,.72));rect('DarkOrange',(x-.038,.54,x+.038,.59))
            rect('Black',(x-.065,.83,x+.065,.94))
        ellipse('Black',(.34,.62,.66,.90));ellipse('White',(.36,.64,.64,.88));ellipse('Black',(.45,.69,.57,.80));ellipse('DarkOrange',(.47,.71,.55,.78))
        poly('Black',[(.41,.83),(.61,.65),(.61,.70),(.64,.69),(.59,.75),(.43,.85)])
        for x in [.32,.68]:
            line('Black',[(x,.04),(x,.16)],.025);rect('Black',(x-.025,.17,x+.025,.21))
        for x,y in [(.27,.35),(.73,.35),(.33,.51),(.67,.51)]:ellipse('Black',(x-.023,y-.023,x+.023,y+.023))
    return im
