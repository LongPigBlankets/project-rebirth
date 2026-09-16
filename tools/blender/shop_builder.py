"""Shops candidate builder: Machine Works and Assembly (see .asset-image/batches/modules-1/BRIEF.md).

One asset per run. Godot metres: X east, Y up, Z south. Static only, no moving groups.
The drive train is deliberately open: mitre gears, bearings and belts must read from the game cameras.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

# ---------------------------------------------------------------- materials
def flatten(m,rgb,rough,metal=0.0):
    """Drop the kit's mapped textures: the workshop family ships flat materials like the Workshop tiers."""
    nodes=m.node_tree.nodes; bs=nodes.get('Principled BSDF')
    for node in list(nodes):
        if node.type in {'TEX_IMAGE','NORMAL_MAP','MIX_RGB'}: nodes.remove(node)
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    return m
flatten(wood,(.31,.255,.19),.90)            # Workshop_Timber, rebound to the shared maps in game
flatten(iron,(.085,.095,.10),.66,.60)       # Workshop_Iron, Workshop tier values
flatten(brick,(.235,.125,.085),.97)         # Workshop_Brick
leather=paint('Leather',(.12,.07,.04),.62,0)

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
        b.cyl('Oil_cup',(x,y_shaft+.13,z),.032,.08,iron,n=6)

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

def mw_shell(b):
    # Floor: timber blocks on a slab, brick pads under the machines.
    if b.lod=='near':
        for i in range(18): b.box('Floor_block',(0,FLOOR-.05,-3.45+(i+.5)*7.07/18),(10.5,.10,7.07/18-.02),wood,tint=random.uniform(.80,1.10))
    else: b.box('Floor',(0,FLOOR-.05,.085),(10.5,.10,7.07),wood)
    for x,z,sx,sz in ((-1.65,-2.75,2.8,1.0),(1.55,-2.75,1.0,1.2),(4.45,-2.95,1.1,.9)):
        b.box('Machine_pad',(x,FLOOR-.02,z),(sx,.10,sz),brick,tint=.72)
    # Brick plinth course round the shelter, kept inside the footprint edge.
    for z in (-3.82,3.82): b.box('Plinth',(0,.12,z),(11.3,.24,.30),brick,tint=.66)
    for x in (-5.78,5.78): b.box('Plinth',(x,.12,0),(.34,.24,7.64),brick,tint=.66)
    # Sill walls, open above: west (power end), north and east.
    sill_wall(b,'North_sill',-5.25,5.00,-3.795,-3.445)
    sill_wall(b,'East_sill',5.25,5.60,-3.20,3.20)
    sill_wall(b,'West_sill',-5.60,-5.25,-3.80,-1.45)
    sill_wall(b,'West_sill',-5.60,-5.25,-.55,3.80)
    # Coursing on the outer faces the sw/ne cameras see (north, west, east).
    brick_face(b,-.12,-3.62,10.25,.35,0,1.02,side=-1)
    brick_face(b,-5.42,-2.62,.35,2.35,0,1.02,side=-1); brick_face(b,-5.42,1.62,.35,4.35,0,1.02,side=-1)
    if b.lod=='near': brick_face(b,5.42,0,.35,6.4,0,1.02,side=1)
    # Brick power pier: carries the wall-box bearing and the overhead gear bracket.
    b.box('Power_pier',(-5.42,1.98,-1.00),(.35,3.95,.90),brick,tint=.60)
    brick_face(b,-5.42,-1.00,.35,.90,0,3.90,side=-1)
    if b.lod=='near':
        for s in (-1,1): brick_face(b,-5.42,-1.00,.35,.90,1.30,3.90,side=s,along_x=True)
    # Posts, eave plates and knee braces.
    for x in TRUSS_X:
        b.box('Upright',(x,2.05,3.62),(.24,3.62,.24),wood)
        b.box('Upright',(x,3.03,-3.62),(.24,5.58,.24),wood)
    for z in (-1.30,1.30): b.box('Upright',(5.42,(1.20+top_at(YS_MW,z)-.45)/2,z),(.24,top_at(YS_MW,z)-.45-1.20,.24),wood)
    for z in (-3.62,.50,3.62): b.box('Upright',(-5.42,(1.20+top_at(YS_MW,z)-.45)/2,z),(.24,top_at(YS_MW,z)-.45-1.20,.24),wood)
    b.box('Upright',(-5.42,(2.20+top_at(YS_MW,-1.0)-.45)/2,-1.00),(.22,top_at(YS_MW,-1.0)-.45-2.20,.22),wood)
    for z in (-3.62,3.62): b.box('Eave_plate',(-.12,3.73 if z>0 else 3.95,z),(10.25,.24,.20),wood)
    for x0,x1,z in ((-5.42,-5.42,0),(5.42,5.42,0)):
        b.beam('Verge_rafter',(x0,top_at(YS_MW,-3.62)-.34,-3.62),(x1,top_at(YS_MW,3.62)-.34,3.62),.17,wood)
    if b.lod!='far':
        for x in TRUSS_X:
            for s in (-1,1): b.beam('Knee_brace',(x+s*.12,3.22,3.62),(x+s*.72,3.61,3.62),.09,wood)
            b.beam('Truss_brace',(x,3.30,3.40),(x,3.85,2.85),.09,wood)
    # Mono-pitch Howe trusses: chords, north end post, timber diagonals, iron rods.
    for x in TRUSS_X:
        b.box('Truss_bottom_chord',(x,3.95,0),(.15,.20,7.24),wood)
        b.beam('Truss_top_chord',(x,top_at(YS_MW,-3.62)-.335,-3.62),(x,top_at(YS_MW,3.62)-.335,3.62),.18,wood)
        b.box('Truss_end_post',(x,4.97,-3.53),(.16,1.84,.20),wood)
        for z,y in ((-1.20,5.41),(1.20,4.94)):
            b.cyl('Truss_rod',(x,(CHORD_TOP+y)/2,z),.024,y-CHORD_TOP,iron,axis='y',n=6)
        b.beam('Truss_diagonal',(x,CHORD_TOP,-3.55),(x,5.41,-1.20),.12,wood)
        b.beam('Truss_diagonal',(x,CHORD_TOP,-1.20),(x,4.94,1.20),.12,wood)
        b.beam('Truss_diagonal',(x,CHORD_TOP,1.20),(x,4.45,3.55),.12,wood)
    b.box('Hanger_timber',(-.12,3.75,TIMBER_Z),(10.25,.20,.15),wood)
    purlins(b,YS_MW,-5.60,5.60,(-3.45,-2.10,-.75,.60,1.95,3.30))
    sheet_roof(b,YS_MW)
    b.box('Entry_step',(1.42,.10,3.78),(2.45,.20,.33),wood)

def mw_drive(b):
    """Port coupling -> open mitre pair -> upright -> open mitre pair -> 120 rpm line shaft."""
    # Half coupling on the footprint edge, exactly as the shaft pieces.
    b.cyl('Half_coupling',(-5.90,1.05,Z_LINE),.21,.20,iron,axis='x',n=lod_pick(b,16,12,8))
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
    if b.lod!='far': b.cyl('Oil_cup',(X_UP,3.26,Z_LINE),.034,.09,iron,n=6)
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
        b.box('Parts_cabinet',(-3.90,.65,-3.15),(1.00,.90,.45),wood)
    if b.lod=='near':
        for i in range(5):
            b.box('Hanging_tool',(-5.12,1.95,-3.15+i*.22),(.05,.34,.05),iron)
            b.box('Hanging_tool',(-5.12,1.72,-3.15+i*.22),(.06,.16,.12),iron)

def machine_works(b):
    mw_shell(b); mw_drive(b); mw_machines(b)
    check_mw(b)

def check_mw(b):
    """Contract, roof clearance, gear meshing, hanger spans and walkway clearance."""
    bpy.context.view_layer.update()
    coupling=[o for o in b.col.objects if o.name.startswith(('Half_coupling','Coupling_'))]
    west=min((o.matrix_world@v.co).x for o in coupling for v in o.data.vertices)
    assert abs(west+6.0)<.002,('coupling face',west)
    for o in coupling:
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            assert math.hypot(p.z-1.05,-p.y-Z_LINE)<.217,('coupling off axis',o.name)
    for o in b.col.objects:
        if not o.name.startswith(('Upright','Truss','Purlin','Hanger_timber','North_sill','East_sill','West_sill','Power_pier','Eave_plate','Verge_rafter','Wall_brick','Coping_brick')): continue
        for v in o.data.vertices:
            p=o.matrix_world@v.co; z=-p.y
            assert p.z<top_at(YS_MW,z)-.055+.002,('through the roof',o.name,round(p.z,3),round(top_at(YS_MW,z),3))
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
    # Wall plates, rolled-iron rafters and the roof.
    b.box('North_wall_plate',(0,6.21,-3.68),(11.4,.24,.20),wood)
    b.box('South_wall_plate',(0,4.74,3.68),(11.4,.24,.20),wood)
    for x in (-2.90,0,2.90): i_beam(b,'Rafter',(x,6.255,-3.68),(x,4.785,3.68),.25,.13,iron)
    for x in (-5.675,5.675): b.beam('Verge_rafter',(x,top_at(YS_AH,-3.68)-.34,-3.68),(x,top_at(YS_AH,3.68)-.34,3.68),.17,wood)
    if b.lod=='near':
        for z0,z1 in ((-3.4,-.2),(.2,3.4)):
            b.cyl('Wind_rod',(-4.28,(top_at(YS_AH,z0)+top_at(YS_AH,z1))/2-.5,(z0+z1)/2),.018,3.3,iron,axis='z',n=6)
    purlins(b,YS_AH,-5.85,5.85,(-3.45,-2.10,-.75,.60,1.95,3.30))
    sheet_roof(b,YS_AH)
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
    for o in b.col.objects:
        if not o.name.startswith(('North_pier','South_pier','Door_pier','End_pier','Rafter','Purlin','Runway','Cladding','Girt','North_wall','South_wall','Verge','North_sill','West_sill','East_sill','South_sill','Wall_brick','Coping_brick','Door_track','Door_leaf')): continue
        for v in o.data.vertices:
            p=o.matrix_world@v.co; z=-p.y
            assert p.z<top_at(YS_AH,z)-.055+.002,('through the roof',o.name,round(p.z,3))
    crane=[o for o in b.col.objects if o.name.startswith(('Bridge_girder','End_truck','Truck_wheel','Crab','Cross_shaft','Travel_','Axle_gear','Hoist_','Traverse_','Pocket_'))]
    top=max((o.matrix_world@v.co).z for o in crane for v in o.data.vertices)
    for z in (3.45,3.10):     # the crane must clear the rafters at its lowest reach
        assert top<top_at(YS_AH,z)-.055-.16-.25-.05,('crane fouls the rafter',round(top,3))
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

BUILD={'machine_works':machine_works,'assembly_hall':assembly_hall}
export_candidate(BUILD[SPEC['id']],port_markers())
