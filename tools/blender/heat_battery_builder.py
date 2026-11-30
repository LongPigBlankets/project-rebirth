"""Approved heat-store family, Godot metres; editable rest-pose mechanisms.

Separate air/salt/argon/vacuum/cooling services, forward through-ladder access and
common heat interface. This is geometry, not certified thermal performance.
"""
from pathlib import Path
import sys, math, json
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
GRADE=SPEC['grade']; PIVOTS.clear()
CLAD=paint('HeatBatteryPaleCladding' if GRADE in (1,3) else 'HeatBatteryCladding'); CERAMIC=paint('HeatBatteryCeramic')
FINISHES={n:paint(n) for n in ('FineConcrete','ForgedIron','SatinSteel','InsulationLagging','CoatedCabinet')}
# Access is intentionally black while structural metal receives shared PBR.
BLACK=paint('HeatBatteryAccess')
_pipe=pipe
_column=column

def column(b,name,x,z,y0,y1,size=.24,m=None,base=True):
    if abs(y0-.12)<1e-6:
        b.box(name+'_GroundPad',(x,.06,z),(max(.24,size*2),.12,max(.24,size*2)),concrete,bevel=0)
    return _column(b,name,x,z,y0,y1,size,m,base)

def pipe(b,name,points,r,m=None,**kwargs):
    pts=[]
    for p in points:
        if not pts or (Vector(p)-Vector(pts[-1])).length>1e-6:pts.append(p)
    assert len(pts)>1,(name,'empty route')
    return _pipe(b,name,pts,r,m or stainless,**kwargs)


def finish(b):
    roles={iron.name:'ForgedIron',concrete.name:'FineConcrete',stainless.name:'SatinSteel',cabinet_grey.name:'CoatedCabinet'}
    industrial_finishes.apply(b.col.objects,project,lambda n:FINISHES[n],lambda ob,old:roles.get(old.name),uv_scale=2.5,weathering_retention=.10)


def box(b,n,p,s,m=iron,bevel=.012):return b.box(n,p,s,m,bevel=bevel)


def bolt(b,n,p,axis='y',r=.023):
    if b.lod=='near':b.cyl(n,p,r,.045,stainless,axis=axis,n=6)


def panel(b,n,x0,x1,y0,y1,z,m=CLAD):
    box(b,n,((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.055),m)
    if b.lod=='near':
        for x in (x0+.07,x1-.07):
            for y in (y0+.07,y1-.07):bolt(b,n+'_bolt',(x,y,z+.04),'z')


def lattice(b,n,x0,x1,y0,y1,z,m=BLACK):
    """Open grille, built as a single mesh instead of hundreds of objects."""
    gap=lod_pick(b,.09,.17,.30);w=lod_pick(b,.011,.014,.018)
    strips=[]
    for i in range(max(2,math.ceil((x1-x0)/gap))+1):
        x=x0+(x1-x0)*i/max(2,math.ceil((x1-x0)/gap));strips.append(((x,(y0+y1)/2,z),(w,y1-y0,w)))
    for i in range(max(2,math.ceil((y1-y0)/gap))+1):
        y=y0+(y1-y0)*i/max(2,math.ceil((y1-y0)/gap));strips.append((((x0+x1)/2,y,z),(x1-x0,w,w)))
    batch_boxes(b,n,strips,m)


def batch_boxes(b,n,items,m):
    vertices=[];faces=[];cube=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
    for p,s in items:
        k=len(vertices)
        vertices.extend((p[0]+ix*s[0]/2,p[1]+iy*s[1]/2,p[2]+iz*s[2]/2) for ix in (-1,1) for iy in (-1,1) for iz in (-1,1))
        faces.extend(tuple(k+j for j in f) for f in cube)
    return surface(b,n,vertices,faces,m,False)


def grate(b,n,x0,x1,z0,z1,y):
    """Open charcoal bar grating with real joists and perimeter channels."""
    gap=lod_pick(b,.09,.15,.26); bars=[]
    count=max(1,math.ceil((x1-x0)/gap))
    for i in range(count+1):bars.append(((x0+(x1-x0)*i/count,y-.025,(z0+z1)/2),(.022,.05,z1-z0)))
    count=max(1,math.ceil((z1-z0)/.45))
    for i in range(count+1):bars.append((((x0+x1)/2,y-.06,z0+(z1-z0)*i/count),(x1-x0,.07,.025)))
    batch_boxes(b,n+'_grating',bars,paint('HeatBatteryCharcoalDeck') if GRADE==1 else BLACK)
    for z in (z0,z1):box(b,n+'_edge',((x0+x1)/2,y-.09,z),(x1-x0,.16,.06),BLACK)
    for x in (x0,x1):box(b,n+'_edge',(x,y-.09,(z0+z1)/2),(.06,.16,z1-z0),BLACK)


def rail(b,n,p,q,y):
    name='Accent_Access_'+n
    length=(Vector(p)-Vector(q)).length; count=max(1,math.ceil(length/1.25))
    for i in range(count+1):
        x=p[0]+(q[0]-p[0])*i/count;z=p[1]+(q[1]-p[1])*i/count
        b.beam(name+'_post',(x,y-.08,z),(x,y+.525,z),.045,BLACK)
    for h,m in ((.525,safety_yellow),(.265,BLACK)):
        b.beam(name+'_rail',(p[0],y+h,p[1]),(q[0],y+h,q[1]),(.028 if GRADE==1 else .04),m)
    b.beam(name+'_toe',(p[0],y+.055,p[1]),(q[0],y+.055,q[1]),(.045 if GRADE==1 else .085),BLACK if GRADE==1 else safety_yellow)


def through_ladder(b,n,x,z,lo,hi,deck_x,deck_z0,deck_z1):
    """Face EAST and climb straight between flared stiles onto the landing.

    The climber remains WEST of the X-normal rung plane. Floor/threshold starts
    .02m east of that plane, so no deck covers the climb envelope. The last rung
    is below floor level; flared handholds, not rungs, extend 1.05m above it.
    """
    assert deck_x-x>=.40 and deck_z0<z<deck_z1
    for side in (-1,1):
        zz=z+side*.29
        for anchor_x in (x,x+.25):
            box(b,n+'_AnchorPlate',(anchor_x,lo+.02,zz),(.25,.04,.13),BLACK,bevel=0)
        b.beam(n+'_black_stile',(x,lo+.06,zz),(x,hi-.28,zz),.045,BLACK)
        b.beam(n+'_stile_flare',(x,hi-.28,zz),(x,hi,z+side*.40),.045,BLACK)
        b.beam(n+'_handhold',(x,hi,z+side*.40),(x,hi+1.05,z+side*.40),.045,BLACK)
        for yy in (lo+.25,(lo+hi)/2,hi-.22):
            b.beam(n+'_bracket',(x,yy,zz),(x+.25,yy,zz),.035,BLACK)
        b.beam(n+'_host',(x+.25,lo,zz),(x+.25,hi-.12,zz),.07,BLACK)
    count=math.ceil((hi-lo-.25)/.28)
    for i in range(count+1):
        yy=lo+.22+(hi-lo-.27)*i/count
        half=.29+.11*max(0.0,(yy-(hi-.28))/.28)
        b.beam(n+'_rung',(x,yy,z-half),(x,yy,z+half),.028,BLACK)
    # A supported receiving threshold continues along the climb normal, EAST.
    # Its channel bears on the landing frame and on the ladder host posts.
    grate(b,n+'_forward_step',x+.02,deck_x+.04,z-.48,z+.48,hi)
    for side in (-1,1):
        rail(b,n+'_threshold_return',(x+.02,z+side*.50),(deck_x,z+side*.50),hi)
    # Gate parks along the north jamb, clear of the straight-ahead opening.
    rail(b,n+'_gate_open',(deck_x,z-.55),(deck_x+.80,z-.55),hi)
    if b.lod=='near':
        box(b,n+'_gatehinge',(deck_x,hi+.30,z-.55),(.09,.18,.09),stainless)


def access(b,levels,reach_z=1.8,top_east=1.4):
    """South dedicated dry bay: lower flight at X−3.2, upper at X−.8."""
    box(b,'Access_GroundLanding',(-3.20,.06,3.36),(1.30,.12,1.20),concrete)
    lo=0.12
    for i,hi in enumerate(levels):
        lx=-3.20 if i==0 else -.80; x0=lx+.42; x1=1.35 if i==0 else top_east
        z0=2.0 if i==0 and len(levels)>1 else reach_z;z1=3.86
        grate(b,'Access_%d'%i,x0,x1,z0,z1,hi)
        for x in (x0,x1):
            for z in (z0,z1):
                column(b,'Access_Column',x,z,.12,hi,.09,BLACK,base=True)
        for x in ((x1,) if i>0 else (x0,x1)):
            b.beam('Access_SwayBrace',(x,.2,z0),(x,hi-.2,z1),.065,BLACK)
        rail(b,'SouthGuard%d'%i,(x0,z1),(x1,z1),hi)
        if i==len(levels)-1 and GRADE in (2,4):
            rail(b,'EastGuard%d'%i,(x1,3.05),(x1,z1),hi)
        elif GRADE==1 and i==0:rail(b,'EastGuard%d'%i,(x1,2.85),(x1,z1),hi)
        else:rail(b,'EastGuard%d'%i,(x1,max(z0,1.10) if GRADE==3 and i==1 else z0),(x1,z1),hi)
        # Forward exit open through a 1.1m rail/toe bay at the west edge.
        if z0<2.72:rail(b,'WestShortGuard%d'%i,(x0,max(z0,1.10) if GRADE==3 and i==1 else z0),(x0,2.72),hi)
        if z1>3.82:rail(b,'WestEndGuard%d'%i,(x0,3.82),(x0,z1),hi)
        if i==0 and len(levels)>1:rail(b,'NorthRestGuard',(x0,z0),(-.86,z0),hi)
        through_ladder(b,'Access_Flight%d'%i,lx,3.30,lo,hi,x0,z0,z1)
        lo=hi


def hatch(b,n,x,y,z,w=.85,h=1.10,cover_group=None):
    box(b,n+'_recess',(x,y,z),(w+.12,h+.12,.10),BLACK)
    def cover():
        box(b,n+'_closed_cover',(x,y,z+.065),(w,h,.09),CLAD,bevel=.04)
        for yy in (y-h*.34,y+h*.34):box(b,n+'_hinge',(x-w*.51,yy,z+.14),(.15,.13,.12),stainless)
        b.beam(n+'_handle',(x+w*.29,y-.12,z+.17),(x+w*.29,y+.12,z+.17),.04,BLACK)
        for xx in (-.42,.42):
            for yy in (-.42,.42):bolt(b,n+'_bolt',(x+w*xx,y+h*yy,z+.13),'z',.028)
    if cover_group:moving(b,cover_group,(x-w*.5,y,z+.065),cover)
    else:cover()


def cylinder_skin(b,n,x,z,r,y0,y1,red0=None):
    """Finished casing includes recessed seams, straps and an enclosed head."""
    if red0 is None:red0=y1+.1
    split=min(y1,red0)
    if split>y0:b.cyl(n,(x,(y0+split)/2,z),r,split-y0,CLAD,n=lod_pick(b,48,32,20))
    if split<y1:b.cyl(n+'_UpperPaint',(x,(split+y1)/2,z),r,y1-split,blue,n=lod_pick(b,48,32,20))
    for yy in (y0+.05,y0+(y1-y0)*.33,y0+(y1-y0)*.66,y1-.06):
        annulus(b,n+'_strap',(x,yy,z),'y',r-.012,r+.025,.045,stainless,n=lod_pick(b,48,32,20))
        if b.lod=='near':
            for px,py,pz in circle_points((x,yy,z),'y',r+.028,18):b.lump(n+'_rivet',(px,py,pz),(.015,.015,.015),stainless)
    if b.lod!='far':
        for i in range(12):
            ang=i*math.tau/12;px=x+(r+.002)*math.cos(ang);pz=z+(r+.002)*math.sin(ang)
            b.beam(n+'_panel_seam',(px,y0+.06,pz),(px,y1-.05,pz),.013,stainless)


def cap(b,n,x,z,r,y0,y1,m=blue):
    count=lod_pick(b,48,32,20);verts=[]
    for y,rad in ((y0,r),(y0+(y1-y0)*.65,r*.8),(y1,r*.38)):
        verts.extend((x+rad*math.cos(i*math.tau/count),y,z+rad*math.sin(i*math.tau/count)) for i in range(count))
    faces=[(j*count+i,j*count+(i+1)%count,(j+1)*count+(i+1)%count,(j+1)*count+i) for j in range(2) for i in range(count)]
    faces.append(tuple(2*count+i for i in range(count)))
    surface(b,n,verts,faces,m,True)


def fan(b,n,x,y,z,r=.38,group=None):
    """Centrifugal blower casing, west-facing screened intake, east outlet."""
    b.cyl(n+'_Volute',(x,y,z),r,.50,CLAD,axis='x',n=lod_pick(b,32,20,12))
    b.cyl(n+'_IntakeCollar',(x-.29,y,z),r*.72,.10,stainless,axis='x')
    # Mesh intake is vertical YZ. Batched horizontal/vertical bars.
    bars=[];ct=lod_pick(b,9,6,4)
    for i in range(-ct,ct+1):
        h=r*.64*i/ct;half=math.sqrt(max(0,(r*.66)**2-h*h))
        bars.append(((x-.35,y+h,z),(.012,.016,half*2)))
        bars.append(((x-.35,y,z+h),(.012,half*2,.016)))
    batch_boxes(b,n+'_IntakeScreen',bars,BLACK)
    box(b,n+'_Discharge',(x+.15,y+r*.60,z),(.42,r*.72,r*.75),CLAD)
    b.cyl(n+'_Motor',(x+.48,y,z),r*.45,.42,cabinet_grey,axis='x')
    for xx in (x-.15,x+.48):
        box(b,n+'_Feet',(xx,y-r-.08,z),(.28,.16,.65),iron)
    for dz in (-r*.60,r*.60):b.beam(n+'_Skid',(x-.35,y-r-.17,z+dz),(x+.73,y-r-.17,z+dz),.07,iron)
    def rotor():
        b.cyl(n+'_Rotor',(x,y,z),r*.22,.80,stainless,axis='x')
        for i in range(6):
            t=i*math.tau/6
            b.beam(n+'_ImpellerBlade',(x-.20,y,z),(x-.20,y+r*.58*math.cos(t),z+r*.58*math.sin(t)),.045,stainless)
    if group:moving(b,group,(x,y,z),rotor)
    else:rotor()
    base_top=y-r-.205
    if base_top>.01:box(b,n+'_GroundPlinth',(x+.19,base_top/2,z),(1.18,base_top,r*1.45),concrete)
    return (x+.36,y+r*.60,z)


def square_duct(b,n,points,width=.65):
    """Rectangular insulated duct with proper mitred elbows, closed side faces.

    Port throat itself is the shared hollow fitting. All internal walls are
    omitted from export only when marked Internal_; no dangling endpoints.
    """
    pts=[Vector(p) for p in points];verts=[]
    for i,p in enumerate(pts):
        if i==0:t=(pts[1]-p).normalized()
        elif i==len(pts)-1:t=(p-pts[i-1]).normalized()
        else:t=((p-pts[i-1]).normalized()+(pts[i+1]-p).normalized()).normalized()
        u=t.cross(Vector((0,0,1)))
        if u.length<.1:u=t.cross(Vector((0,1,0)))
        u.normalize();v=t.cross(u).normalized()
        # Miter expansion keeps the outer corner joined across axis elbows.
        scale=1.41421356 if 0<i<len(pts)-1 else 1
        verts.extend(tuple(p+u*su*width*.5*scale+v*sv*width*.5) for su,sv in ((-1,-1),(1,-1),(1,1),(-1,1)))
    faces=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(len(pts)-1) for j in range(4)]
    surface(b,n,verts,faces,CLAD,False)


def heat_throat(b,from_point):
    port=next(p for p in SPEC['ports'] if p['transport_class']=='heat')
    back=port_back(port); p=Vector(from_point); q=Vector(back)
    assert abs(p.y-q.y)<1e-6 and abs(p.z-q.z)<1e-6
    count=lod_pick(b,32,24,16);verts=[]
    # True open transition: circular hot downcomer to standard 1.10m square
    # aperture, or a square expansion for the two separate air receivers.
    width={1:.64,2:.68,3:.70,4:.62}[GRADE]
    for endpoint in (0,1):
        for i in range(count):
            t=i*math.tau/count;u=math.cos(t);v=math.sin(t)
            if endpoint==1:scale=.55/max(abs(u),abs(v));c=q
            elif GRADE<3:scale=width/2;c=p
            else:scale=width/2/max(abs(u),abs(v));c=p
            verts.append((c.x,c.y+u*scale,c.z+v*scale))
    faces=[(i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count)]
    surface(b,'Heat_ContinuousTransition',verts,faces,CLAD,False)
    for zz in (-1.42,-.58):column(b,'Heat_OutletFoot',3.50,zz,.12,.55,.08,iron,base=True)


def mast(b,x,z,top,square=False,group=None,source=None,free=False):
    r=.22 if square else .16
    for dx in (-.32,.32):
        for dz in (-.32,.32):column(b,'Mast_BracedPost',x+dx,z+dz,.12,top-.65,.065,BLACK,base=True)
    for y in (1.4,3.2,5.2,7.2,9.2):
        if y>top-.8:break
        for dz in (-.32,.32):b.beam('Mast_Tie',(x-.32,y,z+dz),(x+.32,y,z+dz),.045,BLACK)
        b.beam('Mast_PipeClip',(x,y,z-r),(x,y,z-.32),.055,stainless)
        b.beam('Mast_Diagonal',(x-.32,max(.2,y-1.7),z-.32),(x+.32,y,z-.32),.045,BLACK)
    if square:box(b,'Mast_SquareDuct',(x,(top+.5)/2,z),(.42,top-.5,.42),CLAD)
    else:b.cyl('Mast_InnerPipe',(x,(top+.5)/2,z),r,top-.5,CLAD)
    def roof():
        cap(b,'Mast_WeatherHood',x,z,.31,top-.17,top,stainless)
        if not free:b.cyl('Mast_NormalClosedSeat',(x,top-.25,z),r*.95,.06,stainless)
    if group:moving(b,group,(x,top-.25,z),roof)
    else:roof()
    for dx in (-.19,.19):b.beam('Mast_HoodStand',(x+dx,top-.37,z),(x+dx,top-.15,z),.025,stainless)
    if source:pipe(b,'Mast_ConnectedService',[source,(x,source[1],source[2]),(x,source[1],z)],.09,stainless)


def cabinet(b,x,z,height=1.75):
    box(b,'Control_Pad',(x,.16,z),(1.05,.32,.66),concrete)
    box(b,'Control_Cabinet',(x,.32+height/2,z),(.94,height,.56),cabinet_grey)
    for dx in (-.23,.23):
        panel(b,'Control_Door',x+dx-.22,x+dx+.22,.40,.32+height-.05,z+.30,cabinet_grey)
        box(b,'Control_Handle',(x+dx+.14,1.27,z+.35),(.035,.18,.035),BLACK)
    for i in range(4):box(b,'Control_Vent',(x-.25,.65+i*.10,z+.33),(.27,.022,.024),BLACK)
    return (x,.45,z)


def service_cooler(b,n,x,z,y=.55):
    box(b,n+'_Pad',(x,.12,z),(1.18,.24,.78),concrete)
    box(b,n+'_Case',(x,y+.32,z),(.85,1.05,.45),CLAD)
    for xx in (x-.30,x+.30):box(b,n+'_CaseFeet',(xx,(.24+y-.205)/2,z),(.12,y-.445,.35),iron)
    lattice(b,n+'_Radiator',x-.37,x+.37,y-.13,y+.77,z+.24)
    b.cyl(n+'_Pump',(x+.56,.45,z),.13,.35,stainless,axis='z')
    box(b,n+'_PumpFoot',(x+.56,.28,z),(.24,.08,.30),iron)
    b.cyl(n+'_Expansion',(x+.52,1.15,z),.16,.65,CLAD)
    for dz in (-.10,.10):column(b,n+'_ExpansionLeg',x+.52,z+dz,.24,.84,.025,stainless,base=False)
    pipe(b,n+'_ReturnToPump',[(x+.52,.83,z),(x+.52,.45,z),(x+.56,.45,z)],.027,stainless)
    pipe(b,n+'_PumpToCooler',[(x+.56,.45,z),(x+.56,.45,z-.35),(x,.45,z-.35),(x,.60,z-.35),(x,.60,z-.20)],.027,stainless)
    pipe(b,n+'_CoolerOutletNozzle',[(x-.25,1.1,z-.18),(x-.25,1.1,z-.32)],.045,stainless)
    return (x-.25,1.1,z-.32),(x+.52,1.35,z)


def g1(b):
    box(b,'Rock_ConcretePad',(-.6,.12,0),(4.05,.24,4.05),concrete)
    box(b,'Rock_BrickPlenum',(-.6,.62,0),(3.55,.76,3.55),brick)
    for x in (-2.3,1.1):
        for z in (-1.7,1.7):column(b,'Rock_Buckstay',x,z,.18,1.05,.10,iron)
    cylinder_skin(b,'Hero_Store',-.6,0,1.8,1.0,3.98)
    cap(b,'Hero_Store_RedHead',-.6,0,1.8,3.98,4.4)
    hatch(b,'Rock_Inspection',-.6,3.55,1.79,.8,.85)
    # Six serviceable sealed resistance thimbles. Real nozzles and supported cable tray.
    for i in range(6):
        xx=-1.35+(i%3)*.75;zz=-.55+(i//3)*.9
        flange(b,'Heater_SealedNozzle%d'%i,(xx,4.34,zz),'y',.17,.10,6,stainless)
        b.cyl('Heater_ThimbleHead%d'%i,(xx,4.57,zz),.11,.36,stainless)
        box(b,'Heater_Terminal%d'%i,(xx,4.78,zz),(.24,.12,.20),BLACK)
        tz=zz+(-.20 if i<3 else .20); edge=-1.05 if i<3 else .85
        box(b,'Heater_ReachableJunction%d'%i,(xx+.30,5.55,tz),(.20,.18,.16),BLACK)
        b.beam('Heater_JunctionPost%d'%i,(xx+.30,4.60,tz),(xx+.30,5.55,tz),.035,BLACK)
        b.beam('Heater_JunctionBracket%d'%i,(xx+.30,4.60,edge),(xx+.30,4.60,tz),.055,BLACK)
        pipe(b,'Heater_DetachableLead%d'%i,[(xx,4.80,zz),(xx,4.95,zz),(xx+.30,4.95,zz),(xx+.30,5.55,zz),(xx+.30,5.55,tz)],.015,cable_black)
        pipe(b,'Accent_Cables_Thimble',[(xx,4.80,zz),(xx,4.45,zz),(xx,4.45,-1.20),(-2.32,4.45,-1.20),(-2.32,.5,-1.20),(-2.65,.5,-1.9)],.018,cable_black)
    column(b,'Davit_Post',-1.55,-.8,1.05,6.45,.13,BLACK)
    b.beam('Davit_Boom',(-1.55,6.4,-.8),(.15,6.65,-.8),.12,BLACK)
    b.beam('Davit_Tie',(-1.55,5.75,-.8),(-.3,6.58,-.8),.06,BLACK)
    pipe(b,'Davit_Chain',[(.10,6.62,-.8),(.10,5.55,-.8)],.014,BLACK)
    annulus(b,'Davit_Hook',(.10,5.51,-.8),'z',.065,.087,.035,BLACK,n=12)
    outlet=fan(b,'Blower',-3.15,.84,-.50,.42,'Blower')
    pipe(b,'Blower_ColdPlenum',[outlet,(-2.38,1.09,-.5),(-2.38,.62,-.5),(-2.15,.62,-.5)],.22,CLAD)
    pipe(b,'Cold_Bypass',[(-2.52,1.09,-.5),(-2.52,1.09,-2.10),(1.9,1.09,-2.10),(1.9,3.8,-2.10),(1.9,3.8,-1)],.16,CLAD)
    pipe(b,'Hot_TopToMix',[(.95,3.8,0),(1.9,3.8,0),(1.9,3.8,-1)],.30,CLAD)
    pipe(b,'Hot_MixDowncomer',[(1.9,3.8,-1),(2.55,3.8,-1),(2.55,1.05,-1),(3.05,1.05,-1)],.32,CLAD,hollow=True)
    for yy in (1.4,2.35,3.25):annulus(b,'Downcomer_Band',(2.55,yy,-1),'y',.318,.345,.06,stainless)
    box(b,'Mixing_ValveBody',(1.9,3.8,-1),(.5,.6,.6),iron)
    pipe(b,'Mixing_ReachableStem',[(1.9,3.8,-.65),(1.9,3.8,1.9)],.035,stainless)
    moving(b,'ThroatDamper',(1.9,3.8,1.9),lambda:handwheel(b,'Mixing_Handwheel',(1.9,3.8,1.9),'z',.18,BLACK))
    heat_throat(b,(3.05,1.05,-1))
    mast(b,2.25,-2.8,7.2,group='ReliefCowl',source=(1.9,3.8,-1))
    cabinet(b,-2.85,-2.0,1.45)
    access(b,[2.35,4.6],1.90,1.60)
    # Middle-floor spur reaches shell hatch, upper-floor spur approaches all thimbles.
    grate(b,'Middle_HatchApproach',-.8,1.35,1.80,2.55,2.35)
    grate(b,'Middle_ActuatorSpur',1.35,2.2,1.60,2.85,2.35)
    rail(b,'MiddleActuatorOuter',(2.2,1.60),(2.2,2.85),2.35)
    rail(b,'MiddleActuatorSouth',(1.35,2.85),(2.2,2.85),2.35)
    grate(b,'Top_MaintenanceSouth',-2.65,1.60,.75,1.90,4.6)
    grate(b,'Top_MaintenanceWest',-2.65,-1.65,-1.95,.75,4.6)
    grate(b,'Top_MaintenanceNorth',-1.65,.65,-1.95,-.95,4.6)
    for xx,zz in ((-2.65,-1.95),(-2.65,1.90),(.65,-1.95)):
        column(b,'Top_IndependentSupport',xx,zz,.12,4.6,.075,BLACK)
    rail(b,'TopWest',(-2.65,-1.95),(-2.65,1.90),4.6)
    rail(b,'TopSouthExposed',(-2.65,1.90),(-.38,1.90),4.6)
    rail(b,'TopNorth',(-2.65,-1.95),(.65,-1.95),4.6)
    rail(b,'TopNorthEast',(.65,-1.95),(.65,-.95),4.6)
    rail(b,'TopEast',(1.60,.75),(1.60,1.9),4.6)
    box(b,'Dials_Board',(-2.55,1.45,1.60),(.75,.32,.10),BLACK)
    column(b,'Dials_Stand',-2.55,1.55,.12,1.48,.055,BLACK)
    for i in range(3):
        x=-2.82+i*.27;gauge(b,'Accent_Dials',(x,1.47,1.70),'z',.105,m=brass)
        pipe(b,'Dials_SensingLead',[(x,1.45,1.54),(x,.5,1.54),(-1.9,.5,1.54),(-1.9,1.2+i*.15,1.54)],.012,copper)


def g2(b):
    box(b,'Checker_Base',(-.5,.30,-.25),(4.05,.60,4.05),concrete)
    box(b,'Checker_ColdPlenum',(-.5,.85,-.25),(3.8,.50,3.8),CLAD)
    box(b,'Hero_Store',(-.5,3.30,-.25),(3.8,4.4,3.8),CLAD,bevel=.025)
    # Coherent top third paint, shadow seams and external load-bearing buckstays.
    for z in (-2.17,1.67):
        for i in range(4):
            x=-2.4+i*.95
            panel(b,'Checker_LowerPanel',x+.025,x+.925,1.14,3.75,z)
            panel(b,'Checker_UpperPowerPanel',x+.025,x+.925,3.78,5.48,z,blue)
    for x in (-2.42,1.42):box(b,'Checker_SidePower',(x,4.63,-.25),(.045,1.7,3.8),blue)
    for x in (-2.45,1.45):
        for z in (-2.2,1.7):
            i_beam(b,'Checker_Buckstay',(x,.6,z),(x,6.2,z),.15,.13,iron)
            box(b,'Checker_SlidingSeat',(x,.64,z),(.35,.12,.35),stainless)
    for y in (1.15,3.72,5.5):
        for z in (-2.20,1.70):b.beam('Checker_TieRod',(-2.45,y,z),(1.45,y,z),.06,stainless)
    for z in (-2.23,1.73):b.beam('Checker_Diagonal',(-2.40,1.2,z),(1.40,3.65,z),.075,iron)
    box(b,'Hot_Plenum',(-.5,5.8,-.25),(3.8,.60,3.8),CLAD)
    for x in (-2.15,-.7,.75):
        for z in (-1.95,1.45):bolt(b,'Plenum_Fastener',(x,6.13,z))
    for i,z in enumerate((-.9,.75)):
        out=fan(b,'ColdFan%d'%i,-3.08,.75,z,.36,group='FanSet' if i==0 else None)
        if i==1:
            # Same articulated bank group, preserving individual rotor geometry.
            for ob in b.col.objects:
                if ob.name.startswith('ColdFan1_Rotor') or ob.name.startswith('ColdFan1_ImpellerBlade'):ob['assembly']='FanSet'
        pipe(b,'Cold_SeparateBranch%d'%i,[out,(-2.25,.97,z),(-2.25,.85,z)],.19,CLAD)
    pipe(b,'Cold_Bypass',[(-2.62,.97,-.9),(-2.62,.97,-2.50),(2.4,.97,-2.50),(2.45,5.35,-2.50),(2.45,5.35,-1.30)],.14,CLAD)
    pipe(b,'Hot_Outlet',[(1.4,5.8,-1),(2.45,5.8,-1),(2.45,5.35,-1)],.32,CLAD)
    box(b,'Mixing_Valve',(2.45,5.35,-1),(.68,.65,.68),CLAD)
    pipe(b,'Hot_Downcomer',[(2.45,5.35,-1),(2.80,5.35,-1),(2.80,1.05,-1),(3.1,1.05,-1)],.34,CLAD,hollow=True)
    for y in (1.4,2.4,3.4,4.5):annulus(b,'Hot_LaggingStrap',(2.8,y,-1),'y',.34,.365,.06,stainless)
    heat_throat(b,(3.1,1.05,-1))
    mast(b,-2.85,-2.9,8.4,True,'ReliefCap',source=(-.8,5.85,-2.15))
    cabinet(b,-3.1,-2.10,1.7)
    pipe(b,'Accent_Cables_Bus',[(-3.1,1.5,-1.78),(-2.65,1.5,-1.78),(-2.65,4.8,-1.78),(-2.35,4.8,-1.78)],.075,cable_black)
    stack_light(b,'Accent_Status',(-3.1,2.02,-2.10))
    supply,ret=service_cooler(b,'ValveCooling',2.8,1.25)
    pipe(b,'ValveCooling_Supply',[supply,(2.55,1.1,.4),(2.55,5.25,.4),(2.55,5.25,-.70)],.032,stainless)
    pipe(b,'ValveCooling_Return',[(2.7,5.3,-.70),(2.7,5.3,.2),(2.7,1.35,.2),(3.32,1.35,.2),ret],.032,stainless)
    access(b,[3.1,6.2],1.82,1.5)
    grate(b,'Middle_DoorApproach',-.38,1.35,1.75,2.55,3.1)
    hatch(b,'Checker_Rebuild',.35,3.80,1.69,.84,1.30)
    grate(b,'Top_ActuatorSpur',1.50,3.45,.65,3.05,6.2)
    rail(b,'ActuatorEast',(3.45,.65),(3.45,3.05),6.2)
    rail(b,'ActuatorNorth',(1.5,.65),(3.45,.65),6.2)
    rail(b,'ActuatorSouth',(1.5,3.05),(3.45,3.05),6.2)
    b.cyl('Valve_VerticalActuatorShaft',(2.45,6.51,-1),.035,1.72,stainless)
    b.cyl('Valve_HorizontalActuatorShaft',(2.45,7.4,-.075),.035,1.85,stainless,axis='z')
    box(b,'Valve_RightAngleGearbox',(2.45,7.4,-1),(.24,.24,.24),CLAD)
    for yy in (5.9,7.1):b.cyl('Valve_StemBearing',(2.45,yy,-1),.07,.12,stainless)
    column(b,'Valve_ActuatorSupport',2.72,.55,6.2,7.4,.06,BLACK,base=False)
    b.beam('Valve_ActuatorBearingBracket',(2.72,7.4,.55),(2.45,7.4,.55),.055,BLACK)
    b.cyl('Valve_HorizontalBearing',(2.45,7.4,.55),.07,.10,stainless,axis='z')
    moving(b,'BlendingValve',(2.45,7.4,.85),lambda:handwheel(b,'Blending_ReachableHandwheel',(2.45,7.4,.85),'z',.22,BLACK))


def pump_roof(b,n,x,z,group):
    flange(b,n+'_RoofSeal',(x,6.64,z),'y',.28,.10,8,stainless)
    for dx in (-.25,.25):
        for dz in (-.22,.22):column(b,n+'_Stool',x+dx,z+dz,6.65,7.05,.045,stainless,base=False)
    box(b,n+'_StoolHead',(x,7.06,z),(.62,.10,.55),stainless)
    b.cyl(n+'_Motor',(x,7.40,z),.23,.60,cabinet_grey)
    b.cyl(n+'_MotorTop',(x,7.74,z),.25,.08,CLAD)
    if b.lod!='far':
        for a in range(12):
            t=a*math.tau/12
            b.beam(n+'_CoolingFin',(x+.235*math.cos(t),7.16,z+.235*math.sin(t)),(x+.235*math.cos(t),7.64,z+.235*math.sin(t)),.018,stainless)
    moving(b,group,(x,7.0,z),lambda:b.cyl(n+'_PumpShaft',(x,6.95,z),.065,.80,stainless))
    flange(b,n+'_Discharge',(x,6.99,z-.30),'z',.17,.08,6,stainless)
    box(b,n+'_WorkFace',(x,7.80,z+.30),(.30,.18,.14),cabinet_grey)
    handwheel(b,n+'_ServiceHandle',(x,7.80,z+.40),'z',.10,BLACK)
    # Heater terminals are separate from pump inlet/outlet.
    for dx in (-.60,.60):
        flange(b,n+'_HeaterNozzle',(x+dx,6.55,z),'y',.115,.07,6,stainless)
        box(b,n+'_Terminal',(x+dx,6.73,z),(.18,.25,.18),BLACK)
        pipe(b,'Accent_Cables_'+n,[(x+dx,6.75,z),(x+dx,6.9,z),(x+dx,6.9,z-.70),(x+dx,1.0,z-.70)],.025,cable_black)


def roof_ring(b,n,x,z,r):
    """Roof workstation carried by independent posts, not domed tank heads."""
    annulus(b,n+'_GratedRing',(x,6.77,z),'y',.42,r,.06,BLACK,n=lod_pick(b,48,32,20))
    for dx in (-r,r):
        column(b,n+'_IndependentPost',x+dx,z,.15,6.8,.065,BLACK)
    # South walkway spur clears domed head and arrives at pump work ring.
    grate(b,n+'_Approach',x-.55,x+.55,z+.50,1.0,6.8)
    for side in (-1,1):rail(b,n+'_ApproachRail',(x+side*.55,z+.50),(x+side*.55,-.12),6.8)
    # Rounded north guard leaves the southern work approach open.
    nseg=lod_pick(b,12,8,6)
    pts=[(x+r*math.cos(math.pi*i/nseg),z-r*math.sin(math.pi*i/nseg)) for i in range(nseg+1)]
    for p,q in zip(pts,pts[1:]):rail(b,n+'_NorthGuard',p,q,6.8)


def g3(b):
    box(b,'Bund_Floor',(-.30,.12,-1.65),(5.75,.24,3.2),concrete)
    for z in (-3.25,-.25):box(b,'Bund_Kerb',(-.30,.52,z),(5.75,.80,.18),concrete)
    for x in (-3.15,2.55):box(b,'Bund_Kerb',(x,.52,-1.75),(.18,.80,3.1),concrete)
    box(b,'Bund_ClosedDump',(-.25,.265,-2.85),(.55,.06,.42),iron)
    b.beam('Bund_DumpHandle',(-.40,.33,-2.85),(-.10,.33,-2.85),.035,BLACK)
    for x,r,n in ((-1.7,1.1,'Hot'),(1.0,1.0,'Cold')):
        b.cyl(n+'_InsulatedFoot',(x,.62,-1.5),r+.06,.76,refractory,n=32)
        cylinder_skin(b,'Hero_Store_'+n,x,-1.5,r,1.0,6.26,red0=4.60 if n=='Hot' else 5.0)
        cap(b,'Hero_Store_'+n+'_Head',x,-1.5,r,6.26,6.60,blue)
        pump_roof(b,n,x,-1.5,'HotSaltPump' if n=='Hot' else 'ColdSaltPump')
        roof_ring(b,n,x,-1.5,r)
        # Separate level bridle with two actual tank connections.
        xx=x+r+.10
        pipe(b,n+'_LevelLower',[(x+r-.02,1.50,-1.5),(xx,1.5,-1.5),(xx,1.8,-1.5)],.035,stainless)
        pipe(b,n+'_LevelUpper',[(x+r-.02,5.90,-1.5),(xx,5.90,-1.5),(xx,5.6,-1.5)],.035,stainless)
        b.cyl(n+'_LevelBridle',(xx,3.7,-1.5),.06,3.8,CLAD)
        def level():box(b,n+'_LevelPointer',(xx,4.2,-1.41),(.08,.12,.035),beacon_amber)
        moving(b,'LevelIndicators',(-.2,3.7,-1.5),level)
    # Salt heater lies south-centre; the exchanger is a separate east machine.
    b.cyl('ChargeHeater_Casing',(-.4,1.38,1.25),.40,2.3,CLAD,axis='x',n=lod_pick(b,36,24,16))
    for x in (-1.48,.68):flange(b,'ChargeHeater_Flange',(x,1.38,1.25),'x',.44,.08,10,stainless)
    for x in (-1.1,.3):
        box(b,'ChargeHeater_Saddle',(x,.67,1.25),(.18,.64,.75),iron)
        box(b,'ChargeHeater_Foot',(x,.1775,1.25),(.50,.355,.90),concrete)
    box(b,'ChargeHeater_Termination',(-.4,1.8,1.25),(.55,.22,.40),BLACK)
    box(b,'HeatExchanger_Pad',(2.5,.16,.35),(1.55,.32,1.85),concrete)
    box(b,'HeatExchanger_Case',(2.5,1.55,.35),(1.30,1.95,1.65),CLAD)
    for xx in (2.0,3.0):
        for zz in (-.25,.95):box(b,'HeatExchanger_Feet',(xx,.4475,zz),(.12,.255,.14),iron)
    for y in (.65,1.55,2.45):
        for z in (-.52,1.22):b.beam('HeatExchanger_Band',(1.80,y,z),(3.20,y,z),.06,stainless)
    for x in (1.85,3.15):b.beam('HeatExchanger_Stiffener',(x,.60,1.22),(x,2.50,1.22),.06,stainless)
    # CHARGE: cold roof pump -> charge heater -> hot tank, distinct from discharge.
    pipe(b,'Salt_ColdPumpToHeater',[(1.0,6.99,-1.80),(1.0,6.99,-3.10),(1.0,1.38,-3.10),(-.4,1.38,-3.10),(-.4,1.38,.90)],.105,CLAD)
    pipe(b,'Salt_HeaterToHot',[(-1.55,1.38,1.25),(-3.02,1.38,1.25),(-3.02,5.55,1.25),(-3.02,5.55,-1.5),(-2.78,5.55,-1.5)],.105,CLAD)
    # DISCHARGE: hot pump -> salt side of exchanger -> cold tank. Never air.
    pipe(b,'Salt_HotPumpToExchanger',[(-1.7,6.99,-1.80),(-1.7,7.10,-2.95),(-2.98,7.10,-2.95),(-2.98,2.85,-2.95),(-2.98,2.85,-.05),(2.50,2.85,-.05),(2.50,2.46,-.05)],.105,CLAD)
    pipe(b,'Salt_ExchangerToCold',[(2.50,1.50,-.46),(2.50,1.50,-.90),(2.50,2.55,-.90),(2.50,2.55,-1.5),(1.98,2.55,-1.5)],.105,CLAD)
    for x,z,y in ((-3.02,1.25,2),(-2.98,-2.95,3),(1,-3.1,2),(.0,-.05,2.85)):
        column(b,'Salt_SlidingGuidePost',x,z,.12,y-.04,.065,BLACK)
        box(b,'Salt_SlidingGuide',(x,y,z),(.32,.08,.25),stainless)
    for x,y,z in ((-3.02,1.38,1.25),(2.50,2.55,-.90)):
        valve(b,'Salt_Isolation',(x,y,z),'y',.09,stem='z',stem_length=.20,wheel_r=.13,m=stainless)
    out=fan(b,'ExchangerAir',1.5,1.10,.35,.32,'ExchangerFan')
    pipe(b,'Air_IntoSeparateExchanger',[out,(1.85,1.29,.35)],.22,CLAD)
    square_duct(b,'Air_ExchangerHotOutlet',[(3.15,1.05,.35),(3.50,1.05,.35),(3.50,1.05,-1)],.70)
    heat_throat(b,(3.50,1.05,-1))
    mast(b,-3.48,-2.65,10.2,free=True,source=(-3.48,6.95,-2.95))
    pipe(b,'Hot_UllageIndependent',[(-1.70,6.56,-1.82),(-1.70,6.95,-1.82),(-1.70,6.95,-2.95),(-3.48,6.95,-2.95)],.055,stainless)
    pipe(b,'Cold_UllageIndependent',[(1.0,6.56,-1.80),(1.0,7.15,-1.80),(1.0,7.15,-3.10),(-3.23,7.15,-3.10),(-3.23,7.15,-2.65),(-3.23,9.95,-2.65)],.055,stainless)
    cap(b,'Cold_UllageWeatherHood',-3.23,-2.65,.10,10.02,10.12,stainless)
    for dx in (-.07,.07):b.beam('Cold_UllageHoodLeg',(-3.23+dx,9.92,-2.65),(-3.23+dx,10.04,-2.65),.015,stainless)
    access(b,[3.4,6.8],.85,1.4)
    grate(b,'Tank_ServiceBridge',-2.82,2.15,-.05,1.05,6.8)
    rail(b,'TankBridgeEast',(2.15,-.05),(2.15,1.05),6.8)
    rail(b,'TankBridgeWest',(-2.82,-.05),(-2.82,1.05),6.8)
    for left,right in ((-2.82,-2.25),(-1.15,.45),(1.55,2.15)):
        rail(b,'TankBridgeNorth',(left,-.05),(right,-.05),6.8)
    for left,right in ((-2.82,-.38),(1.40,2.15)):
        rail(b,'TankBridgeSouth',(left,1.05),(right,1.05),6.8)
    cabinet(b,2.62,3.10,1.65)
    stack_light(b,'Accent_Status',(2.62,1.97,3.10))
    for i in range(5):b.cyl('Accent_Freeze_Lamp',(2.32+i*.14,1.68,3.42),.035,.025,beacon_amber,axis='z')
    pipe(b,'Accent_Cables_HeaterBus',[(2.62,.40,3.10),(2.62,.40,2.0),(-.40,.40,2.0),(-.40,1.8,2.0),(-.40,1.8,1.40)],.060,cable_black)
    pipe(b,'Accent_Cables_FreezeTrace',[(-3.02,1.38,1.36),(-3.02,5.55,1.36),(-3.02,5.55,-1.38)],.018,cable_black)


def tiled_cube(b):
    """Discrete ceramic tiles over dark joints; never a painted grid texture."""
    x=-.5;y0=1.8;y1=5.2;half=1.6
    rounded(b,'Hero_Store',x,0,[(y0,3.12,3.12,.10),(4.92,3.12,3.12,.14),(y1,2.86,2.86,.22)],BLACK)
    box(b,'Hero_Store_Base',(x,y0+.025,0),(3.12,.05,3.12),BLACK)
    topring=ring_points(2.92,2.92,.24,lod_pick(b,5,3,1))
    surface(b,'Hero_Store_Top',[(x,y1,0)]+[(x+px,y1,pz) for px,pz in topring],[(0,j+1,(j+1)%len(topring)+1) for j in range(len(topring))],CLAD,False)
    rounded(b,'Store_PowerCrown',x,0,[(4.35,3.2,3.2,.14),(4.92,3.2,3.2,.18),(5.20,2.92,2.92,.24)],blue)
    # Wall tile batch uses 20–30 cm nominal sizes, fitted borders and unbroken joints.
    n=12 if b.lod!='far' else 8; rows=10 if b.lod!='far' else 7
    step=2.92/n;dy=(4.35-y0)/rows;items=[]
    for sign in (-1,1):
        for i in range(n):
            xx=x-1.46+(i+.5)*step;zz=-1.46+(i+.5)*step
            for j in range(rows):
                yy=y0+(j+.5)*dy
                # Leave the full inspection opening and its bolted flange uncovered.
                if not (sign==1 and abs(xx+.50)<.60 and 2.90<yy<4.10):
                    items.append(((xx,yy,sign*1.5725),(step-.012,dy-.012,.055)))
                items.append(((x+sign*1.5725,yy,zz),(.055,dy-.012,step-.012)))
    batch_boxes(b,'Ceramic_IndividualWallTiles',items,CERAMIC)
    # Narrow fitted quarter-corner pieces bridge the two flat tile grids.
    segments=lod_pick(b,4,3,2)
    for sx in (-1,1):
        for sz in (-1,1):
            cx=x+sx*1.46;cz=sz*1.46
            for j in range(rows):
                lo=y0+j*dy+.006;hi=y0+(j+1)*dy-.006;vs=[]
                for yy in (lo,hi):
                    for k in range(segments+1):
                        t=(k/segments)*math.pi/2
                        vs.append((cx+sx*.140*math.cos(t),yy,cz+sz*.140*math.sin(t)))
                fs=[(k,k+1,segments+2+k,segments+1+k) for k in range(segments)]
                surface(b,'Ceramic_ShapedCornerTile',vs,fs,CERAMIC,True)


def g4(b):
    for x in (-1.95,.95):
        for z in (-1.45,1.45):
            box(b,'Frame_Foundation',(x,.13,z),(.62,.26,.62),concrete)
            i_beam(b,'Frame_LoadPost',(x,.26,z),(x,1.78,z),.18,.18,iron)
    for z in (-1.45,1.45):
        i_beam(b,'Frame_CrossHead',(-2.08,1.7,z),(1.08,1.7,z),.22,.18,iron)
        b.beam('Frame_Diagonal',(-1.95,.35,z),(.95,1.62,z),.10,iron)
    for x in (-1.95,.95):b.beam('Frame_SideBrace',(x,.35,-1.45),(x,1.62,1.45),.10,iron)
    tiled_cube(b)
    hatch(b,'ProtectedSight',-.50,3.42,1.65,1.02,1.04,'SightPortCover')
    # Physically separate, editable sealed internals are omitted from runtime:
    # graphite in argon, evacuated outer annulus, shutter and air receiver tubes.
    box(b,'Internal_GraphiteCore',(-.65,3.48,0),(2.0,2.25,2.1),dark)
    box(b,'Internal_ArgonPressureBoundary',(-.50,3.48,0),(2.65,2.80,2.65),iron)
    box(b,'Internal_EvacuatedAnnulus',(-.50,3.48,0),(2.95,3.05,2.95),refractory)
    box(b,'Receiver_GasTightHousing',(1.68,3.6,-.65),(1.16,1.25,1.55),CLAD,bevel=.04)
    for yy in (3.02,4.18):
        for zz in (-1.35,.05):b.beam('Receiver_Flange',(1.13,yy,zz),(2.27,yy,zz),.065,stainless)
    for j in range(5):
        pipe(b,'Internal_ReceiverTube%d'%j,[(1.30,3.2+j*.18,-1.2),(1.30,3.2+j*.18,-.2),(1.90,3.2+j*.18,-.2),(1.90,3.2+j*.18,-1.2)],.06,stainless)
    blade=box(b,'Internal_RefractoryShutterBlade',(1.12,3.60,-.65),(.07,1.05,1.28),refractory)
    blade['assembly']='RadiantShutter'
    box(b,'Internal_SealedArgonReceiverNeck',(.98,3.60,-.65),(.50,1.25,1.55),iron)
    pipe(b,'Internal_ReceiverInletManifold',[(1.30,3.14,-1.20),(1.30,4.04,-1.20)],.085,stainless)
    pipe(b,'Internal_ReceiverOutletManifold',[(1.90,3.14,-1.20),(1.90,4.04,-1.20)],.085,stainless)
    pipe(b,'Internal_ReceiverInletFeed',[(1.68,3.60,-1.42),(1.68,3.60,-1.20),(1.30,3.60,-1.20)],.085,stainless)
    pipe(b,'Internal_ReceiverOutletFeed',[(1.90,4.04,-1.20),(1.90,4.04,-.65),(2.12,4.04,-.65),(2.12,3.60,-.65),(2.25,3.60,-.65)],.085,stainless)
    # Sealed small receiver header expands into the external square air duct.
    # The square end shares the duct walls at X2.42; no annular leak/gap.
    count=lod_pick(b,32,24,16);vertices=[]
    for end in (0,1):
        for i in range(count):
            t=i*math.tau/count;u=math.cos(t);v=math.sin(t)
            scale=.085 if end==0 else .31/max(abs(u),abs(v))
            vertices.append((2.25 if end==0 else 2.42,3.6+u*scale,-.65+v*scale))
    surface(b,'Internal_ReceiverOutletFeed_Transition',vertices,[(i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count)],stainless,False)
    # External sealed actuator rod is the articulated visible mechanism.
    box(b,'Shutter_Feedthrough',(1.70,3.6,.18),(.24,.24,.20),stainless)
    moving(b,'RadiantShutter',(1.70,3.6,.30),lambda:b.cyl('Shutter_SealedActuatorRod',(1.70,3.6,.37),.045,.25,stainless,axis='z'))
    handwheel(b,'Shutter_ReachableHandwheel',(1.70,3.6,.55),'z',.18,BLACK)
    out=fan(b,'ReceiverAir',2.62,.88,-2.70,.38,'DischargeBlower')
    pipe(b,'Air_ReceiverSupply',[out,(3.20,1.11,-2.70),(3.20,3.60,-2.70),(1.68,3.60,-2.70),(1.68,3.60,-1.42)],.22,CLAD)
    square_duct(b,'Air_ReceiverDischarge',[(2.25,3.6,-.65),(3.10,3.6,-.65),(3.10,1.05,-.65),(3.10,1.05,-1)],.62)
    heat_throat(b,(3.10,1.05,-1))
    for yy in (1.5,2.6):
        box(b,'Air_DowncomerBracket',(3.10,yy,-1.05),(.75,.07,.12),BLACK)
        b.beam('Air_DowncomerSupport',(3.10,.2,-1.05),(3.10,3.3,-1.05),.075,BLACK)
    # Argon-only north supply; regulated small receiver has a real base and cap.
    argon=next(p for p in SPEC['ports'] if p['transport_class']!='heat')
    back=port_back(argon)
    pipe(b,'Argon_Inlet',[back,(-1,1.05,-3.30),(-1,1.32,-3.30),(-1.75,1.32,-3.30)],.045,stainless)
    b.cyl('Argon_Receiver',(-1.75,1.22,-3.30),.24,1.65,CLAD)
    for dx in (-.18,.18):column(b,'Argon_ReceiverFoot',-1.75+dx,-3.30,.12,.43,.05,stainless)
    cap(b,'Argon_ReceiverHead',-1.75,-3.30,.24,2.02,2.12,CLAD)
    valve(b,'Argon_Regulator',(-1,1.32,-3.30),'x',.065,stem='y',wheel_r=.11,m=stainless)
    b.beam('Accent_Isolator_OrangeHandle',(-1,1.62,-3.30),(-.70,1.62,-3.30),.045,robot_orange)
    gauge(b,'Argon_ReachableGauge',(-1,1.50,-3.45),'-z',.08,m=stainless)
    pipe(b,'Argon_RegulatedCoreFeed',[(-1.75,1.90,-3.30),(-2.35,1.90,-3.30),(-2.35,3.50,-3.30),(-2.35,3.50,-1.85),(-1.75,3.50,-1.85),(-1.75,3.50,-1.25)],.040,stainless)
    # Independent vacuum/cold trap skid (not argon feed and not process air).
    box(b,'Vacuum_Pad',(-3.05,.12,-1.30),(1.05,.24,1.60),concrete)
    b.cyl('Vacuum_Pump',(-3.05,.55,-1.15),.18,.65,CLAD,axis='z')
    box(b,'Vacuum_PumpFeet',(-3.05,.30,-1.15),(.45,.18,.60),iron)
    moving(b,'VacuumSet',(-3.05,.55,-1.15),lambda:b.cyl('Vacuum_Rotor',(-3.05,.55,-1.15),.055,.75,stainless,axis='z'))
    b.cyl('Vacuum_ColdTrap',(-3.05,1.14,-1.75),.19,.80,CLAD)
    for dx in (-.12,.12):column(b,'Vacuum_TrapLeg',-3.05+dx,-1.75,.24,.76,.035,stainless,base=False)
    pipe(b,'Vacuum_TrapToPump',[(-3.05,.75,-1.75),(-3.05,.55,-1.75),(-3.05,.55,-1.46)],.04,stainless)
    pipe(b,'Vacuum_AnnulusOnly',[(-3.05,1.52,-1.75),(-3.05,2.35,-1.75),(-2.5,2.35,-1.75),(-2.5,2.35,-.65),(-1.90,2.35,-.65)],.055,stainless)
    # A separate closed cooling circuit, reachable on the west face.
    supply,ret=service_cooler(b,'ServiceCooling',-3.02,.65)
    pipe(b,'Coolant_Supply',[supply,(-3.27,1.10,-2.25),(2.0,1.10,-2.25),(2.0,3.30,-2.25),(2.0,3.30,-1.39)],.032,stainless)
    pipe(b,'Coolant_Return',[(2.1,3.35,-1.39),(2.1,3.35,-2.05),(-2.8,3.35,-2.05),(-2.8,1.35,-2.05),(-2.8,1.35,.65),ret],.032,stainless)
    pipe(b,'Coolant_ActuatorFeed',[(2,3.30,-1.39),(2.4,3.30,-1.39),(2.4,3.30,.32),(1.8,3.30,.32),(1.8,3.5,.23)],.022,stainless)
    pipe(b,'Coolant_ActuatorReturn',[(1.78,3.60,.23),(1.78,3.20,.23),(2.5,3.20,.23),(2.5,3.20,-1.39),(2.1,3.20,-1.39),(2.1,3.35,-1.39)],.022,stainless)
    pipe(b,'Coolant_FlowBypass',[(-2.8,1.35,.35),(-2.8,1.35,1.02),(-2.8,.80,1.02),(-2.50,.80,1.02),(-2.50,.80,.65),(-2.50,.84,.65)],.025,stainless)
    b.cyl('Accent_Flow_Glass',(-2.8,1.08,1.02),.042,.40,glass)
    b.cyl('Accent_Flow_Indicator',(-2.8,1.02,1.02),.023,.15,led_teal)
    # Mast has distinct closed relief and regulated purge terminations.
    mast(b,-3.1,-2.75,11.4,source=(-1.75,4.8,-1.85))
    pipe(b,'Argon_ReliefNormalNozzle',[(-1.75,4.8,-1.25),(-1.75,4.8,-1.85)],.09,stainless)
    pipe(b,'Argon_PurgeToMast',[(-1.45,4.8,-1.25),(-1.45,4.8,-2.35),(-2.75,4.8,-2.35),(-2.75,10.55,-2.35)],.045,stainless)
    b.cyl('Argon_PurgeSilencer',(-2.75,10.72,-2.35),.10,.34,stainless)
    b.cyl('Accent_Teal_MastStatus',(-3.10,10.9,-2.75),.18,.16,led_teal)
    cabinet(b,2.55,2.85,1.70)
    stack_light(b,'Accent_Status',(2.55,2.02,2.85))
    box(b,'Accent_Teal_LocalIndicator',(2.21,1.55,3.17),(.035,.42,.02),led_teal)
    pipe(b,'Charge_InboardBus',[(2.55,.45,2.85),(2.55,.45,1.5),(.55,.45,1.5),(.55,1.8,1.5)],.085,cable_black)
    for yy in (.55,.95,1.35):box(b,'Accent_BusGuard_Yellow',(.55,yy,1.5),(.26,.12,.26),safety_yellow)
    pipe(b,'Charge_CabinetBranch',[(2.10,1.40,2.85),(1.80,1.40,2.85),(1.80,.45,2.85),(2.55,.45,2.85)],.065,cable_black)
    for xx in (1.63,1.97):
        for zz in (2.60,3.10):
            b.beam('Accent_BusGuard_Post',(xx,.12,zz),(xx,1.60,zz),.065,safety_yellow)
            box(b,'BusGuard_GroundPad',(xx,.06,zz),(.18,.12,.18),concrete)
        for yy in (.62,1.58):b.beam('Accent_BusGuard_Rail',(xx,yy,2.60),(xx,yy,3.10),.065,safety_yellow)
    access(b,[2.2],1.80,1.35)
    grate(b,'Actuator_ServiceSpur',1.35,2.32,.68,3.05,2.2)
    rail(b,'ActuatorOuter',(2.32,.68),(2.32,3.05),2.2)
    rail(b,'ActuatorNorth',(1.35,.68),(2.32,.68),2.2)
    rail(b,'ActuatorSouth',(1.35,3.05),(2.32,3.05),2.2)


def build(b):
    {1:g1,2:g2,3:g3,4:g4}[GRADE](b)
    if GRADE==4:
        for ob in b.col.objects:
            if ob.type=='MESH':
                for slot in ob.material_slots:
                    if slot.material==cabinet_grey:slot.material=CLAD
    finish(b)


export_candidate(build,port_markers())
