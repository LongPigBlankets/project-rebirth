"""TL6 Blending and Formulation. Two diagonal production trains and automated filling."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from blending_line import (rotary, tower, filling, mixer, utility_lines, dry_filter, filling_pumps,
                            hall_buffers, trunk, run, coated_surfaces, rail, deck, drive)
from oil_surface import grain_finish
from metals_glazed import window
from math import radians,tau,cos,sin,pi
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from build_polymer_recovery import instance, verify, check_windows
from functools import lru_cache

DEST=ROOT/'art_source/industrial_cores/large/chemical/blending-formulation-g2'
KEY='blending_formulation'
MODEL=DEST/(KEY+'_g2.blend')
ARGS=sys.argv[sys.argv.index('--')+1:]
ANGLE=radians(65)
ROT=Matrix.Rotation(ANGLE,3,'Z')
ORIGINS=[Vector((-7.3,-3.4,.012)),Vector((.4,-7.,.012))]
SCALE=.89
palette.update(pineMix='166744',faded='2A7963',drumSkin='EEECE2',mixRoof='245477',
               blueDrive='185285',ocean='16405A',pearl='EAEDE7',bright='C8CFD2')
metals.update(('pearl','blueDrive','bright','ocean'))


def hood(i,u,v,h):
    return ORIGINS[i]+ROT@Vector((u,v,h))*SCALE


def drums(m):
    axes={}
    for i,origin in enumerate(ORIGINS):
        # Preserve the meshing ratios and dial every rotating part onto its own axis.
        groups=rotary(m)
        for name,(_,rpm) in groups.items():
            geo=m.parts.pop(name)
            tag=name+' '+str(i)
            centre=Vector(m.pivots.pop(name))
            pivot=origin+ROT@centre*SCALE
            geo.vertices=[pivot+(Vector(v)-centre)*SCALE for v in geo.vertices]
            if 'motor' in name:
                geo.finishes=['blueDrive' if f=='pineMix' else f for f in geo.finishes]
            m.parts[tag]=geo
            m.pivots[tag]=pivot
            axes[tag]=rpm
    # A single narrow catwalk between the drums, above the two drive bases.
    m.group('Drum service bridge')
    def pt(u,v,h):return hood(0,u,v,h)
    for i in range(109):
        a=-13.5+i*.25
        m.beam(pt(a,-5.29,5),pt(a,-4.14,5),.196,.082,'galv')
    for v in (-5.29,-4.14):
        m.beam(pt(-13.6,v,4.87),pt(13.6,v,4.87),.13,.19,'gun')
        rail(m,pt(-13.51,v,5.06),pt(13.51,v,5.06))
    for u in (-13,-7,-2,6.9,13):
        m.beam(pt(u,-4.7,.11),pt(u,-4.7,4.91),.24,.24,'ocean')
        m.beam(pt(u,-5.42,4.72),pt(u,-4,4.72),.19,.16,'steel')
    for j in range(20):
        a=-13.7-j*.297
        m.beam(pt(a,-5.3,4.86-j*.245),pt(a,-4.15,4.86-j*.245),.282,.09,'galv')
    for v in (-5.28,-4.14):
        m.beam(pt(-13.51,v,4.86),pt(-19.53,v,.11),.12,.14,'gun')
        rail(m,pt(-13.51,v,5.05),pt(-19.53,v,.11))
    return axes


def bulk(m):
    start=set(m.parts)
    tower(m,feed=False)
    # Grow the complete tower including the elevator and switchbacks on its own slab.
    def grow(x,y,z):return (-19.55+(x+19)*1.04,21+(y-20.5)*1.04,z-max(z-11.4,0)*.049)
    for key in set(m.parts)-start:
        geo=m.parts[key]
        geo.vertices=[grow(*p) for p in geo.vertices]
        geo.finishes=['ocean' if k in ('graphite','iron') else k for k in geo.finishes]
    m.group('Silos / dust collectors')
    for u in (-15.8,-9.7,-3.6):
        x,y,z=grow(u,20.5,33.08)
        m.cyl(x,y,z,.59,.87,'bright',40)
        m.cyl(x,y,z+.77,.69,.22,'gun',40)
        m.cyl(x,y,z+.99,.7,.39,'bright',40,.24)
        for j in range(15):
            a=j*tau/15
            m.cyl(x+.586*cos(a),y+.586*sin(a),z+.04,.028,.72,'steel',8)
    # Two independent metered screws take off from the same silo collector.
    for i in (0,1):
        m.group('Weigh feed '+str(i))
        u,v,h=grow((-9.7,-3.6)[i],20.5,4.92)
        x,y,_=hood(i,14,0,0)
        trunk(m,(u,v,h),(u,14.4,h),1.03,.81)
        m.box(u,14.4,4.42,1.22,1.19,1.99,'ocean',.085)
        for j in range(4):m.box(u,14.4,4.63+.422*j,1.27,1.26,.077,'bright')
        m.box(u,14.4,6.26,1.42,1.43,1.81,'bright',.115)
        drive(m,u+.87,14.4,7.43,'blueDrive',.73,.307)
        trunk(m,(u,14.4,7.47),(x,y,8.92),1.11,.86)
        m.cyl(x,y,6.53,.397,1.71,'steel',32)
        m.cyl(x,y,7.58,.416,1.04,'pineMix',32,.965)
        m.cyl(x,y,8.59,.975,.68,'bright',36)
        for sign in SIDES:
            m.box(u+sign*.61,14.4,.11,.184,.22,6.47,'ocean')
            m.beam((u+sign*.61,14.4,4.8),(u+sign*.53,14.4,6.5),.14,.16,'steel')
        m.box(u,14.4,6.11,1.65,1.4,.19,'gun')
    m.group('Receiving grate')
    for j in range(42):m.box(-17.8+j*.196,9.62,.11,.093,6.03,.115,'steel')
    for v in (6.58,9.62,12.65):m.box(-13.78,v,.111,8.37,.159,.163,'yellow')
    for x in (-18.17,-9.39):
        for y in (6.47,12.76):
            m.cyl(x,y,.11,.162,1.22,'yellow')
            m.cyl(x,y,.8,.171,.167,'gun')


def hall(m):
    # Ground floor utility sleeves remain below the ribbon glazing.
    m.window_bays=[]
    m.group('Hall / podium')
    m.box(11,22.16,.11,16.83,13.31,.42,'concrete',.14)
    for z in (.53,7.64,14.38):
        m.box(11,22.16,z,16.54,12.83,.46,'ocean',.081)
        m.box(11,22.16,z+.46,16.59,12.87,.135,'bright')
    for y,side in ((15.89,0),(28.43,2)):
        m.group('Hall / pearl panels')
        for j in range(20):
            x=3.21+j*.82
            m.box(x,y,1,.813,.26,2.99,'pearl',.021)
            m.box(x,y,8.22,.813,.26,.94,'pearl',.018)
        for z,h,n in ((3.99,7.64,2),(9.16,14.38,3)):
            window(m,y,side,2.91,19.09,z,h,16,n)
    for x,sign in ((2.96,-1),(19.04,1)):
        m.group('Hall / wing')
        for v in (15.9,28.42):m.box(x,v,.53,.37,.37,14.42,'ocean')
        for z,h in ((1,2.99),(8.22,.94)):m.box(x,22.16,z,.25,12.38,h,'pearl')
        for z,h,n in ((3.99,7.64,2),(9.16,14.38,3)):
            window(m,x,sign,16.11,28.21,z,h,12,n)
    m.group('Hall / automated batch gallery')
    for i in range(4):
        for j in range(2):
            x=5.14+3.91*i
            y=18.86+j*6.26
            vessel(m,x,y,8.23,1.339,4.04,'bright','pineMix',.44)
            m.cyl(x,y,12.21,.317,1.08,'blueDrive',28)
            run(m,[(x+.65,y,11.96),(x+.65,y,13.69),(x+.65,21.82,13.69)],.112,'steel')
            m.box(x,17.09+j*10.12,14.16,3.6,.183,.11,'lamp')
    run(m,[(4.36,21.82,8.22),(4.36,21.82,13.69),(17.55,21.82,13.69),(17.55,21.82,8.22)],.152,'bright')
    for x in (5,9,13,17):
        m.box(x,22.16,.98,.26,.26,6.67,'gun')
        m.box(x,22.16,7.34,.274,12.48,.33,'steel')
    m.group('Hall / roof membrane')
    for i in range(36):m.box(11,15.97+i*.354,14.965,16.33,.348,.081,'pearl')
    for x in (2.92,19.08):
        m.box(x,22.16,15,.21,12.67,.46,'steel')
        run(m,[(x,27.98,15.16),(x,28.85,15.16),(x,28.85,.27)],.122,'steel')
    for y in (15.88,28.44):m.box(11,y,15,16.48,.19,.45,'steel')
    for x in (6.91,15.11):
        m.group('Hall / roof chiller packs')
        m.box(x,22.04,15.04,5.97,6.59,.32,'gun')
        m.box(x,22.04,15.36,5.79,6.48,1.18,'bright',.12)
        for j in range(8):
            for s in SIDES:m.box(x,22.04+s*3.254,15.43+j*.133,5.42,.092,.064,'ocean')
        for s in SIDES:
            for t in SIDES:
                u,v=x+s*1.42,22.04+t*1.54
                m.cyl(u,v,16.51,1.312,.14,'gun',48)
                m.ring(u,v,16.76,1.28,.069,'steel',n=48)
                for i in range(8):
                    a=tau*i/8
                    m.rot(u+.68*cos(a),v+.68*sin(a),16.77,1.04,.34,.065,'steel',(.23,0,a))
                for j in range(7):m.ring(u,v,16.94,.175*(j+1),.017,'galv',n=36)
    hall_buffers(m,6.75)
    m.group('Hall / receiving door')
    m.box(10.19,15.71,.56,4.21,.146,3.29,'gun')
    for n in range(21):m.box(10.19,15.613,.65+n*.142,3.91,.069,.126,'bright')
    m.box(10.19,15.48,3.71,4.35,.56,.21,'blueDrive')
    for n in range(3):m.box(10.19,14.46+n*.34,.11,4.33,.35,.183*(n+1),'concrete')


def liquids(m):
    m.group('Formulation / bund')
    m.box(12.16,-13.12,.11,12.23,15.72,.18,'concrete')
    for s in SIDES:
        m.box(12.16+s*6.04,-13.12,.28,.15,15.72,.44,'stone')
        m.box(12.16,-13.12+s*7.79,.29,12.18,.14,.43,'stone')
    deck(m,10.75,12.6,-20.34,-5.83,5.83,'blr')
    for s in SIDES:
        x=11.67+s*.858
        for v in (-20.02,-17,-11,-6.41):
            m.box(x,v,.28,.229,.234,5.43,'ocean')
            m.beam((x,v,4.3),(11.67,v,5.712),.124,.124,'steel')
    # Stair descends from the rear of the gallery, clear of the filling lines.
    for j in range(26):
        m.box(11.47,-5.83+.244*(j+.5),5.83-(j+1)*.22,1.82,.257,.093,'galv')
    for x in (10.606,12.35):
        m.beam((x,-5.83,5.69),(x,.51,.13),.17,.21,'ocean')
        rail(m,(x,-5.83,5.86),(x,.51,.2))
    for i,x in enumerate((8.40,14.95)):
        m.group('Formulation / header '+str(i))
        u=(6.20,17.14)[i]
        run(m,[(u,-18.28,7.02),(u,-7.92,7.02)],.178,'pineMix')
        for j,y in enumerate((-18.28,-13.1,-7.92)):
            label='Liquid mixer '+str(i*3+j)
            m.group(label)
            mixer(m,x,y)
            # Increase the jacket and head height together, keep the base seated.
            geo=m.parts[label]
            geo.vertices=[(x+(a-x)*1.076,y+(b-y)*1.076,.29+(z-.29)*1.36) for a,b,z in geo.vertices]
            geo.finishes=['blueDrive' if k in ('pineMix','faded') else k for k in geo.finishes]
            m.group('Formulation / header '+str(i))
            a=x+(.956 if i else -.956)
            run(m,[(u,y,7.02),(u,y,8.71),(a,y,8.71),(a,y,7.28)],.137,'bright')
            m.box(u,y+1.84 if j<2 else y-.91,.28,.16,.179,6.58,'ocean')
            m.cyl(u,y,8.01,.199,.101,'steel')
        # Independent drain manifolds run beside the deck into filling pumps.
        a=10.54 if i==0 else 12.85
        z=1.13+i*.44
        m.group('Liquid product '+str(i))
        for y in (-18.28,-13.1,-7.92):
            run(m,[(x,y,2.16),(x,y,z),(a,y,z)],.128,'bright')
        v=-25.08-1.43*i
        run(m,[(a,-7.92,z),(a,-21.01,z),(a,-21.01,.85-i*.33),
               (6.47-i*.45,-21.01,.85-i*.33),(6.47-i*.45,v,.85-i*.33),
               (6.47-i*.45,v,1.05),(7.341,v,1.05)],.117,'steel')
        for y in (-17.42,-15.18,-12.15,-8.67):m.box(a,y,.28,.132,.164,z-.39,'gun')
    filling(m,.79)
    filling_pumps(m)
    # Offset feed risers reach the two headers independently.
    utility_lines(m,[[(15.54,-2.114,3.55),(15.54,-2.114,7.02),(15.54,-4.91,7.02),(17.14,-4.91,7.02),(17.14,-7.92,7.02)],
                     [(14.55,-1.057,3.55),(14.55,-1.057,8.37),(6.20,-1.057,8.37),(6.20,-1.057,7.02),(6.20,-7.92,7.02)]])
    m.group('Formulation / utility trestles')
    for x in (6.74,12.68):
        m.box(x,-1.057,.11,.193,.193,8.107,'ocean')
        m.beam((x,-1.057,7),(x-1,-1.057,8.21),.15,.15,'steel')
    for x,y in ((15.54,-4.37),(17.14,-5.49),(6.20,-6.86)):
        m.box(x,y,.11,.188,.188,6.77,'gun')
    dry_filter(m,hood(1,14,-2.89,5.44))
    m.group('Recovery / second extraction')
    a=hood(0,14,-2.26,6.28)
    run(m,[a,(a.x,a.y,11.2),(12.58,a.y,11.2),(12.58,8.67,11.2),(12.58,8.67,8.95)],.346,'bright')
    m.box(9.56,a.y,.11,.238,.238,10.75,'ocean')
    m.box(9.56,a.y,10.64,.33,.94,.219,'steel')


def sack(m,x,y,z):
    m.m.solid([[(x+rx*cos(tau*j/20),y+ry*sin(tau*j/20),z+h) for j in range(20)]
               for h,rx,ry in ((0,.45,.31),(.08,.598,.396),(.227,.605,.396),(.32,.49,.33))],'sacking')
    m.box(x,y-.374,z+.145,.791,.031,.026,'sackTie')


def dry(m):
    # Two covered discharge conveyors converge at a bucket elevator.
    for i in (0,1):
        m.group('Discharge '+str(i))
        a=hood(i,-17,0,3.47)
        b=Vector((a.x,-22.84-i*1.07,1.96))
        trunk(m,a,b,.91,.67)
        trunk(m,b,(-18.48,b.y,1.96),.91,.67)
        for j in range(1,4):
            x=a.x+(-18.48-a.x)*j/4
            m.box(x,b.y,.11,.157,.18,1.53,'gun')
    m.group('Screens / tower')
    m.box(-18.46,-19.53,.11,1.23,10.33,1.59,'ocean',.088)
    m.box(-18.46,-23.44,1.54,1.4,2.64,.87,'steel',.08)
    m.box(-18.46,-14.44,.11,1.23,1.78,11.94,'ocean',.088)
    for j in range(8):m.box(-18.46,-14.44,.68+1.51*j,1.31,1.85,.107,'bright')
    trunk(m,(-18.46,-14.44,11.26),(-16.51,-4.07,11.26),1.06,.97)
    for y in (-11.42,-8.37,-4.36):
        m.box(-18.98,y,.11,.204,.198,10.52,'steel')
        m.box(-17.52,y,10.57,3.14,.213,.208,'ocean')
        m.beam((-18.99,y,8.55),(-16.73,y,10.57),.128,.154,'gun')
    for x in (-17.98,-15.21):
        m.group('Screens / twin inclined beds')
        trunk(m,(-16.51,-4.07,11.26),(x,-4.07,11.26),.97,.92)
        m.cyl(x,-4.07,7.23,.38,2.18,'bright',28,1.073)
        m.cyl(x,-4.07,9.41,1.073,1.86,'pearl',32)
        for s in SIDES:
            v=x+s*1.08
            for y in (-3,-8.72):
                m.box(v,y,.11,.159,.161,6.79,'ocean')
            m.beam((v,-3.18,7.34),(v,-8.83,5.43),.196,.44,'bright')
            rail(m,(v,-3.18,7.49),(v,-8.83,5.61))
        m.beam((x,-3.18,7.12),(x,-8.83,5.21),1.99,.237,'gun')
        for j in range(34):
            m.box(x,-3.31-j*.16,7.19-j*.054,1.93,.061,.094,'bright')
        drive(m,x,-8.61,5.09,'blueDrive',1.85,.421)
        m.box(x,-8.27,4.22,2.24,1.23,.55,'ocean')
        trunk(m,(x,-8.72,4.91),(-17.15,-13.62,3.95),.964,.735)
    m.group('Screens / inspection landing')
    deck(m,-19.64,-14.42,-10.57,-9.14,4.13,'fr')
    for x in (-19.51,-14.55):
        for y in (-10.46,-9.24):
            m.box(x,y,.11,.165,.175,3.91,'ocean')
            m.beam((x,y,2.53),(x+(-1 if x>-16 else 1)*1.6,y,4.02),.115,.11,'gun')
    for y in (-10.41,-9.34):
        m.cyl(-19.85,y,.11,.049,5.06,'yellow')
    for j in range(14):m.rod((-19.85,-10.41,.31+j*.289),(-19.85,-9.34,.31+j*.289),.042,'steel')
    m.group('Screens / packing belt')
    trunk(m,(-17.15,-13.62,3.95),(-17.15,-24.89,3.33),1.04,.76)
    for v in (-13.62,-18.71,-22.13):
        m.box(-17.15,v,.11,.211,.213,3.52,'ocean')
    m.box(-17.86,-25.39,.11,1.84,1.51,3.76,'pearl',.145)
    m.box(-16.27,-25.39,.11,1.67,1.51,2.04,'ocean',.087)
    m.box(-16.39,-26.14,.96,1.89,.28,1.06,'gun')
    for s in SIDES:
        m.box(-16.39+s*.581,-26.86,1.04,.137,2.16,.31,'ocean')
        m.box(-16.39+s*.581,-27.73,.11,.156,.187,.96,'steel')
    for j in range(11):
        y=-26.13-j*.166
        m.rod((-17,y,1.23),(-15.77,y,1.23),.078,'bright',16)
    # A short roller bed carries the loaded skid through a strapping portal.
    for j in range(25):
        x=-11.89+j*.167
        m.rod((x,-28.43,.186),(x,-26.59,.186),.073,'bright',16)
    for s in SIDES:
        m.box(-9.89,-27.51+s*.919,.11,4.34,.11,.16,'ocean')
        m.box(-8.31,-27.51+s*1.05,.11,1.64,.19,2.25,'ocean')
    m.box(-8.31,-27.51,2.31,1.64,2.26,.19,'bright',.049)
    m.box(-7.64,-27.51,.11,.157,2.14,2.27,'gun')
    m.group('Palletiser infeed')
    sack(m,-16.39,-26.61,1.313)
    m.group('Palletiser cases')
    for x in (-6.05,-3.18):
        for y in (-27.51,-25.55):
            if x==-6.05 and y==-27.51:continue
            for s in (-1,0,1):m.box(x+s*1.11,y,.11,.14,1.74,.185,'wood')
            for j in range(7):m.box(x,y+(j-3)*.247,.295,2.51,.217,.065,'pine')
            for h in range(6):
                for s in SIDES:
                    for t in SIDES:sack(m,x+s*.615,y+t*.405,.36+h*.32)
    m.group('Palletiser skid')
    for dx in (-.64,0,.64):m.box(-10.61+dx,-27.51,.26,.135,1.68,.059,'wood')
    for j in range(7):m.box(-10.61,-27.51+(j-3)*.238,.319,1.54,.21,.034,'pine')
    for j in range(3):
        for side in SIDES:sack(m,-10.61,-27.51+side*.399,.353+.32*j)
    m.group('Robot / guard fence')
    for y in (-29.31,-24.54):
        for j in range(8):
            x=-18.32+1.51*j
            m.box(x,y,.11,.117,.129,2.26,'yellow')
            if j<7 and (y<-29 or j>1):
                for h in range(13):m.box(x+.755,y,.36+h*.144,1.51,.036,.031,'gun')
    m.group('Robot / pedestal')
    m.cyl(-13.5,-27.51,.11,.89,.19,'steel',36)
    m.cyl(-13.5,-27.51,.3,.671,1.32,'ocean',32)
    m.cyl(-13.5,-27.51,1.62,.73,.26,'yellow',32)
    m.group('Palletiser turret',(-13.5,-27.51,0))
    m.cyl(-13.5,-27.51,1.88,.577,.54,'steel',32)
    for a,b in [((-13.5,-27.51,2.19),(-14.34,-27.51,4.28)),((-14.34,-27.51,4.28),(-16.39,-27.51,3.86))]:
        m.beam(a,b,.496,.58,'pearl')
        for p in (a,b):
            u,v,z=p
            m.rod((u,v-.393,z),(u,v+.393,z),.371,'pearl',36)
            m.rod((u,v-.412,z),(u,v+.412,z),.259,'blueDrive',32)
    m.cyl(-16.39,-27.51,3.17,.296,.681,'ocean')
    m.cyl(-16.39,-27.51,3.91,.205,.928,'blueDrive',28)
    m.group('Palletiser gripper',(-13.5,-27.51,0))
    m.cyl(-16.39,-27.51,1.74,.154,1.56,'bright')
    m.box(-16.39,-27.51,1.63,1.11,.65,.154,'gun',.052)
    m.group('Palletiser bag',(-13.5,-27.51,0))
    sack(m,-16.39,-27.51,1.313)


def animate(sc,axes):
    sc.frame_start,sc.frame_end,sc.render.fps=1,241,24
    for name,speed in axes.items():
        ob=sc.objects[name]
        ob.rotation_euler.z=ANGLE
        if not speed:continue
        for f in (0,240):
            ob.rotation_euler.x=tau*speed*f/240
            ob.keyframe_insert('rotation_euler',index=0,frame=f+1)
        for layer in ob.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    for tag in ('turret','gripper','bag'):
        ob=sc.objects['Palletiser '+tag]
        for f,turn,h in [(0,0,0),(16,0,0),(39,0,1.39),(98,-pi,1.39),(120,-pi,0),
                         (126,-pi,0),(148,-pi,1.39),(208,0,1.39),(232,0,0),(240,0,0)]:
            if tag=='bag' and f>126:break
            ob.rotation_euler.z=turn
            ob.keyframe_insert('rotation_euler',index=2,frame=f+1)
            if tag!='turret':
                ob.location.z=h
                ob.keyframe_insert('location',index=2,frame=f+1)
    # Release the bag before the empty return stroke. A fresh skid rises from
    # the indexing table and the next sack advances out of the bagger.
    def keys(name,points):
        ob=sc.objects['Palletiser '+name]
        for f,x,y,z in points:
            ob.location=(x,y,z)
            ob.keyframe_insert('location',frame=f+1)
    keys('infeed',[(0,0,0,0),(150,0,0,0),(197,0,-.9,0),(198,0,.89,0),(240,0,0,0)])
    keys('skid',[(0,0,0,0),(157,0,0,0),(197,2.12,0,0),(198,0,0,-1.28),(240,0,0,0)])
    ob=sc.objects['Palletiser bag']
    for f,x in [(157,0),(197,2.12),(198,0),(240,0)]:
        ob.rotation_euler.z=-pi if f<198 else 0
        ob.location.x=-13.5+x
        ob.keyframe_insert('rotation_euler',index=2,frame=f+1)
        ob.keyframe_insert('location',index=0,frame=f+1)
    # Do not ease across the single-frame handover in the concealed stations.
    for part in ('bag','skid','infeed'):
        action=sc.objects['Palletiser '+part].animation_data.action
        for curve in action.layers[0].strips[0].channelbags[0].fcurves:
            for k in curve.keyframe_points:
                if k.co.x>=158:k.interpolation='LINEAR'
    sc.frame_set(1)


def check(sc):
    check_windows(sc,2)
    @lru_cache(None)
    def surface(name):
        ob=sc.objects[name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [p.vertices[:] for p in ob.data.polygons],epsilon=.00002)
    def touch(a,b):return bool(surface(a).overlap(surface(b)))
    for i in range(5):
        assert touch('Service flange '+str(i),'Utility '+str(i)),i
        target=['Formulation / header 1','Formulation / header 0','Filter / solids receiver',
                'Hall / supply 0','Hall / supply 1'][i]
        assert touch('Utility '+str(i),target),target
        for j in range(i):assert not touch('Utility '+str(i),'Utility '+str(j)),(i,j)
    for i in (0,1):
        for partner in ('Silos / collector','Hood / inlet '+str(i)):
            assert touch('Weigh feed '+str(i),partner),partner
        for partner in ('Screens / tower','Hood / discharge '+str(i)):
            assert touch('Discharge '+str(i),partner),partner
    if 'audit' in ARGS:
        parts=[o.name for o in sc.objects if o.get('assembly')]
        for j,n in enumerate(parts):
            if not n.startswith(('Utility','Drive / reducer','Discharge','Weigh feed','Palletiser','Screens / packing','Recovery / second','Formulation / header','Liquid product','Drum service','Liquid mixer','Filter / exhaust','Hall / podium')):continue
            print(n,'crosses', [t for t in parts if t!=n and touch(n,t)],flush=True)
    for i in (0,1):
        header='Formulation / header '+str(i)
        line='Liquid product '+str(i)
        assert touch(line,'Filling / transfer pumps')
        for j in range(3):
            vat='Liquid mixer '+str(i*3+j)
            assert touch(header,vat) and touch(line,vat)
            assert not touch(vat,'Drive / reducer and motor 1')
    for f in range(1,241,20):
        sc.frame_set(f)
        if 40 <= f <= 101:
            for part in ('bag','gripper'):
                for fixed in ('Robot / guard fence','Screens / packing belt','Discharge 1','Palletiser skid'):
                    assert not touch('Palletiser '+part,fixed),(part,fixed,f)
        for line in (0,1):
            name='Mixing drum '+str(line)
            for ob in sc.objects:
                if not ob.get('assembly') or ob.name.startswith(('Trunnion','Drum pinion')) or ob.name==name:continue
                assert not touch(name,ob.name),(f,name,ob.name)
        surface.cache_clear()
    sc.frame_set(1)
    print('Verified services, twin feeds and discharges, 12 drum poses',flush=True)


def render(sc,views):
    for label,target,view,width,size in views:camera(sc,label,target,view,width,size)
    sc.camera=sc.objects[views[0][0]]
    if 'Coupling' in sc.objects:sc.objects['Coupling'].data.clip_start=240.10
    save(MODEL if views==VIEWS else DEST/'Attached-G2.blend')
    for label,*_ in views:
        if label not in ARGS and 'review' not in ARGS:continue
        sc.camera=sc.objects[label]
        sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
        sc.render.resolution_percentage=50 if 'draft' in ARGS else 100
        sc.cycles.samples=3 if 'draft' in ARGS else 8
        sc.render.filepath=str(DEST/(label+'.png'))
        bpy.ops.render.render(write_still=True)


VIEWS=[('Overview',(0,0,15.8),(.28,-1,.469),76,(1840,1620)),
       ('Drives',(-3,-8,5),(.44,-1,.87),43,(1510,1130)),
       ('Filling',(10,-16,5),(.89,-1,.77),32,(1370,1120)),
       ('Palletiser',(-12,-24.58,2.59),(.51,-1,.68),18,(1460,930)),
       ('Plan',(0,0,6),(0,-.001,1),67,(1180,1680))]
MOUNTED=[('Attached-G2',(-20,-2,10),(-.58,-1,1.28),150,(1890,1710)),
         ('Mounted',(-28,-26,12),(-.22,-1,1.06),99,(1700,1540)),
         ('Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))]


def build():
    PLAN.append(dict(id=KEY,grades=[[4],[6]],plot=[40,60,40],motion='Twin blending and automatic bag handling'))
    m=Studio(KEY,2)
    floor(m,False)
    axes=drums(m)
    bulk(m)
    hall(m)
    liquids(m)
    dry(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    coated_surfaces()
    spec={'pearl':(5,.19,.389),'bright':(6,.81,.24),'blueDrive':(7,.27,.3),'ocean':(7,.37,.29)}
    grain_finish({k:(*spec[k],(1.2,1.2,4),.12) for k in spec if k in matcache})
    for node in matcache['clear'].node_tree.nodes:
        if node.type=='MIX_SHADER':node.inputs[0].default_value=.03
    sc=stage(m)
    sc['grade'],sc['tech_level']=2,6
    sc['model']=KEY+'_g2'
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    sc['ports']=json.dumps(ports(KEY))
    sc['window_bays']=json.dumps(m.window_bays)
    for name,p in ports(KEY).items():
        ob=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(ob)
        ob.location=p
    animate(sc,axes)
    bpy.context.view_layer.update()
    coords=[o.matrix_world@v.co for o in sc.objects if o.get('assembly') for v in o.data.vertices]
    bounds=[(round(min(p[i] for p in coords),4),round(max(p[i] for p in coords),4)) for i in range(3)]
    print('Bounds',bounds,'triangles',tris,flush=True)
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40
    sc['bounds']=json.dumps(bounds)
    check(sc)
    render(sc,VIEWS)


def attached():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    sc['grade'],sc['tech_level']=2,6
    sc.frame_end,sc.render.fps=241,24
    core=instance(sc,DEST.parents[1]/'chemical_g2/chemical_g2.blend','Chemical Plant',(0,0,0))
    bay=instance(sc,MODEL,'Blending and Formulation',(-40,-30,0))
    errors=verify(bay,core)
    print('Mating faces',errors,flush=True)
    (DEST/'Attached-G2.json').write_text(json.dumps(dict(flange_errors_mm=errors),indent=2)+'\n')
    render(sc,MOUNTED)
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)


if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    if 'build' in ARGS:build()
    if 'attached' in ARGS:attached()
