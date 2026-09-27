"""Burner ladder candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.

G1 (TL2): brick-set furnace with a cast-iron gas burner and air register, square back outlet, short stack.
G2 (TL3): forced-draught nozzle-mix gas burner firing an octagonal firebrick-lined steel chamber.
G3 (TL4): G2 plus a counterflow shell-and-tube recuperator on the chamber roof in the flue path.
G4 (TL5): water-cooled oxy-fuel burner, glass-guarded oxygen skid, fuel skid, cooling skid, HMI.
G2-G4 share one contract: fuel_in and air_in/oxygen_in (north), one square heat_out (east), exhaust_out
(north, 3.2 m).
Designs: .asset-image/batches/modules-1/burner_g1..g4/design.md. Godot metres (X east, Y up, Z south).
All four are static models (no moving groups).
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

H=1.05                      # heat outlet height
FLUE_R,FLUE_OUT,SPRING=.64,.81,1.00   # Heat Source channel section, kept so existing consumers still mate

# ---------------------------------------------------------------- small helpers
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
    if cap0: faces.append(tuple(range(k)))
    if cap1: faces.append(tuple(range((len(rings)-1)*k,len(rings)*k)))
    return surface(b,name,verts,faces,m or iron,smooth)
def revolve(b,name,base,axis,profile,m=None,n=None,smooth=True):
    n=n or lod_pick(b,20,12,8); u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(base)
    rings=[[tuple(c+a_*s+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*max(r,.004)) for i in range(n)] for s,r in profile]
    return loft(b,name,rings,m,True,True,smooth)
def vessel(b,name,base,axis,r,length,m=None,n=None):
    """Cylinder with 2:1 ellipsoidal heads; base is the first tangent-line centre."""
    steps=lod_pick(b,4,3,2)
    head=lambda s0,sign:[(s0+sign*(r/2)*math.sin(t),r*math.cos(t)) for t in [k*math.pi/2*.92/steps for k in range(1,steps+1)]]
    prof=list(reversed(head(0,-1)))+[(0,r),(length,r)]+head(length,1)
    return revolve(b,name,base,axis,prof,m,n)
def frustum(b,name,cx,cz,y0,y1,s0,s1,m=None):
    pts=[(cx+sx*s/2,y,cz+sz*s/2) for y,s in ((y0,s0),(y1,s1)) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return surface(b,name,pts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m or brick)
def rpipe(b,name,points,r,m=None,bend=None):
    path=rounded_path(points,bend if bend is not None else max(r*2.5,.10),lod_pick(b,4,2,1))
    return lean_tube(b,name,path,r,lod_pick(b,12,8,6) if r>=.08 else lod_pick(b,8,6,4),m or iron)
def small(b,name,points,r=.018,m=None):
    return lean_tube(b,name,rounded_path(points,max(r*3,.05),lod_pick(b,2,1,1)),r,lod_pick(b,6,4,4),m or iron)
def lean_valve(b,name,center,pipe_axis,r,stem='y',stem_length=.18,wheel_r=.10,m=None,wheel=True):
    m=m or iron; c=Vector(center); s_=AXES[stem.strip('-')]*(-1 if stem.startswith('-') else 1)
    b.cyl(name+'_body',tuple(c),r*1.5,r*3.0,m,axis=pipe_axis,n=lod_pick(b,10,8,6))
    b.cyl(name+'_bonnet',tuple(c+s_*r*1.9),r*.9,r*1.6,m,axis=stem.strip('-'),n=lod_pick(b,8,6,6))
    if far(b): return
    for side in (-1,1): b.cyl(name+'_flange',tuple(c+AXES[pipe_axis]*side*r*1.55),r*1.65,.04,m,axis=pipe_axis,n=lod_pick(b,10,8,6))
    if wheel:
        b.cyl(name+'_stem',tuple(c+s_*(r*1.9+stem_length/2)),.014,stem_length,m,axis=stem.strip('-'),n=6)
        if near(b): handwheel(b,name+'_handwheel',tuple(c+s_*(r*1.9+stem_length)),stem.strip('-'),wheel_r,m)
def lever_valve(b,name,center,pipe_axis,r,lever_dir,m=None,handle=None):
    """Plug cock or ball valve with a lever handle."""
    m=m or iron; c=Vector(center)
    b.cyl(name+'_body',tuple(c),r*1.5,r*2.8,m,axis=pipe_axis,n=lod_pick(b,10,8,6))
    top=c+Vector((0,r*1.6,0)); b.cyl(name+'_stem',tuple(top+Vector((0,.03,0))),.02,.06,m,n=6)
    if not far(b): b.beam(name+'_lever',tuple(top+Vector((0,.06,0))),tuple(top+Vector((0,.06,0))+Vector(lever_dir)),.03,handle or m)
def lumps(b,name,count,x0,x1,y0,y1,z0,z1,size,m):
    for i in range(count):
        b.lump(name,(random.uniform(x0,x1),random.uniform(y0,y1),random.uniform(z0,z1)),size,m)

# Frames for the three heat outlets: along = outward, lat = across (right-handed in plan).
FRAMES={'e':((1,0),(0,1)),'s':((0,1),(-1,0)),'w':((-1,0),(0,-1))}
def P(dirn,d,u,y):
    (ax,az),(lx,lz)=FRAMES[dirn]
    return (ax*d+lx*u,y,az*d+lz*u)
def dbox(b,name,dirn,d0,d1,u0,u1,y0,y1,m=None,bevel=0.0):
    p=P(dirn,d0,u0,y0); q=P(dirn,d1,u1,y1)
    return box(b,name,p[0],q[0],y0,y1,p[2],q[2],m,bevel)

def arch_flue(b,dirn,d0,d1=3.0,r_in=FLUE_R,r_out=FLUE_OUT,spring=SPRING,m=None,throat=True):
    """Brick hot-gas flue, same section as the Heat Source channels: side walls to the springing and
    a semicircular barrel vault, open at the footprint edge."""
    m=m or brick; n=lod_pick(b,14,9,6)
    for s in (-1,1): dbox(b,'Flue_wall_'+dirn,dirn,d0,d1,s*r_in,s*r_out,0,spring,m)
    verts=[]
    for d in (d0,d1):
        for r in (r_in,r_out):
            for i in range(n+1):
                t=i*math.pi/n; verts.append(P(dirn,d,r*math.cos(t),spring+r*math.sin(t)))
    k=n+1; faces=[]
    for i in range(n):
        # inner, outer, both end rings
        faces+=[(i,i+1,2*k+i+1,2*k+i),(k+i,3*k+i,3*k+i+1,k+i+1),(i,k+i,k+i+1,i+1),(2*k+i,2*k+i+1,3*k+i+1,3*k+i)]
    faces+=[(0,2*k,3*k,k),(n,k+n,3*k+n,2*k+n)]
    surface(b,'Flue_vault_'+dirn,verts,faces,m)
    if throat:
        # Sooted throat where the flue leaves the setting: the hot-gas opening, not a blind wall.
        dbox(b,'Flue_throat_'+dirn,dirn,d0+.005,d0+.02,-r_in,r_in,0,spring,dark)
        fan=[P(dirn,d0+.012,0,spring)]+[P(dirn,d0+.012,r_in*math.cos(i*math.pi/n),spring+r_in*math.sin(i*math.pi/n)) for i in range(n+1)]
        surface(b,'Flue_throat_'+dirn,fan,[(0,i+1,i+2) for i in range(n)],dark)
        dbox(b,'Flue_floor_'+dirn,dirn,d0,d1-.03,-r_in,r_in,0,.03,dark)

# ================================================================= G1: brick-set gas burner furnace (TL2)
# A brick setting with a sprung firebrick arch, cast-iron buckstays and tie rods. A cast-iron gas burner
# with a rotating air register fires east from the west front; hot gas leaves the back (east) through a
# square firebrick-lined outlet. Fuel gas (producer or town gas) arrives from the north edge, combustion
# air from the south edge; both are flanged cast-iron pipes with a valve at operator height. A short
# brick stack with a slide damper is a visual only (no exhaust port on G1).
SX0,SX1,SZ,STOP=-1.60,1.90,1.40,2.35     # setting: west front, east back, half width, wall top
G1_BX=-2.02                               # burner body centre x
def g1_setting(b):
    box(b,'Stone_footing',SX0-.15,SX1+.10,0,.15,-SZ-.15,SZ+.15,refractory,bevel=.02)
    # Eight-sided masonry section: broad chamfered shoulders and toes, with the same
    # axis and port centres as the later steel-cased chambers. Iron stays restrain thrust.
    low,high,cut=.15,STOP+.42,.65
    profile=[(-SZ+cut,low),(SZ-cut,low),(SZ,low+cut),(SZ,high-cut),
             (SZ-cut,high),(-SZ+cut,high),(-SZ,high-cut),(-SZ,low+cut)]
    loft(b,'Brick_setting',[[(x,y,z) for z,y in profile] for x in (SX0,SX1)],brick)
    box(b,'Coping',SX0-.02,SX1+.02,high,high+.08,-SZ+cut,SZ-cut,refractory,bevel=.015)
    box(b,'Brass_nameplate',SX0-.03,SX0,1.95,2.13,-.30,.30,brass)

def g1_buckstays(b):
    # Three open iron straps follow the eight-sided brick setting; no rectangular
    # cage hiding the shoulders. Small upper lugs carry the expansion tie rods.
    low,high,cut=.15,STOP+.42,.65
    inner=[(-SZ+cut,low),(SZ-cut,low),(SZ,low+cut),(SZ,high-cut),
           (SZ-cut,high),(-SZ+cut,high),(-SZ,high-cut),(-SZ,low+cut)]
    cy=(low+high)/2
    outer=[(z*1.025,cy+(y-cy)*1.025) for z,y in inner]
    for x in (-1.15,.15,1.45):
        verts=[(xx,y,z) for xx in (x-.05,x+.05) for profile in (inner,outer) for z,y in profile]
        faces=[]
        for i in range(8):
            j=(i+1)%8
            faces += [(i,j,16+j,16+i),(8+i,24+i,24+j,8+j),
                      (i,8+i,8+j,j),(16+i,16+j,24+j,24+i)]
        surface(b,'Buckstay_octagonal_strap',verts,faces,iron)
        half=SZ-cut+.05; y=high+.16
        for sign in (-1,1):
            box(b,'Tie_lug',x-.07,x+.07,high+.02,y+.05,sign*half-.05,sign*half+.05,iron)
        b.cyl('Tie_rod',(x,y,0),.028,2*half+.22,iron,axis='z',n=lod_pick(b,8,6,4))
        if near(b):
            for sign in (-1,1): b.cyl('Tie_rod_nut',(x,y,sign*(half+.08)),.055,.05,iron,axis='z',n=6)

def g1_heat_outlet(b):
    """Square firebrick-lined hot-gas outlet at the back: brick casing, cast-iron face frame, glowing throat."""
    port_fitting(b,'heat_out',own_body=True)
    y=H; half,lin,brk,fr=.55,.65,.85,.93; x0,xf,xe=SX1-.02,2.93,2.998
    for s in (-1,1):
        box(b,'Heat_outlet_brick',x0,xf,y+s*lin,y+s*brk,-brk,brk,brick,bevel=.01)
        box(b,'Heat_outlet_brick',x0,xf,y-lin,y+lin,s*lin,s*brk,brick,bevel=.01)
        box(b,'Heat_outlet_lining',x0,xe,y+s*half,y+s*lin,-lin,lin,refractory)
        box(b,'Heat_outlet_lining',x0,xe,y-half,y+half,s*half,s*lin,refractory)
        box(b,'Heat_outlet_frame',xf,xe,y+s*lin,y+s*fr,-fr,fr,iron)
        box(b,'Heat_outlet_frame',xf,xe,y-lin,y+lin,s*lin,s*fr,iron)
    box(b,'Heat_outlet_glow',2.76,2.80,y-half,y+half,-half,half,ember)
    box(b,'Heat_outlet_plinth',x0,2.98,0,y-brk,-brk,brk,refractory,bevel=.01)
    if near(b):
        mid=(lin+fr)/2
        for k in range(5):
            u=-fr+.14+(2*fr-.28)*k/4
            for p in ((y+mid,u),(y-mid,u),(y+u,mid),(y+u,-mid)): b.cyl('Heat_frame_bolt',(xf-.015,p[0],p[1]),.024,.03,iron,axis='x',n=6)
    # Cast-iron tie band round the brick casing.
    if not far(b):
        for s in (-1,1):
            box(b,'Outlet_tie_band',2.40,2.48,y+s*brk,y+s*(brk+.03),-(brk+.03),brk+.03,iron)
            box(b,'Outlet_tie_band',2.40,2.48,y-brk,y+brk,s*brk,s*(brk+.03),iron)

def g1_stack(b):
    """Short brick stack on the crown with a cast-iron slide damper (visual; no exhaust port on G1)."""
    cx,cz=.80,0; y0=STOP+.30
    box(b,'Stack_base',cx-.52,cx+.52,STOP+.12,y0+.25,cz-.52,cz+.52,brick,bevel=.012)
    frustum(b,'Brick_stack',cx,cz,y0+.25,4.35,.80,.64,brick)
    box(b,'Stack_oversailing',cx-.40,cx+.40,4.35,4.47,cz-.40,cz+.40,refractory)
    box(b,'Stack_mouth',cx-.22,cx+.22,4.465,4.475,cz-.22,cz+.22,dark)
    for yy in (3.30,4.05): box(b,'Stack_band',cx-.37,cx+.37,yy,yy+.06,cz-.37,cz+.37,iron)
    # Cast-iron slide damper in guides on the stack base, lifted by its brass handle.
    dy=y0+.10
    box(b,'Damper_frame',cx-.56,cx+.56,dy-.03,dy+.05,cz-.56,cz-.50,iron)
    box(b,'Damper_plate',cx-.45,cx+.45,dy+.05,dy+.55,cz-.60,cz-.56,iron)
    box(b,'Damper_handle',cx-.08,cx+.08,dy+.52,dy+.60,cz-.66,cz-.60,brass)
    if not far(b):
        for s in (-1,1): box(b,'Damper_guide',cx+s*.50-.03,cx+s*.50+.03,dy,dy+1.05,cz-.63,cz-.56,iron)
        box(b,'Damper_guide_head',cx-.53,cx+.53,dy+1.05,dy+1.11,cz-.63,cz-.56,iron)

def g1_burner(b):
    """Cast-iron gas burner in a fireclay quarl on the west front: rotating air register, gas nozzle at the
    rear, peep hole with a brass cover above."""
    box(b,'Burner_quarl_frame',SX0-.14,SX0+.01,.55,1.55,-.50,.50,refractory,bevel=.015)
    box(b,'Quarl_iron_frame',SX0-.18,SX0-.14,.55,1.55,-.50,.50,iron)
    b.cyl('Burner_throat_glow',(SX0-.185,H,0),.20,.008,ember,axis='x',n=lod_pick(b,14,10,6))
    b.cyl('Burner_mounting_flange',(SX0-.21,H,0),.30,.05,iron,axis='x',n=lod_pick(b,16,12,8))
    bolt_circle(b,'Burner_flange_bolt',(SX0-.21,H,0),'x',.25,6,.02,.08,iron)
    b.cyl('Air_register_drum',(G1_BX,H,0),.26,.54,iron,axis='x',n=lod_pick(b,18,12,8))
    for x in (G1_BX-.22,G1_BX+.22): b.cyl('Register_rib',(x,H,0),.285,.04,iron,axis='x',n=lod_pick(b,18,12,8))
    b.cyl('Register_shutter_ring',(G1_BX,H,0),.27,.16,brass,axis='x',n=lod_pick(b,18,12,8))
    if not far(b):
        for i in range(lod_pick(b,6,4,0)):
            t=i*math.tau/6
            b.box('Register_port',(G1_BX,H+math.sin(t)*.272,math.cos(t)*.272),(.10,.05,.05),dark,bevel=0)
        b.beam('Register_handle',(G1_BX,H+.27,-.02),(G1_BX-.05,H+.52,-.02),.03,brass)
        b.cyl('Register_handle_knob',(G1_BX-.05,H+.54,-.02),.035,.05,brass,n=8)
    b.cyl('Burner_rear_cover',(G1_BX-.31,H,0),.20,.06,iron,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Gas_nozzle_boss',(G1_BX-.38,H,0),.08,.10,iron,axis='x',n=10)
    # Peep hole above the burner: cast-iron sight box with a brass hinged cover swung aside.
    py=1.80
    box(b,'Peep_hole_box',SX0-.10,SX0,py-.13,py+.13,-.13,.13,iron)
    b.cyl('Peep_hole_glow',(SX0-.102,py,0),.055,.006,ember,axis='x',n=10)
    obox(b,'Peep_hole_cover',Vector((SX0-.13,py,.20)),(0,0,1),(0,1,0),(.14,.14,.025),brass)
    if not far(b): b.cyl('Peep_cover_pivot',(SX0-.12,py+.09,.13),.015,.06,iron,n=6)

def g1_gas(b):
    """Fuel gas: flanged cast-iron main from the north edge, plug cock at the port, riser to burner height,
    a handwheel gate valve at operator height on the run south, U-tube gauge, nozzle into the burner rear."""
    r=.065; rx=-2.62; zr=-2.20
    route=[port_back('fuel_in'),(0,.45,zr),(rx,.45,zr),(rx,H,zr),(rx,H,0),(G1_BX-.43,H,0)]   # the kit fits the port itself
    rpipe(b,'Gas_main',route,r,iron,bend=.22)
    lever_valve(b,'Gas_plug_cock',(0,.45,-2.62),'z',.08,(.30,.03,0),iron)
    for x in (-.70,-1.85): brick_pier(b,'Gas_pipe_pier',x,zr,0,.45-r-.10,.26,.26)
    brick_pier(b,'Gas_pipe_pier',rx,-1.55,0,H-r-.10,.26,.26)
    valve(b,'Gas_gate_valve',(rx,H,-.95),'z',.065,stem='y',stem_length=.15,wheel_r=.13,m=iron)
    if not far(b):
        small(b,'Gas_gauge_tap',[(rx+.06,.80,zr),(-2.30,.80,zr),(-2.30,.80,-2.30),(-2.30,1.05,-2.30)],.012,iron)
        box(b,'U_tube_gauge_board',-2.45,-2.15,1.00,1.50,-2.38,-2.35,wood)
        box(b,'U_tube_gauge_tube',-2.36,-2.24,1.05,1.45,-2.35,-2.33,brass)

def g1_air(b):
    """Combustion air: flanged cast-iron main from the south edge, along the south side, into the register
    drum from the south, with a handwheel butterfly valve at operator height."""
    r=.15; zr=2.20
    route=[port_back('air_in'),(0,H,zr),(G1_BX,H,zr),(G1_BX,H,.20)]
    rpipe(b,'Air_main',route,r,iron,bend=.35)
    b.cyl('Air_register_inlet_flange',(G1_BX,H,.30),.22,.05,iron,axis='z',n=lod_pick(b,14,10,6))
    # Butterfly valve on the run to the burner: disc housing, spindle and a handwheel at 1.45 m.
    vz=1.20
    b.cyl('Air_butterfly_body',(G1_BX,H,vz),r+.05,.12,iron,axis='z',n=lod_pick(b,16,12,8))
    for s in (-1,1): flange(b,'Air_butterfly_flange',(G1_BX,H,vz+s*.09),'z',r+.08,.03,6,iron)
    b.cyl('Air_butterfly_spindle',(G1_BX,H+r+.12,vz),.02,.18,iron,n=6)
    b.cyl('Air_butterfly_gearbox',(G1_BX,H+r+.24,vz),.07,.08,iron,n=10)
    handwheel(b,'Air_butterfly_handwheel',(G1_BX,1.47,vz),'y',.16,iron)
    b.cyl('Air_handwheel_stem',(G1_BX,1.40,vz),.018,.12,iron,n=6)
    for x in (-.80,): brick_pier(b,'Air_pipe_pier',x,zr,0,H-r-.10,.28,.28)
    brick_pier(b,'Air_pipe_pier',G1_BX,1.75,0,H-r-.10,.28,.28)

def burner_g1(b):
    g1_setting(b); g1_buckstays(b); g1_heat_outlet(b); g1_stack(b); g1_burner(b); g1_gas(b); g1_air(b)
    drop_far(b,('Tie_rod','Arch_skewback','Register_rib','Outlet_tie','Gas_valve_flange','Burner_mounting','Stack_band'))

# ================================================================= G2-G4: gas burners on an octagonal chamber
# A chamfered-cuboid (octagonal prism) combustion chamber lies east-west. The burner fires east from the
# west end at 1.05 m; the hot gases leave through one large refractory-lined square outlet on the east
# edge (heat_out, to the Process Chamber). Flue gas leaves from the roof (G2, G4) or through the roof
# recuperator (G3) to exhaust_out, a round pipe at 3.2 m on the north edge at x 2.0.
# Fuel gas: north edge x 0 at 0.45 m -> valve train south along x 0 -> west along z -1.5 -> riser west of
# the burner -> burner rear. Air (G2/G3) or oxygen (G4) from the north edge at x -2, 1.05 m.
UP=Vector((0,1,0))
HY=H
CYC,CHW,CHH,CCH=1.25,1.10,1.05,.42    # chamber section: centre y, half width (z), half height, corner chamfer
ROOF=CYC+CHH                          # 2.30
CX1=2.30                              # chamber east end
GZ=-1.5                               # fuel gas west run
M={}

def ring_band(b,name,centre,axis,r,width,m):
    b.cyl(name,centre,r,width,m,axis=axis,n=lod_pick(b,14,10,6))
def band_rings(b,name,points,axis,r,m,width=.07):
    for p in points: ring_band(b,name,p,axis,r,width,m)
def cable(b,name,points,r=.016,m=None,cleats=True):
    lean_tube(b,name,rounded_path(points,.06,lod_pick(b,2,1,1)),r,lod_pick(b,6,4,4),m or cable_black)
    if cleats and near(b):
        for p,q in zip(points,points[1:]):
            c=(Vector(p)+Vector(q))/2; b.box('Cable_cleat',tuple(c),(.04,.04,.04),iron,bevel=0)
def drop_far(b,prefixes):
    """Far LOD: remove small parts by name prefix once everything is authored."""
    if not far(b): return
    for ob in list(b.col.objects):
        if ob.name.split('.')[0].startswith(tuple(prefixes)): bpy.data.objects.remove(ob,do_unlink=True)
def orifice_run(b,name,x,y,z,r,axis='x'):
    """Flow element: orifice plate clamped between a pair of flanges with two impulse tappings."""
    a=AXES[axis]; c=Vector((x,y,z))
    for k in (-1,1): b.cyl(name+'_flange',tuple(c+a*k*.045),r+.07,.05,M['frame'],axis=axis,n=lod_pick(b,14,10,6))
    b.cyl(name+'_plate_tab',tuple(c+UP*(r+.09)),.035,.012,M['frame'],axis=axis,n=6)
    for k in (-1,1): small(b,name+'_tapping',[tuple(c+a*k*.045+UP*(r+.02)),tuple(c+a*k*.045+UP*(r+.24))],.012,M['frame'])
    return c+UP*(r+.24)
def dial(b,name,c,axis,sign,r=.08):
    a_=AXES[axis]*sign; c=Vector(c)
    b.cyl(name+'_case',tuple(c),r,.05,M['frame'],axis=axis,n=lod_pick(b,12,8,6))
    b.cyl(name+'_face',tuple(c+a_*.028),r*.84,.008,M['gauge_face'],axis=axis,n=lod_pick(b,12,8,6))
def thermocouple(b,name,p,axis,sign=1,head=None,sheath=None):
    a_=AXES[axis]*sign; c=Vector(p)
    b.cyl(name+'_sheath',tuple(c-a_*.08),.018,.20,sheath or iron,axis=axis,n=6)
    b.box(name+'_head',tuple(c+a_*.04),(.10,.10,.10),head or safety_yellow,bevel=0)
def skid_valve(b,name,c,axis,r,actuator=True):
    c=Vector(c)
    b.cyl(name+'_body',tuple(c),r*1.5,r*3.0,stainless,axis=axis,n=lod_pick(b,10,8,6))
    if not far(b):
        for side in (-1,1): b.cyl(name+'_flange',tuple(c+AXES[axis]*side*r*1.55),r*1.7,.035,stainless,axis=axis,n=lod_pick(b,10,8,6))
    if actuator:
        b.cyl(name+'_yoke',tuple(c+Vector((0,r*1.5+.05,0))),.018,.10,stainless,n=6)
        box(b,name+'_actuator',c.x-.08,c.x+.08,c.y+r*1.5+.10,c.y+r*1.5+.26,c.z-.08,c.z+.08,cabinet_grey)
        if not far(b): b.box(name+'_led',(c.x,c.y+r*1.5+.27,c.z),(.05,.012,.05),led_teal,bevel=0)
def vent_stack(b,name,base,top_y,r=.022,m=None):
    m=m or stainless
    small(b,name,[base,(base[0],top_y,base[2])],r,m)
    b.cyl(name+'_screen_cap',(base[0],top_y+.04,base[2]),r*2.4,.08,m,n=8)
def transmitter(b,name,p,head=None,m=None):
    small(b,name+'_stub',[p,(p[0],p[1]+.14,p[2])],.012,m or stainless)
    b.box(name+'_head',(p[0],p[1]+.19,p[2]),(.09,.09,.09),head or cabinet_grey,bevel=0)
def pipe_stand(b,name,x,z,top,half,m,along='x'):
    """Pipe stand under a horizontal pipe: post, cradle and sole plate. `along` is the pipe axis."""
    box(b,name+'_post',x-.035,x+.035,0,top-.03,z-.035,z+.035,m)
    if along=='x': box(b,name+'_cradle',x-.05,x+.05,top-.05,top,z-half,z+half,m)
    else: box(b,name+'_cradle',x-half,x+half,top-.05,top,z-.05,z+.05,m)
    if not far(b): box(b,name+'_sole',x-.10,x+.10,0,.02,z-.10,z+.10,m)

# ---------------------------------------------------------------- shared chamber, outlet and flue
def oct_ring(x,grow=0.0):
    hw,hh,c=CHW+grow,CHH+grow,CCH+grow*.414
    return [(x,CYC+y,z) for z,y in ((-hw+c,-hh),(hw-c,-hh),(hw,-hh+c),(hw,hh-c),(hw-c,hh),(-hw+c,hh),(-hw,hh-c),(-hw,-hh+c))]

WAIST=.15                             # the paint starts just above mid-height: upper casing and roof
def oct_half(x,upper):
    """The octagonal section split at the waist (owner, 2026-09-18: two-tone casing)."""
    hw,hh,c,w=CHW,CHH,CCH,WAIST
    pts=((hw,w),(hw,hh-c),(hw-c,hh),(-hw+c,hh),(-hw,hh-c),(-hw,w)) if upper else ((-hw+c,-hh),(hw-c,-hh),(hw,-hh+c),(hw,w),(-hw,w),(-hw,-hh+c))
    return [(x,CYC+y,z) for z,y in pts]

def chamber(b,x0,casing,trim,hoops,lower=None):
    """Refractory-lined steel casing as an octagonal prism on two skids; the east sole plate slides.
    Two-tone: the industry paint above the waist, where the strategy camera sees it, and a plain dark or grey
    plate below it, so the paint marks the module without covering it (paint share 8-25 %)."""
    loft(b,'Combustion_chamber_casing',[oct_half(x0,True),oct_half(CX1,True)],casing)
    loft(b,'Combustion_chamber_lower_casing',[oct_half(x0,False),oct_half(CX1,False)],lower or trim)
    for z in (-1,1): box(b,'Chamber_waist_rail',x0,CX1,CYC+WAIST-.035,CYC+WAIST+.035,z*CHW-(.0 if z>0 else .03),z*CHW+(.03 if z>0 else .0),trim)
    # The end frames close the casing as plates standing 12 mm proud of it. Flush with the casing's own end caps
    # they z-fought, and the paint and the trim showed through each other on the outlet end.
    loft(b,'Chamber_end_frame',[oct_ring(x0-.012,.05),oct_ring(x0+.08,.05)],trim)
    loft(b,'Chamber_end_frame',[oct_ring(CX1-.08,.05),oct_ring(CX1+.012,.05)],trim)
    for x in hoops: loft(b,'Chamber_stiffener_hoop',[oct_ring(x-.035,.04),oct_ring(x+.035,.04)],trim)
    for z in (-.52,.52): box(b,'Chamber_skid',x0-.10,CX1-.10,0,CYC-CHH,z-.08,z+.08,trim)
    for i,x in enumerate((x0+.40,CX1-.50)):
        box(b,'Skid_sole_plate',x-.16,x+.16,0,.03,-.80,.80,trim)
        if near(b) and i==1:
            for z in (-.72,.72): box(b,'Sliding_sole_slot',x-.12,x+.12,.03,.034,z-.02,z+.02,cable_black)

def heat_outlet(b,skin,lining,frame,glow_m,half,wall):
    """Large square hot-gas outlet: steel-skinned, refractory-lined duct stub with a bolted square flange,
    an expansion joint and a stool, glowing inside."""
    port_fitting(b,'heat_out',own_body=True)
    xa,xf,xe=CX1-.02,2.92,2.998; y=HY; t=.045; ho=half+wall; hi=ho-t; hf=ho+.10
    # Square mounting plate on the octagonal end: the duct's lower corners and expansion joints reach past the
    # chamfered corners of the casing, and without a plate behind them they hung in the air.
    box(b,'Heat_duct_mounting_plate',CX1+.012,CX1+.04,y-ho-.07,y+ho+.07,-ho-.07,ho+.07,frame)
    for s in (-1,1):
        box(b,'Heat_duct_skin',xa,xf,y+s*hi,y+s*ho,-ho,ho,skin)
        box(b,'Heat_duct_skin',xa,xf,y-hi,y+hi,s*hi,s*ho,skin)
        box(b,'Heat_duct_lining',xa,xe,y+s*half,y+s*hi,-hi,hi,lining)
        box(b,'Heat_duct_lining',xa,xe,y-half,y+half,s*half,s*hi,lining)
        box(b,'Heat_outlet_flange',xf,xe,y+s*hi,y+s*hf,-hf,hf,frame)
        box(b,'Heat_outlet_flange',xf,xe,y-hi,y+hi,s*hi,s*hf,frame)
    box(b,'Heat_outlet_glow',2.76,2.80,y-half,y+half,-half,half,glow_m)   # hot face 0.2 m inside the mouth so it reads from the cameras
    if not far(b):
        for xj in ((2.52,2.62) if near(b) else (2.57,)):
            for s in (-1,1):
                box(b,'Duct_expansion_joint',xj-.025,xj+.025,y+s*ho,y+s*(ho+.04),-(ho+.04),ho+.04,frame)
                box(b,'Duct_expansion_joint',xj-.025,xj+.025,y-ho,y+ho,s*ho,s*(ho+.04),frame)
    if near(b):
        mid=(hi+hf)/2
        for k in range(5):
            u=-hf+.12+(2*hf-.24)*k/4
            for p in ((y+mid,u),(y-mid,u),(y+u,mid),(y+u,-mid)): b.cyl('Heat_flange_bolt',(xf-.015,p[0],p[1]),.022,.03,frame,axis='x',n=6)
    for z in (-ho+.10,ho-.10): box(b,'Duct_stool_leg',2.72,2.80,0,y-ho,z-.04,z+.04,frame)
    box(b,'Duct_stool_sole',2.68,2.84,0,.03,-ho,ho,frame)
    return ho

def exhaust(b,r,pipe_m,frame,lining,bore_m,y0=None,z0=-.30,post_z=-2.55,post_top=None):
    """Round flue to exhaust_out (2.0, 3.2, -3): optional riser from y0, then north at 3.2 m on a post."""
    pts=([(2.0,y0,z0),(2.0,3.2,z0)] if y0 is not None else [(2.0,3.2,z0)])+[port_back('exhaust_out')]
    rpipe(b,'Flue_pipe',pts,r,pipe_m,bend=max(.35,r*2.5))
    if y0 is not None: b.cyl('Flue_offtake_nozzle',(2.0,y0+.07,z0),r+.06,.14,frame,n=lod_pick(b,16,12,8))
    top=3.2-r-.02
    column(b,'Flue_support_post',2.0,post_z,0,top-.05,.14,frame)
    if not far(b): b.beam('Flue_support_brace',(2.0,top-.60,post_z+.05),(2.0,top-.03,post_z+.55),.05,frame)   # knee brace under the pipe
    box(b,'Flue_support_cradle',1.80,2.20,top-.05,top,post_z-.07,post_z+.07,frame)
    for s in (-1,1): box(b,'Flue_support_cradle',2.0+s*(r+.02)-.025,2.0+s*(r+.02)+.025,top-.05,3.2,post_z-.07,post_z+.07,frame)

def sight_port(b,x,y,m,glow_m):
    z=CHW
    b.cyl('Sight_port_tube',(x,y,z+.07),.075,.14,m,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Sight_port_cover_ring',(x,y,z+.145),.10,.025,m,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Sight_port_glass',(x,y,z+.160),.06,.008,glow_m,axis='z',n=lod_pick(b,12,8,6))

def inspection_door(b,x0,x1,m):
    z=CHW
    box(b,'Inspection_door',x0,x1,.78,1.34,z,z+.06,m,bevel=.01)
    if not far(b):
        for y in (.86,1.26): b.cyl('Inspection_door_hinge',(x0-.02,y,z+.05),.025,.12,m,n=8)
        box(b,'Inspection_door_latch',x1-.10,x1-.06,.96,1.16,z+.06,z+.10,m)

def relief_door(b,x,z,m,arm=True):
    box(b,'Explosion_relief_frame',x-.28,x+.28,ROOF,ROOF+.10,z-.22,z+.22,m)
    a=math.radians(8); obox(b,'Explosion_relief_door',Vector((x,ROOF+.135,z)),(1,0,0),(0,math.cos(a),math.sin(a)),(.60,.04,.48),m)
    if arm and not far(b):
        b.beam('Relief_weight_arm',(x-.30,ROOF+.16,z),(x+.34,ROOF+.24,z),.03,m)
        b.cyl('Relief_weight',(x+.38,ROOF+.24,z),.06,.12,m,axis='z',n=8)

def gas_main(b,r,m,rx,rear_x):
    route=[port_back('fuel_in'),(0,.45,GZ),(rx,.45,GZ),(rx,.45,0),(rx,HY,0),(rear_x,HY,0)]
    rpipe(b,'Gas_main',route,r,m,bend=.18)

# ---------------------------------------------------------------- G2 (TL3): forced-draught nozzle-mix burner
G2_X0=-1.30
def burner_g2(b):
    M.update(frame=iron,gauge_face=refractory)
    chamber(b,G2_X0,blue,iron,(-.35,.65,1.60))
    heat_outlet(b,iron,brick,iron,ember,.55,.22)   # below the waist: plain, the paint is on the upper casing
    # Burner: firebrick quarl block, windbox with air register, rear plate; pilot, igniter, flame eye.
    box(b,'Burner_quarl_block',-1.48,G2_X0+.01,.55,1.55,-.50,.50,brick,bevel=.015)
    b.cyl('Burner_mounting_plate',(-1.51,HY,0),.42,.06,iron,axis='x',n=lod_pick(b,16,12,8))
    bolt_circle(b,'Mounting_bolt',(-1.51,HY,0),'x',.36,8,.02,.09,iron)
    b.cyl('Windbox',(-1.95,HY,0),.36,.80,iron,axis='x',n=lod_pick(b,20,14,8))
    b.cyl('Air_register_ring',(-1.64,HY,0),.41,.07,iron,axis='x',n=lod_pick(b,20,14,8))
    if not far(b):
        box(b,'Register_quadrant',-1.66,-1.62,1.42,1.62,.18,.40,iron)
        b.beam('Register_lever',(-1.64,1.44,.30),(-1.64,1.66,.46),.03,iron)
    b.cyl('Burner_rear_plate',(-2.37,HY,0),.30,.05,iron,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Pilot_burner',(-1.85,1.47,.14),.035,.36,iron,axis='x',n=8)
    b.cyl('Spark_igniter',(-1.85,1.47,-.12),.035,.36,refractory,axis='x',n=8)
    b.cyl('Flame_eye',(-2.46,1.27,0),.045,.14,iron,axis='x',n=8)
    box(b,'Burner_terminal_box',-2.23,-2.07,1.42,1.60,-.23,-.07,cabinet_grey,bevel=.008)
    # Fuel gas: cock, drip pot, governor with gauges, orifice flow element, pilot tee, SSOV and ratio cock.
    rx=-2.62
    gas_main(b,.065,iron,rx,-2.35)
    lever_valve(b,'Gas_isolating_cock',(0,.45,-2.70),'z',.075,(.30,.03,0),iron)
    b.cyl('Drip_tee',(0,.36,-2.40),.05,.10,iron,n=8)
    b.cyl('Drip_pot',(0,.20,-2.40),.12,.24,iron,n=lod_pick(b,12,8,6))
    small(b,'Drip_drain',[(0,.08,-2.40),(0,.04,-2.40),(.18,.04,-2.40)],.016,iron)
    if not far(b): b.cyl('Drain_cock',(.19,.04,-2.40),.028,.06,iron,axis='x',n=6)
    b.cyl('Governor_body',(0,.45,-2.05),.13,.26,iron,axis='z',n=lod_pick(b,10,8,6))
    revolve(b,'Governor_dome',(0,.55,-2.05),'y',[(0,.26),(.06,.26),(.14,.16),(.19,.02)],iron,n=lod_pick(b,14,10,6))
    if not far(b):
        small(b,'Governor_vent',[(0,.74,-2.05),(0,.90,-2.05),(.26,.90,-2.05),(.26,.82,-2.05)],.016,iron)
        for z in (-2.30,-1.80):
            small(b,'Gauge_siphon',[(0,.51,z),(0,.74,z),(.06,.74,z)],.012,iron)
            dial(b,'Gas_pressure_gauge',(.09,.74,z),'x',1)
    fe=orifice_run(b,'Gas_flow_orifice',-.80,.45,GZ,.065,'x')
    if not far(b): box(b,'Gas_flow_manometer',-.95,-.65,fe.y,fe.y+.34,GZ-.04,GZ,iron)
    pipe_stand(b,'Gas_stand',-1.60,GZ,.45-.065,.09,iron)
    pipe_stand(b,'Gas_stand',rx,-.75,.45-.065,.09,iron,along='z')
    small(b,'Pilot_line',[(-2.38,.50,GZ),(-2.38,1.64,GZ),(-2.38,1.64,.14),(-2.03,1.64,.14),(-2.03,1.50,.14)],.016,iron)
    b.cyl('Pilot_cock',(-2.38,1.10,GZ),.03,.10,iron,n=6)
    b.cyl('SSOV_body',(rx,.70,0),.11,.20,iron,n=lod_pick(b,10,8,6))
    box(b,'SSOV_coil',rx-.10,rx+.10,.60,.80,.10,.30,cabinet_grey,bevel=.006)
    b.cyl('Ratio_cock_body',(rx,.94,0),.09,.16,iron,n=lod_pick(b,10,8,6))
    b.cyl('Ratio_cock_stem',(rx+.12,.94,0),.02,.10,iron,axis='x',n=6)
    lever_tip=Vector((rx+.16,1.36,-.24))
    if not far(b): b.beam('Ratio_cock_lever',(rx+.16,.94,0),tuple(lever_tip),.03,iron)
    # Combustion air: round flanged main straight down x -2 into the windbox, isolating butterfly,
    # orifice flow element with draught gauge, ratio butterfly linked to the gas ratio cock.
    ar=.18
    rpipe(b,'Air_main',[port_back('air_in'),(-2,HY,-.26)],ar,iron)
    # Flanged inlet branch on the windbox, so the main lands on a nozzle instead of sinking into the drum.
    b.cyl('Windbox_air_inlet',(-2,HY,-.41),ar+.04,.12,iron,axis='z',n=lod_pick(b,16,12,8))
    b.cyl('Windbox_air_inlet_flange',(-2,HY,-.49),ar+.09,.04,iron,axis='z',n=lod_pick(b,16,12,8))
    b.cyl('Air_isolating_butterfly',(-2,HY,-2.62),ar+.05,.10,iron,axis='z',n=lod_pick(b,16,12,8))
    if not far(b): b.beam('Air_isolating_lever',(-2,HY+ar+.05,-2.62),(-1.72,HY+ar+.10,-2.62),.03,iron)
    fe=orifice_run(b,'Air_flow_orifice',-2,HY,-2.15,ar,'z')
    box(b,'Air_draught_gauge',-2.13,-1.87,fe.y,fe.y+.24,-2.22,-2.08,iron)
    if not far(b): box(b,'Air_draught_gauge_face',-1.87,-1.86,fe.y+.03,fe.y+.21,-2.20,-2.10,refractory)
    b.cyl('Air_ratio_butterfly',(-2,HY,-1.0),ar+.05,.10,iron,axis='z',n=lod_pick(b,16,12,8))
    link=Vector((-2,HY+ar+.26,-1.0))
    if not far(b):
        b.beam('Air_ratio_lever',(-2,HY+ar+.05,-1.0),tuple(link),.03,iron)
        b.beam('Ratio_link_rod',tuple(link),tuple(lever_tip),.022,iron)
    pipe_stand(b,'Air_stand',-2,-1.78,HY-ar,.22,iron,along='z')
    pipe_stand(b,'Air_stand',-2,-.62,HY-ar,.22,iron,along='z')
    # Flue: roof offtake, damper, riser to 3.2 m and north to exhaust_out.
    exhaust(b,.21,iron,iron,brick,dark,y0=ROOF-.02)
    ring_band(b,'Flue_damper_body',(2.0,2.85,-.30),'y',.26,.12,iron)
    if not far(b):
        box(b,'Flue_damper_quadrant',2.25,2.29,2.75,3.05,-.45,-.15,iron)
        b.beam('Flue_damper_lever',(2.27,2.85,-.30),(2.27,3.05,-.52),.03,iron)
    relief_door(b,.25,.10,iron)
    thermocouple(b,'Roof_pyrometer',(1.15,ROOF+.10,.40),'y',1,cabinet_grey)
    sight_port(b,.85,1.25,iron,ember); inspection_door(b,-.75,-.20,iron)
    # TL3 electrics: grey cast junction box on a post, black cables on cleats.
    box(b,'Junction_box_post',-1.04,-.96,0,1.64,-2.34,-2.26,iron)
    box(b,'Junction_box',-1.17,-.83,1.30,1.66,-2.46,-2.34,cabinet_grey,bevel=.01)
    cable(b,'Burner_cable',[(-1.05,1.66,-2.40),(-1.05,1.90,-2.40),(-2.15,1.90,-2.40),(-2.15,1.90,-.15),(-2.15,1.60,-.15)])
    cable(b,'SSOV_cable',[(-1.10,1.30,-2.40),(-1.10,.06,-2.40),(-2.86,.06,-2.40),(-2.86,.06,.20),(-2.86,.70,.20),(rx-.10,.70,.20)])
    cable(b,'Supply_cable',[(-.93,1.20,-2.30),(-.93,.02,-2.30),(-.93,.02,-2.05)],cleats=False)
    drop_far(b,('Drip_tee','Drain','Sliding','Skid_sole','Duct_stool_sole','Gas_stand_sole','Air_stand_sole','Pilot_cock','Flame_eye'))

# ---------------------------------------------------------------- G3 (TL4): recuperative
G3_X0=-1.30
RY,RR=3.20,.38                         # roof recuperator axis height and shell radius (axis along x, z 0)
def burner_g3(b):
    air_band=paint('AirBand',(.42,.66,.86),.5,0)
    M.update(frame=iron,gauge_face=refractory)
    chamber(b,G3_X0,blue,iron,(-.35,.65,1.60))
    heat_outlet(b,iron,refractory,iron,ember,.575,.20)
    # Burner: castable quarl, iron windbox fed with preheated air from the north, yellow terminal box.
    box(b,'Burner_quarl_block',-1.48,G3_X0+.01,.55,1.55,-.50,.50,refractory,bevel=.015)
    b.cyl('Burner_mounting_plate',(-1.51,HY,0),.42,.06,iron,axis='x',n=lod_pick(b,16,12,8))
    bolt_circle(b,'Mounting_bolt',(-1.51,HY,0),'x',.36,8,.02,.09,iron)
    b.cyl('Windbox',(-1.95,HY,0),.35,.80,iron,axis='x',n=lod_pick(b,20,14,8))
    b.cyl('Air_register_ring',(-1.64,HY,0),.40,.07,iron,axis='x',n=lod_pick(b,20,14,8))
    b.cyl('Burner_rear_plate',(-2.37,HY,0),.30,.05,iron,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Pilot_burner',(-1.85,1.46,.14),.035,.36,iron,axis='x',n=8)
    b.cyl('Spark_igniter',(-1.85,1.46,-.12),.035,.36,refractory,axis='x',n=8)
    b.cyl('UV_flame_scanner',(-2.46,1.27,0),.045,.14,cable_black,axis='x',n=8)
    box(b,'Burner_terminal_box',-2.23,-2.07,1.40,1.60,-.23,-.07,safety_yellow,bevel=.008)
    # Fuel gas: ball valve, filter, governor, SSOV 1, orifice + DP transmitter, bleed to vent, pilot, SSOV 2,
    # actuated control valve (double block and bleed).
    rx=-2.62
    gas_main(b,.075,iron,rx,-2.35)
    lever_valve(b,'Gas_ball_valve',(0,.45,-2.74),'z',.08,(.30,.03,0),iron)   # plain lever: no safety yellow within 1 m of a port
    b.cyl('Gas_filter',(0,.22,-2.42),.13,.30,iron,n=lod_pick(b,12,8,6))
    b.cyl('Governor_body',(0,.45,-2.08),.13,.26,iron,axis='z',n=lod_pick(b,10,8,6))
    revolve(b,'Governor_dome',(0,.55,-2.08),'y',[(0,.26),(.06,.26),(.14,.16),(.19,.02)],iron,n=lod_pick(b,14,10,6))
    if not far(b):
        for z in (-2.30,-1.90):
            small(b,'Gauge_siphon',[(0,.52,z),(0,.74,z),(.06,.74,z)],.012,iron)
            dial(b,'Gas_pressure_gauge',(.09,.74,z),'x',1)
    b.cyl('SSOV_1_body',(0,.45,-1.74),.12,.22,iron,axis='z',n=lod_pick(b,10,8,6))
    box(b,'SSOV_1_coil',-.10,.10,.58,.80,-1.84,-1.64,safety_yellow,bevel=.006)
    band_rings(b,'Gas_band',[(-.35,.45,GZ),(-1.95,.45,GZ)],'x',.087,safety_yellow,.06)
    fe=orifice_run(b,'Gas_flow_orifice',-.80,.45,GZ,.075,'x')
    if not far(b): transmitter(b,'Gas_DP_transmitter',tuple(fe),safety_yellow,iron)
    small(b,'Bleed_line',[(-1.35,.52,GZ),(-1.35,2.30,GZ)],.022,iron)
    box(b,'Bleed_valve_coil',-1.45,-1.25,.95,1.15,GZ-.10,GZ+.10,safety_yellow,bevel=.006)
    b.cyl('Bleed_vent_cap',(-1.35,2.34,GZ),.055,.08,iron,n=8)
    pipe_stand(b,'Gas_stand',-1.75,GZ,.45-.075,.09,iron)
    pipe_stand(b,'Gas_stand',rx,-.75,.45-.075,.09,iron,along='z')
    small(b,'Pilot_line',[(-2.40,.52,GZ),(-2.40,1.64,GZ),(-2.40,1.64,.14),(-2.03,1.64,.14),(-2.03,1.49,.14)],.016,iron)
    b.cyl('SSOV_2_body',(rx,.70,0),.12,.20,iron,n=lod_pick(b,10,8,6))
    box(b,'SSOV_2_coil',rx-.10,rx+.10,.60,.80,.11,.31,safety_yellow,bevel=.006)
    b.cyl('Control_valve_body',(rx,.95,0),.10,.16,iron,n=lod_pick(b,10,8,6))
    box(b,'Control_valve_actuator',rx+.10,rx+.30,.86,1.04,-.10,.10,safety_yellow,bevel=.006)
    # Cold air: port -> butterfly -> orifice + DP transmitter -> actuated damper -> riser to the recuperator.
    ar=.17
    rpipe(b,'Cold_air_main',[port_back('air_in'),(-2,HY,-2.55),(1.40,HY,-2.55),(1.40,RY,-2.55),(1.40,RY,-RR+.02)],ar,iron,bend=.36)
    b.cyl('Air_isolating_butterfly',(-1.45,HY,-2.55),ar+.05,.10,iron,axis='x',n=lod_pick(b,16,12,8))
    if not far(b): b.beam('Air_isolating_lever',(-1.45,HY+ar+.05,-2.55),(-1.45,HY+ar+.10,-2.28),.035,iron)
    fe=orifice_run(b,'Air_flow_orifice',-.80,HY,-2.55,ar,'x')
    if not far(b): transmitter(b,'Air_DP_transmitter',tuple(fe),safety_yellow,iron)
    # Damper and its yellow actuator sit 0.2 m east of the old spot: no safety yellow within 1 m of fuel_in.
    b.cyl('Air_control_damper',(.70,HY,-2.55),ar+.05,.10,iron,axis='x',n=lod_pick(b,16,12,8))
    box(b,'Air_damper_actuator',.58,.82,HY+ar+.05,HY+ar+.25,-2.65,-2.45,safety_yellow,bevel=.006)
    band_rings(b,'Air_band',[(-1.15,HY,-2.55),(1.05,HY,-2.55)],'x',ar+.015,air_band)
    band_rings(b,'Air_band',[(1.40,2.30,-2.55)],'y',ar+.015,air_band)
    pipe_stand(b,'Air_stand',-.35,-2.55,HY-ar,.22,iron)
    pipe_stand(b,'Air_stand',.95,-2.55,HY-ar,.22,iron)
    b.cyl('Cold_air_nozzle',(1.40,RY,-RR-.05),ar+.04,.08,iron,axis='z',n=lod_pick(b,14,10,6))
    # Roof recuperator: flue in at the west head, through the tubes, out of the east head to exhaust_out;
    # air enters the shell at the east end and leaves hot at the west end (counterflow).
    for z in (-.40,.40): box(b,'Roof_beam',-1.20,2.20,ROOF,ROOF+.10,z-.05,z+.05,iron)
    for x,slide in ((-.10,False),(1.30,True)):
        box(b,'Recuperator_saddle',x-.06,x+.06,ROOF+.10,RY-RR+.06,-.45,.45,iron)
        box(b,'Saddle_base',x-.14,x+.14,ROOF+.10,ROOF+.14,-.47,.47,iron)
        if slide and near(b):
            for z in (-.38,.38): box(b,'Saddle_slide_slot',x-.10,x+.10,ROOF+.14,ROOF+.145,z-.015,z+.015,cable_black)
    b.cyl('Recuperator_west_head',(-.915,RY,0),RR+.03,.27,blue,axis='x',n=lod_pick(b,20,14,8))
    revolve(b,'Recuperator_west_dome',(-1.05,RY,0),'x',[(0,RR+.03),(-.08,RR-.03),(-.14,.22),(-.17,.02)],blue,n=lod_pick(b,20,14,8))
    b.cyl('Recuperator_shell',(.47,RY,0),RR,2.50,blue,axis='x',n=lod_pick(b,20,14,8))
    b.cyl('Recuperator_east_head',(1.985,RY,0),RR+.03,.53,blue,axis='x',n=lod_pick(b,20,14,8))
    revolve(b,'Recuperator_east_dome',(2.25,RY,0),'x',[(0,RR+.03),(.08,RR-.03),(.14,.22),(.17,.02)],blue,n=lod_pick(b,20,14,8))
    for x in (-.78,1.72): ring_band(b,'Tubesheet_flange',(x,RY,0),'x',RR+.08,.06,iron)
    if not far(b): band_rings(b,'Shell_expansion_bellows',[(x,RY,0) for x in (.40,.47,.54)],'x',RR+.04,iron,.035)
    b.cyl('Flue_offtake',(-.92,(ROOF+RY-RR)/2+.03,0),.22,RY-RR-ROOF+.10,refractory,n=lod_pick(b,14,10,6))
    if not far(b): band_rings(b,'Offtake_bellows',[(-.92,y,0) for y in (2.52,2.58)],'y',.25,iron,.03)
    exhaust(b,.18,iron,iron,refractory,cable_black,y0=None,z0=-RR+.08)
    # Hot air: west end of the shell -> lagged main -> down to the windbox; yellow bleed valve.
    hr=.19
    rpipe(b,'Hot_air_main',[(-.45,RY,-RR+.05),(-.45,RY,-.78),(-2,RY,-.78),(-2,HY,-.78),(-2,HY,-.24)],hr,refractory,bend=.36)
    b.cyl('Hot_air_nozzle',(-.45,RY,-RR-.05),hr+.04,.08,iron,axis='z',n=lod_pick(b,14,10,6))
    # The same at the windbox end: the lagged main used to sink straight into the painted drum.
    b.cyl('Windbox_air_inlet',(-2,HY,-.41),hr+.04,.12,iron,axis='z',n=lod_pick(b,16,12,8))
    b.cyl('Windbox_air_inlet_flange',(-2,HY,-.49),hr+.09,.04,iron,axis='z',n=lod_pick(b,16,12,8))
    band_rings(b,'Air_band',[(-2,2.20,-.78)],'y',hr+.015,air_band)
    small(b,'Hot_air_bleed',[(-1.20,RY+hr-.02,-.78),(-1.20,RY+.42,-.78)],.05,iron)
    box(b,'Hot_air_bleed_actuator',-1.30,-1.10,RY+.42,RY+.58,-.88,-.68,safety_yellow,bevel=.006)
    thermocouple(b,'TC_flue_in',(-.92,2.62,.26),'z',1)
    thermocouple(b,'TC_flue_out',(2.0,RY+.26,-1.60),'y',1)
    thermocouple(b,'TC_hot_air',(-2.24,2.30,-.78),'x',-1)
    relief_door(b,.35,.05,iron,arm=False)
    sight_port(b,1.30,1.25,iron,ember); inspection_door(b,-.75,-.20,iron)
    # Roof walkway with safety-yellow rails and ladder (recuperator bellows, thermocouples, bleed).
    wy=2.45
    platform(b,'Roof_walkway',-.60,1.90,.50,1.40,wy,iron)
    for x in (-.55,1.85): column(b,'Walkway_post',x,1.35,0,wy-.06,.08,iron)
    handrail(b,'Walkway_rail',[(-.58,.55),(-.58,1.38),(.33,1.38)],wy,1.0,safety_yellow)
    handrail(b,'Walkway_rail',[(.87,1.38),(1.88,1.38),(1.88,.55)],wy,1.0,safety_yellow)
    ladder(b,'Walkway_ladder',.60,1.50,0,wy,'z',.46,safety_yellow)
    # Burner management panel and stack light at the south-west; striped cables to the burner and SSOV 2.
    column(b,'Panel_post',-2.40,1.22,0,1.70,.08,iron,base=False)
    box(b,'Burner_management_panel',-2.70,-2.10,.95,1.70,1.28,1.44,safety_yellow,bevel=.01)
    if not far(b): box(b,'Panel_door_handle',-2.20,-2.16,1.20,1.40,1.44,1.47,cable_black)
    stack_light(b,'Stack_light',(-2.20,1.70,1.36),('green','amber','red'),.30)
    striped_cable(b,'Burner_cable',[(-2.25,1.70,1.30),(-2.25,1.95,1.30),(-2.25,1.95,-.15),(-2.15,1.95,-.15),(-2.15,1.60,-.15)],.022)
    striped_cable(b,'Valve_cable',[(-2.55,.95,1.30),(-2.55,.12,1.30),(-2.86,.12,1.00),(-2.86,.12,.21),(-2.86,.70,.21),(rx-.10,.70,.21)],.022)
    drop_far(b,('Shell_expansion','Offtake_bellows','TC_','Gas_band','Tubesheet','Saddle_base','Skid_sole','Duct_stool_sole','Gas_stand_sole','Air_stand_sole','Bleed_vent','UV_flame'))

# ---------------------------------------------------------------- G4 (TL5): oxy-fuel
G4_X0=-1.05
def burner_g4(b):
    M.update(frame=stainless,gauge_face=cabinet_grey)
    chamber(b,G4_X0,blue,stainless,(-.30,.80,1.75))
    heat_outlet(b,stainless,refractory,stainless,ember,.50,.18)
    # Water-cooled oxy-fuel burner: small quarl, stainless jacketed body, LED status ring, UV scanner.
    box(b,'Burner_quarl_block',-1.18,G4_X0+.01,.70,1.40,-.35,.35,refractory,bevel=.012)
    b.cyl('Burner_mounting_plate',(-1.21,HY,0),.28,.05,stainless,axis='x',n=lod_pick(b,16,12,8))
    bolt_circle(b,'Mounting_bolt',(-1.21,HY,0),'x',.23,6,.018,.08,stainless)
    b.cyl('Burner_body',(-1.55,HY,0),.16,.64,stainless,axis='x',n=lod_pick(b,16,12,8))
    for x in (-1.42,-1.80): b.cyl('Burner_jacket_collar',(x,HY,0),.195,.06,stainless,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Burner_status_ring',(-1.50,HY,0),.185,.03,led_teal,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Burner_rear_plate',(-1.89,HY,0),.19,.04,stainless,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('UV_flame_scanner',(-1.98,1.21,0),.045,.14,cabinet_grey,axis='x',n=8)
    b.cyl('Spark_igniter',(-1.40,1.25,-.12),.03,.26,stainless,axis='x',n=8)
    b.cyl('Oxygen_burner_nozzle',(-1.30,HY,-.20),.06,.10,stainless,axis='z',n=8)
    b.cyl('Bursting_disc_holder',(.60,ROOF+.05,.25),.12,.10,stainless,n=lod_pick(b,12,8,6))
    b.cyl('Bursting_disc',(.60,ROOF+.11,.25),.09,.02,cabinet_grey,n=lod_pick(b,12,8,6))
    # Fuel gas skid on the x 0 run, stainless small bore.
    rx=-2.30
    gas_main(b,.045,stainless,rx,-1.90)
    box(b,'Fuel_skid_base',-.28,.28,0,.08,-2.88,-1.80,cabinet_grey)
    skid_valve(b,'Fuel_ball_valve',(0,.45,-2.72),'z',.045)
    b.cyl('Fuel_filter',(0,.24,-2.48),.08,.30,stainless,n=lod_pick(b,12,8,6))
    revolve(b,'Fuel_regulator_dome',(0,.52,-2.26),'y',[(0,.14),(.05,.14),(.12,.06),(.15,.02)],stainless,n=lod_pick(b,12,8,6))
    skid_valve(b,'Fuel_SSOV_1',(0,.45,-2.02),'z',.045)
    small(b,'Fuel_bleed_line',[(.05,.47,-1.86),(.22,.47,-1.86)],.02,stainless)
    b.box('Fuel_bleed_valve',(.27,.47,-1.86),(.10,.10,.10),cabinet_grey,bevel=0)
    vent_stack(b,'Fuel_bleed_vent',(.27,.52,-1.86),2.75)
    skid_valve(b,'Fuel_SSOV_2',(-.40,.45,GZ),'x',.045)
    if not far(b): transmitter(b,'Fuel_PT',(-.62,.49,GZ))
    b.cyl('Fuel_flow_meter_body',(-.90,.45,GZ),.07,.24,stainless,axis='x',n=8)
    box(b,'Fuel_flow_meter',-1.02,-.78,.56,.74,GZ-.07,GZ+.07,cabinet_grey)
    if not far(b): box(b,'Fuel_meter_display',-.98,-.82,.60,.70,GZ-.08,GZ-.07,led_teal)
    pipe_stand(b,'Fuel_stand',-1.75,GZ,.45-.045,.07,stainless)
    pipe_stand(b,'Fuel_stand',rx,-.75,.45-.045,.07,stainless,along='z')
    # Oxygen: stainless small bore through the glass-guarded skid, then flow skid on the x -1.30 run.
    ox=-1.30
    rpipe(b,'Oxygen_line',[port_back('oxygen_in'),(-2,HY,-2.35),(ox,HY,-2.35),(ox,HY,-.26)],.04,stainless,bend=.16)
    box(b,'Oxygen_skid_base',-2.60,-1.45,0,.12,-2.75,-1.95,cabinet_grey)
    skid_valve(b,'O2_ball_valve',(-2,HY,-2.72),'z',.04)
    b.cyl('O2_filter',(-2,.80,-2.52),.08,.34,stainless,n=lod_pick(b,12,8,6))
    revolve(b,'O2_regulator_dome',(-1.72,HY+.03,-2.35),'y',[(0,.13),(.05,.13),(.11,.06),(.14,.02)],stainless,n=lod_pick(b,12,8,6))
    small(b,'O2_relief_valve',[(-1.58,HY+.03,-2.35),(-1.58,HY+.25,-2.35)],.022,stainless)
    vent_stack(b,'O2_relief_vent',(-1.58,HY+.25,-2.35),2.55,.018)
    if not far(b): transmitter(b,'O2_PT',(-1.86,HY+.03,-2.35))
    skid_valve(b,'O2_SSOV_1',(ox,HY,-2.02),'z',.04)
    small(b,'O2_bleed_tee',[(ox+.03,HY,-1.87),(ox+.20,HY,-1.87)],.02,stainless)
    b.box('O2_bleed_valve',(ox+.25,HY,-1.87),(.10,.10,.10),cabinet_grey,bevel=0)
    vent_stack(b,'O2_bleed_vent',(ox+.25,HY+.05,-1.87),2.75)
    skid_valve(b,'O2_SSOV_2',(ox,HY,-1.72),'z',.04)
    b.cyl('O2_coriolis_flanges',(ox,HY,-1.18),.075,.30,stainless,axis='z',n=lod_pick(b,12,8,6))
    box(b,'O2_coriolis_meter',ox-.10,ox+.10,HY+.08,HY+.30,-1.33,-1.03,cabinet_grey)
    if not far(b): box(b,'O2_meter_display',ox+.10,ox+.11,HY+.14,HY+.24,-1.24,-1.12,led_teal)
    skid_valve(b,'O2_flow_control_valve',(ox,HY,-.72),'z',.045)
    for z in (-2.22,-.95): pipe_stand(b,'O2_stand',ox,z,HY-.04,.06,stainless,along='z')
    gz0,gz1,gx0,gx1,gy=-2.75,-1.95,-2.60,-1.45,2.05
    for x in (gx0,gx1):
        for z in (gz0,gz1): box(b,'Skid_frame_post',x-.03,x+.03,.12,gy,z-.03,z+.03,stainless)
    for z in (gz0,gz1): box(b,'Skid_frame_top',gx0,gx1,gy-.05,gy,z-.03,z+.03,stainless)
    for x in (gx0,gx1): box(b,'Skid_frame_top',x-.03,x+.03,gy-.05,gy,gz0,gz1,stainless)
    box(b,'Skid_glass_south',gx0+.03,gx1-.03,.20,gy-.08,gz1-.006,gz1+.006,glass)
    box(b,'Skid_glass_west',gx0-.006,gx0+.006,.20,gy-.08,gz0+.03,gz1-.03,glass)
    box(b,'Skid_LED_strip',gx0+.05,gx1-.05,gy-.12,gy-.09,gz1+.01,gz1+.025,led_teal)
    # Closed-loop burner cooling skid at the south-west: dry cooler, pump, expansion tank; hoses to the jacket.
    box(b,'Cooling_skid_base',-2.75,-1.20,0,.12,1.35,2.55,cabinet_grey)
    box(b,'Dry_cooler',-2.70,-1.95,.12,1.05,1.40,2.50,cabinet_grey,bevel=.01)
    annulus(b,'Fan_shroud',(-2.32,1.08,1.95),'y',.30,.35,.06,stainless,n=lod_pick(b,20,14,8))
    b.cyl('Fan_guard',(-2.32,1.06,1.95),.30,.02,cabinet_grey,n=lod_pick(b,16,10,8))
    if not far(b):
        for i in range(4): b.beam('Fan_guard_bar',(-2.61,1.10,1.75+.13*i),(-2.03,1.10,1.75+.13*i),.012,stainless)
        box(b,'Cooler_LED',-2.60,-2.10,.90,.92,2.50,2.51,led_teal)
    b.cyl('Cooling_pump',(-1.72,.32,1.62),.11,.28,stainless,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Pump_motor',(-1.44,.32,1.62),.12,.28,cabinet_grey,axis='x',n=lod_pick(b,12,8,6))
    box(b,'Expansion_tank_stand',-1.59,-1.51,.12,.62,2.26,2.34,stainless)
    vessel(b,'Expansion_tank',(-1.55,.66,2.30),'y',.09,.26,stainless,n=lod_pick(b,12,8,6))
    small(b,'Tank_relief_valve',[(-1.55,1.00,2.30),(-1.55,1.10,2.30)],.02,stainless)
    small(b,'Cooling_supply',[(-1.72,.43,1.62),(-1.72,.58,1.62),(-1.40,.58,1.62),(-1.40,1.58,1.62),(-1.40,1.58,.36)],.025,stainless)
    small(b,'Cooling_return',[(-1.95,.70,1.75),(-1.72,.70,1.75),(-1.72,1.58,1.75),(-1.72,1.58,.36)],.025,stainless)
    small(b,'Cooling_return_tee',[(-1.72,1.58,1.33),(-1.72,1.70,1.33)],.02,stainless)
    for x in (-1.40,-1.72): lean_tube(b,'Jacket_hose',rounded_path([(x,1.58,.36),(x,1.58,.04),(x+(.02 if x<-1.5 else -.02),1.20,0)],.12,lod_pick(b,3,2,1)),.03,lod_pick(b,8,6,4),cable_black)
    column(b,'Cooling_pipe_post',-1.56,.95,0,1.53,.06,stainless,base=False)
    box(b,'Cooling_pipe_arm',-1.78,-1.34,1.50,1.54,.92,.98,stainless)
    # Small-bore oxy-fuel flue (CO2 and water vapour): roof offtake, O2 analyser, thermocouple, to exhaust_out.
    exhaust(b,.12,stainless,stainless,refractory,dark,y0=ROOF-.02,post_z=-2.40)
    box(b,'Flue_O2_analyser',2.16,2.36,2.60,2.85,-.40,-.20,cabinet_grey)
    b.cyl('Analyser_probe',(2.13,2.72,-.30),.02,.08,stainless,axis='x',n=6)
    thermocouple(b,'Flue_TC',(2.0,3.40,-1.60),'y',1,cabinet_grey,stainless)
    # South face (sw camera): water-cooled flame-viewing port with glass and LED ring, a cooled camera lance
    # beside it, and a bolted inspection door. Cooling water is teed off the burner supply and return.
    z=CHW; vx,vy=.25,1.25
    b.cyl('Viewport_jacket',(vx,vy,z+.09),.11,.18,stainless,axis='z',n=lod_pick(b,16,12,8))
    annulus(b,'Viewport_flange',(vx,vy,z+.195),'z',.075,.15,.03,stainless,n=lod_pick(b,16,12,8))
    b.cyl('Viewport_hot_face',(vx,vy,z+.183),.075,.006,ember,axis='z',n=lod_pick(b,12,10,6))   # flame seen through the glass
    b.cyl('Viewport_glass',(vx,vy,z+.213),.078,.006,glass,axis='z',n=lod_pick(b,12,10,6))
    annulus(b,'Viewport_LED_ring',(vx,vy,z+.214),'z',.09,.115,.012,led_teal,n=lod_pick(b,16,12,8))
    if near(b): bolt_circle(b,'Viewport_bolt',(vx,vy,z+.195),'z',.13,6,.014,.05,stainless)
    for dx in (-.07,.07): small(b,'Viewport_water_stub',[(vx+dx,vy+.09,z+.09),(vx+dx,vy+.33 if dx<0 else vy+.45,z+.09),(vx+dx,vy+.33 if dx<0 else vy+.45,z+.15)],.016,stainless)
    cx=.62
    b.cyl('Camera_lance',(cx,vy,z+.09),.05,.18,stainless,axis='z',n=lod_pick(b,10,8,6))
    b.box('Flame_camera',(cx,vy,z+.28),(.14,.14,.22),cabinet_grey,bevel=.01)
    b.cyl('Flame_camera_status',(cx,vy+.075,z+.28),.03,.012,led_teal,n=8)
    if not far(b):
        small(b,'Camera_air_purge',[(cx+.07,vy,z+.20),(cx+.16,vy,z+.20),(cx+.16,2.30,z+.20),(cx+.16,2.30,1.96)],.012,stainless)   # instrument-air purge from the tray
    # Cooling water for the port: supply at 1.58 m, return at 1.70 m, run east along the south face.
    small(b,'Viewport_supply',[(-1.40,1.58,1.25),(vx-.07,1.58,1.25),(vx-.07,vy+.33,z+.15)],.02,stainless)
    small(b,'Viewport_return',[(-1.72,1.70,1.33),(vx+.07,1.70,1.33),(vx+.07,vy+.45,z+.15)],.02,stainless)
    box(b,'Inspection_door',-.90,-.40,.75,1.35,z,z+.05,stainless,bevel=.008)
    box(b,'Inspection_door_handle',-.70,-.60,1.02,1.08,z+.05,z+.09,cabinet_grey)
    if near(b):
        for k in range(4):
            for y in (.79,1.31): b.cyl('Inspection_door_bolt',(-.86+.42*k/3,y,z+.06),.016,.03,stainless,axis='z',n=6)
            for x in (-.86,-.44): b.cyl('Inspection_door_bolt',(x,.87+.36*k/3,z+.06),.016,.03,stainless,axis='z',n=6)
    for x in (-.93,-.37):
        if not far(b): b.cyl('Inspection_door_hinge',(x,1.05,z+.04),.02,.10,stainless,n=6)
    # Control cabinet with HMI (south-east) and a stainless cable tray to the burner.
    box(b,'Cabinet_plinth',1.00,2.30,0,.10,1.85,2.50,stainless)
    box(b,'Control_cabinet',1.05,2.25,.10,2.00,1.90,2.45,cabinet_grey,bevel=.01)
    box(b,'HMI_screen',1.35,1.95,1.15,1.55,2.45,2.47,led_teal)
    box(b,'HMI_bezel',1.31,1.99,1.11,1.59,2.445,2.455,stainless)
    box(b,'Cabinet_LED_strip',2.25,2.27,.30,1.90,2.00,2.04,led_teal)
    box(b,'Cable_tray_riser',1.55,1.75,2.00,2.30,1.95,2.05,stainless)
    box(b,'Cable_tray',-1.10,1.75,2.30,2.36,1.92,2.08,stainless)
    for x in (.20,): box(b,'Tray_post',x-.03,x+.03,0,2.30,1.97,2.03,stainless)
    box(b,'Cable_tray_drop',-1.20,-1.10,1.10,2.36,1.92,2.08,stainless)
    drop_far(b,('Burner_jacket_collar','Tank_relief','Analyser_probe','Flue_TC','Skid_sole','Duct_stool_sole','Fuel_stand_sole','O2_stand','Tray_post','Mounting_bolt','Spark_igniter','Cooling_pipe_arm'))

BUILD={'burner_g1':burner_g1,'burner_g2':burner_g2,'burner_g3':burner_g3,'burner_g4':burner_g4}
def finished_module(b):
    BUILD[SPEC['id']](b)
    from metallurgy_finishes import apply
    apply(b,project,SPEC,'burners',a.output)

export_candidate(finished_module,port_markers())
