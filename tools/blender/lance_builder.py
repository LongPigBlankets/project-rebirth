"""Injection lance ladder candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.

G1 injection_lance (TL3): consumable refractory-coated lance on a monorail trolley with counterweight and
hand winch; blow tank fed by an air-motor screw; compressed-air valve train; flexible hose.
G2 electric_injection_lance (TL4): water-cooled lance on a carriage riding an inclined box girder, electric
hoist with encoder on a column platform; injection vessel on load cells fed by pneumatic transfer; electric
gas preheater; closed-loop cooling skid; isolator, cabinet, tray, pendant, stack light.
Designs: .asset-image/batches/modules-1/<id>/design.md. Godot metres (X east, Y up, Z south). Static models.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

GLAND=Vector((-2.80,1.05,0.0))   # lance passes through the centre of the ball-joint lance port
# G2 only: a mid-dark control grey (kit cabinet_grey renders near-white in game) and matte aluminium lagging.
CONTROL_GREY=paint('ControlGrey',(.20,.215,.21),.7,.1)
LAGGING=paint('Lagging',(.42,.43,.42),.85,.2)
# Injection light (owner 2026-09-17): the lance alludes to injection with light, not with fire equipment.
FLARE=glow('LanceFlare',(1.0,.45,.08),.9)      # G1: orange-white flare at the tip
HOT=glow('LanceHot',(.90,.20,.02),1.3)          # G1: hot-glow on the last part of the lance
ARC=glow('ArcGlow',(.10,.35,1.0),.6)            # G2: blue-white plasma arc (name must not contain 'Blue': the game repaints those)

# ---------------------------------------------------------------- helpers
def near(b): return b.lod=='near'
def far(b): return b.lod=='far'
def box(b,name,x0,x1,y0,y1,z0,z1,m=None,bevel=0.0):
    return b.box(name,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),m or iron,bevel=bevel)
def obox(b,name,c,u,v,size,m=None):
    """Box on local axes u, v (w = u x v); size along (u, v, w)."""
    c=Vector(c); u=Vector(u).normalized(); v=Vector(v).normalized(); w=u.cross(v).normalized()
    pts=[tuple(c+u*size[0]*(sx-.5)+v*size[1]*(sy-.5)+w*size[2]*(sz-.5)) for sx in (0,1) for sy in (0,1) for sz in (0,1)]
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return surface(b,name,pts,faces,m or iron)
def loft(b,name,rings,m=None,cap0=True,cap1=True,smooth=False):
    k=len(rings[0]); verts=[tuple(p) for r in rings for p in r]
    faces=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(rings)-1) for i in range(k)]
    if cap0: faces.append(tuple(range(k-1,-1,-1)))
    if cap1: faces.append(tuple(range((len(rings)-1)*k,len(rings)*k)))
    return surface(b,name,verts,faces,m or iron,smooth)
def revolve(b,name,base,axis,profile,m=None,n=None,smooth=True):
    n=n or lod_pick(b,18,12,8); u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(base)
    rings=[[tuple(c+a_*s+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*max(r,.004)) for i in range(n)] for s,r in profile]
    return loft(b,name,rings,m,True,True,smooth)
def dished(s0,r,height,steps,sign=1):
    """Profile points of an ellipsoidal head starting at the tangent line s0."""
    return [(s0+sign*height*math.sin(t),r*math.cos(t)) for t in [k*(math.pi/2*.93)/steps for k in range(1,steps+1)]]
def rod(b,name,p,q,r,m=None,sides=None):
    return lean_tube(b,name,[tuple(p),tuple(q)],r,sides or lod_pick(b,10,8,6),m or iron)
def small(b,name,points,r=.02,m=None):
    return lean_tube(b,name,rounded_path(points,max(r*3,.06),lod_pick(b,2,1,1)),r,lod_pick(b,6,4,4),m or iron)
def hose(b,name,points,r,m):
    return lean_tube(b,name,rounded_path(points,.22,lod_pick(b,4,2,1)),r,lod_pick(b,8,5,4),m)
def drop_far(b,prefixes):
    if not far(b): return
    for ob in list(b.col.objects):
        if ob.name.split('.')[0].startswith(tuple(prefixes)): bpy.data.objects.remove(ob,do_unlink=True)
def lance_axis(K):
    d=Vector((1,K,0)).normalized(); n=Vector((-K,1,0)).normalized()
    def at(x): return Vector((x,GLAND.y+K*(x-GLAND.x),0.0))
    return d,n,at
def plug_valve(b,name,centre,axis,r,lever,m=None):
    c=Vector(centre); b.cyl(name+'_body',tuple(c),r*1.5,r*2.6,m or iron,axis=axis,n=lod_pick(b,10,8,6))
    if not far(b): b.beam(name+'_lever',tuple(c),tuple(c+Vector(lever)),.03,m or iron)
def fixed_ladder(b,name,x,z,y0,y1,width=.44,m=None):
    """Ladder facing x with stiles to 1 m above the landing; rungs 0.28 m (near) or 0.56 m (medium) apart."""
    m=m or iron
    for s in (-width/2,width/2): b.beam(name+'_stile',(x,y0,z+s),(x,y1+1.0,z+s),.05,m)
    if far(b): return
    step=lod_pick(b,.28,.56,.56); y=y0+step
    while y<y1+.9: b.beam(name+'_rung',(x,y,z-width/2),(x,y,z+width/2),.028,m); y+=step
def open_hopper(b,name,cx,cz,y0,y1,bottom,top,m,wall=.03):
    """Open-topped square hopper: a thick frustum shell with an inner wall, open to the sky."""
    def ring(y,half): return [(cx-half,y,cz-half),(cx+half,y,cz-half),(cx+half,y,cz+half),(cx-half,y,cz+half)]
    rings=[ring(y0,bottom/2),ring(y1,top/2),ring(y1,top/2-wall),ring(y0+wall,bottom/2-wall)]
    return loft(b,name,rings,m,True,True)
def chute_trough(b,name,half_w,z0,y0,z1,y1,m,cheek=.16):
    """Open inclined chute running along z: a floor plate with two side cheeks; (z0, y0) is the lip."""
    a_=Vector((0,y0,z0)); c_=Vector((0,y1,z1)); u=(c_-a_).normalized(); L=(c_-a_).length; mid=(a_+c_)/2
    v=Vector((0,1,0))-u*u.y; v.normalize()
    obox(b,name+'_floor',(0,mid.y-v.y*.012,mid.z-v.z*.012),u,Vector((1,0,0)),(L,2*half_w+.048,.024),m)
    for sx in (-1,1): obox(b,name+'_cheek',(sx*(half_w+.012),mid.y+v.y*cheek/2,mid.z+v.z*cheek/2),u,v,(L,cheek,.024),m)
def pad(b,name,x0,x1,z0,z1,h=.10):
    box(b,name,x0,x1,0,h,z0,z1,concrete)

def lance_port(b,K,body,flange_r,spigot_r,sleeve_r):
    """Ball-joint lance port: an open flanged spigot on the lance_out edge (mates with the chamber's east
    port flange), a ball socket that lets the inclined lance pass, and an inclined gland sleeve behind it.
    The lance tip sits inside the open spigot bore at the edge."""
    d=Vector((1,K,0)).normalized(); c=GLAND
    pad(b,'Port_pad',-2.98,-2.30,-.36,.36)
    box(b,'Port_pedestal',-2.88,-2.72,.10,c.y-.20,-.08,.08,iron)
    box(b,'Port_pedestal_foot',-2.98,-2.62,.10,.14,-.22,.22,iron)
    if near(b): tube(b,'Port_spigot',[(-2.99,c.y,0),(c.x-.10,c.y,0)],spigot_r,.02,body)
    else: rod(b,'Port_spigot',(-2.99,c.y,0),(c.x-.10,c.y,0),spigot_r,body,lod_pick(b,14,10,8))
    annulus(b,'Lance_port_flange',(-2.97,c.y,0),'x',spigot_r-.02,flange_r,.06,iron,lod_pick(b,24,12,8))
    if near(b): bolt_circle(b,'Lance_port_flange_bolt',(-2.965,c.y,0),'x',flange_r*.80,8,.02,.07,iron)
    steps=lod_pick(b,6,4,3); rb=sleeve_r+.07
    revolve(b,'Port_ball',(c.x,c.y,0),'x',[(-rb*math.cos(t),rb*math.sin(t)) for t in [k*math.pi/steps for k in range(1,steps)]],body,lod_pick(b,14,10,8))
    s0=c+d*(rb-.03); s1=c+d*(rb+.34)
    rod(b,'Lance_gland_sleeve',s0,s1,sleeve_r,body,lod_pick(b,14,10,8))
    rod(b,'Lance_gland_follower',s1-d*.02,s1+d*.05,sleeve_r+.035,iron,lod_pick(b,14,10,8))
    if near(b): bolt_circle(b,'Gland_follower_bolt',tuple(s1+d*.015),'x',sleeve_r+.012,6,.014,.05,iron)
    return s1+d*.05

# ================================================================= G1: Injection Lance (TL3)
def injection_lance(b):
    K=.30; d,n,at=lance_axis(K); w=Vector((0,0,1))
    RAIL=.50; DEPTH=.20
    cosT=1/math.sqrt(1+K*K)
    def rail_top(x): return at(x).y+(RAIL+DEPTH/2)/cosT

    gland_end=lance_port(b,K,iron,.30,.13,.13)
    # Lance: glowing nozzle in the port bore, hot-glow on the burnt-back front, refractory coating, bare pipe.
    rod(b,'Lance_nozzle_glow',at(-2.985),at(-2.62),.055,FLARE,lod_pick(b,10,8,6))
    # Hot-glow gradient where the lance leaves the port: orange-white, then orange, then the dull coating.
    rod(b,'Lance_hot_white',at(-2.25),at(-2.02),.10,FLARE,lod_pick(b,12,8,6))
    rod(b,'Lance_hot_front',at(-2.02),at(-1.58),.10,HOT,lod_pick(b,12,8,6))
    rod(b,'Lance_coating',at(-1.58),at(-1.20),.10,refractory,lod_pick(b,12,8,6))
    # Flare at the mouth: a glow disc in the bore and short rays in the flange plane.
    b.cyl('Tip_flare_core',(-2.99,1.05,0),.10,.025,FLARE,axis='x',n=lod_pick(b,12,10,8))
    for i in range(lod_pick(b,8,6,4)):
        a=i*math.tau/lod_pick(b,8,6,4)+.2; ln=.36 if i%2==0 else .26
        b.beam('Tip_flare_ray',(-3.0,1.05+math.sin(a)*.10,math.cos(a)*.10),(-3.0,1.05+math.sin(a)*ln,math.cos(a)*ln),.028,FLARE)
    rod(b,'Lance_pipe',at(-1.26),at(.98),.058,iron,lod_pick(b,10,8,6))
    for x in ([-1.20,-.2] if not far(b) else []): rod(b,'Lance_joint_collar',at(x-.05),at(x+.05),.078,iron,lod_pick(b,10,8,6))
    rod(b,'Lance_head',at(.92),at(1.12),.10,iron,lod_pick(b,12,8,6))
    rod(b,'Lance_head_nipple',at(1.10),at(1.26),.06,iron,lod_pick(b,10,8,6))
    # Monorail I-beam hung from two portals.
    x0,x1=-2.28,1.72
    p=at(x0)+n*RAIL; q=at(x1)+n*RAIL; c=(p+q)/2; L=(q-p).length
    obox(b,'Monorail_web',c,d,n,(L,DEPTH,.016),blue)
    for s in (-1,1): obox(b,'Monorail_flange',c+n*s*(DEPTH/2-.012),d,n,(L,.024,.12),blue)
    for xs in (x0+.05,x1-.05): obox(b,'Monorail_end_stop',at(xs)+n*(RAIL-.13),d,n,(.05,.08,.14),iron)
    # Trolley: side plates, four wheels on the bottom flange, hangers and two lance clamps.
    XT=.55; T=at(XT)+n*RAIL
    for s in (-1,1):
        obox(b,'Trolley_plate',T-n*.14+w*s*.085,d,n,(.50,.42,.02),blue)
        for e in ((-1,1) if near(b) else ()):
            b.cyl('Trolley_wheel',tuple(T-n*(DEPTH/2-.055)+d*e*.16+w*s*.05),.055,.035,iron,axis='z',n=lod_pick(b,12,8,6))
    for e in (-1,1):
        obox(b,'Trolley_spacer',T-n*.30+d*e*.18,d,n,(.06,.06,.19),iron)
        rod(b,'Lance_clamp',at(XT+e*.18)-d*.05,at(XT+e*.18)+d*.05,.085,blue,lod_pick(b,10,8,6))
        obox(b,'Clamp_hanger',at(XT+e*.18)+n*.18,d,n,(.05,.20,.05),iron)
    # Portals: goalpost frames above the monorail.
    for name,x in (('West_portal',-2.05),('East_portal',1.55)):
        top=rail_top(x)
        for s in (-1,1):
            pad(b,name+'_pad',x-.16,x+.16,s*.62-.16,s*.62+.16)
            box(b,name+'_leg',x-.06,x+.06,.10,top+.16,s*.62-.06,s*.62+.06,blue)
            box(b,name+'_base',x-.11,x+.11,.10,.13,s*.62-.11,s*.62+.11,iron)
            if not far(b): b.beam(name+'_knee',(x,top-.40,s*.62),(x,top+.02,s*.24),.05,blue)
        box(b,name+'_beam',x-.07,x+.07,top,top+.16,-.72,.72,blue)
        box(b,name+'_hanger',x-.09,x+.09,top-.02,top+.01,-.08,.08,iron)
    # Counterweight: rope from the trolley over the head sheave, weight in a guide, rope to the winch drum.
    top=rail_top(1.55); SH=Vector((1.88,top-.06,0)); R=.15
    box(b,'Sheave_bracket',1.49,2.12,top+.16,top+.26,-.12,.12,blue)
    for s in (-1,1): box(b,'Sheave_cheek',1.80,1.96,top-.20,top+.16,s*.05-.01,s*.05+.01,iron)
    annulus(b,'Head_sheave',tuple(SH),'z',R-.04,R,.06,iron,lod_pick(b,20,12,8))
    b.cyl('Head_sheave_hub',tuple(SH),.04,.11,iron,axis='z',n=8)
    for s in (-1,1): box(b,'Weight_guide',1.94,2.12,.10,top+.16,s*.14-.02,s*.14+.02,iron)
    pad(b,'Weight_guide_pad',1.86,2.20,-.26,.26)
    CW=(2.03,1.55,2.15)
    box(b,'Counterweight',1.93,2.13,CW[1],CW[2],-.10,.10,iron,bevel=.01)
    eye=T+d*.26-n*.06
    rope=.02   # 40 mm wire rope, thick enough to read from the game cameras
    small(b,'Rope_trolley',[tuple(eye),(SH.x-.02,SH.y+R*.98,0)],rope,iron)
    small(b,'Rope_weight',[(SH.x+R,SH.y,0),(CW[0],CW[2],0)],rope,iron)
    # Hand winch on its own blue stand north of the weight guide, clear of the south valve train: the rope drops
    # from the weight to a lead sheave at the guide foot and runs north to the drum; crank grip at about 1.1 m.
    LS=Vector((2.03,.28,0))
    b.cyl('Lead_sheave',tuple(LS),.10,.05,iron,axis='x',n=lod_pick(b,14,10,8))
    b.cyl('Lead_sheave_pin',tuple(LS),.022,.20,iron,axis='x',n=6)
    for sx in (-1,1): box(b,'Lead_sheave_cheek',LS.x+sx*.075-.012,LS.x+sx*.075+.012,.14,.40,-.16,.16,iron)
    small(b,'Rope_winch',[(CW[0],CW[1],0),(LS.x,LS.y+.10,0)],rope,iron)
    WD=Vector((2.03,.55,-.78))
    small(b,'Rope_to_drum',[(LS.x,LS.y,-.10),(WD.x,WD.y-.13,WD.z)],rope,iron)
    pad(b,'Winch_pad',1.74,2.40,-1.08,-.48)
    for s in (-1,1): box(b,'Winch_frame',WD.x+s*.22-.025,WD.x+s*.22+.025,.10,.95,-1.02,-.54,blue)
    box(b,'Winch_crossbar',WD.x-.22,WD.x+.22,.86,.92,-1.00,-.94,blue)
    b.cyl('Winch_drum',tuple(WD),.12,.36,iron,axis='x',n=lod_pick(b,14,10,8))
    for s in (-1,1): b.cyl('Winch_drum_flange',tuple(WD+Vector((s*.19,0,0))),.18,.025,iron,axis='x',n=lod_pick(b,14,10,8))
    b.cyl('Winch_shaft',tuple(WD+Vector((.08,0,0))),.025,.62,iron,axis='x',n=6)
    PN=WD+Vector((0,.23,0))
    b.cyl('Winch_gear',tuple(WD+Vector((.30,0,0))),.17,.03,blue,axis='x',n=lod_pick(b,18,10,8))
    b.cyl('Winch_pinion_shaft',tuple(PN+Vector((.12,0,0))),.022,.52,iron,axis='x',n=6)
    b.cyl('Winch_pinion',tuple(PN+Vector((.30,0,0))),.055,.035,iron,axis='x',n=8)
    if not far(b):
        b.beam('Winch_crank',tuple(PN+Vector((.39,0,0))),tuple(PN+Vector((.39,.32,0))),.04,iron)
        b.cyl('Winch_crank_grip',tuple(PN+Vector((.45,.32,0))),.025,.13,iron,axis='x',n=6)
    if near(b): b.beam('Winch_pawl',tuple(WD+Vector((.27,.26,-.10))),tuple(WD+Vector((.27,.16,-.20))),.03,iron)
    assert 1.0<=PN.y+.32<=1.5

    # ---- Air (south side, facing the operator): flange, gate valve, relief valve, gauges, globe valve, injector.
    ZA=.95; YA=1.05; RA=.055
    flange(b,'Air_in_flange',(2.965,YA,0),'x',.20,.06,8 if near(b) else 0,iron)
    pipe(b,'Air_main',[(2.94,YA,0),(2.80,YA,0),(2.80,YA,ZA),(-.10,YA,ZA),(-.10,.36,ZA),(-.25,.36,ZA)],RA,iron,bend=.22)
    for x,z in ((2.80,.50),(.40,ZA)):
        box(b,'Air_main_support',x-.04,x+.04,.10,YA-RA,z-.04,z+.04,iron)
        pad(b,'Air_main_support_pad',x-.10,x+.10,z-.10,z+.10,.10)
    valve(b,'Air_gate_valve',(2.05,YA,ZA),'x',RA,'y',.22,.14)
    small(b,'Relief_valve_riser',[(1.72,YA+RA-.01,ZA),(1.72,YA+.18,ZA)],.022,iron)
    b.cyl('Relief_valve_body',(1.72,YA+.23,ZA),.038,.10,iron,n=8)
    b.cyl('Relief_valve_spring',(1.72,YA+.36,ZA),.024,.16,iron,n=6)
    if not far(b): b.beam('Relief_valve_lever',(1.72,YA+.44,ZA),(1.84,YA+.36,ZA),.02,iron)
    for x,name in ((1.48,'Supply_gauge'),(.62,'Blowing_gauge')):
        small(b,name+'_riser',[(x,YA+RA-.01,ZA),(x,YA+.30,ZA)],.016,iron)
        gauge(b,name,(x,YA+.34,ZA+.08),'z',.09,.07)
    valve(b,'Air_globe_valve',(1.20,YA,ZA),'x',RA,'y',.20,.12)
    b.cyl('Injector_body',(-.40,.36,ZA),.085,.32,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Injector_branch',(-.40,.36,ZA-.13),.06,.10,iron,axis='z',n=8)
    b.cyl('Injector_outlet',(-.40,.48,ZA),.065,.10,iron,n=8)
    box(b,'Injector_stand',-.45,-.35,.10,.28,ZA-.05,ZA+.05,iron)
    b.cyl('Injector_blind_flange',(-.575,.36,ZA),.10,.03,iron,axis='x',n=lod_pick(b,12,8,6))
    # Pressurising branch: tees off after the regulating valve, passes low under the lance to the tank side and
    # rises to the tank top, with a needle valve at hand height and the tap for the screw's air motor.
    press=[(.95,YA,ZA),(.95,YA,-1.25),(.95,2.30,-1.25),(.28,2.30,-1.25),(.28,2.30,-1.60),(.28,1.84,-1.60)]
    small(b,'Pressurising_line',press,.025,iron)
    box(b,'Pressurising_support',.91,.99,.10,YA-.02,-.04,.04,iron)
    b.cyl('Needle_valve',(.95,1.40,-1.25),.045,.12,iron,n=8)
    if not far(b):
        b.cyl('Needle_valve_stem',(1.05,1.40,-1.25),.012,.14,iron,axis='x',n=6)
        handwheel(b,'Needle_valve_wheel',(1.12,1.40,-1.25),'x',.07,iron)
    small(b,'Air_motor_tap',[(.95,2.30,-1.30),(.95,2.30,-2.15),(.95,2.52,-2.15),(.40,2.52,-2.15)],.018,iron)

    # ---- Powder: coupling, boot, inclined screw with air motor, blow tank, metering plug cock, powder line.
    # Carbon arrives as loose Pure Carbon powder: an open iron receiving chute on the north edge (lip at the
    # 1.20 m port), a receiving hopper with a hand slide gate, a spout into the boot of an enclosed bucket
    # elevator, and an inclined discharge chute from the elevator head to the tank's charging valve.
    chute_trough(b,'Carbon_chute',.22,-2.99,1.20,-2.70,.96,iron)
    HZ=-2.58
    open_hopper(b,'Carbon_hopper',0,HZ,.62,.95,.18,.64,iron)
    for sx in (-1,1):
        for sz in (-1,1): box(b,'Carbon_hopper_leg',sx*.28-.025,sx*.28+.025,.10,.93,HZ+sz*.28-.025,HZ+sz*.28+.025,iron)
    box(b,'Slide_gate_body',-.14,.14,.54,.62,HZ-.12,HZ+.12,iron)
    box(b,'Slide_gate_plate',.14,.46,.565,.595,HZ-.10,HZ+.10,iron)
    box(b,'Slide_gate_guide',-.16,.52,.53,.54,HZ-.13,HZ+.13,iron)
    if not far(b):
        b.beam('Slide_gate_rod',(.46,.58,HZ),(.72,.58,HZ),.022,iron)
        b.beam('Slide_gate_handle',(.72,.50,HZ),(.72,.66,HZ),.03,iron)
    pad(b,'Carbon_hopper_pad',-.34,.34,HZ-.34,HZ+.34)
    EZ=-2.15
    small(b,'Carbon_spout',[(0,.54,HZ+.02),(0,.34,EZ-.10)],.055,iron)
    box(b,'Elevator_boot',-.18,.18,.10,.36,EZ-.20,EZ+.20,iron,bevel=.01)
    box(b,'Elevator_casing',-.12,.12,.36,2.40,EZ-.14,EZ+.14,iron)
    if not far(b):
        for y in (.95,1.65): box(b,'Elevator_casing_joint',-.14,.14,y-.02,y+.02,EZ-.16,EZ+.16,iron)
    revolve(b,'Elevator_head',(-.15,2.52,EZ),'x',[(0,.20),(.30,.20)],iron,lod_pick(b,14,10,8),smooth=False)
    box(b,'Elevator_head_base',-.15,.15,2.34,2.52,EZ-.20,EZ+.20,iron)
    b.cyl('Elevator_air_motor',(.28,2.52,EZ),.09,.24,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Air_motor_silencer',(.28,2.64,EZ),.03,.10,iron,n=8)
    small(b,'Elevator_discharge',[(0,2.40,EZ+.18),(0,2.02,-1.62)],.06,iron)
    TX,TZ,TR=0.0,-1.6,.50
    prof=[(0,.06),(.10,.07),(.48,TR),(1.10,TR)]+dished(1.10,TR,.25,lod_pick(b,4,3,2))
    revolve(b,'Blow_tank',(TX,.50,TZ),'y',prof,iron,lod_pick(b,20,12,8))
    if near(b):
        for y in (.98,1.60): b.cyl('Blow_tank_band',(TX,y,TZ),TR+.012,.05,iron,n=lod_pick(b,20,12,8))
    b.cyl('Charging_valve_seat',(TX,1.86,TZ),.11,.06,iron,n=lod_pick(b,12,8,6))
    b.cyl('Charging_valve',(TX,1.94,TZ),.075,.10,iron,n=lod_pick(b,12,8,6))
    if not far(b): b.beam('Charging_valve_lever',(TX,1.96,TZ),(TX-.40,2.02,TZ),.025,iron)
    b.cyl('Pressurising_nozzle',(.28,1.83,TZ),.04,.06,iron,n=8)
    b.cyl('Tank_relief_valve',(-.25,1.86,TZ),.035,.14,iron,n=8)
    b.cyl('Tank_relief_cap',(-.25,1.96,TZ),.05,.05,iron,n=8)
    gauge(b,'Tank_gauge',(TX+.60,1.45,TZ),'x',.09,.10)
    for i in range(3):
        a=math.pi/2+i*math.tau/3; lx=TX+math.cos(a)*.58; lz=TZ+math.sin(a)*.58
        box(b,'Tank_leg',lx-.045,lx+.045,.10,1.04,lz-.045,lz+.045,iron)
        b.beam('Tank_lug',(lx,1.02,lz),(TX+math.cos(a)*.46,1.02,TZ+math.sin(a)*.46),.08,iron)
    pad(b,'Tank_pad',TX-.70,TX+.70,TZ-.70,TZ+.70)
    # Metering plug cock under the cone, worked from a floor stand east of the tank: horizontal extension spindle,
    # bevel box and a handwheel at 1.10 m.
    b.cyl('Metering_cock_body',(TX,.44,TZ),.075,.14,iron,n=lod_pick(b,10,8,6))
    b.cyl('Metering_cock_plug',(TX+.09,.44,TZ),.05,.08,iron,axis='x',n=8)
    b.cyl('Metering_spindle',(TX+.44,.44,TZ),.02,.62,iron,axis='x',n=6)
    FS=Vector((TX+.80,0,TZ))
    box(b,'Metering_bevel_box',FS.x-.07,FS.x+.07,.36,.52,FS.z-.07,FS.z+.07,iron)
    box(b,'Metering_floor_stand',FS.x-.05,FS.x+.05,.10,1.02,FS.z-.05,FS.z+.05,iron)
    box(b,'Metering_stand_foot',FS.x-.14,FS.x+.14,.10,.14,FS.z-.14,FS.z+.14,iron)
    b.cyl('Metering_stand_head',(FS.x,1.05,FS.z),.05,.08,iron,n=8)
    handwheel(b,'Metering_handwheel',(FS.x,1.10,FS.z),'y',.13,iron)
    if not far(b): box(b,'Metering_indicator',FS.x-.01,FS.x+.01,.80,1.00,FS.z+.05,FS.z+.07,refractory)
    assert 1.0<=1.10<=1.5
    small(b,'Powder_line',[(TX,.40,TZ),(TX,.30,TZ+.18),(TX,.30,.62),(-.40,.30,.62),(-.40,.36,ZA-.16)],.045,iron)
    for z in (-.55,.25): box(b,'Powder_line_stool',-.05,.05,.10,.26,z-.05,z+.05,iron)
    # Flexible hose with a slack loop from the injector up to the swivel head.
    tail=at(1.26)
    hpts=[(-.40,.52,ZA),(-.40,.85,ZA),(.15,1.30,.75),(.95,1.85,.48),(1.48,2.15,.18),(tail.x+.16,tail.y+.02,0),(tail.x-.01,tail.y,0)]
    hose(b,'Lance_hose',hpts,.05,cable_black)
    if near(b):
        b.cyl('Hose_clamp',hpts[0],.07,.05,iron,n=8); rod(b,'Hose_clamp',at(1.28),at(1.34),.07,iron,8)
    # Spare consumable lances on a rack: the coated lance is burnt back in service and replaced.
    for x in (-2.0,.2):
        box(b,'Lance_rack_trestle',x-.04,x+.04,.10,.56,2.18,2.62,iron)
        box(b,'Lance_rack_bar',x-.06,x+.06,.56,.60,2.12,2.68,iron)
        pad(b,'Lance_rack_pad',x-.12,x+.12,2.14,2.66,.10)
    for z in ((2.26,2.40,2.54) if not far(b) else (2.40,)):
        rod(b,'Spare_lance_coating',(-2.55,.66,z),(-.90,.66,z),.06,refractory,lod_pick(b,8,6,6))
        rod(b,'Spare_lance_pipe',(-.92,.66,z),(.75,.66,z),.042,iron,lod_pick(b,8,6,6))
    drop_far(b,('Air_gate_valve_handwheel','Air_globe_valve_handwheel','Air_gate_valve_end','Air_globe_valve_end','Trolley_wheel','Air_main_support_pad','Gland_pedestal_foot','Tank_relief_cap','Pressurising_nozzle','Injector_stand','Winch_pad','Winch_crossbar','Metering_stand_foot','Hose_clamp','Winch_drum_flange','Winch_pinion','Winch_gear','Metering_bevel_box','Metering_handwheel_spoke','Metering_stand_head','Metering_cock_plug','Needle_valve','Relief_valve_spring','Supply_gauge','Blowing_gauge','Tank_gauge','Injector_blind_flange','Elevator_casing_joint','Carbon_hopper_leg','Slide_gate_guide','Carbon_hopper_pad','Charging_valve_seat','Monorail_end_stop','West_portal_base','East_portal_base'))
    # Self-checks: lance clears the rail; clamps sit on the lance axis; rope reaches the trolley.
    assert (RAIL-DEPTH/2)-.075>.2
    assert abs((at(XT)-GLAND).normalized().dot(d))>.999
    assert abs(at(-2.985).y-1.05)<.13-.055-.004   # nozzle stays inside the spigot bore
    assert rail_top(1.55)+.26<SPEC['height_max']

# ================================================================= G2: Electric Injection Lance (TL4)
def electric_injection_lance(b):
    K=.36; d,n,at=lance_axis(K); w=Vector((0,0,1))
    GIR=.50; GD=.28; GW=.22
    cosT=1/math.sqrt(1+K*K)
    def girder_top(x): return at(x).y+(GIR+GD/2)/cosT
    def girder_bottom(x): return at(x).y+(GIR-GD/2)/cosT

    lance_port(b,K,stainless,.24,.12,.13)
    # Plasma-assisted tip: arc core in the port bore, arc strands crackling across the mouth, a glow ring
    # in the torch sight window behind the gland.
    rod(b,'Plasma_tip_core',at(-2.985),at(-2.66),.05,ARC,lod_pick(b,10,8,6))
    b.cyl('Arc_core_disc',(-2.99,1.05,0),.09,.025,ARC,axis='x',n=lod_pick(b,12,10,8))
    random.seed(77)
    for k in range(lod_pick(b,5,2,2)):
        a=k*math.tau/lod_pick(b,5,2,2)+.4; pts=[]
        for t in range(5):
            r_=.09+t*.055; jit=random.uniform(-.22,.22)
            pts.append((-3.0,1.05+math.sin(a+jit)*r_,math.cos(a+jit)*r_))
        for q0,q1 in zip(pts,pts[1:]): b.beam('Arc_strand',q0,q1,.024,ARC)
    # Water-cooled lance and head block with gas and water nipples.
    rod(b,'Lance_tube',at(-2.66),at(.96),.075,stainless,lod_pick(b,12,8,6))
    rod(b,'Torch_body',at(-2.30),at(-1.72),.10,stainless,lod_pick(b,12,8,6))
    rod(b,'Torch_sight_ring',at(-2.04),at(-1.98),.104,ARC,lod_pick(b,12,8,6))
    if not far(b):
        for x in (-1.6,-.4): rod(b,'Lance_coupling',at(x-.04),at(x+.04),.090,iron,lod_pick(b,12,8,6))
    H=at(1.08)
    obox(b,'Lance_head',H,d,n,(.26,.24,.24),iron)
    rod(b,'Lance_gas_nipple',H+d*.12,H+d*.30,.05,stainless,lod_pick(b,10,8,6))
    for e in (-1,1): rod(b,'Lance_water_nipple',H+d*e*.06+w*.11,H+d*e*.06+w*.24,.028,stainless,6)
    # Box girder boom with rails on top.
    x0,x1=-2.22,1.55
    p=at(x0)+n*GIR; q=at(x1)+n*GIR; c=(p+q)/2; L=(q-p).length
    obox(b,'Boom_girder',c,d,n,(L,GD,GW),blue)
    for s in (-1,1): obox(b,'Boom_rail',c+n*(GD/2+.02)+w*s*.075,d,n,(L,.04,.04),iron)
    if near(b):
        for t in (.2,.4,.6,.8): obox(b,'Boom_stiffener',p+(q-p)*t+w*(GW/2+.006),d,n,(.03,GD-.02,.012),blue)
    # Carriage riding the rails; hanger plates down the south face; clamps under the girder.
    XC=.55; C=at(XC)+n*(GIR+GD/2+.13)
    obox(b,'Carriage_body',C,d,n,(.60,.16,.34),blue)
    for e in (-1,1):
        for s in (-1,1): rod(b,'Carriage_roller',C-n*.08+d*e*.22+w*s*.075-w*s*.03,C-n*.08+d*e*.22+w*s*.075+w*s*.03,.035,iron,lod_pick(b,8,6,6))
        hp=at(XC+e*.20)
        obox(b,'Carriage_hanger',(hp+C)/2+w*.15,d,n,(.10,(C-hp).dot(n)+.12,.03),blue)
        obox(b,'Clamp_arm',hp+w*.08,d,n,(.10,.06,.16),blue)
        rod(b,'Lance_clamp',hp-d*.06,hp+d*.06,.095,iron,lod_pick(b,12,8,6))
    for e in (-1,1): obox(b,'Limit_switch',at(XC+e*1.1)+n*GIR+w*(GW/2+.05),d,n,(.10,.12,.08),CONTROL_GREY)
    # West portal with hazard bands.
    xw=-2.05; gb=girder_bottom(xw)
    for s in (-1,1):
        pad(b,'Portal_pad',xw-.16,xw+.16,s*.45-.16,s*.45+.16)
        box(b,'Portal_leg',xw-.07,xw+.07,.10,gb-.10,s*.45-.07,s*.45+.07,blue)
        hazard_band(b,'Portal_hazard',(xw,.55,s*.45),'y',.085,.48,4)
    box(b,'Portal_beam',xw-.08,xw+.08,gb-.18,gb-.02,-.55,.55,blue)
    box(b,'Portal_seat',xw-.12,xw+.12,gb-.03,gb+.03,-.13,.13,iron)
    # Column, head platform, hoist.
    CX=1.75; DECK=3.30
    pad(b,'Column_pad',CX-.34,CX+.34,-.34,.34,.12)
    box(b,'Column',CX-.18,CX+.18,.12,DECK-.06,-.18,.18,blue)
    box(b,'Column_base',CX-.26,CX+.26,.12,.16,-.26,.26,iron)
    box(b,'Girder_bracket',x1-.05,CX-.18,girder_bottom(x1)-.08,girder_top(x1)+.02,-.14,.14,iron)
    platform(b,'Hoist_deck',1.57,2.85,-.70,.70,DECK,iron)
    box(b,'Deck_post',2.74,2.82,.10,DECK-.06,-.66,-.58,iron)
    pad(b,'Deck_post_pad',2.66,2.90,-.74,-.50)
    if not far(b): b.beam('Deck_knee',(CX+.18,DECK-.70,0),(2.40,DECK-.08,0),.07,blue)
    handrail(b,'Deck_rail',[(1.60,-.70),(2.85,-.70),(2.85,.12)],DECK,1.05,safety_yellow)
    handrail(b,'Deck_rail',[(2.85,.72),(1.60,.70)],DECK,1.05,safety_yellow)
    fixed_ladder(b,'Deck_ladder',2.93,.45,0.0,DECK,.44,iron)
    DR=Vector((1.72,DECK+.30,0))
    b.cyl('Hoist_drum',tuple(DR),.16,.40,iron,axis='z',n=lod_pick(b,16,12,8))
    for s in (-1,1):
        annulus(b,'Hoist_drum_flange',tuple(DR+w*s*.21),'z',.10,.21,.03,iron,lod_pick(b,14,6,6))
        box(b,'Hoist_bearing_stand',DR.x-.08,DR.x+.08,DECK,DR.y-.02,s*.30-.05,s*.30+.05,iron)
    b.cyl('Hoist_shaft',tuple(DR+w*.16),.04,.76,iron,axis='z',n=8)
    box(b,'Hoist_gearbox',1.90,2.26,DECK,DECK+.52,.28,.64,iron,bevel=.01)
    b.cyl('Hoist_motor',(2.52,DECK+.30,.46),.15,.42,stainless,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Hoist_motor_cowl',(2.78,DECK+.30,.46),.12,.10,stainless,axis='x',n=lod_pick(b,12,8,6))
    box(b,'Hoist_motor_terminal',2.42,2.62,DECK+.45,DECK+.56,.36,.56,CONTROL_GREY)
    b.cyl('Hoist_brake',(2.30,DECK+.30,.46),.12,.07,iron,axis='x',n=lod_pick(b,14,10,8))
    box(b,'Hoist_motor_feet',2.28,2.76,DECK,DECK+.14,.36,.56,iron)
    if not far(b):
        b.cyl('Hoist_encoder',tuple(DR-w*.40),.06,.10,CONTROL_GREY,axis='z',n=8)
        box(b,'Hoist_encoder_bracket',DR.x-.03,DR.x+.03,DECK,DR.y,-.44,-.36,iron)
    eye=C+d*.30+n*.02
    small(b,'Hoist_rope',[tuple(eye),(DR.x-.14,DR.y-.08,0)],.013,iron)
    stack_light(b,'Stack_light',(2.72,DECK,-.58),('green',))
    # Hazard band on the column where the carriage and hoses work.

    # ---- Cooling water skid (closed loop) and risers to the lance head.
    box(b,'Skid_base',1.05,2.85,0,.12,1.45,2.85,iron)
    b.cyl('Water_tank',(1.55,.55,2.40),.30,.90,blue,axis='x',n=lod_pick(b,16,12,8))
    for x in (1.25,1.85): box(b,'Water_tank_saddle',x-.05,x+.05,.12,.40,2.20,2.60,iron)
    b.cyl('Cooling_pump',(2.35,.34,2.40),.10,.22,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Cooling_pump_motor',(2.62,.34,2.40),.11,.30,stainless,axis='x',n=lod_pick(b,12,8,6))
    box(b,'Pump_feet',2.24,2.78,.12,.24,2.30,2.50,iron)
    box(b,'Cooler_frame',1.20,2.40,1.02,1.22,1.55,2.05,iron,bevel=.01)
    for x in (1.25,2.35):
        for z in (1.60,2.00): box(b,'Cooler_leg',x-.03,x+.03,.12,1.02,z-.03,z+.03,iron)
    annulus(b,'Cooler_fan_ring',(1.80,1.30,1.80),'y',.20,.24,.16,iron,lod_pick(b,16,8,6))
    b.cyl('Cooler_fan_motor',(1.80,1.44,1.80),.07,.14,stainless,n=8)
    if not far(b):
        for i in range(3):
            a=i*math.tau/3; b.beam('Cooler_fan_blade',(1.80,1.30,1.80),(1.80+math.cos(a)*.19,1.30,1.80+math.sin(a)*.19),.04,iron)
    small(b,'Water_suction',[(1.95,.55,2.40),(2.24,.34,2.40)],.035,iron)
    small(b,'Water_to_cooler',[(2.35,.44,2.40),(2.35,.70,2.40),(2.35,.70,1.80),(2.35,1.02,1.80)],.035,iron)
    rx=(1.68,1.84); rz=.24
    small(b,'Water_supply_riser',[(1.25,1.12,1.60),(1.25,1.12,1.25),(rx[0],1.12,1.25),(rx[0],1.12,rz),(rx[0],2.95,rz)],.035,stainless)
    small(b,'Water_return_riser',[(rx[1],2.95,rz),(rx[1],1.30,rz),(1.30,1.30,rz+.60),(1.30,.80,2.10),(1.30,.80,2.40)],.035,stainless)
    for i,x in enumerate(rx):
        nip=H+d*(-1 if i==0 else 1)*.06+w*.24
        hose(b,'Water_hose',[(x,2.95,rz),(x,3.05,rz+.12),(x-.40,2.90,.55),(nip.x+.10,nip.y-.10,.45),(nip.x,nip.y,nip.z+.02)],.032,cable_black)
    if not far(b):
        for y in (1.05,2.30): box(b,'Riser_clip',rx[0]-.05,rx[1]+.05,y-.03,y+.03,.18,.28,iron)
    box(b,'Water_level_glass',1.14,1.18,.40,.78,2.32,2.48,CONTROL_GREY)

    # ---- Air: flange, control valve, orifice + DP cell, heater, injector.
    ZA=-.85; YA=1.05; RA=.055
    flange(b,'Air_in_flange',(2.965,YA,0),'x',.20,.06,8 if near(b) else 0,iron)
    pipe(b,'Air_main',[(2.94,YA,0),(2.45,YA,0),(2.45,YA,ZA),(1.62,YA,ZA)],RA,iron,bend=.22)
    b.cyl('Control_valve_body',(2.15,YA,ZA),.08,.16,iron,axis='x',n=lod_pick(b,12,8,6))
    for s in (-1,1): b.cyl('Control_valve_flange',(2.15+s*.10,YA,ZA),.10,.03,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Control_valve_yoke',(2.15,YA+.22,ZA),.025,.26,iron,n=6)
    revolve(b,'Control_valve_actuator',(2.15,YA+.34,ZA),'y',[(0,.05),(.03,.16),(.10,.16),(.14,.05)],CONTROL_GREY,lod_pick(b,14,10,8))
    for s in (-1,1): b.cyl('Orifice_flange',(1.88+s*.035,YA,ZA),.10,.04,iron,axis='x',n=lod_pick(b,12,8,6))
    box(b,'DP_transmitter',1.80,1.96,YA+.22,YA+.40,ZA-.07,ZA+.07,CONTROL_GREY)
    if not far(b):
        for s in (-1,1): small(b,'DP_impulse',[(1.88+s*.035,YA+.09,ZA),(1.88+s*.035,YA+.22,ZA)],.012,stainless)
    # Electric preheater: lagged shell on saddles, terminal box on the inlet end.
    HX0,HX1=.20,1.60
    b.cyl('Heater_shell',((HX0+HX1)/2,YA,ZA),.23,HX1-HX0-.06,LAGGING,axis='x',n=lod_pick(b,16,12,8))
    for x in (HX0,HX1): b.cyl('Heater_head',(x,YA,ZA),.25,.06,iron,axis='x',n=lod_pick(b,16,8,8))
    if not far(b):
        for x in ((.48,.78,1.02,1.32) if near(b) else (.65,1.15)): b.cyl('Heater_lagging_band',(x,YA,ZA),.238,.03,iron,axis='x',n=lod_pick(b,16,12,8))
    for x in (.45,1.35):
        box(b,'Heater_saddle',x-.06,x+.06,.10,YA-.16,ZA-.18,ZA+.18,iron)
    pad(b,'Heater_pad',.25,1.55,ZA-.25,ZA+.25)
    box(b,'Heater_terminal_box',1.30,1.56,YA+.22,YA+.44,ZA-.13,ZA+.13,CONTROL_GREY)
    b.cyl('Heater_TC',(.40,YA+.28,ZA),.03,.14,stainless,n=6)
    box(b,'Heater_TC_head',.35,.45,YA+.34,YA+.42,ZA-.05,ZA+.05,CONTROL_GREY)
    pipe(b,'Hot_gas_line',[(HX0-.02,YA,ZA),(-.55,YA,ZA),(-.55,.38,ZA),(-.82,.38,ZA)],.075,LAGGING,bend=.24)
    b.cyl('Injector_body',(-.95,.38,ZA),.09,.30,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Injector_branch',(-.95,.38,ZA-.12),.065,.10,iron,axis='z',n=8)
    b.cyl('Injector_outlet',(-.95,.38,ZA+.12),.065,.10,iron,axis='z',n=8)
    box(b,'Injector_stand',-1.00,-.90,.10,.29,ZA-.05,ZA+.05,iron)
    b.cyl('Injector_blind_flange',(-1.115,.38,ZA),.11,.03,iron,axis='x',n=lod_pick(b,12,8,6))
    gn=H+d*.30
    hose(b,'Lance_metal_hose',[(-.95,.38,ZA+.16),(-.95,.40,-.30),(-.40,.80,.42),(.60,1.60,.58),(1.40,2.40,.40),(gn.x+.22,gn.y+.03,.05),(gn.x-.01,gn.y,0)],.05,stainless)
    # Conveying air and vessel pressurising branches.
    small(b,'Conveying_air',[(2.45,YA,-.62),(2.45,YA,-2.60),(2.45,.42,-2.60),(.12,.42,-2.60)],.03,iron)
    box(b,'Conveying_air_support',2.41,2.49,.10,.38,-2.64,-2.56,iron)
    b.cyl('Conveying_air_valve',(1.60,.42,-2.60),.05,.12,iron,axis='x',n=8)
    # Vessel pressurising line tees off the clean conveying air before the pick-up and rises beside the riser.
    small(b,'Pressurising_line',[(.62,.42,-2.60),(.62,2.25,-2.60),(.62,2.25,-2.30),(-.63,2.25,-2.30),(-.63,2.25,-1.65),(-.63,1.98,-1.65)],.025,iron)
    b.cyl('Pressurising_valve',(.62,1.10,-2.60),.045,.12,iron,n=8)

    # ---- Powder: coupling, rotary airlock, pick-up, riser, filter receiver, vessel on load cells, metering valve.
    # Pure Carbon powder arrives by chute: an open steel receiving chute on the north edge (lip at 1.20 m),
    # a steel receiving hopper with a level probe, and a motorised rotary valve metering into the pick-up tee;
    # from there the internal dense-phase transfer to the vessel stays a pipe.
    chute_trough(b,'Carbon_chute',.22,-2.99,1.20,-2.78,1.05,stainless)
    open_hopper(b,'Carbon_hopper',0,-2.60,.84,1.04,.22,.56,stainless)
    for sx in (-1,1):
        for sz in (-1,1): box(b,'Carbon_hopper_leg',sx*.24-.025,sx*.24+.025,.10,1.02,-2.60+sz*.24-.025,-2.60+sz*.24+.025,blue)
    if not far(b): b.cyl('Hopper_level_probe',(.16,1.10,-2.60),.03,.16,cable_black,n=6)
    b.cyl('Rotary_valve',(0,.68,-2.60),.14,.26,iron,axis='x',n=lod_pick(b,14,10,8))
    for y in (.56,.82): box(b,'Rotary_valve_flange',-.13,.13,y-.02,y+.02,-2.73,-2.47,iron)
    b.cyl('Airlock_motor',(.30,.68,-2.60),.08,.24,stainless,axis='x',n=lod_pick(b,12,8,6))
    small(b,'Rotary_valve_outlet',[(0,.56,-2.60),(0,.46,-2.60)],.05,iron)
    b.cyl('Pickup_tee',(0,.42,-2.60),.06,.22,iron,axis='x',n=8)
    VX,VZ=-.95,-1.65
    small(b,'Transfer_riser',[(-.10,.42,-2.60),(VX,.42,-2.60),(VX,2.45,-2.60),(VX,2.45,-1.84)],.045,stainless)
    if not far(b): box(b,'Riser_bracket',VX-.04,.66,1.36,1.44,-2.64,-2.56,iron)
    box(b,'Riser_stay',VX-.04,VX+.04,1.36,1.44,-2.60,-2.14,iron)
    prof=[(0,.06),(.08,.07),(.40,.36),(1.20,.36)]+dished(1.20,.36,.18,lod_pick(b,4,3,2))
    revolve(b,'Injection_vessel',(VX,.75,VZ),'y',prof,blue,lod_pick(b,18,10,8))
    revolve(b,'Filter_receiver',(VX,2.08,VZ),'y',[(0,.20),(.52,.20),(.64,.10),(.66,.05)],stainless,lod_pick(b,14,10,8))
    b.cyl('Vent_filter',(VX,2.84,VZ),.06,.22,stainless,n=8)
    b.cyl('Vessel_relief_valve',(VX+.10,2.02,VZ+.27),.035,.16,iron,n=8)
    small(b,'Vessel_gauge_siphon',[(VX+.36,1.55,VZ),(VX+.46,1.55,VZ)],.014,iron)
    b.cyl('Vessel_gauge_case',(VX+.49,1.55,VZ),.08,.06,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Vessel_gauge_face',(VX+.522,1.55,VZ),.067,.008,CONTROL_GREY,axis='x',n=lod_pick(b,12,8,6))
    # Frame and load cells.
    FY=1.35
    for sx in (-1,1):
        for sz in (-1,1):
            box(b,'Vessel_frame_leg',VX+sx*.50-.04,VX+sx*.50+.04,.10,FY,VZ+sz*.50-.04,VZ+sz*.50+.04,blue)
    for sx in (-1,1): box(b,'Vessel_frame_rail',VX+sx*.50-.05,VX+sx*.50+.05,FY-.08,FY,VZ-.55,VZ+.55,blue)
    for sz in (-1,1): box(b,'Vessel_frame_rail',VX-.55,VX+.55,FY-.08,FY,VZ+sz*.50-.05,VZ+sz*.50+.05,blue)
    for sx in (-1,1):
        b.cyl('Load_cell',(VX+sx*.50,FY+.045,VZ),.05,.09,stainless,n=lod_pick(b,10,6,6))
        box(b,'Vessel_lug',min(VX+sx*.36,VX+sx*.56),max(VX+sx*.36,VX+sx*.56),FY+.09,FY+.14,VZ-.07,VZ+.07,iron)
    for sz in (-1,1):
        b.cyl('Load_cell',(VX,FY+.045,VZ+sz*.50),.05,.09,stainless,n=lod_pick(b,10,6,6))
        box(b,'Vessel_lug',VX-.07,VX+.07,FY+.09,FY+.14,min(VZ+sz*.36,VZ+sz*.56),max(VZ+sz*.36,VZ+sz*.56),iron)
    pad(b,'Vessel_pad',VX-.62,VX+.62,VZ-.62,VZ+.62)
    box(b,'Load_cell_junction',VX+.54,VX+.62,.80,1.06,VZ-.40,VZ-.24,CONTROL_GREY)
    box(b,'Metering_valve',VX-.12,VX+.12,.50,.74,VZ-.12,VZ+.12,iron,bevel=.01)
    b.cyl('Metering_motor',(VX+.26,.62,VZ),.075,.22,stainless,axis='x',n=lod_pick(b,12,8,6))
    small(b,'Powder_feed',[(VX,.52,VZ),(VX,.38,VZ),(VX,.38,ZA-.16)],.05,iron)

    # ---- Electricity: isolator at the port, cabinet, tray, cables to every consumer, pendant.
    # Local isolator beside the cabinet, well inboard: nothing electrical reaches the south edge (power arrives
    # later by underground run or pole; the electricity_in marker is kept for the contract).
    box(b,'Isolator_post',.06,.14,.10,.82,2.06,2.14,iron)
    pad(b,'Isolator_pad',-.04,.24,1.96,2.24)
    box(b,'Isolator',-.08,.28,.82,1.28,2.00,2.24,safety_yellow,bevel=.01)
    if not far(b): b.beam('Isolator_handle',(-.08,1.10,2.12),(-.16,1.22,2.12),.03,cable_black)
    box(b,'Cabinet_plinth',.31,.99,0,.12,1.91,2.37,concrete)
    box(b,'Control_cabinet',.35,.95,.12,1.52,1.95,2.33,CONTROL_GREY,bevel=.01)
    if not far(b):
        box(b,'Cabinet_door_seam',.64,.66,.20,1.44,2.33,2.34,iron)
        for x in (.58,.72): box(b,'Cabinet_handle',x-.01,x+.01,.80,1.00,2.33,2.36,iron)
    striped_cable(b,'Isolator_to_cabinet',[(.10,.84,2.10),(.10,.20,2.10),(.28,.20,2.14),(.37,.20,2.14)],.035)
    TY=2.35; TZ=1.25
    box(b,'Tray_riser',.60,.70,1.52,TY,1.85,1.95,iron)
    box(b,'Cable_tray',-.45,1.57,TY,TY+.05,TZ-.12,TZ+.12,iron)
    box(b,'Cable_tray_link',.60,.70,TY,TY+.05,TZ,1.95,iron)
    for x in (-.40,1.00): box(b,'Tray_post',x-.04,x+.04,.10,TY,TZ-.04,TZ+.04,iron)
    box(b,'Tray_column_riser',CX-.08,CX+.08,TY,DECK-.06,.18,.22,iron)
    box(b,'Tray_column_link',CX-.08,CX+.08,TY,TY+.05,.22,TZ+.12,iron)
    box(b,'Tray_to_column',1.50,CX-.08,TY,TY+.05,TZ-.12,TZ+.12,iron)
    striped_cable(b,'Tray_cable',[(.65,TY+.08,1.90),(.65,TY+.08,TZ),(CX,TY+.08,TZ),(CX,TY+.08,.21),(CX,DECK+.05,.21),(2.52,DECK+.05,.40)],.028)
    striped_cable(b,'Heater_cable',[(CX+.20,1.90,-.10),(CX+.20,1.60,-.60),(1.45,1.52,ZA)],.025,near(b))
    striped_cable(b,'Column_cable',[(CX+.20,TY+.05,.21),(CX+.20,1.90,-.10)],.025,near(b))
    if near(b): striped_cable(b,'Motor_cable',[(1.30,1.52,ZA-.12),(.40,1.52,-1.20),(VX+.40,1.20,VZ),(VX+.30,.70,VZ)],.022,near(b))
    striped_cable(b,'Airlock_cable',[(VX+.58,1.00,VZ-.32),(.10,.40,-2.10),(.34,.90,-2.55)],.02,near(b)) if not far(b) else None
    if near(b): striped_cable(b,'Pump_cable',[(.93,.25,2.10),(1.05,.18,2.07),(2.62,.18,2.07),(2.62,.40,2.35)],.022,near(b)) if not far(b) else None
    # Pendant station hanging outside the guard rail.
    PX=-.30; gz=GW/2
    arm0=at(PX)+n*GIR; ay=arm0.y
    box(b,'Pendant_arm',PX-.03,PX+.03,ay-.03,ay+.03,gz,1.00,iron)
    striped_cable(b,'Pendant_cable',[(PX,ay-.03,1.00),(PX,1.52,1.00)],.018,False)
    box(b,'Pendant',PX-.07,PX+.07,1.26,1.52,.95,1.05,safety_yellow)
    if not far(b):
        for i in range(3): b.cyl('Pendant_button',(PX,1.46-i*.07,1.055),.022,.02,cable_black,axis='z',n=6)
    striped_cable(b,'Pendant_feed',[(PX,TY,TZ-.10),(PX,ay+.04,1.00)],.018,False)
    # Guard rail along the lance travel.
    handrail(b,'Travel_guard',[(-1.70,.75),(1.00,.75)],0.0,1.05,iron)
    for x in (-1.70,1.00): pad(b,'Guard_post_pad',x-.08,x+.08,.67,.83,.04)
    drop_far(b,('Hoist_bearing_stand','Heater_TC','Riser_clip','DP_transmitter','Pressurising_valve','Conveying_air_valve',
                'Conveying_air_support','Isolator_pad','Guard_post_pad','Pump_feet','Column_base','Water_level_glass','Riser_stay',
                'Load_cell_junction','Vessel_relief','Vent_filter','Deck_post_pad','Boom_rail',
                'Carriage_roller','Load_cell','Cooler_leg','Heater_head','Hoist_drum_flange','Isolator_to_cabinet','Lance_gland_follower','Cabinet_plinth','Pendant_arm','Torch_sight_ring','Motor_cable','Column_cable','Heater_cable','Limit_switch',
                'Water_suction','Water_to_cooler','Hopper_level_probe','Rotary_valve_flange','Vessel_gauge','Control_valve_flange','Orifice_flange','Metering_motor','Airlock_motor','Hoist_brake','Hoist_motor_cowl'))
    assert GIR-GD/2-.075>.25
    assert DECK+1.05+.45+.30<SPEC['height_max']

def reported(fn):
    """Print the heaviest parts per LOD to build.log (LANCE_TRIS lines) to steer the budget."""
    def run(b):
        fn(b); bpy.context.view_layer.update(); tally={}
        for ob in b.col.objects:
            if ob.type!='MESH': continue
            ob.data.calc_loop_triangles(); key=ob.name.split('.')[0]
            tally[key]=tally.get(key,0)+len(ob.data.loop_triangles)
        top=sorted(tally.items(),key=lambda kv:-kv[1])
        print('LANCE_TRIS',b.lod,sum(tally.values()),top[:22])
    return run

BUILD={'injection_lance':injection_lance,'electric_injection_lance':electric_injection_lance}
def finished_module(b):
    reported(BUILD[SPEC['id']])(b)
    from metallurgy_finishes import apply
    apply(b,project,SPEC,'lances',a.output)

export_candidate(finished_module,port_markers())
