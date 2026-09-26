"""Shops candidate builder: Machine Works and Assembly (see .asset-image/batches/modules-1/BRIEF.md).

One asset per run. Godot metres: X east, Y up, Z south. Static only, no moving groups.
The drive train is deliberately open: mitre gears, bearings and belts must read from the game cameras.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

# ---------------------------------------------------------------- materials
# Every material is the kit's token material, mapped and painted by the game factory like every other module
# family. This builder used to flatten them to the Workshop tiers' values and to bake a burgundy paint, which
# the runtime industry paint could never reach.
leather=paint('Leather')

SLOPE=.20; ANG=math.atan(SLOPE)
BRICK_L=.41; COURSE=.18                      # Workshop wall brick module

# ---------------------------------------------------------------- shared shell parts
def top_at(ys,z): return ys+SLOPE*(3.95-z)   # roof top surface

def slab(b,name,x,width,z0,z1,ys,drop,thick,m,tint=None):
    """Slab lying on the roof plane (Kit boxes bake their offset, so sloping parts are built by points)."""
    pts=[]
    for z in (z0,z1):
        yt=top_at(ys,z)-drop
        for dy in (0,-thick):
            for dx in (-width/2,width/2): pts.append((x+dx,yt+dy,z))
    faces=[(0,1,5,4),(2,3,7,6),(0,4,6,2),(1,3,7,5),(0,2,3,1),(4,5,7,6)]
    ob=surface(b,name,pts,faces,m,False)
    if tint is not None:
        for data in ob.data.color_attributes[0].data: data.color=(tint,tint,tint,1)
    return ob

def sheet_roof(b,ys,x0=-5.95,x1=5.95,count=13,z0=-3.95,z1=3.95):
    """Reclaimed corrugated sheets running down the slope, with ribs, fasteners and trims."""
    width=(x1-x0)/count; ribs=lod_pick(b,5,1,0)
    for i in range(count):
        x=x0+(i+.5)*width
        slab(b,'Salvaged_sheet',x,width-.012,z0,z1,ys,0,.055,roof,random.uniform(.74,1.12))
        for r in range(ribs):
            slab(b,'Sheet_rib',x-width/2+(r+.5)*width/ribs,.028,z0,z1,ys,-.034,.034,roof)
        if b.lod=='near':
            for z in (-2.10,1.95): b.cyl('Roof_fastener',(x,top_at(ys,z)+.012,z),.022,.028,iron,n=6)
    for x in (x0+.035,x1-.035):
        slab(b,'Roof_edge',x,.07,z0,z1,ys,-.03,.15,roof)
    for z in (z0,z1): b.box('Roof_drip_edge',(0,top_at(ys,z)-.10,z),(x1-x0,.13,.06),roof)

def purlins(b,ys,x0,x1,zs,depth=.16,width=.12):
    # Seated just under the sheets; the drop clears the sloping plane at the purlin's downhill corner.
    for z in zs:
        b.box('Purlin',((x0+x1)/2,top_at(ys,z)-.055-SLOPE*width/2-.01-depth/2,z),(x1-x0,depth,width),wood)

def sill_wall(b,name,x0,x1,z0,z1,top=1.20,face=None):
    """Low brick wall with a coping course; open framing above (the Workshop tiers' open bays)."""
    b.box(name,((x0+x1)/2,top/2,(z0+z1)/2),(x1-x0,top,z1-z0),brick,tint=.62)
    if b.lod=='far': return
    along_x=(x1-x0)>(z1-z0); span=(x1-x0) if along_x else (z1-z0)
    count=max(2,int(span/BRICK_L)) if b.lod=='near' else max(2,int(span/(BRICK_L*3)))
    step=span/count
    for i in range(count):
        c=(x0 if along_x else z0)+(i+.5)*step
        pos=(c,top-.08,(z0+z1)/2) if along_x else ((x0+x1)/2,top-.08,c)
        size=(step-.015,.15,(z1-z0)+.05) if along_x else ((x1-x0)+.05,.15,step-.015)
        b.box('Coping_brick',pos,size,brick,tint=random.uniform(.72,1.05),bevel=0)
    b.box(name+'_sill',((x0+x1)/2,top+.05,(z0+z1)/2),(x1-x0,.10,(z1-z0)+.04),wood)

def brick_face(b,x,z,sx,sz,y0,y1,side=1,along_x=None):
    """Running-bond bricks proud of a wall core on one face (side +1/-1): the face the cameras see."""
    if b.lod=='far': return
    along_x=(sx>sz) if along_x is None else along_x
    span=sx if along_x else sz
    rows=int((y1-y0)/COURSE); per=lod_pick(b,max(2,int(span/BRICK_L)),max(2,int(span/(BRICK_L*3))),0)
    for r in range(rows):
        y=y0+(r+.5)*COURSE
        base=(x if along_x else z); L=span/per
        for i in range(per+(r%2)):
            lo=max(base-span/2,base-span/2+(i-(r%2)*.5)*L); hi=min(base+span/2,lo+L if i or not r%2 else base-span/2+L*.5)
            if hi-lo<.08: continue          # running bond: half bricks at the ends, clipped to the wall
            c=(lo+hi)/2; length=hi-lo
            pos=(c,y,z+side*(sz/2+.015)) if along_x else (x+side*(sx/2+.015),y,c)
            size=(length-.014,COURSE-.024,.03) if along_x else (.03,COURSE-.024,length-.014)
            b.box('Wall_brick',pos,size,brick,tint=random.uniform(.70,1.08),bevel=0)

def boarding(b,name,x0,x1,z0,z1,y0,y1,along_x=True):
    """Vertical weatherboards on girts."""
    span=(x1-x0) if along_x else (z1-z0); count=max(2,int(span/(.26 if b.lod=='near' else .8)))
    for i in range(count):
        c=(x0 if along_x else z0)+(i+.5)*span/count
        pos=(c,(y0+y1)/2,(z0+z1)/2) if along_x else ((x0+x1)/2,(y0+y1)/2,c)
        size=(span/count-.012,y1-y0,.04) if along_x else (.04,y1-y0,span/count-.012)
        b.box(name,pos,size,wood,tint=random.uniform(.78,1.08))

def bench(b,x,z,length=2.0,along_z=True,vices=1):
    """Fitter's bench, top 0.90 above the floor."""
    sx,sz=(.75,length) if along_z else (length,.75)
    b.box('Bench_top',(x,1.04,z),(sx,.12,sz),wood,tint=1.12)
    for dx in (-sx/2+.12,sx/2-.12):
        for dz in (-sz/2+.14,sz/2-.14): b.box('Bench_leg',(x+dx,.63,z+dz),(.10,.70,.10),wood)
    b.box('Bench_stretcher',(x,.45,z),(sx-.3,.10,.10) if not along_z else (.10,.10,sz-.3),wood)
    if b.lod=='far': return
    for i in range(vices):
        vx,vz=(x-sx/2+.14,z-sz/4+i*sz/2) if along_z else (x-sx/4+i*sx/2,z-sz/2+.14)
        b.box('Vice_body',(vx,1.16,vz),(.30,.14,.26),iron)
        for d in (-.06,.08): b.box('Vice_jaw',(vx+d,1.27,vz),(.05,.16,.24),iron)
        b.cyl('Vice_screw',(vx+.22,1.16,vz),.03,.24,iron,axis='x',n=6)
    if b.lod=='near':
        b.box('Bench_drawer',(x,.84,z),(sx-.14,.22,sz-.5) if along_z else (sx-.5,.22,sz-.14),wood,tint=.82)

def drop_hanger(b,x,y_shaft,z,from_y,shaft_r=.031):
    """Drop hanger under a timber: base plate, two arms, split bearing box, adjusting screws."""
    b.box('Hanger_plate',(x,from_y+.03,z),(.34,.06,.24),iron)
    if b.lod=='far':
        b.box('Hanger_body',(x,(from_y+y_shaft)/2,z),(.08,from_y-y_shaft+.06,.14),iron); return
    for dz in (-.13,.13): b.beam('Hanger_arm',(x,from_y,z+dz),(x,y_shaft+.02,z+dz*.55),.055,iron)
    b.cyl('Hanger_box',(x,y_shaft,z),shaft_r*2.6,.22,iron,axis='x',n=lod_pick(b,12,8,6))
    if b.lod=='near': b.box('Hanger_cap',(x,y_shaft+shaft_r*2.3,z),(.16,.06,.22),iron)
    if b.lod=='near':
        for dz in (-.12,.12): b.cyl('Hanger_screw',(x,y_shaft+.11,z+dz),.022,.10,iron,n=6)
        b.cyl('Oil_cup',(x,y_shaft+.13,z),.032,.08,brass,n=6)

def web_pulley(b,name,x,y,z,diameter,face=.22,axis='x'):
    n=lod_pick(b,16,10,6)
    b.cyl(name,(x,y,z),diameter/2,face,iron,axis=axis,n=n)
    if b.lod=='near': b.cyl(name+'_hub',(x,y,z),max(.05,diameter*.16),face+.05,iron,axis=axis,n=10)

def cone_pulley(b,name,x,y,z,steps,axis='x',step=.11):
    if b.lod!='near':   # one stepped drum reads the same beyond 45 m
        b.cyl(name,(x,y,z),steps[0]/2,step*len(steps),iron,axis=axis,n=lod_pick(b,14,10,6)); return
    for i,d in enumerate(steps):
        b.cyl(name,(x+(i-(len(steps)-1)/2)*step,y,z),d/2,step-.012,iron,axis=axis,n=14)

def bevel_wheel(b,name,centre,axis,r_pitch=.28,teeth=20,toward=1,face=.10):
    """Open mitre wheel: web, hub, arms and a slanted ring of teeth, so the gearing reads as gearing."""
    u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(centre); n=lod_pick(b,16,10,8)
    b.cyl(name+'_web',tuple(c),r_pitch-.07,.05,iron,axis=axis,n=n)
    b.cyl(name+'_hub',tuple(c+a_*(-toward*.06)),.085,.20,iron,axis=axis,n=lod_pick(b,10,8,6))
    count=lod_pick(b,teeth,teeth//2,0)
    for i in range(count):
        t=i*math.tau/count; d=(u*math.cos(t)+v*math.sin(t))
        root=c+d*(r_pitch-.075)-a_*toward*.03; tip=c+d*(r_pitch+.02)+a_*toward*(face-.02)
        b.beam(name+'_tooth',tuple(root),tuple(tip),.045,iron)
    if b.lod!='far':
        for i in range(4):
            t=(i+.5)*math.tau/4; d=(u*math.cos(t)+v*math.sin(t))
            b.beam(name+'_arm',tuple(c-a_*toward*.02),tuple(c+d*(r_pitch-.09)-a_*toward*.02),.05,iron)

def gear_guard(b,name,centre,r=.40,axis='z',straps=3,spread=.30):
    """Skeleton guard: straps arch over the gears but leave the teeth visible (fenced, still legible)."""
    u,v=circle_frame(axis); c=Vector(centre)
    for s in range(straps):
        off=AXES[axis]*((s/(straps-1)-.5)*spread if straps>1 else 0)
        pts=[tuple(c+off+(u*math.cos(a)+v*math.sin(a))*r) for a in (math.pi*.02,math.pi*.28,math.pi*.5,math.pi*.72,math.pi*.98)]
        for i in range(len(pts)-1): b.beam(name,pts[i],pts[i+1],.035,iron)

# ================================================================ Machine Works
YS_MW=4.72; FLOOR=.20; Y_LINE=3.60; Y_CS=3.30; Z_LINE=-1.00; X_UP=-4.60
CHORD_TOP=4.05; CHORD_BOT=3.85; TIMBER_Z=-2.80; TIMBER_BOT=3.65
TRUSS_X=(-2.85,0,2.85)
# Roofless frame: plates on the long-side posts, tie beams on the plates and end posts.
FOOTING_TOP=.50; PLATE_TOP=3.61; POST_TOP=CHORD_BOT
TIE_X=(-5.42,)+TRUSS_X+(5.42,)
MW_POSTS=[(x,z,PLATE_TOP) for x in (-5.42,)+TRUSS_X+(5.42,) for z in (-3.62,3.62)]+\
         [(-5.42,.50,POST_TOP),(5.42,-1.30,POST_TOP),(5.42,1.30,POST_TOP)]

def mw_shell(b):
    # Floor: timber blocks on a slab, brick pads under the machines.
    if b.lod=='near':
        for i in range(18): b.box('Floor_block',(0,FLOOR-.05,-3.45+(i+.5)*7.07/18),(10.5,.10,7.07/18-.02),wood,tint=random.uniform(.80,1.10))
    else: b.box('Floor',(0,FLOOR-.05,.085),(10.5,.10,7.07),wood)
    for x,z,sx,sz in ((-1.65,-2.75,2.8,1.0),(1.55,-2.75,1.0,1.2),(4.45,-2.95,1.1,.9)):
        b.box('Machine_pad',(x,FLOOR-.02,z),(sx,.10,sz),brick,tint=.72)
    # Brick plinth course round the floor edge, kept inside the footprint edge.
    for z in (-3.82,3.82): b.box('Plinth',(0,.12,z),(11.3,.24,.30),brick,tint=.66)
    for x in (-5.78,5.78): b.box('Plinth',(x,.12,0),(.34,.24,7.64),brick,tint=.66)
    # No roof and no enclosing walls (owner rule): modular industry walls and roofs come later.
    # What stays is the frame that carries the shafting: free-standing posts on brick footings,
    # longitudinal plates, transverse tie beams, knee braces and the hanger timber.
    # Brick power pier: carries the wall-box bearing, the overhead gear bracket and the west tie beam.
    b.box('Power_pier',(-5.42,POST_TOP/2,-1.00),(.35,POST_TOP,.90),brick,tint=.60)
    brick_face(b,-5.42,-1.00,.35,.90,0,POST_TOP,side=-1)
    if b.lod=='near':
        for s in (-1,1): brick_face(b,-5.42,-1.00,.35,.90,1.30,POST_TOP,side=s,along_x=True)
    for x,z,top in MW_POSTS:
        b.box('Post_footing',(x,FOOTING_TOP/2,z),(.36,FOOTING_TOP,.36),brick,tint=.64)
        b.box('Upright',(x,(FOOTING_TOP+top)/2,z),(.24,top-FOOTING_TOP,.24),wood)
    for z in (-3.62,3.62): b.box('Tie_plate',(0,(PLATE_TOP+POST_TOP)/2,z),(11.08,POST_TOP-PLATE_TOP,.20),wood)
    for x in TIE_X: b.box('Tie_beam',(x,(POST_TOP+CHORD_TOP)/2,0),(.15,CHORD_TOP-POST_TOP,7.44),wood)
    if b.lod!='far':
        for x in TRUSS_X:
            for z in (-3.62,3.62):
                for s in (-1,1): b.beam('Knee_brace',(x+s*.12,PLATE_TOP-.39,z),(x+s*.72,PLATE_TOP,z),.09,wood)
            b.beam('Tie_brace',(x,PLATE_TOP-.36,3.50),(x,POST_TOP,2.90),.09,wood)
            b.beam('Tie_brace',(x,PLATE_TOP-.36,-3.50),(x,POST_TOP,-2.95),.09,wood)
    b.box('Hanger_timber',(0,3.75,TIMBER_Z),(10.98,.20,.15),wood)
    b.box('Entry_step',(1.42,.10,3.78),(2.45,.20,.33),wood)

def mw_drive(b):
    """Port coupling -> open mitre pair -> upright -> open mitre pair -> 120 rpm line shaft."""
    # Half coupling on the footprint edge, exactly as the shaft pieces.
    # The kit fits the mechanical port with the class half coupling; the line shaft reaches it.
    b.cyl('Coupling_hub',(-5.72,1.05,Z_LINE),.14,.16,iron,axis='x',n=lod_pick(b,12,10,6))
    bolt_circle(b,'Coupling_bolt',(-5.85,1.05,Z_LINE),'x',.155,8,.028,.06,iron)
    b.cyl('Drive_shaft',(-5.30,1.05,Z_LINE),.11,1.00,iron,axis='x',n=lod_pick(b,12,10,6))
    # Cast wall box in the brick pier, with face plates.
    b.box('Wall_box',(-5.42,1.05,Z_LINE),(.40,.46,.46),iron)
    if b.lod!='far':
        for x in (-5.62,-5.22): b.box('Wall_box_plate',(x,1.05,Z_LINE),(.04,.60,.60),iron)
    b.box('Drive_plinth',(-4.85,.35,Z_LINE),(1.10,.70,1.10),brick,tint=.66)
    pillow_block(b,'Drive_bearing',(-5.00,1.05,Z_LINE),'x',.11,iron,foot_to=.70)
    # Lower mitre pair, open: wheel on the drive shaft, wheel on the upright shaft.
    bevel_wheel(b,'Mitre_wheel',(-4.88,1.05,Z_LINE),'x',toward=1)
    bevel_wheel(b,'Mitre_pinion',(X_UP,1.33,Z_LINE),'y',toward=-1)
    # Gear stand carrying the upright's lower bearing above the gears.
    for dz in (-.34,.34):
        b.box('Gear_stand_column',(X_UP,1.10,Z_LINE+dz),(.14,1.20,.14),iron)
        if b.lod=='near': b.cyl('Stand_bolt',(X_UP,.74,Z_LINE+dz),.026,.05,iron,axis='y',n=6)
    b.box('Gear_stand_head',(X_UP,1.76,Z_LINE),(.40,.16,.86),iron)
    b.cyl('Upright_collar',(X_UP,1.90,Z_LINE),.085,.12,iron,axis='y',n=lod_pick(b,10,8,6))
    b.cyl('Upright_shaft',(X_UP,2.45,Z_LINE),.038,1.42,iron,axis='y',n=lod_pick(b,10,8,6))
    gear_guard(b,'Gear_guard',(-4.80,1.16,Z_LINE),.46,'z',3,.62)
    # Bracket off the brick pier for the overhead gearing and the first line-shaft bearing.
    b.box('Gear_bracket',(-4.85,3.02,Z_LINE),(1.10,.16,.70),iron)
    for dz in (-.26,.26): b.beam('Bracket_strut',(-5.22,2.30,Z_LINE+dz),(-4.42,2.94,Z_LINE+dz),.08,iron)
    b.box('Upright_top_bearing',(X_UP,3.12,Z_LINE),(.34,.20,.34),iron)
    if b.lod!='far': b.cyl('Oil_cup',(X_UP,3.26,Z_LINE),.034,.09,brass,n=6)
    # Upper mitre pair, open: crown on the upright, pinion on the line shaft.
    bevel_wheel(b,'Crown_wheel',(X_UP,3.32,Z_LINE),'y',toward=1)
    bevel_wheel(b,'Line_pinion',(-4.32,Y_LINE,Z_LINE),'x',toward=-1)
    pillow_block(b,'Line_bearing',(-4.90,Y_LINE,Z_LINE),'x',.031,iron,foot_to=3.10)
    gear_guard(b,'Gear_guard',(-4.46,3.66,Z_LINE),.42,'z',3,.58)
    # Line shaft at 120 rpm: two lengths, flange coupling, thrust collars, hangers.
    b.cyl('Line_shaft',(.25,Y_LINE,Z_LINE),.031,9.10,iron,axis='x',n=lod_pick(b,10,8,6))
    flange(b,'Line_coupling',(.35,Y_LINE,Z_LINE),'x',.11,.07,lod_pick(b,6,0,0),iron)
    for x in TRUSS_X: drop_hanger(b,x,Y_LINE,Z_LINE,CHORD_BOT)
    b.box('Post_bracket',(5.28,Y_LINE+.02,-1.18),(.30,.16,.50),iron)
    b.cyl('Post_bearing',(5.22,Y_LINE,Z_LINE),.075,.20,iron,axis='x',n=lod_pick(b,10,8,6))
    if b.lod!='far':
        for dx in (-.09,.09): b.cyl('Thrust_collar',(-2.85+dx,Y_LINE,Z_LINE),.055,.05,iron,axis='x',n=8)
    # Drive pulleys, countershafts, belt shifters and the seven belts.
    drives={'grindstone':(-3.17,.30),'lathe':(-1.55,.28),'shaper':(1.13,.52),'drill':(3.90,.23)}
    for name,(x,d) in drives.items(): web_pulley(b,'Line_pulley',x,Y_LINE,Z_LINE,d,.22)
    counters={'lathe':(-2.95,-1.30,-1.60,-1.49,.23,-2.50,(.28,.23,.18,.13)),
              'shaper':(.95,2.25,1.19,1.08,.46,1.95,(.30,.24,.18)),
              'drill':(3.70,5.10,3.95,3.84,.254,4.75,(.26,.22,.18,.14))}
    for name,(x0,x1,xf,xl,dia,xc,steps) in counters.items():
        b.cyl('Countershaft',((x0+x1)/2,Y_CS,TIMBER_Z),.025,x1-x0,iron,axis='x',n=lod_pick(b,10,8,6))
        drop_hanger(b,x0+.05,Y_CS,TIMBER_Z,TIMBER_BOT,.025); drop_hanger(b,x1-.05,Y_CS,TIMBER_Z,TIMBER_BOT,.025)
        web_pulley(b,'Fast_pulley',xf,Y_CS,TIMBER_Z,dia,.10); web_pulley(b,'Loose_pulley',xl,Y_CS,TIMBER_Z,dia,.10)
        cone_pulley(b,'Countershaft_cone',xc,Y_CS,TIMBER_Z,steps)
        if b.lod!='far':   # belt shifter: fork, slide bar and a pull rod the operator can reach
            b.box('Shifter_bar',((xf+xl)/2,Y_CS+.20,TIMBER_Z-.30),(.7,.05,.05),iron)
            for dz in (-.05,.05): b.beam('Shifter_fork',((xf+xl)/2,Y_CS+.18,TIMBER_Z-.28),((xf+xl)/2,Y_CS+dia/2+.03,TIMBER_Z+dz),.03,iron)
            b.cyl('Shifter_rod',((xf+xl)/2+.3,2.55,TIMBER_Z-.30),.018,1.55,iron,axis='y',n=6)
            b.box('Shifter_handle',((xf+xl)/2+.3,1.74,TIMBER_Z-.30),(.07,.16,.07),wood)
    seg=lod_pick(b,8,5,1)
    belt(b,'Belt',(-1.55,Y_LINE,Z_LINE),.14,(-1.55,Y_CS,TIMBER_Z),.115,'x',.076,.012,leather,seg)
    belt(b,'Belt',(1.13,Y_LINE,Z_LINE),.26,(1.13,Y_CS,TIMBER_Z),.23,'x',.09,.012,leather,seg)
    belt(b,'Belt',(3.90,Y_LINE,Z_LINE),.115,(3.90,Y_CS,TIMBER_Z),.127,'x',.09,.012,leather,seg)
    belt(b,'Belt',(-3.17,Y_LINE,Z_LINE),.15,(-3.17,1.00,.20),.25,'x',.09,.012,leather,seg)
    if b.lod!='far':
        belt(b,'Cone_belt',(-2.50,Y_CS,TIMBER_Z),.115,(-2.50,1.30,-2.75),.115,'x',.064,.012,leather,seg)
        belt(b,'Cone_belt',(1.95,Y_CS,TIMBER_Z),.12,(1.95,.95,-3.05),.12,'x',.076,.012,leather,seg)
        belt(b,'Cone_belt',(4.75,Y_CS,TIMBER_Z),.11,(4.75,2.15,-2.95),.11,'x',.076,.012,leather,seg)
    handrail(b,'Drive_rail',[(-5.20,-1.70),(-3.95,-1.70),(-3.95,-.40),(-5.20,-.40)],FLOOR,1.05,iron)

def mw_machines(b):
    # 16 in engine lathe: bed, headstock cone, carriage, tailstock, lead screw.
    b.box('Lathe_bed',(-1.65,.98,-2.75),(2.60,.22,.42),iron)
    for x in (-2.70,-.60): b.box('Lathe_stand',(x,.60,-2.75),(.34,.80,.52),iron)
    b.box('Lathe_headstock',(-2.62,1.28,-2.75),(.50,.42,.44),iron)
    cone_pulley(b,'Lathe_cone',-2.50,1.30,-2.75,(.28,.23,.18,.13),step=.10)
    b.cyl('Lathe_spindle',(-2.30,1.30,-2.75),.055,.30,iron,axis='x',n=lod_pick(b,10,8,6))
    b.cyl('Lathe_chuck',(-2.12,1.30,-2.75),.15,.12,iron,axis='x',n=lod_pick(b,12,10,6))
    b.box('Lathe_carriage',(-1.45,1.16,-2.75),(.44,.20,.62),iron)
    b.box('Lathe_toolpost',(-1.45,1.36,-2.83),(.14,.22,.14),iron)
    b.box('Lathe_tailstock',(-.85,1.22,-2.75),(.34,.30,.30),iron)
    b.cyl('Lead_screw',(-1.65,1.02,-2.98),.022,2.4,iron,axis='x',n=6)
    if b.lod!='far':
        b.cyl('Lathe_handwheel',(-1.45,1.12,-3.08),.13,.04,iron,axis='z',n=lod_pick(b,12,8,6))
        b.cyl('Tailstock_wheel',(-.62,1.22,-2.75),.12,.04,iron,axis='x',n=lod_pick(b,12,8,6))
    # 16 in shaping machine: column, ram, table, cone at the back.
    b.box('Shaper_column',(1.55,.80,-2.85),(.55,1.20,.80),iron)
    b.box('Shaper_ram',(1.55,1.42,-2.55),(.26,.26,1.40),iron)
    b.box('Shaper_head',(1.55,1.32,-1.95),(.24,.34,.16),iron)
    b.box('Shaper_table',(1.55,1.00,-2.12),(.42,.36,.30),iron)
    cone_pulley(b,'Shaper_cone',1.95,.95,-3.05,(.30,.24,.18),step=.12)
    if b.lod!='far': b.cyl('Shaper_feed_wheel',(1.55,1.12,-2.02),.12,.04,iron,axis='z',n=10)
    # Pillar drill: base, column, head with bevel drive, table, cone at the back.
    b.box('Drill_base',(4.45,.30,-2.95),(.75,.20,.55),iron)
    b.cyl('Drill_column',(4.62,1.35,-2.95),.10,2.10,iron,axis='y',n=lod_pick(b,12,8,6))
    b.box('Drill_head',(4.50,2.20,-2.95),(.60,.28,.30),iron)
    b.cyl('Drill_spindle',(4.28,1.90,-2.95),.05,.52,iron,axis='y',n=lod_pick(b,10,8,6))
    b.box('Drill_table',(4.24,1.00,-2.95),(.46,.08,.46),iron)
    b.box('Drill_table_arm',(4.42,1.00,-2.95),(.34,.14,.16),iron)
    cone_pulley(b,'Drill_cone',4.75,2.15,-2.95,(.26,.22,.18,.14),step=.11)
    if b.lod!='far': b.cyl('Drill_feed_wheel',(4.28,2.20,-3.14),.14,.04,iron,axis='z',n=10)
    # Sellers-type grindstone box on three wheels, belted straight off the line shaft.
    b.box('Grindstone_box',(-3.45,.63,.20),(.40,.50,1.05),iron)
    b.cyl('Grindstone',(-3.45,1.00,.20),.455,.15,brick,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Grindstone_arbor',(-3.29,1.00,.20),.035,.70,iron,axis='x',n=6)
    web_pulley(b,'Grindstone_fast',-3.23,1.00,.20,.50,.11); web_pulley(b,'Grindstone_loose',-3.11,1.00,.20,.50,.11)
    b.box('Tool_rest',(-3.45,1.30,.70),(.34,.06,.20),iron)
    if b.lod!='far':
        for dz in (-.4,.4): b.cyl('Box_wheel',(-3.62,.30,.20+dz),.10,.06,iron,axis='x',n=8)
    # Benches, racks and stock.
    bench(b,4.87,-.95,2.0); bench(b,4.87,1.25,2.0)
    if b.lod!='far':
        for y in (.60,1.20,1.80): b.box('Bar_rack_arm',(-4.95,y,2.35),(.50,.08,.08),wood)
        for z in (1.45,3.25): b.box('Bar_rack_post',(-4.95,1.20,z),(.12,2.0,.12),wood)
        for i in range(lod_pick(b,6,3,0)): b.cyl('Bar_stock',(-4.95,1.88,1.6+i*.3),.022,1.7,iron,axis='z',n=6)
        b.box('Tool_board',(-5.18,1.75,-2.70),(.08,.90,1.20),wood,tint=.88)
        for z in (-3.22,-2.18): b.box('Tool_board_leg',(-5.26,1.20,z),(.08,2.00,.08),wood)
        b.box('Parts_cabinet',(-3.90,.65,-3.15),(1.00,.90,.45),wood)
    if b.lod=='near':
        for i in range(5):
            b.box('Hanging_tool',(-5.12,1.95,-3.15+i*.22),(.05,.34,.05),iron)
            b.box('Hanging_tool',(-5.12,1.72,-3.15+i*.22),(.06,.16,.12),iron)

def machine_works(b):
    mw_shell(b); mw_drive(b); mw_machines(b)
    check_mw(b)

def check_mw(b):
    """Contract, roofless frame seating, gear meshing, hanger spans and walkway clearance."""
    bpy.context.view_layer.update()
    coupling=[o for o in b.col.objects if o.name.startswith(('Half_coupling','Coupling_'))]
    west=min((o.matrix_world@v.co).x for o in coupling for v in o.data.vertices)
    assert abs(west-port_back('mechanical_in')[0])<.05,('the line shaft must reach the kit coupling on the west edge',west)
    for o in coupling:
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            assert math.hypot(p.z-1.05,-p.y-Z_LINE)<.217,('coupling off axis',o.name)
    # Roofless frame: nothing roof-like is left, every post bears on a footing and under a plate or
    # tie beam, and the frame stays below the tie-beam tops.
    for o in b.col.objects:
        assert not o.name.startswith(('Salvaged_sheet','Sheet_rib','Roof_','Purlin','Truss','Verge_rafter','Eave_plate','North_sill','East_sill','West_sill')),('roof or wall left',o.name)
    def span(prefix,axis):
        # 'Upright' alone means the timber posts, not the drive's Upright_shaft/_collar/_top_bearing.
        own=lambda n: n.split('.')[0]=='Upright' if prefix=='Upright' else n.startswith(prefix)
        vs=[(o.matrix_world@v.co)[axis] for o in b.col.objects if own(o.name) for v in o.data.vertices]
        return min(vs),max(vs)
    assert abs(span('Upright',2)[0]-FOOTING_TOP)<.015 and abs(span('Post_footing',2)[1]-FOOTING_TOP)<.015,'posts off their footings'
    assert abs(span('Upright',2)[1]-POST_TOP)<.015,('post tops',span('Upright',2))
    assert abs(span('Tie_beam',2)[0]-POST_TOP)<.015 and abs(span('Tie_plate',2)[1]-POST_TOP)<.015,'ties not seated'
    assert span('Power_pier',2)[1]<POST_TOP+.015,'pier above the tie beam'
    for prefix in ('Upright','Tie_','Hanger_timber','Power_pier')+(('Knee_brace',) if b.lod!='far' else ()):
        assert span(prefix,2)[1]<=CHORD_TOP+.015,('frame too tall',prefix)
    # Mitre pairs: intersecting axes, and each wheel offset from the apex by its mate's pitch radius,
    # so the two pitch circles touch (1:1, R = r = 0.28).
    for (gx,gy),axis,(ax,ay) in (((-4.88,1.05),'x',(X_UP,1.05)),((X_UP,1.33),'y',(X_UP,1.05)),
                                 ((X_UP,3.32),'y',(X_UP,Y_LINE)),((-4.32,Y_LINE),'x',(X_UP,Y_LINE))):
        along,across=(gx-ax,gy-ay) if axis=='x' else (gy-ay,gx-ax)
        assert abs(abs(along)-.28)<.001 and abs(across)<.001,('mitre offset',gx,gy,axis)
    spans=[-4.90]+list(TRUSS_X)+[5.22]
    for a,c in zip(spans,spans[1:]): assert c-a<=2.87,('hanger span',a,c)
    for o in b.col.objects:   # nothing hangs into the entrance aisle
        if o.name.startswith(('Floor','Entry','Machine_pad','Plinth')): continue
        for v in o.data.vertices:
            p=o.matrix_world@v.co; x,y,z=p.x,p.z,-p.y
            assert not(.2<x<2.65 and .6<z<3.9 and .25<y<2.2),('aisle blocked',o.name)

# ================================================================ Assembly
YS_AH=5.27; FLOOR_A=.12; RAIL_TOP=4.30; Z_RUN=3.30
PIERS_N=(-5.55,-2.90,0,2.90,5.55)

def ah_shell(b):
    b.box('Paved_floor',(0,FLOOR_A-.05,0),(11.0,.10,7.0),brick,tint=.70)
    if b.lod=='near':
        for i in range(12): b.box('Paving_joint',(0,FLOOR_A-.002,-3.2+i*.58),(11.0,.01,.03),brick,tint=.5,bevel=0)
    b.box('Threshold_ramp',(0,FLOOR_A-.04,3.67),(4.9,.10,.36),iron)
    # Brick piers and pilasters carry the crane runway and the roof.
    for x in PIERS_N:
        b.box('North_pier',(x,3.05,-3.675),(.60,6.09,.35),brick,tint=.62)
        b.box('North_pilaster',(x,1.95,-3.37),(.60,3.88,.25),brick,tint=.58)
        if b.lod!='far': b.box('Corbel',(x,3.80,-3.25),(.66,.16,.14),brick,tint=.74)
        brick_face(b,x,-3.675,.60,.35,0,2.40)
    for x in (-5.55,5.55):
        b.box('South_pier',(x,2.31,3.675),(.60,4.62,.35),brick,tint=.62)
        brick_face(b,x,3.675,.60,.35,0,2.40)
    for x in (-2.90,2.90):
        b.box('Door_pier',(x,2.31,3.675),(.90,4.62,.35),brick,tint=.62)
        b.box('Door_pilaster',(x,1.95,3.37),(.90,3.88,.25),brick,tint=.58)
        brick_face(b,x,3.675,.90,.35,0,2.40)
    for z in (0,):
        for x in (-5.675,5.675): b.box('End_pier',(x,2.31,z),(.35,4.62,.60),brick,tint=.62)
    # Sill walls and boarding; open bands give daylight and show the crane.
    sill_wall(b,'North_sill',-5.25,5.25,-3.85,-3.50)
    sill_wall(b,'West_sill',-5.85,-5.50,-3.50,3.50); sill_wall(b,'East_sill',5.50,5.85,-3.50,3.50)
    sill_wall(b,'South_sill',-5.25,-3.35,3.50,3.85); sill_wall(b,'South_sill',3.35,5.25,3.50,3.85)
    boarding(b,'Cladding',-5.25,5.25,-3.80,-3.56,1.20,2.20)
    boarding(b,'Cladding',-5.50,-5.26,-3.50,3.50,1.20,4.30,along_x=False)
    boarding(b,'Cladding',5.26,5.50,-3.50,3.50,1.20,2.20,along_x=False)
    for x0,x1 in ((-5.25,-3.35),(3.35,5.25)):
        boarding(b,'Cladding',x0,x1,3.56,3.80,1.20,4.62)
    boarding(b,'Cladding',-2.45,2.45,3.56,3.80,4.20,4.62)
    for y,x0,x1 in ((2.26,-5.25,5.25),(4.36,-5.25,5.25)): b.box('Girt',((x0+x1)/2,y,-3.62),(x1-x0,.12,.12),wood)
    # No roof (owner rule): wall plates, rafters, purlins and sheets are gone. The walls, cladding
    # and doors below are still the old design; design.md now specifies an open floor with the
    # runway on free-standing columns, to be built when the owner decides.
    # Sliding doors parked open on their track.
    b.box('Door_track',(0,3.83,3.92),(10.6,.10,.06),iron)
    for x in (-3.93,3.93):
        b.box('Door_leaf',(x,1.90,3.93),(2.55,3.66,.06),wood,tint=.92)
        if b.lod!='far':
            for dx in (-.9,.9): b.cyl('Door_roller',(x+dx,3.78,3.93),.06,.05,iron,axis='z',n=8)
            for dx in (-1.1,0,1.1): b.box('Door_brace',(x+dx,1.90,3.88),(.10,3.5,.04),wood,tint=.8)

def ah_crane(b):
    """Hand travelling crane: runway on corbels, twin-girder bridge, cross shaft, low-pattern crab."""
    for z in (-Z_RUN,Z_RUN):
        b.box('Runway_stringer',(0,4.06,z),(10.5,.36,.30),wood)
        b.box('Runway_rail',(0,4.27,z),(10.5,.06,.10),iron)
        if b.lod!='far':
            for x in (-5.15,5.15): b.box('Rail_stop',(x,4.38,z),(.12,.16,.12),iron)
    for x in PIERS_N:
        b.box('Bearing_plate',(x,3.86,-Z_RUN),(.44,.04,.34),iron)
        if b.lod=='near':
            for dx in (-.14,.14): b.cyl('Plate_bolt',(x+dx,3.90,-Z_RUN),.022,.05,iron,n=6)
    for x in (-5.15,-2.90,2.90,5.15):
        b.box('Bearing_plate',(x,3.86,Z_RUN),(.44,.04,.34),iron)
    # Twin riveted girders over the door: the inner one carries the rail, the outer the wall above.
    for z,depth,y in ((Z_RUN,.55,3.96),(3.675,.45,3.97)):
        b.box('Plate_girder_web',(0,y,z),(5.50,depth,.03),iron)
        for dy in (-depth/2+.02,depth/2-.02): b.box('Girder_flange',(0,y+dy,z),(5.50,.04,.26),iron)
        if b.lod!='far':
            for x in (-2.2,-1.1,0,1.1,2.2): b.box('Girder_stiffener',(x,y,z),(.04,depth-.06,.20),iron)
    # Bridge parked over the cart jig.
    XB=.95
    for x in (XB-.40,XB+.40): i_beam(b,'Bridge_girder',(x,4.515,-3.55),(x,4.515,3.55),.25,.13,iron)
    for z in (-Z_RUN,Z_RUN):
        b.box('End_truck',(XB,4.48,z),(1.60,.32,.30),iron)
        for dx in (-.60,.60):
            b.cyl('Truck_wheel',(XB+dx,4.44,z),.14,.08,iron,axis='z',n=lod_pick(b,12,8,6))
            if b.lod!='far': b.box('Axle_box',(XB+dx,4.44,z+.17),(.18,.18,.06),iron)
    b.cyl('Cross_shaft',(XB+.70,4.56,0),.025,6.30,iron,axis='z',n=6)
    for z in (-3.05,3.05): b.cyl('Travel_pinion',(XB+.70,4.56,z),.06,.05,iron,axis='z',n=lod_pick(b,10,8,6))
    for z in (-Z_RUN,Z_RUN): b.cyl('Axle_gear',(XB+.60,4.44,z-.02),.10,.05,iron,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Travel_chain_wheel',(XB+.70,4.30,-3.00),.25,.06,iron,axis='z',n=lod_pick(b,14,10,6))
    # Low-pattern crab with the geared hoist; hook lowering a car engine into the chassis.
    b.box('Crab_frame',(XB,4.30,1.80),(1.10,.40,.60),iron)
    for dx in (-.55,.55):
        b.box('Crab_side',(XB+dx,4.20,1.80),(.06,.60,.56),iron)
        for dz in (-.22,.22): b.cyl('Crab_wheel',(XB+dx-.02,4.68,1.80+dz),.08,.06,iron,axis='z',n=lod_pick(b,10,8,6))
    b.cyl('Hoist_chain_wheel',(XB-.62,4.15,1.80),.20,.05,iron,axis='x',n=lod_pick(b,14,10,6))
    b.cyl('Traverse_chain_wheel',(XB+.62,4.15,2.05),.15,.05,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Pocket_wheel',(XB,4.02,1.80),.065,.10,iron,axis='x',n=lod_pick(b,10,8,6))
    b.box('Hook_block',(XB,2.72,1.80),(.24,.26,.18),iron)
    b.cyl('Hook',(XB,2.55,1.80),.05,.22,iron,axis='y',n=8)
    for dx in (-.07,.07): b.cyl('Load_chain',(XB+dx,3.38,1.80),.02,1.30,iron,axis='y',n=6)
    if b.lod!='far':
        for x,z,y0 in ((XB-.62,-3.00,1.05),(XB-.62,1.80,1.10),(XB+.62,2.05,1.15)):
            for dz in (-.06,.06):
                b.cyl('Hand_chain',(x,(4.0+y0)/2,z+dz),.015,4.0-y0,iron,axis='y',n=6)

def ah_stands(b):
    # Station 1: motorised-cart chassis on jig trestles, just inside the door.
    for x in (-.80,.80):
        b.box('Jig_trestle',(x,.46,1.80),(.20,.68,1.20),wood)
        if b.lod!='far':
            for dz in (-.45,.45): b.box('Jig_block',(x,.84,1.80+dz),(.26,.10,.16),iron)
    for z in (1.35,2.25): b.box('Chassis_rail',(0,.90,z),(2.60,.16,.08),iron)
    for x in (-1.05,1.05): b.box('Chassis_cross',(x,.90,1.80),(.08,.10,.90),iron)
    for x in (-1.05,1.05):
        b.cyl('Cart_axle',(x,.78,1.80),.05,1.30,iron,axis='z',n=8)
        if b.lod!='far':
            for z in (1.40,2.20): b.box('Leaf_spring',(x,.84,z),(.40,.05,.10),iron)
    b.box('Car_engine',(.95,1.56,1.80),(.60,.62,.55),iron,tint=.85)
    if b.lod!='far':
        b.box('Engine_head',(.95,1.90,1.80),(.52,.12,.48),iron)
        b.cyl('Engine_pulley',(.62,1.45,1.80),.10,.06,iron,axis='x',n=8)
        for dz in (-.22,.22): b.beam('Sling_chain',(.95,1.88,1.80+dz),(.95,2.60,1.80),.02,iron)
    for i in range(lod_pick(b,4,2,0)):
        b.cyl('Cart_wheel',(3.75+i*.12,.47,1.15),.35,.10,iron,axis='x',n=lod_pick(b,12,8,6))
    # Station 2: steam-engine bed and cylinder on sleepers; crankshaft and flywheel not yet fitted.
    for x in (-3.90,-3.00,-2.10): b.box('Sleeper',(x,.21,-1.30),(.22,.18,1.30),wood)
    b.box('Girder_bed',(-2.70,.52,-1.30),(2.40,.45,.48),iron)
    b.box('Trunk_guide',(-3.30,.82,-1.30),(.80,.16,.40),iron)
    b.cyl('Engine_cylinder',(-4.20,.97,-1.30),.22,.60,iron,axis='x',n=lod_pick(b,14,10,8))
    b.box('Valve_chest',(-4.20,1.30,-1.30),(.30,.22,.40),iron)
    if b.lod!='far':
        for x in (-4.49,-3.91): flange(b,'Cylinder_cover',(x,.97,-1.30),'x',.24,.05,lod_pick(b,6,0,0),iron)
    b.box('Main_bearing',(-1.75,.90,-1.30),(.34,.34,.44),iron)
    b.box('Crank_trestle',(-2.30,.45,-2.60),(.30,.50,1.10),wood)
    b.cyl('Crank_shaft',(-2.30,.80,-2.60),.055,1.10,iron,axis='z',n=8)
    for dz in (-.16,.16): b.cyl('Crank_web',(-2.30,.80,-2.60+dz),.16,.07,iron,axis='z',n=lod_pick(b,10,8,6))
    b.cyl('Crank_pin',(-2.30,.98,-2.60),.045,.32,iron,axis='z',n=8)   # real throw, 0.178 offset
    b.box('Flywheel_cradle',(-4.10,.30,-2.60),(.90,.36,.50),wood)
    b.cyl('Flywheel_rim',(-4.10,.87,-2.60),.70,.16,iron,axis='z',n=lod_pick(b,18,12,8))
    b.cyl('Flywheel_hub',(-4.10,.87,-2.60),.14,.22,iron,axis='z',n=lod_pick(b,10,8,6))
    if b.lod!='far':
        for p in circle_points((-4.10,.87,-2.60),'z',.60,6): b.beam('Flywheel_arm',(-4.10,.87,-2.60),p,.06,iron)
    # Station 3: marking-out table with surface plate. Station 4: fitting benches.
    b.box('Table_stand',(3.90,.55,-2.50),(1.00,.80,.70),wood)
    b.box('Surface_plate',(3.90,1.02,-2.50),(1.20,.15,.90),iron)
    if b.lod!='far':
        b.box('Angle_plate',(4.20,1.28,-2.70),(.30,.36,.22),iron)
        b.cyl('Surface_gauge',(3.60,1.28,-2.30),.02,.36,iron,n=6)
    bench(b,5.12,-.50,2.0); bench(b,5.12,1.70,2.0)
    if b.lod!='far':
        for y in (.50,1.10,1.70): b.box('Rack_shelf',(-5.22,y,1.70),(.55,.06,2.40),wood)
        for z in (.55,2.85): b.box('Rack_post',(-5.22,1.05,z),(.10,1.90,.10),wood)
        for i in range(lod_pick(b,4,2,0)): b.box('Parts_bin',(-5.22,1.26,.90+i*.55),(.44,.26,.44),iron)
        for i in range(lod_pick(b,3,1,0)): b.box('Crate',(-2.0+i*.55,.35,2.85),(.50,.46,.50),wood,tint=.9)

def assembly_hall(b):
    ah_shell(b); ah_crane(b); ah_stands(b)
    check_ah(b)

def check_ah(b):
    bpy.context.view_layer.update()
    for o in b.col.objects:   # roofless: no sheets, purlins, rafters or wall plates
        assert not o.name.startswith(('Salvaged_sheet','Sheet_rib','Roof_','Purlin','Rafter','Verge_rafter','Wind_rod','North_wall_plate','South_wall_plate')),('roof left',o.name)
    wheels=[o for o in b.col.objects if o.name.startswith('Truck_wheel')]
    low=min((o.matrix_world@v.co).z for o in wheels for v in o.data.vertices)
    assert abs(low-RAIL_TOP)<.01,('wheels off the rail',round(low,3))
    hook=[o for o in b.col.objects if o.name.startswith(('Hook','Load_chain'))]
    assert min((o.matrix_world@v.co).z for o in hook for v in o.data.vertices)>1.0,'hook too low'
    for o in b.col.objects:   # the door opening stays clear
        if o.name.startswith(('Paved_floor','Threshold','Paving')): continue
        for v in o.data.vertices:
            p=o.matrix_world@v.co; x,y,z=p.x,p.z,-p.y
            assert not(-2.40<x<2.40 and 3.30<z<4.00 and .13<y<3.55),('door blocked',o.name)

# ================================================================ Assembly ladder (shared drop-in contract)
# parts_in W [0,1] and assembly_out E [5,1] on one line at z -1.00; frame_in N [2,0] at x -1.00; all palletized at 0.80.
LINE_Z=-1.00; SPUR_X=-1.00; DECK=.80

def run_pt(axis,u,y,c):
    """Point on a conveyor that runs along `axis` ('x' or 'z'): u along the run, c the cross coordinate."""
    return (u,y,c) if axis=='x' else (c,y,u)

def run_size(axis,along,y,across):
    return (along,y,across) if axis=='x' else (across,y,along)

def roller_table(b,name,a0,a1,c,axis='x',width=.90,pitch=.25,r=.05,rail=.08,rail_depth=.16,rail_m=None,floor_top=.10,cheek=None,roller_m=None):
    """Roller conveyor with roller tops at DECK. Rails run the full length so an edge end meets the footprint edge."""
    rail_m=rail_m or wood; roller_m=roller_m or iron
    length=a1-a0; mid=(a0+a1)/2; half=width/2-rail/2
    for s in (-1,1):
        b.box(name+'_rail',run_pt(axis,mid,DECK-.02-rail_depth/2,c+s*half),run_size(axis,length,rail_depth,rail),rail_m,bevel=0)
    step=pitch*lod_pick(b,1,2,4); count=max(2,int((length-.06)/step))
    for i in range(count):
        u=a0+(length-(count-1)*step)/2+i*step
        b.cyl(name+'_roller',run_pt(axis,u,DECK-r,c),r,width-2*rail+.02,roller_m,axis='z' if axis=='x' else 'x',n=lod_pick(b,8,6,5))
    legs=[a0+.12,a1-.12]; spans=max(1,int(round((length-.24)/1.4)))
    legs=[a0+.12+k*(length-.24)/spans for k in range(spans+1)]
    for u in legs:
        for s in (-1,1): b.box(name+'_leg',run_pt(axis,u,(floor_top+DECK-.02-rail_depth)/2,c+s*half),(.08,DECK-.02-rail_depth-floor_top,.08),rail_m,bevel=0)
        if b.lod!='far': b.box(name+'_tie',run_pt(axis,u,.34,c),run_size(axis,.06,.06,width-2*rail),rail_m,bevel=0)
    if cheek is not None:
        u=a0 if cheek=='start' else a1
        b.box(name+'_end_cheek',run_pt(axis,u,DECK-.10,c),run_size(axis,.03,.20,width+.04),blue,bevel=0)

def edge_assert(b,prefix,axis,value):
    vs=[(o.matrix_world@v.co) for o in b.col.objects if o.name.startswith(prefix) for v in o.data.vertices]
    got=max(abs(v.x) if axis=='x' else abs(v.y) for v in vs)
    assert abs(got-value)<.02,('conveyor end off the footprint edge',prefix,round(got,3))

def top_assert(b,prefix,value,tol=.012):
    top=max((o.matrix_world@v.co).z for o in b.col.objects if o.name.startswith(prefix) for v in o.data.vertices)
    assert abs(top-value)<tol,('deck height',prefix,round(top,3))

def no_roof(b):
    for o in b.col.objects:
        assert not o.name.startswith(('Salvaged_sheet','Sheet_rib','Roof_','Purlin','Rafter','Truss','Cladding','Door_leaf','Wall_plate')),('roof or wall object',o.name)

def top_of(b,prefix):
    return max((o.matrix_world@v.co).z for o in b.col.objects if o.name.startswith(prefix) for v in o.data.vertices)
def bottom_of(b,prefix):
    return min((o.matrix_world@v.co).z for o in b.col.objects if o.name.startswith(prefix) for v in o.data.vertices)

# ---------------------------------------------------------------- G1: brick bench shop (TL2)
G1_FLOOR=.10; FRAME_X=(-4.45,3.95); CAP_TOP=3.35; JOIST_D=.25; TROLLEY_X=1.70

def brick_bench(b,name,x0,x1,z0,z1,top,thick,piers,face=1):
    """Brick piers with coping and a thick timber top; running-bond coursing on the face the cameras see."""
    sz=z1-z0-.10; px=.45; ptop=top-thick
    for k in range(piers):
        x=x0+px/2+.05+k*(x1-x0-px-.10)/max(1,piers-1)
        b.box(name+'_pier',(x,(G1_FLOOR+ptop)/2,(z0+z1)/2),(px,ptop-G1_FLOOR,sz),brick,tint=.64)
        if b.lod=='near':
            for side in (-1,1): brick_face(b,x,(z0+z1)/2,px,sz,G1_FLOOR,ptop,side=side,along_x=True)
    b.box(name+'_top',((x0+x1)/2,top-thick/2,(z0+z1)/2),(x1-x0,thick,z1-z0),wood,tint=1.05)

def vice_at(b,x,y,z,facing=1):
    b.box('Vice_body',(x,y+.07,z),(.26,.14,.30),iron)
    if b.lod=='far': return
    for d in (-.05,.07): b.box('Vice_jaw',(x,y+.18,z+facing*d),(.24,.16,.05),iron,bevel=0)
    b.cyl('Vice_screw',(x,y+.07,z+facing*.24),.028,.22,iron,axis='z',n=6)
    b.box('Vice_tommy_bar',(x,y+.07,z+facing*.35),(.24,.02,.02),iron,bevel=0)
    if b.lod=='near': b.box('Vice_nameplate',(x+.131,y+.07,z),(.004,.05,.12),brass,bevel=0)

def a_frame(b,x,apex_z=LINE_Z,feet=(-2.40,.40)):
    cap_bot=CAP_TOP-.30; foot_y=G1_FLOOR+.10
    tops=(apex_z-.25,apex_z+.25)
    for zf,zt in zip(feet,tops):
        b.box('Trestle_footing',(x,G1_FLOOR+.05,zf),(.44,.10,.44),brick,tint=.6,bevel=0)
        b.beam('Trestle_leg',(x,foot_y,zf),(x,cap_bot,zt),.18,wood)
    b.box('Trestle_cap',(x,cap_bot+.15,apex_z),(.30,.30,.90),wood,tint=.95)
    def at(zf,zt,y): t=(y-foot_y)/(cap_bot-foot_y); return zf+(zt-zf)*t
    zn=at(feet[0],tops[0],2.20); zs=at(feet[1],tops[1],2.20)
    b.box('Trestle_collar',(x,2.20,(zn+zs)/2),(.12,.18,zs-zn+.20),wood)
    b.box('Trestle_king_post',(x,(2.29+cap_bot)/2,apex_z),(.14,cap_bot-2.29,.14),wood)
    inward=1 if x<0 else -1
    if b.lod!='far': b.beam('Trestle_knee_brace',(x+inward*.07,2.50,apex_z),(x+inward*.95,CAP_TOP,apex_z),.10,wood)
    if b.lod=='near':
        for dz in (-.30,.30): b.cyl('Cap_bolt',(x,CAP_TOP+.01,apex_z+dz),.02,.03,iron,n=6)

def g1_hoist(b):
    x0,x1=FRAME_X[0]-.30,FRAME_X[1]+.30; yc=CAP_TOP+JOIST_D/2
    i_beam(b,'Runway_joist',(x0,yc,LINE_Z),(x1,yc,LINE_Z),JOIST_D,.13,iron)
    if b.lod!='far':
        for s in (-1,1): b.box('Joist_lining',((x0+x1)/2,yc,LINE_Z+s*.0115),(x1-x0-.2,.03,.004),blue,bevel=0)
    flange_top=CAP_TOP+.024; wr=.045; x=TROLLEY_X
    for s in (-1,1):
        b.box('Trolley_plate',(x,CAP_TOP-.04+.12,LINE_Z+s*.078),(.40,.36,.02),blue)
        for dx in (-.14,.14):
            b.cyl('Trolley_wheel',(x+dx,flange_top+wr,LINE_Z+s*.045),wr,.03,iron,axis='z',n=lod_pick(b,10,8,6))
            b.cyl('Trolley_axle',(x+dx,flange_top+wr,LINE_Z+s*.069),.014,.035,iron,axis='z',n=6)
    b.box('Trolley_spacer',(x,CAP_TOP-.13,LINE_Z),(.12,.08,.176),iron,bevel=0)
    # Geared chain block: shackle, gear case, hand wheel, hand-chain loop, load chain, hook, sling, casting.
    case_y=2.95
    b.box('Block_shackle',(x,(CAP_TOP-.17+case_y+.15)/2,LINE_Z),(.05,CAP_TOP-.17-case_y-.15+.02,.05),iron,bevel=0)
    b.cyl('Block_gear_case',(x,case_y,LINE_Z),.15,.22,iron,axis='z',n=lod_pick(b,14,10,8))
    if b.lod=='near': b.box('Block_nameplate',(x,case_y+.03,LINE_Z-.112),(.12,.06,.004),brass,bevel=0)
    wz=LINE_Z+.40      # hand wheel on an extended shaft, so the chain loop hangs clear of the casting
    b.cyl('Block_wheel_shaft',(x,case_y,(LINE_Z+.11+wz)/2),.03,wz-LINE_Z-.11+.02,iron,axis='z',n=6)
    b.cyl('Block_hand_wheel',(x,case_y,wz),.15,.03,iron,axis='z',n=lod_pick(b,14,10,8))
    chain_bottom=1.30
    for dx in (-.14,.14): b.beam('Hand_chain',(x+dx,case_y,wz),(x+dx,chain_bottom,wz),.018,iron)
    b.box('Hand_chain_bight',(x,chain_bottom,wz),(.30,.03,.03),iron,bevel=0)
    hook_y=1.95
    for dx in (-.04,.04): b.beam('Load_chain',(x+dx,case_y-.15,LINE_Z),(x+dx,hook_y+.10,LINE_Z),.022,iron)
    b.box('Hook_block',(x,hook_y+.03,LINE_Z),(.16,.16,.12),iron)
    b.beam('Hook',(x,hook_y-.05,LINE_Z),(x,hook_y-.20,LINE_Z),.05,iron)
    casting_y=1.30
    for dz in (-.22,.22): b.beam('Sling_chain',(x,hook_y-.18,LINE_Z),(x,casting_y+.20,LINE_Z+dz),.02,iron)
    b.cyl('Pump_casing',(x,casting_y,LINE_Z),.28,.56,iron,axis='x',n=lod_pick(b,16,12,8))
    for dz in (-.22,.22): b.box('Casing_lug',(x,casting_y+.24,LINE_Z+dz),(.10,.06,.06),iron,bevel=0)
    if b.lod!='far':
        for dx in (-.30,.30): b.cyl('Casing_flange',(x+dx,casting_y,LINE_Z),.31,.04,iron,axis='x',n=lod_pick(b,16,12,8))
    return {'hook_y':hook_y,'casting_bottom':casting_y-.31}

def assembly_g1(b):
    for _port in ('parts_in','frame_in','assembly_out'): port_fitting(b,_port,own_body=True,width=1.06)   # the conveyors are this builder's
    b.box('Brick_floor',(0,G1_FLOOR/2,0),(11.80,G1_FLOOR,7.80),brick,tint=.78,bevel=0)
    if b.lod=='near':
        # Brick-on-edge paving: joints both ways so it reads as brick, not boards.
        for i in range(15): b.box('Floor_joint',(0,G1_FLOOR+.002,-3.5+i*.5),(11.8,.006,.02),brick,tint=.42,bevel=0)
        for i in range(23): b.box('Floor_joint',(-5.5+i*.5,G1_FLOOR+.002,0),(.02,.006,7.8),brick,tint=.42,bevel=0)
    # Conveyors in and out, and the frame table from the north.
    roller_table(b,'Parts_table',-6.00,-3.70,LINE_Z,'x',floor_top=G1_FLOOR,cheek='end')
    roller_table(b,'Frame_table',-4.00,LINE_Z-.45,SPUR_X,'z',floor_top=G1_FLOOR,cheek='end')
    roller_table(b,'Out_table',3.70,6.00,LINE_Z,'x',floor_top=G1_FLOOR,cheek='start')
    # Receiving bench with iron wear strips flush with the rollers; erecting bench under the hoist.
    brick_bench(b,'Receiving_bench',-3.70,-.30,LINE_Z-.45,LINE_Z+.45,DECK-.03,.12,4)
    for dz in (-.30,0,.30): b.box('Wear_strip',(-2.00,DECK-.015,LINE_Z+dz),(3.40,.03,.10),iron,bevel=0)
    brick_bench(b,'Erecting_bench',.30,3.10,LINE_Z-.55,LINE_Z+.55,DECK,.14,3)
    # Loads: parts crate on the parts table, frame casting on the frame table, finished pump out.
    b.box('Parts_skid',(-5.00,DECK+.05,LINE_Z),(.95,.10,.75),wood,tint=.9)
    b.box('Parts_crate',(-5.00,DECK+.33,LINE_Z),(.80,.46,.62),wood,tint=.8)
    b.box('Frame_skid',(SPUR_X,DECK+.05,-2.60),(.75,.10,.95),wood,tint=.9)
    b.box('Frame_casting',(SPUR_X,DECK+.30,-2.60),(.55,.40,.75),iron,tint=.8)
    b.box('Out_skid',(5.00,DECK+.05,LINE_Z),(.95,.10,.75),wood,tint=.9)
    b.cyl('Finished_pump',(5.00,DECK+.42,LINE_Z),.26,.56,iron,axis='x',n=lod_pick(b,16,12,8))
    b.box('Finished_pump_base',(5.00,DECK+.13,LINE_Z),(.80,.06,.50),iron,bevel=0)
    if b.lod!='far': b.cyl('Finished_pump_pulley',(5.36,DECK+.42,LINE_Z),.18,.08,iron,axis='x',n=lod_pick(b,14,10,8))
    # Work on the erecting bench: base plate awaiting the casing, bearings, bolts and an oil can.
    b.box('Pump_base_plate',(TROLLEY_X,DECK+.04,LINE_Z),(.90,.08,.60),iron)
    if b.lod!='far':
        for dx in (-.9,-.6): b.cyl('Bearing_shell',(TROLLEY_X+dx,DECK+.07,LINE_Z+.2),.08,.12,iron,axis='x',n=lod_pick(b,10,8,6))
        b.cyl('Oil_can',(2.80,DECK+.09,LINE_Z-.3),.06,.18,brass,n=lod_pick(b,10,8,6))
    # Hoist: two A-frame trestles and the runway joist.
    for x in FRAME_X: a_frame(b,x)
    info=g1_hoist(b)
    # Fitters' benches on the south side, parts racks on the north.
    for x0,x1 in ((-5.20,-1.20),(.80,4.80)):
        brick_bench(b,'Fitting_bench',x0,x1,2.60,3.40,.92,.10,3)
        for k in range(3): vice_at(b,x0+.7+k*1.3,.92,2.72,facing=-1)
    for x0,x1 in ((-5.50,-2.10),(.30,4.60)):
        b.box('Rack_plinth',((x0+x1)/2,G1_FLOOR+.10,-3.50),(x1-x0,.20,.50),brick,tint=.6,bevel=0)
        posts=[x0+.05,(x0+x1)/2,x1-.05]
        for x in posts: b.box('Rack_upright',(x,1.25,-3.50),(.08,1.90,.50),wood,bevel=0)
        for y in (.75,1.25,1.75): b.box('Rack_shelf',((x0+x1)/2,y,-3.50),(x1-x0,.04,.50),wood,tint=.9,bevel=0)
        if b.lod!='far':
            for y in (.77,1.27):
                for i in range(lod_pick(b,6,3,0)):
                    b.box('Parts_bin',(x0+.35+i*(x1-x0-.7)/5,y+.10,-3.48),(.36,.18,.40),iron,tint=.75,bevel=0)
    if b.lod!='far':
        b.box('Tool_board',(-5.56,1.30,-3.50),(.04,.60,.46),wood,tint=.85,bevel=0)
        if b.lod=='near':
            for i in range(4): b.box('Hanging_spanner',(-5.60,1.30,-3.65+i*.10),(.02,.30,.03),iron,bevel=0)
    check_g1(b,info)

def check_g1(b,info):
    bpy.context.view_layer.update()
    edge_assert(b,'Parts_table_rail','x',6.0); edge_assert(b,'Out_table_rail','x',6.0); edge_assert(b,'Frame_table_rail','z',4.0)
    for p in ('Parts_table_roller','Frame_table_roller','Out_table_roller'): top_assert(b,p,DECK)
    top_assert(b,'Wear_strip',DECK,.005); top_assert(b,'Erecting_bench_top',DECK,.005)
    # Trolley wheels on the joist's bottom flange; joist on both caps; enough trolley travel.
    assert abs(bottom_of(b,'Trolley_wheel')-(CAP_TOP+.024))<.01,('trolley wheels off the flange',bottom_of(b,'Trolley_wheel'))
    assert abs(bottom_of(b,'Runway_joist')-CAP_TOP)<.01 and abs(top_of(b,'Trestle_cap')-CAP_TOP)<.01,'joist not on the caps'
    assert (FRAME_X[1]-.95)-(FRAME_X[0]+.95)>=6.5,'trolley travel between knee braces'
    assert info['casting_bottom']>DECK+.08,'casting must hang clear of its base plate'
    assert JOIST_D>=.25
    print('ASSEMBLY_G1_HOIST joist 10x5 in, span %.2f m, rated 0.5 t'%(FRAME_X[1]-FRAME_X[0]))
    no_roof(b)
    assert top_of(b,'')<=3.80,('too tall',top_of(b,''))

# ---------------------------------------------------------------- G2: fitting shop (TL3)
G2_FLOOR=.12; G2_COLS=(-5.40,-2.70,0,2.70,5.40); G2_CAP=3.94; G2_RAIL=4.30; G2_XB=-1.75; G2_CZ=1.30

def g2_bench(b,name,x,z,length,along_z,top=.92,floor=G2_FLOOR,vices=1,jig=False):
    sx,sz=(.75,length) if along_z else (length,.75)
    b.box(name+'_top',(x,top-.05,z),(sx,.10,sz),wood,tint=1.05)
    for dx in (-sx/2+.06,sx/2-.06):
        for dz in (-sz/2+.06,sz/2-.06): b.box(name+'_leg',(x+dx,(floor+top-.10)/2,z+dz),(.05,top-.10-floor,.05),iron,bevel=0)
    b.box(name+'_shelf',(x,.32,z),(sx-.08,.03,sz-.08),wood,tint=.85,bevel=0)
    for i in range(vices):
        vx,vz=(x+sx/2-.16,z-sz/4+i*sz/2) if along_z else (x-sx/4+i*sx/2,z-sz/2+.16)
        b.box('Vice_body',(vx,top+.07,vz),(.26,.14,.26),iron)
        if b.lod!='far':
            for d in (-.05,.07): b.box('Vice_jaw',(vx+d,top+.18,vz),(.05,.16,.24),iron,bevel=0)
    if jig:
        jx,jz=(x,z-sz/2+.9) if along_z else (x+sx/2-.5,z)
        b.box('Drill_jig_body',(jx,top+.10,jz),(.36,.20,.30),iron,tint=.8)
        b.box('Drill_jig_plate',(jx,top+.215,jz),(.40,.03,.34),blue,bevel=0)
        if b.lod=='near':
            for dx in (-.10,0,.10): b.cyl('Jig_bushing',(jx+dx,top+.245,jz),.018,.03,iron,n=6)

def g2_structure(b):
    for x in G2_COLS:
        for z in (-Z_RUN,Z_RUN):
            b.box('Column_base_plate',(x,G2_FLOOR+.02,z),(.44,.04,.44),iron,bevel=0)
            b.cyl('Column_base_ring',(x,G2_FLOOR+.115,z),.14,.15,iron,n=lod_pick(b,12,8,6))
            b.cyl('Column_shaft',(x,(G2_FLOOR+.19+G2_CAP-.14)/2,z),.10,G2_CAP-.14-G2_FLOOR-.19,iron,n=lod_pick(b,12,8,6))
            b.cyl('Column_band',(x,G2_CAP-.24,z),.115,.10,blue,n=lod_pick(b,12,8,6))
            b.box('Column_cap',(x,G2_CAP-.07,z),(.40,.14,.40),iron)
            if b.lod=='near':
                for dx in (-.16,.16):
                    for dz in (-.16,.16): b.cyl('Column_bolt',(x+dx,G2_FLOOR+.055,z+dz),.018,.03,iron,n=6)
            if b.lod!='far':
                for s in (-1,1):
                    if abs(x+s*.70)<=5.60: b.beam('Knee_brace',(x+s*.10,3.30,z),(x+s*.70,G2_CAP,z),.06,iron)
    for z in (-Z_RUN,Z_RUN):
        i_beam(b,'Runway_girder',(-5.60,G2_CAP+.15,z),(5.60,G2_CAP+.15,z),.30,.13,iron)
        b.box('Runway_rail',(0,G2_RAIL-.03,z),(11.0,.06,.06),iron,bevel=0)
        if b.lod!='far':
            for x in (-5.15,5.15): b.box('Rail_stop',(x,G2_RAIL+.08,z),(.12,.16,.12),iron,bevel=0)
    for x in (-5.40,5.40):
        b.box('Portal_tie',(x,3.70,0),(.10,.20,2*Z_RUN-.20),iron,bevel=0)
        if b.lod!='far':
            for s in (-1,1): b.beam('Portal_knee_brace',(x,3.00,s*(Z_RUN-.10)),(x,3.60,s*(Z_RUN-.70)),.06,iron)
    if b.lod!='far':
        for x0,x1 in ((-5.30,-2.80),(2.80,5.30)):
            b.beam('Tie_rod',(x0,.50,-Z_RUN),(x1,3.70,-Z_RUN),.025,iron)
            b.beam('Tie_rod',(x1,.50,-Z_RUN),(x0,3.70,-Z_RUN),.025,iron)

def g2_crane(b,XB=G2_XB,CZ=G2_CZ):
    """Early electric overhead travelling crane (TL3): twin I-beam bridge on end trucks; bridge motor and
    reducer on a girder platform driving the cross line shaft geared to one wheel of each truck; low-pattern
    crab with hoist motor, brake and rope drum, and a traverse motor; pendant control; current collectors on
    the north runway girder (inboard) and a festoon on a messenger along the bridge. Nothing electrical
    reaches the footprint edge. The crab's upper carriage hangs inboard of the girders and its lower frame
    stays below the girder soffit, so bridge-mounted gear outboard of the girders never meets it."""
    for x in (XB-.40,XB+.40): i_beam(b,'Bridge_girder',(x,4.515,-3.55),(x,4.515,3.55),.25,.13,iron)
    for z in (-Z_RUN,Z_RUN):
        b.box('End_truck',(XB,4.48,z),(1.60,.32,.30),blue)
        for dx in (-.60,.60):
            b.cyl('Truck_wheel',(XB+dx,G2_RAIL+.14,z),.14,.08,iron,axis='z',n=lod_pick(b,12,8,6))
            if b.lod!='far': b.box('Axle_box',(XB+dx,4.44,z+(.18 if z<0 else -.18)),(.18,.18,.06),iron,bevel=0)
        s=1 if z>0 else -1
        b.cyl('Travel_pinion',(XB+.70,4.56,s*3.05),.06,.05,iron,axis='z',n=lod_pick(b,10,8,6))
        b.cyl('Axle_gear',(XB+.60,4.44,s*3.05),.10,.05,iron,axis='z',n=lod_pick(b,12,8,6))
        b.cyl('Axle_stub',(XB+.60,4.44,s*3.10),.03,.12,iron,axis='z',n=6)
    b.cyl('Cross_shaft',(XB+.70,4.56,0),.025,6.30,iron,axis='z',n=6)
    if b.lod!='far':
        for z in (-1.6,1.6): b.box('Cross_shaft_bracket',(XB+.585,4.56,z),(.25,.05,.06),iron,bevel=0)
    # Bridge travel drive: platform off the east girder, motor, spur reducer on the cross shaft.
    b.box('Drive_platform',(XB+.81,4.39,-.225),(.68,.02,.75),iron,bevel=0)
    b.box('Travel_reducer',(XB+.88,4.52,-.35),(.52,.24,.20),iron)
    b.cyl('Travel_motor',(XB+.98,4.52,-.10),.12,.30,iron,axis='z',n=lod_pick(b,14,10,8))
    b.box('Travel_terminal_box',(XB+.84,4.46,-.52),(.14,.12,.12),iron,bevel=0)
    # Crab: wheels on the girder tops, carriage ties over them, hangers inboard of the girders,
    # lower frame below the soffit carrying the rope drum, hoist gear case, motor and brake.
    for dx in (-.40,.40):
        for dz in (-.22,.22):
            b.cyl('Crab_wheel',(XB+dx,4.72,CZ+dz),.08,.06,iron,axis='x',n=lod_pick(b,10,8,6))
            b.cyl('Crab_axle',(XB+dx*.875,4.72,CZ+dz),.025,.12,iron,axis='x',n=6)
    for dz in (-.36,.36): b.box('Crab_top_tie',(XB,4.77,CZ+dz),(.94,.06,.08),iron,bevel=0)
    for s in (-1,1):
        b.box('Crab_hanger',(XB+s*.30,4.58,CZ),(.04,.44,.80),iron,bevel=0)
        b.box('Crab_side',(XB+s*.55,4.155,CZ),(.06,.41,.66),iron)
    for dz in (-.30,.30): b.box('Crab_lower_tie',(XB,4.33,CZ+dz),(1.16,.06,.06),iron,bevel=0)
    b.cyl('Rope_drum',(XB,4.08,CZ),.12,1.04,iron,axis='x',n=lod_pick(b,14,10,8))
    if b.lod=='near':
        for dx in (-.35,-.20,-.05,.10,.25): b.cyl('Rope_turn',(XB+dx,4.08,CZ),.126,.03,iron,axis='x',n=14)
    b.box('Hoist_gear_case',(XB-.63,4.12,CZ),(.10,.34,.34),iron)
    b.cyl('Hoist_motor',(XB-.83,4.12,CZ),.13,.30,iron,axis='x',n=lod_pick(b,14,10,8))
    if b.lod!='far': b.cyl('Hoist_brake',(XB-1.005,4.12,CZ),.10,.05,iron,axis='x',n=lod_pick(b,12,8,6))
    b.box('Traverse_gear_case',(XB+.40,4.86,CZ+.36),(.14,.12,.12),iron,bevel=0)
    b.cyl('Traverse_motor',(XB+.58,4.86,CZ+.36),.07,.22,iron,axis='x',n=lod_pick(b,12,8,6))
    hook_y=2.72
    for dx in (-.15,.15): b.beam('Hoist_rope',(XB+dx,3.96,CZ),(XB+dx*.5,hook_y+.13,CZ),.016,iron)
    b.box('Hook_block',(XB,hook_y,CZ),(.24,.26,.18),safety_yellow)
    b.beam('Hook',(XB,hook_y-.13,CZ),(XB,hook_y-.32,CZ),.06,safety_yellow)
    # Load: a crankshaft on a two-leg sling, being lowered into the main bearing.
    ly=1.55
    for dz in (-.40,.40): b.beam('Sling_chain',(XB,hook_y-.30,CZ),(XB,ly+.05,CZ+dz),.02,iron)
    b.cyl('Crankshaft',(XB,ly,CZ),.055,1.20,iron,axis='z',n=8)
    for dz in (-.16,.16): b.cyl('Crank_web',(XB,ly+.09,CZ+dz),.16,.07,iron,axis='z',n=lod_pick(b,10,8,6))
    b.cyl('Crank_pin',(XB,ly+.178,CZ),.045,.32,iron,axis='z',n=8)
    # Pendant control hanging from the crab's lower tie.
    b.beam('Pendant_cable',(XB+.45,4.30,CZ-.30),(XB+.45,1.42,CZ-.30),.02,cable_black)
    b.box('Pendant',(XB+.45,1.30,CZ-.30),(.10,.24,.08),cabinet_grey,bevel=0)
    if b.lod=='far': return hook_y
    # Current collectors: three bars on insulators under brackets on the north runway girder, inboard.
    for k in range(8):
        x=-4.72+k*9.44/7
        b.box('Collector_bracket',(x,4.09,-3.145),(.04,.04,.31),iron,bevel=0)
        if b.lod=='near':
            for z in (-3.02,-3.08,-3.14): b.cyl('Collector_insulator',(x,4.045,z),.02,.05,cabinet_grey,n=6)
    for z in (-3.02,-3.08,-3.14): b.box('Collector_bar',(0,4.01,z),(10.20,.02,.02),iron,tint=.7,bevel=0)
    for x in (-5.10,5.10): b.box('Collector_bar_anchor',(x,4.05,-3.08),(.05,.10,.18),cabinet_grey,bevel=0)
    # Collector arm and shoe on the north truck, junction box, cable to the travel motor.
    b.box('Collector_junction',(XB-.10,4.48,-3.10),(.20,.14,.08),iron,bevel=0)
    b.beam('Collector_arm',(XB-.10,4.41,-3.10),(XB-.10,4.05,-3.08),.04,iron)
    b.box('Collector_shoe',(XB-.10,4.035,-3.08),(.16,.03,.16),iron,bevel=0)
    striped_cable(b,'Bridge_cable',[(XB,4.43,-3.06),(XB,4.34,-2.96),(XB+.52,4.34,-2.96),(XB+.52,4.48,-2.86),(XB+.52,4.48,-.62),(XB+.78,4.48,-.62)],.018,tracer=False)
    # Festoon to the crab: messenger along the bridge centre, parked loops at the north end, one loop to the crab.
    b.beam('Festoon_messenger',(XB,4.46,-3.06),(XB,4.46,3.15),.012,iron)
    for z in (-2.95,-2.80,-2.65):
        lean_tube(b,'Festoon_loop',rounded_path([(XB,4.455,z),(XB,4.30,z+.06),(XB,4.455,z+.12)],.05,2),.014,6,cable_black)
    b.box('Crab_cable_bar',(XB,4.40,CZ-.38),(.62,.05,.05),iron,bevel=0)
    b.box('Crab_junction',(XB,4.34,CZ-.38),(.12,.08,.06),iron,bevel=0)
    lean_tube(b,'Festoon_loop',rounded_path([(XB,4.455,CZ-.75),(XB,4.30,CZ-.60),(XB,4.34,CZ-.42)],.05,2),.014,6,cable_black)
    striped_cable(b,'Hoist_motor_cable',[(XB-.05,4.33,CZ-.38),(XB-.83,4.30,CZ-.38),(XB-.83,4.27,CZ-.12)],.014,tracer=False)
    return hook_y

def assembly_g2(b):
    for _port in ('parts_in','frame_in','assembly_out'): port_fitting(b,_port,own_body=True,width=1.06)   # the conveyors are this builder's
    b.box('Concrete_floor',(0,G2_FLOOR/2,0),(11.80,G2_FLOOR,7.80),concrete,tint=.95,bevel=0)
    if b.lod=='near':
        for x in (-2.95,0,2.95): b.box('Expansion_joint',(x,G2_FLOOR+.002,0),(.015,.006,7.8),concrete,tint=.6,bevel=0)
    g2_structure(b); hook_y=g2_crane(b)
    # First electrification has to read on a 6x4 open shop (accents were 0.3 %): the crane's black conductor cables
    # along the south runway girder on porcelain-style cleats, dropping to a cast-grey switchboard
    # between the south-east columns.
    for dy in (-.06,.06): pipe(b,'Crane_conductor_cable',[(-5.50,G2_CAP-.12+dy,Z_RUN+.12),(5.30,G2_CAP-.12+dy,Z_RUN+.12)],.045,cable_black)
    if b.lod!='far':
        for x in (-4.05,-1.35,1.35,4.05): b.box('Conductor_cleat',(x,G2_CAP-.12,Z_RUN+.085),(.08,.22,.05),cabinet_grey,bevel=0)
    pipe(b,'Switchboard_feeder',[(5.30,G2_CAP-.12,Z_RUN+.12),(5.30,2.10,Z_RUN+.32),(4.76,1.95,Z_RUN+.32)],.05,cable_black,bend=.15)
    b.box('Crane_switchboard',(4.10,G2_FLOOR+1.00,Z_RUN+.32),(1.60,1.90,.30),cabinet_grey)   # the south entry (x 0.25-2.45) stays clear
    if b.lod!='far':
        for x in (3.70,4.10,4.50): b.cyl('Switchboard_meter',(x,G2_FLOOR+1.55,Z_RUN+.48),.08,.02,cable_black,axis='z',n=10)
        for x in (3.80,4.40): b.box('Knife_switch',(x,G2_FLOOR+1.05,Z_RUN+.485),(.06,.22,.03),cable_black,bevel=0)
    # Powered live-roller line, chain guard on the north frame, frame spur from the north.
    roller_table(b,'Roller_line',-6.00,6.00,LINE_Z,'x',width=.94,pitch=.30,r=.045,rail=.06,rail_depth=.15,rail_m=iron,floor_top=G2_FLOOR)
    b.box('Chain_guard',(0,DECK-.10,LINE_Z-.49),(11.90,.10,.04),blue,bevel=0)
    roller_table(b,'Frame_spur',-4.00,LINE_Z-.51,SPUR_X,'z',width=.90,pitch=.30,r=.045,rail=.06,rail_depth=.15,rail_m=iron,floor_top=G2_FLOOR)
    # Drive: motor, coupling, worm reducer, chain case up to the line guard; cable on cleats to the starter.
    b.box('Motor_stand',(2.25,.195,-2.00),(.62,.15,.36),iron,bevel=0)
    b.cyl('Line_motor',(2.20,.42,-2.00),.15,.40,iron,axis='x',n=lod_pick(b,14,10,8))
    b.box('Motor_terminal_box',(2.20,.61,-2.00),(.14,.08,.12),iron,bevel=0)
    b.cyl('Motor_coupling',(2.44,.42,-2.00),.05,.08,iron,axis='x',n=8)
    b.box('Worm_reducer',(2.60,.42,-2.00),(.24,.32,.28),iron)
    b.beam('Drive_chain_case',(2.60,.42,-1.86),(2.60,DECK-.10,LINE_Z-.52),.12,blue)
    b.box('Starter_post',(3.00,(G2_FLOOR+.92)/2,-1.80),(.06,.92-G2_FLOOR,.06),iron,bevel=0)
    b.box('Starter_box',(3.00,.72,-1.80),(.22,.30,.16),iron)
    if b.lod!='far':
        striped_cable(b,'Motor_cable',[(2.20,.65,-2.00),(2.20,.66,-1.80),(2.89,.66,-1.80)],.018,tracer=False)
        if b.lod=='near':
            for x in (2.45,2.70): b.box('Cable_cleat',(x,.66,-1.80),(.03,.05,.05),iron,bevel=0)
    # Skids: jig station on the line, frame on the spur, finished motor at the out end.
    b.box('Jig_skid',(-3.60,DECK+.06,LINE_Z),(.90,.12,.70),wood,tint=.9)
    for dz in (-.36,.36): b.box('Jig_skid_edge',(-3.60,DECK+.06,LINE_Z+dz),(.90,.08,.02),blue,bevel=0)
    b.box('Jig_workpiece',(-3.60,DECK+.245,LINE_Z),(.45,.25,.40),iron,tint=.8)
    for dx in (-.26,.26):
        for dz in (-.22,.22): b.box('Jig_post',(-3.60+dx,DECK+.24,LINE_Z+dz),(.05,.24,.05),iron,bevel=0)
    b.box('Jig_plate',(-3.60,DECK+.385,LINE_Z),(.62,.05,.52),iron)
    if b.lod=='near':
        for dx in (-.12,0,.12): b.cyl('Jig_bushing',(-3.60+dx,DECK+.425,LINE_Z),.02,.03,iron,n=6)
    b.box('Frame_skid',(SPUR_X,DECK+.06,-2.70),(.70,.12,.90),wood,tint=.9)
    b.box('Frame_casting',(SPUR_X,DECK+.32,-2.70),(.50,.40,.70),iron,tint=.8)
    b.box('Out_skid',(4.80,DECK+.06,LINE_Z),(.90,.12,.70),wood,tint=.9)
    b.cyl('Finished_motor',(4.80,DECK+.42,LINE_Z),.25,.55,iron,axis='x',n=lod_pick(b,16,12,8))
    b.box('Finished_motor_feet',(4.80,DECK+.14,LINE_Z),(.46,.04,.44),iron,bevel=0)
    # Engine erecting stand (south), crankshaft on the crane hook above its main bearing.
    for x in (-3.90,-3.00,-2.10): b.box('Sleeper',(x,G2_FLOOR+.09,G2_CZ),(.22,.18,1.30),wood)
    b.box('Girder_bed',(-2.70,.52,G2_CZ),(2.40,.45,.48),iron)
    b.box('Trunk_guide',(-3.30,.82,G2_CZ),(.80,.16,.40),iron)
    b.box('Cylinder_saddle',(-4.20,(G2_FLOOR+.75)/2,G2_CZ),(.50,.75-G2_FLOOR,.40),iron,tint=.8)
    b.cyl('Engine_cylinder',(-4.20,.97,G2_CZ),.22,.60,iron,axis='x',n=lod_pick(b,14,10,8))
    b.box('Valve_chest',(-4.20,1.30,G2_CZ),(.30,.22,.40),iron)
    if b.lod!='far':
        for x in (-4.49,-3.91): b.cyl('Cylinder_cover',(x,.97,G2_CZ),.24,.05,iron,axis='x',n=lod_pick(b,14,10,8))
    b.box('Main_bearing',(-1.75,.90,G2_CZ),(.34,.34,.44),iron)
    b.box('Flywheel_cradle',(-4.10,.30,2.55),(.90,.36,.50),wood)
    b.cyl('Flywheel_rim',(-4.10,.87,2.55),.70,.16,iron,axis='z',n=lod_pick(b,18,12,8))
    b.cyl('Flywheel_hub',(-4.10,.87,2.55),.14,.22,iron,axis='z',n=lod_pick(b,10,8,6))
    if b.lod!='far':
        for p in circle_points((-4.10,.87,2.55),'z',.60,6): b.beam('Flywheel_arm',(-4.10,.87,2.55),p,.06,iron)
    # Cart chassis jig (south).
    for x in (-.80,.80):
        b.box('Jig_trestle',(x,.46,1.80),(.20,.68,1.20),wood)
        if b.lod!='far':
            for dz in (-.45,.45): b.box('Jig_block',(x,.84,1.80+dz),(.26,.08,.16),iron,bevel=0)
    for z in (1.35,2.25): b.box('Chassis_rail',(0,.96,z),(2.60,.16,.08),iron)
    for x in (-1.05,1.05):
        b.box('Chassis_cross',(x,.96,1.80),(.08,.10,.86),iron,bevel=0)
        b.cyl('Cart_axle',(x,.83,1.80),.05,1.30,iron,axis='z',n=8)
    b.box('Car_engine',(.60,1.35,1.80),(.60,.62,.55),iron,tint=.85)
    if b.lod!='far': b.box('Engine_head',(.60,1.71,1.80),(.52,.10,.48),iron,bevel=0)
    for i in range(lod_pick(b,4,2,1)):
        b.cyl('Cart_wheel',(3.78+i*.12,.47,1.15),.35,.10,iron,axis='x',n=lod_pick(b,14,10,8))
    # Benches with jigs, marking-out table, racks, crate.
    g2_bench(b,'Fitting_bench',5.12,1.20,2.0,True,vices=2)
    g2_bench(b,'Fitting_bench',4.00,2.65,2.0,False,vices=2)
    g2_bench(b,'Jig_bench',1.30,-2.55,2.0,False,vices=1,jig=True)
    b.box('Table_stand',(3.90,(G2_FLOOR+.945)/2,-2.50),(1.00,.945-G2_FLOOR,.70),wood)
    b.box('Surface_plate',(3.90,1.02,-2.50),(1.20,.15,.90),iron)
    if b.lod!='far': b.box('Angle_plate',(4.20,1.28,-2.70),(.30,.36,.22),iron,bevel=0)
    for x in (-4.95,-3.25):
        b.box('Rack_upright',(x,(G2_FLOOR+2.0)/2,-2.60),(.05,2.0-G2_FLOOR,.50),iron,bevel=0)
    for y in (.55,1.15,1.75):
        b.box('Rack_shelf',(-4.10,y,-2.60),(1.75,.03,.50),iron,bevel=0)
        if b.lod!='far':
            for i in range(lod_pick(b,3,2,0)): b.box('Parts_bin',(-4.60+i*.5,y+.12,-2.60),(.40,.22,.42),wood,tint=.8,bevel=0)
    b.box('Crate',(1.85,G2_FLOOR+.23,2.60),(.50,.46,.50),wood,tint=.9)
    check_g2(b,hook_y)

def check_g2(b,hook_y):
    bpy.context.view_layer.update()
    edge_assert(b,'Roller_line_rail','x',6.0); edge_assert(b,'Frame_spur_rail','z',4.0)
    top_assert(b,'Roller_line_roller',DECK); top_assert(b,'Frame_spur_roller',DECK)
    assert abs(bottom_of(b,'Truck_wheel')-G2_RAIL)<.01,('truck wheels off the rail',bottom_of(b,'Truck_wheel'))
    assert abs(top_of(b,'Column_cap')-G2_CAP)<.01 and abs(bottom_of(b,'Runway_girder')-G2_CAP)<.01,'girders not on the caps'
    assert abs(bottom_of(b,'Crab_wheel')-4.64)<.02,('crab wheels off the girders',bottom_of(b,'Crab_wheel'))
    spur_end=min((o.matrix_world@v.co).y for o in b.col.objects if o.name.startswith('Frame_spur_rail') for v in o.data.vertices)
    guard_n=max((o.matrix_world@v.co).y for o in b.col.objects if o.name.startswith('Chain_guard') for v in o.data.vertices)
    assert abs(-spur_end-(-guard_n))<.03 or abs(spur_end-guard_n)<.03,('spur does not meet the line',spur_end,guard_n)
    # Crane sweep: hand chains at the bridge's travel limits clear the portal ties by 0.2 m.
    # Crane at its end stop: truck end against the stop; the pendant (x = XB+0.45) clears the portal tie face,
    # and bridge-mounted drive gear stays above the portal ties and inside the footprint.
    xb_max=5.15-.06-.80
    assert 5.35-(xb_max+.45+.05)>=.08,'pendant fouls the portal at the end stop'
    assert xb_max+1.14<6.0-.3 and bottom_of(b,'Drive_platform')>3.80+.3,'bridge drive at the end stop'
    assert hook_y>2.0 and 3.96-hook_y>=.9,'hook range'
    # Crab clears everything outboard of the girders: its lower frame stays under the soffit (4.39).
    assert top_of(b,'Crab_side')<=4.37 and top_of(b,'Crab_lower_tie')<=4.37 and top_of(b,'Hoist_motor')<=4.37,'crab lower frame above the girder soffit'
    assert not any(o.name.startswith(('Hand_chain','Travel_hand','Hoist_hand','Traverse_hand','Travel_chain_wheel','Hoist_chain_wheel','Traverse_chain_wheel','Load_chain')) for o in b.col.objects),'hand-crane parts left'
    # Electrics stay inboard: nothing electrical within 0.4 m of the footprint edge.
    for o in b.col.objects:
        if not o.name.startswith(('Collector','Bridge_cable','Festoon','Pendant','Hoist_motor_cable','Travel_terminal','Crab_junction','Line_motor','Motor_cable','Starter')): continue
        for v in o.data.vertices:
            q=o.matrix_world@v.co
            assert abs(q.x)<=5.60 and abs(q.y)<=3.60,('electrics near the footprint edge',o.name)
    for o in b.col.objects:   # south entry clear
        if o.name.startswith(('Concrete_floor','Expansion')): continue
        for v in o.data.vertices:
            p=o.matrix_world@v.co; x,y,z=p.x,p.z,-p.y
            assert not(.25<x<2.45 and 3.0<z<4.0 and .13<y<3.20),('south entry blocked',o.name)
    no_roof(b)


# ---------------------------------------------------------------- G3: production line (TL4)
G3_FLOOR=.10; CELL=(-2.60,5.20,-3.85,-.35); ROBOT_L1=.90; ROBOT_L2=.85
G3_STATIONS=(-4.60,-3.20,-.20,2.00,4.20,5.55)
ROBOTS={'R1':((-.20,-2.60),(-.20,1.45,-1.00),'gripper'),'R2':((2.00,-2.60),(1.85,1.35,-.95),'screwdriver'),'R3':((4.20,-2.60),(4.30,1.30,-1.05),'probe')}

def g3_pipe(b,name,points,r=.025,m=None,bend=.10):
    lean_tube(b,name,rounded_path(points,bend,lod_pick(b,3,2,1)),r,lod_pick(b,8,6,4),m or iron)

def robot_pose(base,target):
    """Planar two-link IK, elbow up, in the vertical plane through the base axis and the wrist target."""
    bx,bz=base; S=Vector((bx,1.05,bz)); W=Vector(target)
    d=Vector((W.x-bx,0,W.z-bz)); r=d.length; dh=d/r; h=W.y-S.y; D=math.hypot(r,h)
    assert D<=ROBOT_L1+ROBOT_L2-.02,('target out of reach',base,target,D)
    a=math.atan2(h,r); c=math.acos((ROBOT_L1**2+D**2-ROBOT_L2**2)/(2*ROBOT_L1*D)); t=a+c
    E=S+dh*ROBOT_L1*math.cos(t)+Vector((0,ROBOT_L1*math.sin(t),0))
    return S,E,W,dh

def g3_robot(b,name,base,target,tool):
    bx,bz=base; S,E,W,dh=robot_pose(base,target)
    side=Vector((dh.z,0,-dh.x))    # horizontal, square to the arm plane
    b.box(name+'_floor_plate',(bx,G3_FLOOR+.02,bz),(.70,.04,.70),iron,bevel=0)
    b.box(name+'_pedestal',(bx,G3_FLOOR+.04+.175,bz),(.50,.35,.50),iron,tint=.8)
    if b.lod!='far':
        for k in range(lod_pick(b,4,2,1)):
            b.box(name+'_hazard_band',(bx,G3_FLOOR+.10+k*.07,bz),(.52,.035,.52),safety_yellow,bevel=0)
    b.cyl(name+'_turntable',(bx,.60,bz),.30,.22,blue,n=lod_pick(b,16,10,8))
    b.cyl(name+'_waist',(bx,.78,bz),.18,.16,blue,n=lod_pick(b,12,8,6))
    b.box(name+'_shoulder',tuple(S),(.42,.42,.42),blue)
    axis='x' if abs(side.x)>abs(side.z) else 'z'
    b.cyl(name+'_shoulder_motor',tuple(S+side*.30),.11,.18,blue,axis=axis,n=lod_pick(b,12,8,6))
    b.beam(name+'_upper_arm',tuple(S),tuple(E),.20,blue)
    b.cyl(name+'_elbow',tuple(E),.13,.30,blue,axis=axis,n=lod_pick(b,12,8,6))
    b.beam(name+'_forearm',tuple(E),tuple(W),.15,blue)
    if b.lod!='far':
        b.cyl(name+'_forearm_motor',tuple(E-(W-E).normalized()*.20),.09,.22,blue,axis=axis,n=lod_pick(b,10,8,6))
        b.beam(name+'_counterbalance',(bx-dh.x*.26,.82,bz-dh.z*.26),tuple(S+(E-S)*.35-side*.22),.07,iron)
        b.box(name+'_counterbalance_lug',tuple(S+(E-S)*.35-side*.16),(.06,.10,.06),iron,bevel=0)
    b.cyl(name+'_wrist',(W.x,W.y,W.z),.075,.18,iron,n=lod_pick(b,10,8,6))
    tip=W.y-.09
    if tool=='gripper':
        b.box(name+'_gripper_body',(W.x,tip-.06,W.z),(.30,.12,.16),cabinet_grey)
        for dx in (-.12,.12): b.box(name+'_finger',(W.x+dx,tip-.24,W.z),(.04,.24,.12),iron,bevel=0)
        b.box(name+'_held_frame',(W.x,tip-.30,W.z),(.20,.26,.34),iron,tint=.8)
        tip-=.43
    elif tool=='screwdriver':
        b.cyl(name+'_spindle_motor',(W.x,tip-.12,W.z),.06,.24,cabinet_grey,n=lod_pick(b,10,8,6))
        b.cyl(name+'_bit',(W.x,tip-.30,W.z),.012,.12,iron,n=6)
        tip-=.36
    else:
        b.box(name+'_probe_head',(W.x,tip-.08,W.z),(.18,.16,.18),cabinet_grey)
        b.cyl(name+'_probe',(W.x,tip-.24,W.z),.015,.16,iron,n=6)
        tip-=.32
    return {'S':S,'E':E,'W':W,'tip':tip}

def g3_guard(b):
    x0,x1,z0,z1=CELL; post=.06; y_top=2.10
    def openings(side):
        # (a0,a1) spans where the pane stops at 1.30 so conveyors pass under (tunnels)
        if side in ('w','e'): return [(LINE_Z-.46,LINE_Z+.46)]
        if side=='n': return [(SPUR_X-.46,SPUR_X+.46)]
        return []
    runs={'s':('x',x0,x1,z1),'n':('x',x0,x1,z0),'w':('z',z0,z1,x0),'e':('z',z0,z1,x1)}
    for side,(axis,a0,a1,c) in runs.items():
        n=max(2,int(math.ceil((a1-a0)/1.25))); step=(a1-a0)/n
        for k in range(n+1):
            if side in ('w','e') and k in (0,n): continue      # corners are placed by the x runs
            u=a0+k*step; b.box('Guard_post',run_pt(axis,u,(G3_FLOOR+y_top+.02)/2,c),(post,y_top+.02-G3_FLOOR,post),cabinet_grey,tint=.8,bevel=0)
        b.box('Guard_top_rail',run_pt(axis,(a0+a1)/2,y_top,c),run_size(axis,a1-a0,.04,.04),cabinet_grey,tint=.8,bevel=0)
        b.box('Guard_kick_rail',run_pt(axis,(a0+a1)/2,G3_FLOOR+.15,c),run_size(axis,a1-a0,.10,.03),safety_yellow,bevel=0)
        if b.lod=='far': continue
        for k in range(n):
            p0=a0+k*step+post/2; p1=a0+(k+1)*step-post/2
            cuts=[o for o in openings(side) if o[0]<p1 and o[1]>p0]
            segs=[(p0,p1,.20)]
            if cuts:
                o=cuts[0]; segs=[]
                if o[0]>p0+.05: segs.append((p0,o[0],.20))
                segs.append((max(p0,o[0]),min(p1,o[1]),1.30))
                if o[1]<p1-.05: segs.append((o[1],p1,.20))
            for s0,s1,yb in segs:
                b.box('Guard_glass',run_pt(axis,(s0+s1)/2,(yb+y_top-.02)/2,c),run_size(axis,s1-s0,y_top-.02-yb,.008),glass,tint=1.0,bevel=0)
                if yb>1: b.box('Tunnel_lintel',run_pt(axis,(s0+s1)/2,yb,c),run_size(axis,s1-s0,.04,.05),iron,bevel=0)   # beside a port: not yellow
    # Interlocked gate in the south fence, west end.
    if b.lod!='far':
        b.box('Gate_interlock',(x0+.12,1.20,z1+.05),(.08,.14,.06),safety_yellow,bevel=0)
        b.box('Gate_handle',(x0+.95,1.05,z1+.03),(.18,.03,.03),cabinet_grey,bevel=0)
    # Stack light on the south-west corner post.
    sx,sy,sz=x0,y_top+.02,z1
    b.cyl('Stack_light_pole',(sx,sy+.13,sz),.018,.26,iron,n=6)
    for i,m in enumerate((beacon_green,safety_yellow,blue)):
        b.cyl('Stack_light_lamp',(sx,sy+.30+i*.085,sz),.045,.08,m,n=lod_pick(b,12,8,6))
    b.cyl('Stack_light_cap',(sx,sy+.30+2*.085+.05,sz),.03,.02,cabinet_grey,n=6)


OFFICE=(-5.95,-3.40,1.60,3.70)      # open steel structure: work under, catwalk deck and a small office over
DECK_TOP=3.22; OFFICE_TOP=5.25

def g3_tower(b):
    """Two-storey steel observation structure beside the line. The ground floor is open: columns, main
    beams, knee braces and exposed joists over a kitting bench, pallet racking, a stillage and a trolley,
    so it reads walk-through from the sw camera. Above sits a plated deck edged by a catwalk with handrail
    and kick plate, a small office over the line at one corner, a plan table and a davit; an external stair
    with a half-landing climbs to the catwalk. It stands south-west of the robot cell, clear of both cameras."""
    x0,x1,z0,z1=OFFICE; deck=DECK_TOP; top=OFFICE_TOP
    col_x=(x0+.20,(x0+x1)/2,x1-.20); col_z=(z0+.18,z1-.18)
    for x in col_x:
        for z in col_z:
            b.box('Block_column',(x,(G3_FLOOR+deck-.32)/2,z),(.18,deck-.32-G3_FLOOR,.18),iron)
            b.box('Block_base_plate',(x,G3_FLOOR+.02,z),(.34,.04,.34),iron,bevel=0)
    for z in col_z: b.box('Block_beam',((x0+x1)/2,deck-.22,z),(x1-x0-.30,.20,.16),iron)
    for x in col_x: b.box('Block_cross_beam',(x,deck-.22,(z0+z1)/2),(.14,.20,z1-z0-.36),iron)
    if b.lod!='far':
        for x in col_x:
            for z in col_z:
                for s in (-1,1):
                    if x0+.30<x+s*.55<x1-.30: b.beam('Block_brace',(x+s*.09,deck-.95,z),(x+s*.55,deck-.34,z),.08,iron)
    joists=lod_pick(b,7,4,2)
    for k in range(joists):
        x=x0+.35+k*(x1-x0-.70)/max(1,joists-1)
        b.box('Block_joist',(x,deck-.11,(z0+z1)/2),(.06,.14,z1-z0-.10),iron,tint=.85,bevel=0)
    plate(b,'Deck_plate',((x0+x1)/2,deck-.02,(z0+z1)/2),(x1-x0,.04,z1-z0),iron)
    # Catwalk: kick plate and handrail round the deck, with the gap where the stair lands.
    for z in (z0+.02,z1-.02): b.box('Catwalk_kick',((x0+x1)/2,deck+.06,z),(x1-x0,.12,.03),safety_yellow,bevel=0)
    b.box('Catwalk_kick',(x0+.02,deck+.06,(z0+z1)/2),(.03,.12,z1-z0),safety_yellow,bevel=0)
    b.box('Catwalk_kick',(x1-.02,deck+.06,(z0+z1)/2+.45),(.03,.12,z1-z0-.90),safety_yellow,bevel=0)
    handrail(b,'Catwalk_rail',[(x1-.04,z0+.04),(x0+.04,z0+.04),(x0+.04,z1-.04),(x1-.04,z1-.04),(x1-.04,z1-.50)],deck,1.05,safety_yellow,post_spacing=1.1)
    # Office over the line: glazed front (north), solid back and sides, door onto the catwalk.
    ox0,ox1,oz0,oz1=x0+.10,x0+1.40,z1-1.15,z1-.10
    for x in (ox0+.06,ox1-.06):
        for z in (oz0+.06,oz1-.06): b.box('Office_post',(x,(deck+top)/2,z),(.10,top-deck,.10),cabinet_grey,bevel=0)
    b.box('Office_back',((ox0+ox1)/2,(deck+top)/2,oz1-.04),(ox1-ox0,top-deck,.08),cabinet_grey,tint=.8,bevel=0)
    b.box('Office_side',(ox0+.04,(deck+top)/2,(oz0+oz1)/2),(.08,top-deck,oz1-oz0),cabinet_grey,tint=.8,bevel=0)
    b.box('Office_front_spandrel',((ox0+ox1)/2,deck+.32,oz0+.04),(ox1-ox0,.60,.08),cabinet_grey,tint=.85,bevel=0)
    b.box('Office_front_head',((ox0+ox1)/2,top-.20,oz0+.04),(ox1-ox0,.38,.08),cabinet_grey,tint=.85,bevel=0)
    b.box('Office_door',(ox1-.04,deck+.98,(oz0+oz1)/2),(.08,1.96,.76),cabinet_grey,tint=.7,bevel=0)
    if b.lod!='far':
        b.box('Office_glass',((ox0+ox1)/2,deck+1.32,oz0+.04),(ox1-ox0-.20,1.20,.02),glass,tint=1.0,bevel=0)
        b.box('Office_desk',((ox0+ox1)/2,deck+.78,oz0+.34),(1.00,.05,.40),cabinet_grey,bevel=0)
        b.box('Office_screen',((ox0+ox1)/2,deck+1.06,oz0+.16),(.34,.22,.01),beacon_green,bevel=0)
        b.box('Office_handle',(ox1+.02,deck+.95,(oz0+oz1)/2+.28),(.04,.05,.18),iron,bevel=0)
    b.box('Office_roof',((ox0+ox1)/2,top+.06,(oz0+oz1)/2),(ox1-ox0+.12,.12,oz1-oz0+.12),cabinet_grey,tint=.9)
    # Deck furniture: plan table, a parts bin and a davit over the line.
    b.box('Deck_table_top',(x0+1.95,deck+.86,z1-.55),(.90,.05,.60),iron,tint=.9,bevel=0)
    for dx in (-.40,.40):
        for dz in (-.24,.24): b.box('Deck_table_leg',(x0+1.95+dx,deck+.44,z1-.55+dz),(.05,.84,.05),cabinet_grey,bevel=0)
    b.box('Deck_bin',(x0+1.95,deck+.20,z1-1.35),(.52,.32,.44),safety_yellow,tint=.8,bevel=0)
    dx_,dz_=x1-.42,z0+.42
    b.cyl('Davit_post',(dx_,deck+.70,dz_),.09,1.40,iron,n=lod_pick(b,12,8,6))
    b.beam('Davit_jib',(dx_,deck+1.32,dz_),(dx_,deck+1.24,dz_-1.05),.09,iron)
    b.beam('Davit_stay',(dx_,deck+1.30,dz_),(dx_,deck+1.26,dz_-.55),.05,iron)
    b.box('Davit_hook_block',(dx_,deck+.92,dz_-1.02),(.12,.20,.12),cabinet_grey,bevel=0)
    b.beam('Davit_rope',(dx_,deck+1.22,dz_-1.02),(dx_,deck+1.02,dz_-1.02),.014,iron)
    # Ground floor, open: kitting bench, pallet racking, a stillage of sub-assemblies and a parts trolley.
    b.box('Crib_bench_top',(x0+.95,.92,z0+.55),(1.40,.06,.70),iron,tint=.9,bevel=0)
    for dx in (-.62,.62):
        for dz in (-.28,.28): b.box('Crib_bench_leg',(x0+.95+dx,(G3_FLOOR+.89)/2,z0+.55+dz),(.06,.89-G3_FLOOR,.06),cabinet_grey,bevel=0)
    if b.lod!='far':
        for i in range(lod_pick(b,3,2,0)): b.box('Crib_bin',(x0+.45+i*.48,1.06,z0+.40),(.40,.22,.34),safety_yellow,tint=.8,bevel=0)
        b.box('Crib_subassembly',(x0+1.35,1.12,z0+.70),(.40,.34,.44),iron,tint=.8)
    for k in range(2):
        rx=x0+1.05+k*1.10
        for dx in (-.50,.50): b.box('Rack_upright',(rx+dx,(G3_FLOOR+2.40)/2,z1-.55),(.07,2.40-G3_FLOOR,.07),cabinet_grey,bevel=0)
        for y in (1.15,1.95):
            for dz in (-.36,.36): b.box('Rack_beam',(rx,y,z1-.55+dz),(1.04,.09,.06),safety_yellow,tint=.85,bevel=0)
            if b.lod!='far':
                b.box('Rack_pallet',(rx,y+.10,z1-.55),(.92,.10,.72),iron,tint=.7,bevel=0)
                b.box('Rack_crate',(rx,y+.36,z1-.55),(.80,.42,.62),cabinet_grey,tint=.85,bevel=0)
    b.box('Stillage_base',(x1-.65,.22,z0+.95),(.90,.14,.70),safety_yellow,tint=.75,bevel=0)
    for dx in (-.42,.42):
        for dz in (-.32,.32): b.box('Stillage_post',(x1-.65+dx,.62,z0+.95+dz),(.05,.66,.05),iron,bevel=0)
    if b.lod!='far':
        for i in range(2): b.box('Stillage_part',(x1-.85+i*.40,.44,z0+.95),(.32,.28,.44),iron,tint=.85)
    b.box('Trolley_shelf',(x1-.60,.62,z1-.75),(.70,.04,.48),cabinet_grey,bevel=0)
    b.box('Trolley_shelf',(x1-.60,.28,z1-.75),(.70,.04,.48),cabinet_grey,bevel=0)
    for dx in (-.30,.30):
        for dz in (-.20,.20): b.box('Trolley_post',(x1-.60+dx,.46,z1-.75+dz),(.03,.40,.03),cabinet_grey,bevel=0)
    if b.lod!='far':
        b.box('Trolley_handle',(x1-.28,.78,z1-.75),(.03,.34,.44),cabinet_grey,bevel=0)
        for dx in (-.26,.26):
            for dz in (-.17,.17): b.cyl('Trolley_castor',(x1-.60+dx,.14,z1-.75+dz),.05,.03,iron,axis='x',n=8)
    # External steel stair with a half-landing, handrails both sides, up to the catwalk.
    half=1.70; sx=x1+.26
    n1=lod_pick(b,8,4,2); n2=lod_pick(b,8,4,2)
    for k in range(n1):
        b.box('Stair_tread',(sx,G3_FLOOR+(k+1)*(half-G3_FLOOR)/n1,3.62-k*.80/n1),(.52,.05,.80/n1+.04),iron,tint=.85,bevel=0)
    platform(b,'Stair_landing',sx-.26,sx+.26,2.38,2.82,half,iron)
    for k in range(n2):
        b.box('Stair_tread',(sx,half+(k+1)*(deck-half)/n2,2.34-k*.72/n2),(.52,.05,.72/n2+.04),iron,tint=.85,bevel=0)
    for dx in (-.26,.26):
        b.beam('Stair_stringer',(sx+dx,G3_FLOOR+.06,3.66),(sx+dx,half+.04,2.80),.07,iron)
        b.beam('Stair_stringer',(sx+dx,half+.04,2.40),(sx+dx,deck+.04,1.58),.07,iron)
    handrail(b,'Stair_rail',[(sx+.26,3.64),(sx+.26,1.60)],half+.30,1.00,safety_yellow,post_spacing=.85)
    handrail(b,'Stair_rail',[(sx-.26,3.64),(sx-.26,2.86)],half+.30,1.00,safety_yellow,post_spacing=.85)

def assembly_g3(b):
    for _port in ('parts_in','frame_in','assembly_out'): port_fitting(b,_port,own_body=True,width=0.8)   # the conveyors are this builder's
    b.box('Concrete_floor',(0,G3_FLOOR/2,0),(11.80,G3_FLOOR,7.80),concrete,tint=.95,bevel=0)
    if b.lod!='far':
        x0,x1,z0,z1=CELL
        b.box('Walkway_line',((x0+x1)/2,G3_FLOOR+.002,z1+.20),(x1-x0+.40,.004,.06),safety_yellow,bevel=0)
        b.box('Walkway_line',(-1.30,G3_FLOOR+.002,1.60),(3.20,.004,.06),safety_yellow,bevel=0)
    # Pallet conveyor: grey profiles, dark twin belts, legs, head drive under a burgundy cover.
    for s in (-1,1):
        b.box('Pallet_line_profile',(0,.68,LINE_Z+s*.40),(12.0,.12,.08),cabinet_grey,bevel=0)
        b.box('Pallet_line_belt',(0,.75,LINE_Z+s*.36),(11.9,.02,.06),iron,tint=.45,bevel=0)
    for k in range(9):
        x=-5.85+k*11.70/8
        for s in (-1,1): b.box('Pallet_line_leg',(x,(G3_FLOOR+.62)/2,LINE_Z+s*.40),(.06,.62-G3_FLOOR,.06),cabinet_grey,bevel=0)
        if b.lod!='far': b.box('Pallet_line_tie',(x,.30,LINE_Z),(.05,.05,.74),cabinet_grey,bevel=0)
    b.cyl('Line_gearmotor',(5.40,.60,LINE_Z-.56),.09,.24,cabinet_grey,axis='z',n=lod_pick(b,12,8,6))
    b.box('Line_drive_cover',(5.40,.68,LINE_Z-.46),(.36,.20,.04),cabinet_grey,bevel=0)
    for i,x in enumerate(G3_STATIONS):
        b.box('Pallet_plate',(x,.78,LINE_Z),(.64,.04,.64),iron,tint=.9)
        if i<5: b.box('Stop_lift_unit',(x,.66,LINE_Z),(.30,.12,.30),cabinet_grey,bevel=0)
        if b.lod=='near':
            for dx in (-.24,.24): b.cyl('Locating_pin',(x+dx,.83,LINE_Z-.24),.015,.06,iron,n=6)
            for dz in (-.22,.22): b.box('Toggle_clamp',(x+.24,.845,LINE_Z+dz),(.10,.05,.04),safety_yellow if abs(x+.24)<HALF_X-1.15 else iron,bevel=0)   # plain within 1 m of a port
    # Progressive build on the pallets: frame, frame + stator, + end shield, finished motor.
    for x,stage in ((-4.60,0),(-3.20,1),(-.20,0),(2.00,2),(4.20,3),(5.55,3)):
        if x==-.20: continue         # R1 is setting this frame down
        b.box('Work_frame',(x,.95,LINE_Z),(.34,.26,.40),iron,tint=.8)
        if stage>=1: b.cyl('Work_stator',(x,1.02,LINE_Z),.15,.30,iron,axis='x',n=lod_pick(b,12,8,6))
        if stage>=2: b.cyl('Work_end_shield',(x+.17,1.02,LINE_Z),.16,.04,cabinet_grey,axis='x',n=lod_pick(b,12,8,6))
        if stage>=3: b.box('Work_terminal_box',(x,1.20,LINE_Z),(.14,.08,.12),cabinet_grey,bevel=0)
    # Frame spur from frame_in: belt conveyor into the cell.
    for s in (-1,1):
        b.box('Spur_profile',(SPUR_X+s*.40,.68,(-4.0+LINE_Z-.44)/2),(.08,.12,4.0+LINE_Z-.44),cabinet_grey,bevel=0)
    b.box('Spur_belt',(SPUR_X,.78,(-4.0+LINE_Z-.44)/2),(.72,.04,4.0+LINE_Z-.44-.04),iron,tint=.45,bevel=0)
    for z in (-3.80,-2.60):
        for s in (-1,1): b.box('Spur_leg',(SPUR_X+s*.40,(G3_FLOOR+.62)/2,z),(.06,.62-G3_FLOOR,.06),cabinet_grey,bevel=0)
    b.box('Spur_frame',(SPUR_X,.95,-3.20),(.34,.26,.40),iron,tint=.8)
    # Robot cell.
    g3_guard(b)
    poses={name:g3_robot(b,name,base,target,tool) for name,(base,target,tool) in ROBOTS.items()}
    # Bowl feeder for R2 and its pick nest.
    b.box('Feeder_stand',(2.95,(G3_FLOOR+.95)/2,-3.30),(.60,.95-G3_FLOOR,.60),cabinet_grey)
    b.cyl('Feeder_bowl',(2.95,1.04,-3.30),.25,.18,iron,n=lod_pick(b,16,12,8))
    if b.lod!='far': b.cyl('Feeder_bowl_rim',(2.95,1.14,-3.30),.27,.03,iron,n=lod_pick(b,16,12,8))
    nest=(2.60,.93,-2.05)
    b.box('Pick_nest_post',(nest[0],(G3_FLOOR+.88)/2,nest[2]),(.06,.88-G3_FLOOR,.06),iron,bevel=0)
    b.box('Pick_nest',nest,(.16,.10,.16),cabinet_grey,bevel=0)
    b.beam('Feeder_track',(2.85,1.12,-3.08),(nest[0],nest[1]+.05,nest[2]-.07),.05,iron)
    # Robot controllers outside the cell; cable-trench covers to each robot base.
    for x in (-5.40,-4.60,-3.80):
        b.box('Robot_controller',(x,G3_FLOOR+.90,-3.60),(.75,1.80,.55),cabinet_grey)
        if b.lod=='near':
            for y in (.5,1.5): b.box('Controller_vent',(x,y,-3.32),(.40,.12,.01),iron,bevel=0)
    if b.lod!='far':
        b.box('Trench_cover',(-.10,G3_FLOOR+.006,-3.15),(7.60,.012,.30),iron,tint=.7,bevel=0)
        for name,((bx,bz),_,_) in ROBOTS.items(): b.box('Trench_cover',(bx,G3_FLOOR+.006,(bz-.35-3.00)/2),(.30,.012,abs(-3.00-(bz-.35))),iron,tint=.7,bevel=0)
    # Compressor on its receiver; air main to the tool rail.
    rx,ry,rz=-4.30,.55,-2.30
    b.cyl('Air_receiver',(rx,ry,rz),.25,1.40,cabinet_grey,axis='x',n=lod_pick(b,16,12,8))
    for dx in (-.72,.72): b.cyl('Receiver_head',(rx+dx,ry,rz),.21,.06,cabinet_grey,axis='x',n=lod_pick(b,14,10,8))
    for dx in (-.50,.50): b.box('Receiver_saddle',(rx+dx,(G3_FLOOR+ry-.18)/2,rz),(.12,ry-.18-G3_FLOOR,.40),iron,bevel=0)
    b.box('Compressor_plate',(rx-.05,.82,rz),(.90,.04,.40),iron,bevel=0)
    b.cyl('Compressor_motor',(rx-.35,.97,rz),.12,.35,cabinet_grey,axis='x',n=lod_pick(b,12,8,6))
    b.box('Compressor_pump',(rx+.25,.99,rz),(.30,.30,.30),iron)
    b.box('Compressor_belt_guard',(rx-.05,.97,rz+.17),(.80,.22,.04),cabinet_grey,bevel=0)
    g3_pipe(b,'Compressor_discharge',[(rx+.40,1.05,rz),(rx+.55,1.05,rz),(rx+.55,ry+.22,rz)],.022)
    if b.lod!='far':
        b.cyl('Safety_valve',(rx-.55,ry+.30,rz),.03,.12,iron,n=8)
        b.cyl('Receiver_gauge_stem',(rx+.10,ry+.05,rz+.235),.014,.06,iron,axis='z',n=6)
        b.cyl('Receiver_gauge_case',(rx+.10,ry+.05,rz+.28),.06,.04,iron,axis='z',n=10)
        b.cyl('Receiver_gauge_face',(rx+.10,ry+.05,rz+.302),.05,.006,cabinet_grey,axis='z',n=10)
        g3_pipe(b,'Receiver_drain',[(rx+.40,ry-.24,rz),(rx+.40,.20,rz)],.015)
        b.box('Drain_valve',(rx+.40,.20,rz),(.06,.05,.06),iron,bevel=0)
    riser_x=-3.45; hy=2.70
    g3_pipe(b,'Air_main',[(rx+.72,ry,rz),(riser_x,ry,rz),(riser_x,2.90,rz),(riser_x,2.90,-.20),(riser_x,hy,-.20)],.025)
    b.box('Air_main_stanchion',(riser_x+.10,(G3_FLOOR+2.95)/2,rz),(.06,2.95-G3_FLOOR,.06),iron,bevel=0)
    for y in (1.2,2.4): b.box('Pipe_clamp',(riser_x+.05,y,rz),(.10,.04,.06),iron,bevel=0)
    # Tool rail with spring balancers and nutrunners (manual stations S1, S2), air header and hoses.
    for x in (-5.70,-2.90): b.box('Tool_rail_post',(x,(G3_FLOOR+2.66)/2,-.20),(.10,2.66-G3_FLOOR,.10),iron,bevel=0)
    b.box('Tool_rail',(-4.30,2.60,-.20),(2.90,.12,.08),iron,bevel=0)
    g3_pipe(b,'Air_header',[(-5.62,hy,-.20),(riser_x,hy,-.20)],.025)
    for x in (-5.20,-4.00,-3.60): b.box('Header_clip',(x,2.68,-.20),(.04,.04,.07),iron,bevel=0)
    for x in (-4.60,-3.20):
        b.box('Balancer_trolley',(x,2.50,-.20),(.12,.08,.10),iron,bevel=0)
        b.cyl('Spring_balancer',(x,2.36,-.20),.08,.12,cabinet_grey,axis='z',n=lod_pick(b,12,8,6))
        b.beam('Balancer_cable',(x,2.28,-.20),(x,1.42,-.20),.012,iron)
        b.cyl('Nutrunner',(x,1.26,-.20),.04,.32,cabinet_grey,n=lod_pick(b,10,8,6))
        b.box('Nutrunner_handle',(x+.08,1.30,-.20),(.14,.04,.04),iron,bevel=0)
        if x==-3.20: continue      # the S2 hose drops from the riser tee instead
        if b.lod!='far': g3_pipe(b,'Air_hose',[(x+.10,hy-.02,-.20),(x+.28,2.05,-.14),(x+.16,1.55,-.16),(x+.04,1.40,-.20)],.012,bend=.12)
    if b.lod!='far': g3_pipe(b,'Air_hose',[(riser_x+.02,hy-.02,-.20),(-3.30,2.05,-.14),(-3.25,1.55,-.16),(-3.18,1.40,-.20)],.012,bend=.12)
    # Tote rack for S1/S2 and the operator HMI.
    for x in (-5.55,-3.65):
        for z in (.50,1.00): b.box('Tote_rack_post',(x,(G3_FLOOR+1.30)/2,z),(.05,1.30-G3_FLOOR,.05),cabinet_grey,bevel=0)
    for y in (.70,1.15):
        b.box('Tote_rack_shelf',(-4.60,y,.75),(1.95,.03,.55),cabinet_grey,tint=.8,bevel=0)
        if b.lod!='far':
            for i in range(4): b.box('Tote',(-5.25+i*.44,y+.10,.75),(.38,.18,.45),safety_yellow,tint=.8,bevel=0)
    hx,hz=-2.95,.10
    b.box('HMI_pedestal',(hx,(G3_FLOOR+1.22)/2,hz),(.10,1.22-G3_FLOOR,.10),cabinet_grey,bevel=0)
    b.box('HMI_box',(hx,1.36,hz),(.40,.28,.14),cabinet_grey)
    b.box('HMI_screen',(hx-.05,1.39,hz+.072),(.22,.14,.006),beacon_green,bevel=0)
    if b.lod!='far':
        for dx in (.12,.16): b.cyl('HMI_button',(hx+dx,1.40,hz+.08),.012,.02,safety_yellow,axis='z',n=6)
        b.cyl('E_stop',(hx+.14,1.30,hz+.085),.03,.03,blue,axis='z',n=8)
    # South floor: end-of-line test bench, kitting trolleys, and a marked staging bay for empty fixture pallets.
    tx,tz=3.40,.95
    b.box('Test_bench_top',(tx,.86,tz),(2.00,.05,.70),iron,tint=.9)
    for dx in (-.94,.94):
        for dz in (-.30,.30): b.box('Test_bench_leg',(tx+dx,(G3_FLOOR+.835)/2,tz+dz),(.05,.835-G3_FLOOR,.05),cabinet_grey,bevel=0)
    b.box('Test_cabinet',(tx+.60,1.22,tz-.05),(.50,.68,.40),cabinet_grey)
    b.box('Test_screen',(tx+.60,1.34,tz+.152),(.30,.18,.006),beacon_green,bevel=0)
    b.box('Test_motor_frame',(tx-.35,1.02,tz),(.34,.26,.40),iron,tint=.8)
    b.cyl('Test_motor_stator',(tx-.35,1.09,tz),.15,.30,iron,axis='x',n=lod_pick(b,12,8,6))
    if b.lod!='far': b.box('Test_lead',(tx+.08,.90,tz),(.60,.02,.03),iron,tint=.4,bevel=0)
    for kx in (-1.20,.10):
        b.box('Kitting_trolley_shelf',(kx,.45,2.35),(.90,.03,.60),cabinet_grey,bevel=0)
        b.box('Kitting_trolley_shelf',(kx,.95,2.35),(.90,.03,.60),cabinet_grey,bevel=0)
        for dx in (-.42,.42):
            for dz in (-.27,.27): b.box('Kitting_trolley_post',(kx+dx,(.20+1.00)/2,2.35+dz),(.03,.80,.03),cabinet_grey,bevel=0)
        b.box('Kitting_trolley_handle',(kx-.48,1.05,2.35),(.03,.03,.50),iron,bevel=0)
        if b.lod!='far':
            for dx in (-.38,.38):
                for dz in (-.24,.24): b.cyl('Kitting_trolley_castor',(kx+dx,.15,2.35+dz),.05,.03,iron,axis='x',n=8)
            for i in range(2): b.box('Tote',(kx-.20+i*.40,1.06,2.35),(.36,.18,.44),safety_yellow,tint=.8,bevel=0)
    sx0,sx1,sz0,sz1=2.60,5.40,2.20,3.60
    if b.lod!='far':
        for z in (sz0,sz1): b.box('Staging_line',((sx0+sx1)/2,G3_FLOOR+.002,z),(sx1-sx0,.004,.06),safety_yellow,bevel=0)
        for x in (sx0,sx1): b.box('Staging_line',(x,G3_FLOOR+.002,(sz0+sz1)/2),(.06,.004,sz1-sz0),safety_yellow,bevel=0)
    for k,(px,pz) in enumerate(((3.40,2.90),(4.60,2.90))):
        b.box('Pallet_stack_skid',(px,G3_FLOOR+.06,pz),(.80,.12,.80),iron,tint=.6,bevel=0)
        for i in range(lod_pick(b,6,3,2) if k==0 else lod_pick(b,4,2,1)):
            b.box('Spare_pallet_plate',(px,G3_FLOOR+.14+i*.05,pz),(.64,.04,.64),iron,tint=.85+.03*(i%2),bevel=0)
    g3_tower(b)
    check_g3(b,poses,nest)

def check_g3(b,poses,nest):
    bpy.context.view_layer.update()
    edge_assert(b,'Pallet_line_profile','x',6.0); edge_assert(b,'Spur_profile','z',4.0)
    top_assert(b,'Pallet_plate',DECK,.005); top_assert(b,'Spur_belt',DECK,.005)
    for name,p in poses.items():
        assert abs((p['E']-p['S']).length-ROBOT_L1)<.005 and abs((p['W']-p['E']).length-ROBOT_L2)<.005,('robot links',name)
        assert p['tip']>DECK+.02,('tool into the pallet',name,p['tip'])
        x0,x1,z0,z1=CELL
        for o in b.col.objects:
            if not o.name.startswith(name+'_'): continue
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                assert x0<q.x<x1 and z0<-q.y<z1,('robot outside the guard',o.name)
    S2=poses['R2']['S']; assert (Vector(nest)-S2).length<=ROBOT_L1+ROBOT_L2,'pick nest out of R2 reach'
    # Tunnels: every pane over the line or spur starts at 1.30 or more.
    for o in b.col.objects:
        if not o.name.startswith('Guard_glass'): continue
        vs=[o.matrix_world@v.co for v in o.data.vertices]; lo=min(v.z for v in vs)
        xs=[v.x for v in vs]; zs=[-v.y for v in vs]
        over_line=(max(zs)>LINE_Z-.44 and min(zs)<LINE_Z+.44 and (abs(min(xs)-CELL[0])<.02 or abs(max(xs)-CELL[1])<.02))
        over_spur=(max(xs)>SPUR_X-.44 and min(xs)<SPUR_X+.44 and abs(min(zs)-CELL[2])<.02)
        if over_line or over_spur: assert lo>=1.25,('tunnel too low',o.name,lo)
    no_roof(b)
    assert top_of(b,'')<=6.95,('too tall',top_of(b,''))
    assert top_of(b,'Office')>=5.2,'the observation block must read from the strategy camera'
    for o in b.col.objects:   # the tower stays clear of the robot cell and the line
        if not o.name.startswith(('Block_','Deck_','Catwalk_','Office_','Stair_','Davit_','Crib_','Rack_','Stillage_','Trolley_')): continue
        for v in o.data.vertices:
            q=o.matrix_world@v.co
            assert q.x<CELL[0]-.2 and -q.y>.55,('observation block in the way',o.name)


# ---------------------------------------------------------------- G4: clean/precision cell (TL5)
G4_FLOOR=.10; CELL4=(-3.60,5.40,-2.95,.45); CELL_TOP=2.85
VEST=(-5.40,-3.60,-1.95,-.05); VEST_TOP=2.45
FFU_X=(-1.00,1.80,4.20); FFU_Z=(-2.20,-1.00)
G4_STATIONS=(-5.40,-2.80,.20,2.40,4.40,5.60)
SCARA_L1=.55; SCARA_L2=.45

def clean_wall(b,name,axis,a0,a1,c,y0,y1,openings=(),post=.06,frame=None,pane=None):
    """Stainless frame with glass panes and a kick panel; panes are left out over an opening span."""
    frame=frame or stainless; pane=pane or glass
    n=max(2,int(math.ceil((a1-a0)/1.35))); step=(a1-a0)/n
    for k in range(n+1):
        b.box(name+'_post',run_pt(axis,a0+k*step,(y0+y1)/2,c),(post,y1-y0,post),frame,bevel=0)
    b.box(name+'_kick',run_pt(axis,(a0+a1)/2,y0+.075,c),run_size(axis,a1-a0,.15,.04),frame,bevel=0)
    b.box(name+'_head',run_pt(axis,(a0+a1)/2,y1-.04,c),run_size(axis,a1-a0,.08,.08),frame,bevel=0)
    if b.lod=='far': return
    for k in range(n):
        p0=a0+k*step+post/2; p1=a0+(k+1)*step-post/2
        gaps=[o for o in openings if o[0]<p1 and o[1]>p0]
        spans=[(p0,p1)]
        if gaps:
            o=gaps[0]; spans=[]
            if o[0]>p0+.05: spans.append((p0,o[0]))
            if o[1]<p1-.05: spans.append((o[1],p1))
        for s0,s1 in spans:
            b.box(name+'_glass',run_pt(axis,(s0+s1)/2,(y0+.15+y1-.08)/2,c),run_size(axis,s1-s0,y1-.08-y0-.15,.008),pane,tint=1.0,bevel=0)
            if b.lod=='near': b.box(name+'_mid_rail',run_pt(axis,(s0+s1)/2,(y0+y1)/2,c),run_size(axis,s1-s0,.05,.05),frame,bevel=0)

def pass_hood(b,name,axis,c,centre,width=.90,sill=.80,head=1.30,depth=.34):
    """Shrouded pass-through where a conveyor crosses a clean wall: jambs, lintel and a status strip."""
    for s in (-1,1):
        b.box(name+'_jamb',run_pt(axis,centre+s*(width/2+.07),(sill+head)/2+.05,c),run_size(axis,.14,head-sill+.30,depth),stainless,bevel=0)
    b.box(name+'_lintel',run_pt(axis,centre,head+.11,c),run_size(axis,width+.28,.16,depth),stainless,bevel=0)
    if b.lod!='far':
        off=depth/2+.01
        b.box(name+'_status',run_pt(axis,centre,head+.11,c+off) if axis=='x' else run_pt(axis,centre,head+.11,c+off),run_size(axis,width-.10,.05,.01),led_teal,bevel=0)

def g4_scara(b,name,bx,bz,wx,wz):
    S=Vector((bx,1.38,bz)); W=Vector((wx,1.38,wz)); d=W-S; D=d.length
    assert D<=SCARA_L1+SCARA_L2-.02,('scara reach',name,D)
    a=math.atan2(d.z,d.x); c=math.acos((SCARA_L1**2+D**2-SCARA_L2**2)/(2*SCARA_L1*D)); t=a-c
    E=S+Vector((math.cos(t),0,math.sin(t)))*SCARA_L1
    b.box(name+'_pedestal',(bx,(G4_FLOOR+.95)/2,bz),(.45,.95-G4_FLOOR,.45),stainless)
    if b.lod!='far':
        for k in range(lod_pick(b,3,2,1)): b.box(name+'_hazard_band',(bx,G4_FLOOR+.08+k*.07,bz),(.47,.03,.47),safety_yellow,bevel=0)
    b.cyl(name+'_column',(bx,1.12,bz),.16,.34,blue,n=lod_pick(b,14,10,8))
    b.beam(name+'_arm1',tuple(S),tuple(E),.18,blue)
    b.cyl(name+'_elbow',tuple(E),.11,.22,blue,n=lod_pick(b,12,8,6))
    b.beam(name+'_arm2',tuple(E),tuple(W),.14,blue)
    b.cyl(name+'_quill',(W.x,1.16,W.z),.035,.44,stainless,n=lod_pick(b,10,8,6))
    b.box(name+'_tool',(W.x,.93,W.z),(.10,.10,.10),cabinet_grey,bevel=0)
    return {'S':S,'E':E,'W':W,'tip':.88}

def g4_cell(b):
    x0,x1,z0,z1=CELL4
    line=(LINE_Z-.45,LINE_Z+.45); spur=(SPUR_X-.45,SPUR_X+.45)
    clean_wall(b,'Cell_north','x',x0,x1,z0,G4_FLOOR,CELL_TOP,openings=(spur,))
    clean_wall(b,'Cell_south','x',x0,x1,z1,G4_FLOOR,CELL_TOP,openings=((.70,1.50),(2.75,3.65)))
    clean_wall(b,'Cell_west','z',z0,z1,x0,G4_FLOOR,CELL_TOP,openings=(line,))
    clean_wall(b,'Cell_east','z',z0,z1,x1,G4_FLOOR,CELL_TOP,openings=(line,))
    pass_hood(b,'Cell_west_hood','z',x0,LINE_Z)
    pass_hood(b,'Cell_east_hood','z',x1,LINE_Z)
    pass_hood(b,'Cell_north_hood','x',z0,SPUR_X)
    # Personnel door and the AGV transfer box in the south wall.
    b.box('Cell_door_frame',(1.10,(G4_FLOOR+2.10)/2,z1),(.92,2.10-G4_FLOOR,.10),stainless,bevel=0)
    if b.lod!='far':
        b.box('Cell_door_glass',(1.10,1.12,z1),(.76,1.86,.01),glass,tint=1.0,bevel=0)
        b.box('Cell_door_handle',(1.48,1.05,z1+.07),(.05,.28,.04),cabinet_grey,bevel=0)
        b.box('Cell_door_status',(1.10,2.14,z1),(.60,.06,.06),led_teal,bevel=0)
    b.box('Transfer_box',(3.20,1.00,z1),(.80,.80,.56),stainless)
    if b.lod!='far': b.box('Transfer_status',(3.20,1.36,z1+.29),(.56,.05,.01),led_teal,bevel=0)
    # Open filter frame over the cell: cross beams on the wall heads, a supply header with branch drops,
    # and separate fan-filter units over the work stations. No deck: the sky shows between the members.
    for x in FFU_X: b.box('FFU_frame_beam',(x,CELL_TOP-.01,(z0+z1)/2),(.08,.08,z1-z0),stainless,bevel=0)
    b.box('FFU_header',((-3.30+x1-.20)/2,3.05,-2.60),(x1-.20+3.30,.24,.24),stainless,bevel=0)   # fed by the tower's down-duct
    for x in FFU_X:
        b.box('FFU_branch',(x,3.05,(-2.60+FFU_Z[1])/2),(.16,.16,FFU_Z[1]+2.60),stainless,bevel=0)
        for z in FFU_Z:
            b.box('FFU_drop',(x,2.93,z),(.14,.22,.14),stainless,bevel=0)
            b.box('FFU_unit',(x,2.72,z),(.92,.26,.92),stainless)
            if b.lod!='far':
                b.box('FFU_grille',(x,2.58,z),(.84,.03,.84),iron,tint=.45,bevel=0)
                b.box('FFU_fan_cover',(x,2.86,z),(.44,.06,.44),cabinet_grey,bevel=0)
                b.box('FFU_status',(x,2.72,z+.47),(.40,.04,.01),led_teal,bevel=0)

def g4_airlock(b):
    x0,x1,z0,z1=VEST; line=(LINE_Z-.45,LINE_Z+.45)
    clean_wall(b,'Airlock_west','z',z0,z1,x0,G4_FLOOR,VEST_TOP,openings=(line,))
    clean_wall(b,'Airlock_north','x',x0,x1,z0,G4_FLOOR,VEST_TOP)
    clean_wall(b,'Airlock_south','x',x0,x1,z1,G4_FLOOR,VEST_TOP)
    pass_hood(b,'Airlock_west_hood','z',x0,LINE_Z)
    b.box('Airlock_roof',((x0+x1)/2,VEST_TOP+.05,(z0+z1)/2),(x1-x0+.08,.10,z1-z0+.08),stainless)
    if b.lod!='far':
        b.box('Airlock_fan',((x0+x1)/2,VEST_TOP+.20,(z0+z1)/2),(.70,.20,.70),cabinet_grey,bevel=0)
        b.box('Gowning_bench',(-4.55,.85,-.35),(1.10,.06,.34),stainless,bevel=0)
        for dx in (-.48,.48):
            for dz in (-.13,.13): b.box('Bench_leg',(-4.55+dx,(G4_FLOOR+.82)/2,-.35+dz),(.04,.82-G4_FLOOR,.04),stainless,bevel=0)
        for x in (-5.10,-4.55): b.box('Gown_locker',(x,(G4_FLOOR+1.75)/2,-1.72),(.40,1.75-G4_FLOOR,.38),cabinet_grey)

def g4_tower(b):
    tx,tz=-5.10,-2.90
    b.box('Tower_base',(tx,(G4_FLOOR+.25)/2,tz),(1.50,.25-G4_FLOOR,1.50),concrete,tint=.85,bevel=0)
    b.box('Return_riser',(tx,(.25+4.40)/2,tz),(1.00,4.15,1.00),stainless)
    b.box('AHU',(tx,5.05,tz),(1.50,1.40,1.25),stainless)
    if b.lod!='far':
        for dz in (-.30,.30): b.box('AHU_panel',(tx,5.05,tz+.64),(.60,1.10,.03),cabinet_grey,bevel=0)
        b.box('AHU_label',(tx,5.70,tz+.64),(.40,.06,.02),led_teal,bevel=0)
    b.cyl('Relief_stack',(tx,6.15,tz),.22,.84,stainless,n=lod_pick(b,14,10,8))
    b.cyl('Stack_cowl',(tx,6.62,tz),.28,.10,stainless,n=lod_pick(b,14,10,8))
    b.box('Supply_duct',(-3.90,5.00,-2.60),(1.35,.50,.50),stainless)
    b.box('Supply_down_duct',(-3.20,(3.05+5.03)/2,-2.60),(.50,5.03-3.05,.50),stainless)
    b.box('Return_duct',(-4.10,.90,-2.60),(1.00,.50,.60),stainless)
    b.box('Return_grille',(-3.58,.90,-2.60),(.04,.42,.52),iron,tint=.45,bevel=0)
    ladder(b,'Tower_ladder',tx,tz+.55,.25,4.30,facing='z')
    platform(b,'Tower_platform',tx-.65,tx+.65,tz+.50,tz+1.10,4.30,iron)
    handrail(b,'Tower_rail',[(tx-.63,tz+.52),(tx-.63,tz+1.08),(tx+.63,tz+1.08),(tx+.63,tz+.52)],4.30,1.05,safety_yellow)

def g4_line(b):
    for s in (-1,1):
        b.box('Pallet_line_profile',(0,.68,LINE_Z+s*.40),(12.0,.12,.08),stainless,bevel=0)
        b.box('Pallet_line_belt',(0,.75,LINE_Z+s*.36),(11.9,.02,.06),iron,tint=.45,bevel=0)
    for k in range(9):
        x=-5.85+k*11.70/8
        for s in (-1,1): b.box('Pallet_line_leg',(x,(G4_FLOOR+.62)/2,LINE_Z+s*.40),(.06,.62-G4_FLOOR,.06),stainless,bevel=0)
    for i,x in enumerate(G4_STATIONS):
        b.box('Pallet_plate',(x,.78,LINE_Z),(.60,.04,.60),stainless,tint=1.1)
        b.box('Work_module',(x,.94,LINE_Z),(.26,.28,.32),stainless,tint=.9)
        if b.lod!='far' and i>=4: b.box('Work_lid',(x,1.10,LINE_Z),(.28,.04,.34),glass,tint=1.0,bevel=0)
        if b.lod=='near': b.box('Stop_unit',(x,.66,LINE_Z),(.26,.12,.26),cabinet_grey,bevel=0)
    # Frame spur into the cell's north wall.
    for s in (-1,1): b.box('Spur_profile',(SPUR_X+s*.40,.68,(-4.0+CELL4[2])/2),(.08,.12,4.0+CELL4[2]),stainless,bevel=0)
    b.box('Spur_belt',(SPUR_X,.78,(-4.0+CELL4[2])/2),(.72,.04,4.0+CELL4[2]-.04),iron,tint=.45,bevel=0)
    for z in (-3.75,-3.15):
        for s in (-1,1): b.box('Spur_leg',(SPUR_X+s*.40,(G4_FLOOR+.62)/2,z),(.06,.62-G4_FLOOR,.06),stainless,bevel=0)

def assembly_g4(b):
    for _port in ('parts_in','frame_in','assembly_out'): port_fitting(b,_port,own_body=True,width=0.8)   # the conveyors are this builder's
    b.box('Concrete_floor',(0,G4_FLOOR/2,0),(11.80,G4_FLOOR,7.80),concrete,tint=1.05,bevel=0)
    if b.lod!='far':
        for z in (1.35,2.95): b.box('AGV_lane_line',(2.90,G4_FLOOR+.002,z),(5.40,.004,.06),safety_yellow,bevel=0)
        for i in range(5): b.box('Dock_hatch',(2.90+i*.16,G4_FLOOR+.002,.90),(.05,.004,.80),safety_yellow,bevel=0)
    g4_line(b); g4_cell(b); g4_airlock(b); g4_tower(b)
    poses={'S1':g4_scara(b,'S1',.20,-1.90,.45,LINE_Z),'S2':g4_scara(b,'S2',2.40,-1.90,2.65,LINE_Z)}
    poses['R4']=g3_robot(b,'R4',(3.40,-2.10),(4.70,1.32,-2.25),'probe')
    # Metrology: bridge CMM on a granite table, with the measured module under the probe.
    b.box('CMM_stand',(4.70,(G4_FLOOR+.86)/2,-2.25),(1.00,.86-G4_FLOOR,.80),cabinet_grey)
    b.box('CMM_table',(4.70,.93,-2.25),(1.10,.14,.90),stainless,tint=.85)
    for x in (4.15,5.25): b.box('CMM_column',(x,1.63,-2.25),(.12,1.26,.12),stainless,bevel=0)
    b.box('CMM_beam',(4.70,2.32,-2.25),(1.30,.14,.16),stainless,bevel=0)
    b.box('CMM_ram',(4.70,2.00,-2.25),(.12,.50,.12),cabinet_grey,bevel=0)
    b.cyl('CMM_probe',(4.70,1.485,-2.25),.02,.53,stainless,n=6)   # stylus down onto the measured module
    b.box('CMM_part',(4.70,1.09,-2.25),(.22,.18,.26),stainless,tint=.9)
    # Tray feeder, lift table under the north pass-through, overhead tray shuttle.
    b.box('Feeder_stand',(-2.90,(G4_FLOOR+.90)/2,-2.30),(.60,.90-G4_FLOOR,.60),cabinet_grey)
    for i in range(lod_pick(b,5,3,1)): b.box('Feeder_tray',(-2.90,.94+i*.06,-2.30),(.50,.04,.34),stainless,tint=1.1,bevel=0)
    b.box('Lift_table_base',(SPUR_X,(G4_FLOOR+.88)/2,-2.55),(.34,.88-G4_FLOOR,.34),cabinet_grey,bevel=0)
    b.box('Lift_table',(SPUR_X,.93,-2.55),(.70,.08,.70),stainless,bevel=0)
    b.box('Shuttle_rail',(.95,2.45,-2.75),(8.50,.10,.10),stainless,bevel=0)
    for x in (-3.00,0,3.00,5.00): b.box('Shuttle_hanger',(x,2.67,-2.75),(.06,.34,.06),stainless,bevel=0)
    b.box('Shuttle_carriage',(1.00,2.33,-2.75),(.40,.16,.24),cabinet_grey)
    b.box('Shuttle_arm',(1.00,1.95,-2.75),(.08,.70,.08),stainless,bevel=0)
    b.box('Shuttle_tray',(1.00,1.57,-2.75),(.50,.05,.36),stainless,tint=1.1,bevel=0)
    if b.lod!='far':
        for dx in (-.16,.16): b.box('Tray_part',(1.00+dx,1.64,-2.75),(.14,.09,.16),stainless,tint=.9,bevel=0)
    # Laminar-flow hood over the kitting bench inside the cell.
    b.box('LF_bench',(-1.90,.90,-2.25),(1.00,.06,.70),stainless,bevel=0)
    for dx in (-.44,.44):
        for dz in (-.29,.29): b.box('LF_bench_leg',(-1.90+dx,(G4_FLOOR+.87)/2,-2.25+dz),(.05,.87-G4_FLOOR,.05),stainless,bevel=0)
    for dx in (-.46,.46):
        for dz in (-.31,.31): b.box('LF_hood_post',(-1.90+dx,1.45,-2.25+dz),(.05,1.04,.05),stainless,bevel=0)
    b.box('LF_hood',(-1.90,2.10,-2.25),(1.04,.30,.74),stainless)
    b.box('LF_filter_face',(-1.90,1.93,-2.25),(.92,.04,.62),iron,tint=.45,bevel=0)
    if b.lod!='far':
        b.box('LF_hood_strip',(-1.90,2.10,-1.89),(.80,.05,.01),led_teal,bevel=0)
        for dx in (-.20,.20): b.box('LF_work_tray',(-1.90+dx,.96,-2.25),(.30,.06,.36),stainless,tint=1.1,bevel=0)
    # Finished-goods staging rack outside the cell, on the AGV lane.
    for dx in (-.46,.46):
        for dz in (-.28,.28): b.box('Staging_post',(4.80+dx,(G4_FLOOR+1.30)/2,2.60+dz),(.05,1.30-G4_FLOOR,.05),stainless,bevel=0)
    for i,y in enumerate((.55,.95,1.32)):
        b.box('Staging_shelf',(4.80,y,2.60),(1.00,.04,.62),stainless,tint=1.1,bevel=0)
        if b.lod!='far' and i<2:
            b.box('Sealed_tray',(4.80,y+.11,2.60),(.60,.18,.44),stainless,tint=.9,bevel=0)
            b.box('Sealed_tray_lid',(4.80,y+.22,2.60),(.62,.02,.46),glass,tint=1.0,bevel=0)
    # Ionising bars over the line, hung from the plenum; vision camera over the line.
    for x in (-2.00,2.00):
        b.box('Ioniser_bar',(x,2.20,LINE_Z),(.06,.06,1.40),stainless,bevel=0)
        for dz in (-.70,.70): b.box('Ioniser_hanger',(x,2.53,LINE_Z+dz),(.04,.64,.04),stainless,bevel=0)
        if b.lod!='far':
            for dz in (-.66,.66): b.box('Ioniser_led',(x,2.20,LINE_Z+dz),(.05,.05,.05),led_teal,bevel=0)
    b.box('Camera_hanger',(1.20,2.28,-.70),(.05,1.14,.05),stainless,bevel=0)
    b.box('Camera',(1.20,1.64,-.70),(.16,.18,.16),cabinet_grey)
    if b.lod!='far': annulus(b,'Camera_ring',(1.20,1.53,-.70),'y',.08,.12,.03,led_teal)
    # AGV on its lane, control cabinets and the HMI post.
    b.box('AGV_body',(2.60,.28,2.30),(1.10,.30,.70),cabinet_grey)
    if b.lod!='far':
        for dz in (-.36,.36): b.box('AGV_strip',(2.60,.34,2.30+dz),(.90,.05,.01),led_teal,bevel=0)
        for dx in (-.42,.42):
            for dz in (-.28,.28): b.cyl('AGV_wheel',(2.60+dx,.15,2.30+dz),.09,.06,iron,axis='x',n=8)
    for i in range(3): b.box('AGV_tray',(2.60,.50+i*.22,2.30),(.80,.04,.56),stainless,tint=1.1,bevel=0)
    for dx in (-.46,.46):
        for dz in (-.24,.24): b.box('AGV_rack_post',(2.60+dx,.72,2.30+dz),(.04,.52,.04),stainless,bevel=0)
    for x in (-5.20,-4.20):
        b.box('Control_cabinet',(x,(G4_FLOOR+1.80)/2,1.60),(.80,1.80-G4_FLOOR,.55),cabinet_grey)
        if b.lod!='far': b.box('Cabinet_strip',(x,1.60,1.88),(.56,.04,.01),led_teal,bevel=0)
    b.box('HMI_post',(1.20,(G4_FLOOR+1.22)/2,.95),(.10,1.22-G4_FLOOR,.10),cabinet_grey,bevel=0)
    b.box('HMI_box',(1.20,1.36,.95),(.40,.28,.14),cabinet_grey)
    b.box('HMI_screen',(1.20,1.39,1.022),(.26,.16,.006),led_teal,bevel=0)
    check_g4(b,poses)

def check_g4(b,poses):
    bpy.context.view_layer.update()
    edge_assert(b,'Pallet_line_profile','x',6.0); edge_assert(b,'Spur_profile','z',4.0)
    top_assert(b,'Pallet_plate',DECK,.005); top_assert(b,'Spur_belt',DECK,.005)
    for name in ('S1','S2'):
        p=poses[name]
        assert abs((p['E']-p['S']).length-SCARA_L1)<.005 and abs((p['W']-p['E']).length-SCARA_L2)<.005,('scara links',name)
        assert p['tip']>DECK+.05,('scara tool into the pallet',name)
    r=poses['R4']
    assert abs((r['E']-r['S']).length-ROBOT_L1)<.005 and abs((r['W']-r['E']).length-ROBOT_L2)<.005,'six-axis links'
    x0,x1,z0,z1=CELL4
    for o in b.col.objects:   # every robot inside the clean cell
        if not o.name.startswith(('S1_','S2_','R4_')): continue
        for v in o.data.vertices:
            q=o.matrix_world@v.co
            assert x0<q.x<x1 and z0<-q.y<z1 and q.z<CELL_TOP,('robot outside the clean cell',o.name)
    # Air loop: AHU -> supply duct -> down-duct -> plenum, and cell grille -> return duct -> riser.
    joins=[('AHU','Supply_duct'),('Supply_duct','Supply_down_duct'),('Supply_down_duct','FFU_header'),
           ('FFU_header','FFU_branch'),('FFU_branch','FFU_drop'),('FFU_drop','FFU_unit'),
           ('Return_grille','Return_duct'),('Return_duct','Return_riser'),('Return_riser','AHU')]
    def aabb(prefix):
        pts=[(o.matrix_world@v.co) for o in b.col.objects if o.name.split('.')[0]==prefix for v in o.data.vertices]
        assert pts,('missing duct part',prefix)
        return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
    for a,c in joins:
        (l1,h1),(l2,h2)=aabb(a),aabb(c)
        gap=max(max(l1[i]-h2[i],l2[i]-h1[i]) for i in range(3))
        assert gap<.06,('air path broken',a,c,round(gap,3))
    # Pass-through hoods clear the pallets, and only equipment stands high over the open floor.
    for o in b.col.objects:
        if o.name.startswith(('Cell_west_hood_lintel','Cell_east_hood_lintel','Airlock_west_hood_lintel','Cell_north_hood_lintel')):
            assert min((o.matrix_world@v.co).z for v in o.data.vertices)-DECK>=.34,('hood too low',o.name)
    allowed=('Tower_','AHU','Relief','Stack','Supply_','Return_riser','FFU_','Cell_','Airlock_','Shuttle_','Ioniser_','Camera_','Transfer','Ladder')
    for o in b.col.objects:
        if o.name.startswith(allowed): continue
        for v in o.data.vertices:
            assert (o.matrix_world@v.co).z<=2.55,('something roof-like over the open floor',o.name)
    # Nothing decks over the cell: the filter units are separate and small, with sky between them.
    units=[o for o in b.col.objects if o.name.split('.')[0]=='FFU_unit']
    assert len(units)==len(FFU_X)*len(FFU_Z),'one fan-filter unit per station'
    for o in units:
        pts=[(o.matrix_world@v.co) for v in o.data.vertices]
        assert max(p.x for p in pts)-min(p.x for p in pts)<1.2 and max(-p.y for p in pts)-min(-p.y for p in pts)<1.2,'filter units must stay small and separate'
    no_roof(b)
    assert top_of(b,'')<=6.95,('too tall',top_of(b,''))

BUILD={'machine_works':machine_works,'assembly_hall':assembly_hall,'assembly_g1':assembly_g1,'assembly_g2':assembly_g2,'assembly_g3':assembly_g3,'assembly_g4':assembly_g4}
export_candidate(BUILD[SPEC['id']],port_markers())
