"""Process Chamber ladder G2-G4 candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.

G2 tilting basic open-hearth furnace (TL3), G3 top-blown oxygen converter (TL4), G4 sealed AOD-VCR converter (TL5).
All three keep the installed Process Chamber contract: 5x5 tiles, iron N[0,0] 0.8, heat W[0,2] 1.05 (square
refractory throat), carbon N[2,0] 1.2, air E[4,2] 1.05, molten S[2,4] 0.8. Design notes live in
.asset-image/batches/modules-1/process_chamber_gN/design.md.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

def near(b): return b.lod=='near'
def far(b): return b.lod=='far'

# ---------------------------------------------------------------- local geometry helpers
BOX_FACES=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]

def obox(b,name,c,u,v,size,m):
    """Oriented box: centre, length axis u, up hint v, size (along u, along v, across)."""
    c=Vector(c); u=Vector(u).normalized(); v=Vector(v); v=(v-u*v.dot(u)).normalized(); w=u.cross(v)
    pts=[tuple(c+u*sx*size[0]/2+v*sy*size[1]/2+w*sz*size[2]/2) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]
    return b.volume(name,pts,BOX_FACES,m)

def span(b,name,p,q,width,height,m,up=(0,1,0)):
    """Box from point p to point q (a chute, launder cheek or inclined casing)."""
    p=Vector(p); q=Vector(q)
    return obox(b,name,(p+q)/2,q-p,up,((q-p).length,height,width),m)

def prism_x(b,name,x0,x1,poly,m):
    """Convex (z, y) polygon extruded along x."""
    n=len(poly); pts=[(x,y,z) for x in (x0,x1) for z,y in poly]
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return b.volume(name,pts,faces,m)

def lathe(b,name,c,profile,m,n=None,cap_top=False,cap_bottom=False,smooth=True):
    """Surface of revolution about a vertical axis at c=(x, z); profile is [(y, r), ...]."""
    n=n or lod_pick(b,32,20,12); cx,cz=c
    pts=[(cx+r*math.cos(i*math.tau/n),y,cz+r*math.sin(i*math.tau/n)) for y,r in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    if cap_bottom: faces.append(tuple(range(n-1,-1,-1)))
    if cap_top: k=(len(profile)-1)*n; faces.append(tuple(k+i for i in range(n)))
    return surface(b,name,pts,faces,m,smooth)

def arc_points(cz,cy,r,a0,a1,n):
    """(z, y) points on a circle in the z-y plane; angle 0 points straight down, positive towards +z."""
    return [(cz+r*math.sin(a0+(a1-a0)*i/n),cy-r*math.cos(a0+(a1-a0)*i/n)) for i in range(n+1)]

def heat_throat(b,lining,casing,frame,recess,clear=1.10,wall=.22,depth=.80):
    """Square refractory-lined heat inlet on the west edge (x=-5), centred at the 1.05 m heat port.

    A Burner G2-G4 square outlet (1.0-1.2 m) meets the bolted frame face to face."""
    port_fitting(b,'heat',own_body=True)   # the throat is this builder's; the kit adds the class band and chevrons
    y=1.05; h=clear/2; x0=-4.996; x1=x0+depth; cx=(x0+x1)/2; outer=clear+2*wall
    for s in (-1,1):
        plate(b,'Heat_throat_lining',(cx,y+s*(h+wall/2),0),(depth,wall,outer),lining)
        plate(b,'Heat_throat_lining',(cx,y,s*(h+wall/2)),(depth,clear,wall),lining)
        b.box('Heat_throat_casing',(cx+.04,y+s*(h+wall+.02),0),(depth-.08,.04,outer+.08),casing)
        b.box('Heat_throat_casing',(cx+.04,y,s*(h+wall+.02)),(depth-.08,outer,.04),casing)
    # Bolted square face frame flush with the footprint edge.
    fw=.12
    for s in (-1,1):
        b.box('Heat_throat_frame',(x0+.05,y+s*(h+wall-fw/2+.06),0),(.10,fw,outer+.12),frame)
        b.box('Heat_throat_frame',(x0+.05,y,s*(h+wall-fw/2+.06)),(.10,outer+.12,fw),frame)
    if near(b):
        for t in (-.6,-.2,.2,.6):
            for s in (-1,1):
                b.cyl('Heat_throat_bolt',(x0+.11,y+s*(h+wall),t*outer/1.2),.026,.04,frame,axis='x',n=6)
                b.cyl('Heat_throat_bolt',(x0+.11,y+t*outer/1.2,s*(h+wall)),.026,.04,frame,axis='x',n=6)
    b.box('Heat_throat_back',(x1-.03,y,0),(.06,clear,clear),recess,bevel=0)
    plate(b,'Heat_throat_plinth',(cx,(y-h-wall)/2,0),(depth,y-h-wall,outer+.1),refractory)

def swing_check(b,prefix,ty,angles,exclude=(),voxel=.07):
    """Static parts must stay clear of the tilting body at every sampled angle (vertex voxel test)."""
    bpy.context.view_layer.update()
    moving=[ob for ob in b.col.objects if ob.type=='MESH' and ob.name.startswith(prefix)]
    static=[ob for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith(prefix) and not ob.name.startswith(tuple(exclude))]
    cells=set(); xs=[9e9,-9e9]
    for ob in moving:
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co; x,y,z=p.x,p.z,-p.y; xs=[min(xs[0],x),max(xs[1],x)]
            dz=z; dy=y-ty
            for a_ in angles:
                s,c=math.sin(math.radians(a_)),math.cos(math.radians(a_))
                cells.add((round(x/voxel),round((ty-dz*s+dy*c)/voxel),round((dz*c+dy*s)/voxel)))
    hits=[]
    for ob in static:
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co; x,y,z=p.x,p.z,-p.y
            if x<xs[0]-.1 or x>xs[1]+.1: continue
            if (round(x/voxel),round(y/voxel),round(z/voxel)) in cells: hits.append('%s (%.2f,%.2f,%.2f)'%(ob.name,x,y,z)); break
    assert not hits,'Static parts inside the tilt swing: '+'; '.join(hits[:10])
    print('SWING_CHECK',SPEC['id'],b.lod,'moving parts',len(moving),'angles',angles[0],'..',angles[-1],'clear')

# ================================================================ shared: poses and molten launders
from mathutils import Matrix

def frustum(b,name,cx,cz,y0,y1,bottom,top,m):
    """Rectangular hopper: bottom (sx, sz) at y0 widening to top (sx, sz) at y1."""
    pts=[(cx+s1*sx/2,y,cz+s2*sz/2) for y,(sx,sz) in ((y0,bottom),(y1,top)) for s1,s2 in ((-1,-1),(1,-1),(1,1),(-1,1))]
    return b.volume(name,pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)

def square_nozzle(b,name,surface_pt,axis,r,collar=.15,m=None):
    """Flanged nozzle whose axis is normal to the vessel surface at surface_pt. Returns (flange face centre, unit axis)."""
    m=m or iron; ax=Vector(axis).normalized(); N=Vector(surface_pt); k=lod_pick(b,20,14,8)
    lean_tube(b,name+'_collar',[tuple(N-ax*.12),tuple(N+ax*collar)],r+.06,k,m)
    lean_tube(b,name+'_flange',[tuple(N+ax*(collar-.03)),tuple(N+ax*(collar+.03))],r+.15,k,m)
    return N+ax*(collar+.03),ax

def nozzle_face(N,axis,collar=.15):
    ax=Vector(axis).normalized(); return Vector(N)+ax*(collar+.03),ax

def sliding_sleeve(b,name,N,axis,r,collar=.12,m=None):
    """Static sleeve over a nozzle that rises with the cover: the duct end slides inside it."""
    m=m or stainless; ax=Vector(axis).normalized(); N=Vector(N); k=lod_pick(b,18,12,8)
    lean_tube(b,name,[tuple(N+ax*.02),tuple(N+ax*(collar+.42))],r+.20,k,m)
    lean_tube(b,name+'_gland',[tuple(N+ax*(collar+.34)),tuple(N+ax*(collar+.42))],r+.26,k,iron)

def assert_square_entry(label,path,face,ax,at_start=False):
    """The duct's end segment runs along the nozzle axis (within 5 deg) and its end sits on the flange face."""
    end,prev=(Vector(path[0]),Vector(path[1])) if at_start else (Vector(path[-1]),Vector(path[-2]))
    outward=(prev-end).normalized(); angle=math.degrees(outward.angle(ax))
    assert angle<=5.0 and (end-face).length<.01,'%s: duct end must be square on its nozzle (angle %.1f deg, offset %.3f m)'%(label,angle,(end-face).length)
    print('SQUARE_ENTRY',SPEC['id'],label,'angle %.2f deg offset %.4f m'%(angle,(end-face).length))

def cone_normal(r0,y0,r1,y1):
    """Outward (radial, up) unit normal of a lathe cone segment from (r0, y0) to (r1, y1)."""
    n=Vector((y1-y0,r0-r1)); return n.normalized()

def lift_then_tilt_check(b,prefix,lift_names,lift,ty,angles,voxel=.05):
    """The cover must clear the tilting vessel once it is raised by `lift` (lift first, then tilt)."""
    bpy.context.view_layer.update()
    cells=set()
    for ob in b.col.objects:
        if ob.type!='MESH' or not ob.name.startswith(prefix): continue
        for v in ob.data.vertices:
            q=ob.matrix_world@v.co; x,y,z=q.x,q.z,-q.y; dy=y-ty
            for a_ in angles:
                sn,cs=math.sin(math.radians(a_)),math.cos(math.radians(a_))
                cells.add((round(x/voxel),round((ty-z*sn+dy*cs)/voxel),round((z*cs+dy*sn)/voxel)))
    hits=[]
    for ob in b.col.objects:
        if ob.type!='MESH' or not ob.name.startswith(tuple(lift_names)): continue
        for v in ob.data.vertices:
            q=ob.matrix_world@v.co; x,y,z=q.x,q.z+lift,-q.y
            if (round(x/voxel),round(y/voxel),round(z/voxel)) in cells: hits.append(ob.name); break
    assert not hits,'cover fouls the vessel when lifted %.2f m: %s'%(lift,', '.join(sorted(set(hits))[:6]))
    print('LIFT_THEN_TILT',SPEC['id'],b.lod,'lift %.2f m clear over %d..%d deg'%(lift,angles[0],angles[-1]))

def segment_gap(p0,p1,q0,q1,steps=24):
    """Approximate minimum distance between two segments by sampling."""
    p0,p1,q0,q1=map(Vector,(p0,p1,q0,q1)); best=9e9
    for i in range(steps+1):
        a_=p0+(p1-p0)*(i/steps)
        d=q1-q0; t=max(0,min(1,(a_-q0).dot(d)/max(d.length_squared,1e-9)))
        best=min(best,(a_-(q0+d*t)).length)
    for i in range(steps+1):
        a_=q0+(q1-q0)*(i/steps)
        d=p1-p0; t=max(0,min(1,(a_-p0).dot(d)/max(d.length_squared,1e-9)))
        best=min(best,(a_-(p0+d*t)).length)
    return best

def tilt_point(p,ty,deg):
    """Godot point rotated about the x axis through (0, ty, 0); positive degrees turn the top towards +z (south)."""
    x,y,z=p; dy=y-ty; s,c=math.sin(math.radians(deg)),math.cos(math.radians(deg))
    return Vector((x,ty+dy*c-z*s,z*c+dy*s))

def tilt_pose(b,prefix,ty,deg):
    """Turn every object whose name starts with prefix into a static tilted pose (rest pose of the export)."""
    bpy.context.view_layer.update()
    M=Matrix.Translation((0,0,ty))@Matrix.Rotation(math.radians(deg),4,'X')@Matrix.Translation((0,0,-ty))
    for ob in b.col.objects:
        if ob.name.startswith(prefix): ob.matrix_world=M@ob.matrix_world

def molten_launder(b,lip,head_y,cheek_m,piers=(),cover_m=None,edge_z=4.965):
    """Refractory-lined launder from a pouring lip on the vessel to the molten S[2,4] port (0, 0.8, 5).

    lip: underside point of the spout or taphole lip (Godot). The launder head lies directly under it and a
    glowing stream bridges the gap; asserts the upstream end meets the spout."""
    port_fitting(b,'molten',own_body=True,width=.82,band_u=.29)
    lip=Vector(lip); head_z=lip.z-.04
    gap=lip.y-head_y
    assert abs(lip.x)<=.05 and .0<gap<=.40,'launder head must sit just under the pouring lip: lip %s head_y %.3f'%(tuple(round(v,3) for v in lip),head_y)
    assert head_z<lip.z<head_z+.40 and head_y>.80,'launder head must extend under the lip and fall to the port'
    top0=Vector((0,head_y,head_z)); top1=Vector((0,.80,edge_z))
    down=Vector((0,-.07,0))
    span(b,'Launder_bed',tuple(top0+down),tuple(top1+down),.80,.14,refractory)
    for s in (-1,1):
        off=Vector((s*.36,.14,0))
        span(b,'Launder_cheek',tuple(top0+off),tuple(top1+off),.10,.30,cheek_m)
    span(b,'Launder_hot_metal',tuple(top0+Vector((0,.01,.02))),tuple(top1+Vector((0,.01,-.05))),.44,.02,ember)
    moving(b,'PourStream',(0,head_y,lip.z),lambda: b.box('Tap_stream',(0,(lip.y+head_y)/2,lip.z),(.12,gap+.04,.12),ember,bevel=0))
    for z in piers:
        t=(z-head_z)/(edge_z-head_z); y=head_y+(.80-head_y)*t-.14
        plate(b,'Launder_pier',(0,y/2,z),(.62,y,.40),refractory)
    if cover_m is not None:
        for t in ((.30,.62,.90) if not far(b) else (.62,)):
            p=top0+(top1-top0)*t+Vector((0,.33,0))
            span(b,'Launder_cover',tuple(p-Vector((0,-.02,.28))),tuple(p+Vector((0,-.02,.28))),.86,.04,cover_m)
    print('LAUNDER_CHECK',SPEC['id'],b.lod,'lip',tuple(round(v,3) for v in lip),'head',(0,round(head_y,3),round(head_z,3)),'gap',round(gap,3))

# ================================================================ G2: tilting basic open hearth (TL3)
G2_TY=2.40      # rocker centre (tilt axis, along x, at z=0)
G2_R=2.05       # rocker rim radius
G2_HX=3.00      # hearth body half length (x)
G2_HZ=2.20      # hearth body half width (z)
G2_PAN=1.12     # pan bottom
G2_SHOULDER=1.78
G2_WALL=3.72    # wall top; stepped brick dome rises 2.10 m above
G2_PINION=.22
G2_RACK_R=2.50    # rack sector pitch radius on the south face
G2_RACK_ANGLE=68  # pinion position, degrees south of bottom dead centre
G2_RACK_X=1.90
G2_TILT=(-10,20)
G2_TAP_LIP_Z=3.10  # north (slag-off, charging) .. south (pouring) service range
G2_BUCK_X=(-2.80,-.95,.95,2.80)
G2_DOOR_X=(-1.90,0,1.90)

def g2_body(b):
    T='Tilt_'; HX,HZ,ty=G2_HX,G2_HZ,G2_TY
    # Dished steel pan (bath), brick walls, sprung silica roof.
    prism_x(b,T+'Hearth_pan',-HX,HX,[(-1.55,G2_PAN),(1.55,G2_PAN),(HZ,G2_SHOULDER),(-HZ,G2_SHOULDER)],iron)
    wall=plate(b,T+'Hearth_walls',(0,(G2_SHOULDER+G2_WALL)/2,0),(2*HX,G2_WALL-G2_SHOULDER,2*HZ),brick)
    # Stepped masonry dome: each laid course sets back from the last. The external
    # envelope follows a spherical crown, but the brick courses remain visibly level.
    # The rectangular bonded shoulders carry its thrust into the restrained walls.
    base_radius,rise=HZ-.04,2.10
    radius=(base_radius*base_radius+rise*rise)/(2*rise)
    centre_y=G2_WALL+rise-radius
    from masonry_uv import vertical_density, match_course_uv
    # The shared brick tile has 11 courses vertically. Match the existing wall's
    # measured UV/m, so this cannot inherit the metal surface helper's .7 UV/m.
    course_height=1/(11*vertical_density(wall))
    levels=[i*course_height for i in range(int(rise/course_height)+1)]+[rise]
    profile=[]
    for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
        # Retain a small flat closing course instead of a needle at the pole.
        r=math.sqrt(max(0,radius*radius-(G2_WALL+lo-centre_y)**2))
        profile.extend([(G2_WALL+lo,r),(G2_WALL+hi-.012,r),
                        (G2_WALL+hi-.012,r-.025),(G2_WALL+hi,r-.025)])
    crown=lathe(b,T+'Stepped_brick_dome',(0,0),profile,brick,
                n=lod_pick(b,64,30,18),cap_top=True,cap_bottom=True,smooth=False)
    uv_report=match_course_uv(crown,wall,G2_WALL)
    uv_report.update({'asset':SPEC['id'],'lod':b.lod,'course_height_m':course_height,
                      'brick_courses_per_step':1,'closing_course_height_m':levels[-1]-levels[-2]})
    Path(a.output,SPEC['id']+'-masonry-uv-'+b.lod+'.json').write_text(json.dumps(uv_report,indent=2)+'\n')
    print('MASONRY_UV_CHECK',b.lod,uv_report)
    # Smooth only cylindrical risers, retaining crisp horizontal courses/setbacks.
    for face in crown.data.polygons:
        face.use_smooth=abs(face.normal.z)<.15
    for s in (-1,1): b.box(T+'Roof_skewback_channel',(0,G2_WALL+.03,s*(HZ+.05)),(2*HX+.06,.14,.10),iron)
    # End plates round the port openings (fixed port noses stop short: tilt gap) and end girders to the rockers.
    for s in (-1,1):
        b.box(T+'End_plate',(s*(HX+.02),2.75,0),(.05,1.60,2*HZ-.30),iron)
        b.box(T+'Port_mouth',(s*(HX+.045),2.55,0),(.02,.62,1.36),dark,bevel=0)
        plate(b,T+'End_girder',(s*(HX+.12),1.13,0),(.30,.30,2*HZ-.30),blue)
    # Buckstays with sprung tie rods over the roof: the brickwork grows when hot.
    top=G2_WALL+.26
    for x in G2_BUCK_X:
        for s in (-1,1):
            plate(b,T+'Buckstay',(x,(G2_SHOULDER+top)/2,s*(HZ+.12)),(.18,top-G2_SHOULDER,.20),blue)
        if abs(x) > base_radius:
            b.cyl(T+'Tie_rod',(x,top+.24,0),.028,2*HZ+.56,iron,axis='z',n=6)
        else:
            # Bent retaining hoops clear each brick-course corner; low anchors keep
            # the entire tilted hoop away from the fixed south hot-air main.
            side=[(x,top+.24,-HZ-.28)]
            for lo,hi in zip(levels,levels[1:]):
                r2=radius*radius-(G2_WALL+lo-centre_y)**2
                if r2 <= x*x: continue
                z=math.sqrt(r2-x*x)+.10
                side.append((x,G2_WALL+hi+.12,-z))
            path=side+[(px,py,-pz) for px,py,pz in reversed(side)]
            lean_tube(b,T+'Dome_retaining_hoop',path,.035,lod_pick(b,6,6,4),iron)
        for s in (-1,1):
            if not far(b): b.cyl(T+'Tie_spring',(x,top+.24,s*(HZ+.22)),.075,.22,dark if near(b) else iron,axis='z',n=lod_pick(b,10,8,6))
            if near(b): b.cyl(T+'Tie_nut',(x,top+.24,s*(HZ+.35)),.045,.05,iron,axis='z',n=6)
            b.box(T+'Tie_bracket',(x,top+.12,s*(HZ+.12)),(.14,.24,.14),iron)
    # Charging doors on the north face: water-cooled frames, peepholes, lift chains to a beam on the stays.
    z0=-HZ
    for x in G2_DOOR_X:
        b.box(T+'Door_frame',(x,2.55,z0-.04),(1.02,.90,.08),blue)
        b.box(T+'Door_leaf',(x,2.53,z0-.11),(.86,.74,.07),iron)
        b.cyl(T+'Door_peephole',(x,2.58,z0-.15),.055,.02,ember,axis='z',n=8)
        if not far(b):
            for dx in (-.3,.3): b.beam(T+'Door_chain',(x+dx,2.92,z0-.13),(x+dx,3.62,z0-.24),.022,iron)
            b.cyl(T+'Door_sheave',(x,3.66,z0-.25),.10,.16,iron,axis='x',n=lod_pick(b,12,8,6))
    b.box(T+'Door_lift_beam',(0,3.74,z0-.25),(5.7,.10,.12),iron)
    for x in (-2.80,2.80): b.box(T+'Door_beam_bracket',(x,3.74,z0-.19),(.10,.14,.16),iron)
    # Tap spout (south, centre) and slag notch spout (south-west).
    span(b,T+'Tap_spout',(0,2.05,HZ-.08),(0,1.62,G2_TAP_LIP_Z),.44,.22,iron)
    span(b,T+'Tap_spout_lining',(0,2.17,HZ-.08),(0,1.74,G2_TAP_LIP_Z-.02),.24,.05,refractory)
    b.box(T+'Tap_lip_glow',(0,1.74,G2_TAP_LIP_Z-.10),(.16,.03,.12),ember,bevel=0)
    b.box(T+'Taphole_plate',(0,2.10,HZ+.01),(.70,.50,.04),iron)
    span(b,T+'Slag_spout',(-2.3,2.50,HZ-.08),(-2.3,2.28,2.78),.34,.12,iron)
    b.box(T+'Slag_notch',(-2.3,2.58,HZ+.02),(.28,.16,.03),dark,bevel=0)
    # Rockers: plate girders with treads about the tilt axis.
    arc=arc_points(0,ty,G2_R,math.radians(-36),math.radians(36),lod_pick(b,16,10,6))
    for s in (-1,1):
        xr=s*(HX+.15)
        prism_x(b,T+'Rocker',xr-.08,xr+.08,arc+[(1.95,G2_PAN+.01),(-1.95,G2_PAN+.01)],blue)
        inner=arc_points(0,ty,G2_R-.16,math.radians(-36),math.radians(36),lod_pick(b,16,10,6))
        xt=s*(HX+.30)
        if not far(b):
            for i in range(len(arc)-1):
                pts=[(x,y,z) for x in (xt-.05,xt+.05) for (z,y) in (arc[i],arc[i+1],inner[i+1],inner[i])]
                b.volume(T+'Rocker_tread',pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],iron)
        plate(b,T+'Rocker_web_stiffener',(xr,.85,0),(.20,.4,.12),blue)
    # South-face rack sectors, concentric with the tilt axis (pinions are fixed on pedestals).
    for s in (-1,1):
        x=s*G2_RACK_X
        outer=arc_points(0,ty,G2_RACK_R,math.radians(52),math.radians(84),lod_pick(b,10,6,4))
        prism_x(b,T+'Rack_sector',x-.05,x+.05,outer+[(HZ-.05,2.12),(1.55,G2_PAN)],blue)
        inner=arc_points(0,ty,G2_RACK_R-.10,math.radians(52),math.radians(84),lod_pick(b,10,6,4))
        for i in (range(len(outer)-1) if not far(b) else ()):
            pts=[(xx,y,z) for xx in (x-.07,x+.07) for (z,y) in (outer[i],outer[i+1],inner[i+1],inner[i])]
            b.volume(T+'Rack_rim',pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],iron)
        if near(b):
            for i in range(16):
                t=math.radians(54+28*i/15)
                p=(x,ty-(G2_RACK_R+.03)*math.cos(t),(G2_RACK_R+.03)*math.sin(t))
                obox(b,T+'Rack_tooth',p,(0,-math.cos(t),math.sin(t)),(1,0,0),(.06,.05,.12),iron)


def g2_heat_throat(b):
    """Square 1.10 m heat inlet: a steel-cased refractory throat projecting 0.38 m from the brick uptake
    housing to the west edge, with a heavy dark bolted face frame, pale refractory reveal and a glowing floor."""
    y=1.05; h=.55; w=.22; x0=-5.0; xb=-4.62; x1=-4.30; outer=2*(h+w)
    # Brick housing (set back from the edge) round the throat; the uptake block continues behind.
    cx=(xb+x1)/2
    plate(b,'Throat_housing_brick',(cx,(y+h+w+2.55)/2,0),(x1-xb,2.55-(y+h+w),2.60),brick)
    plate(b,'Throat_housing_brick',(cx,(y-h-w)/2,0),(x1-xb,y-h-w,2.60),brick)
    for s in (-1,1): plate(b,'Throat_housing_brick',(cx,y,s*(h+w+1.30)/2),(x1-xb,outer,1.30-(h+w)),brick)
    if not far(b): plate(b,'Throat_housing_coping',(cx,2.59,0),(x1-xb+.06,.08,2.66),refractory)
    # Refractory lining of the throat, full depth to the uptake.
    for s in (-1,1):
        b.box('Throat_refractory_reveal',((-4.95+x1)/2,y+s*(h+w/2),0),(x1+4.95,w,outer),refractory,bevel=0)
        b.box('Throat_refractory_reveal',((-4.95+x1)/2,y,s*(h+w/2)),(x1+4.95,2*h,w),refractory,bevel=0)
    # Steel casing of the projecting collar.
    ccx=(-4.92+xb)/2; cl=xb+4.92
    for s in (-1,1):
        b.box('Throat_steel_casing',(ccx,y+s*(h+w+.03),0),(cl,.06,outer+.12),iron)
        b.box('Throat_steel_casing',(ccx,y,s*(h+w+.03)),(cl,outer,.06),iron)
    plate(b,'Throat_collar_plinth',(ccx,(y-h-w-.06)/2,0),(cl,y-h-w-.06,outer+.12),refractory)
    # Glowing hot floor and back wall, visible from above through the opening.
    b.box('Throat_hot_floor',(-4.62,y-h+.012,0),(.60,.02,.80),ember,bevel=0)
    b.box('Throat_back_wall',(x1,y,0),(.04,2*h,2*h),dark,bevel=0)
    b.box('Throat_back_glow',(x1-.03,y-.18,0),(.02,.50,.80),ember,bevel=0)
    # Heavy dark bolted face frame flush with the footprint edge.
    fw=.24; fo=2*(h+fw)
    for s in (-1,1):
        b.box('Heat_throat_frame',((x0-4.90)/2+.005,y+s*(h+fw/2),0),(.09,fw,fo),dark,bevel=.01)
        b.box('Heat_throat_frame',((x0-4.90)/2+.005,y,s*(h+fw/2)),(.09,2*h,fw),dark,bevel=.01)
    b.box('Throat_lintel',(xb-.05,y+h+w+.20,0),(.10,.20,outer+.60),iron)
    for s in ((-1,1) if not far(b) else ()): b.box('Throat_jamb_angle',(xb-.05,y+.05,s*(h+w+.20)),(.10,outer+.30,.12),iron)
    if not far(b):
        for i in range(4):
            t=(-1.5+i)*(2*h+fw)/3
            for s in (-1,1):
                b.cyl('Heat_throat_bolt',(x0+.10,y+s*(h+fw/2),t),.035,.04,iron,axis='x',n=6)
                b.cyl('Heat_throat_bolt',(x0+.10,y+t,s*(h+fw/2)),.035,.04,iron,axis='x',n=6)

def g2_static(b):
    ty=G2_TY; R=G2_R; HX,HZ=G2_HX,G2_HZ
    plate(b,'Foundation_slab',(0,.04,0),(9.4,.08,5.4),refractory)
    # Roller nests under both rockers carry the weight.
    for s in (-1,1):
        x=s*(HX+.15)
        plate(b,'Roller_nest_pier',(x,.05,0),(.56,.10,1.10),refractory)
        for a_ in (-9,9):
            t=math.radians(a_); rr=R+.16
            b.cyl('Roller',(x,ty-rr*math.cos(t),rr*math.sin(t)),.16,.20,iron,axis='x',n=lod_pick(b,14,10,6))
            for dx in (-.13,.13): b.box('Roller_bearing',(x+dx,ty-rr*math.cos(t),rr*math.sin(t)),(.06,.20,.20),iron)
    # Tilt drive on the SOUTH face (seen from the sw camera): a pinion meshes each body-mounted rack sector,
    # through its own reducer and motor on plinths outboard of the body ends.
    t=math.radians(G2_RACK_ANGLE); pr=G2_RACK_R+G2_PINION; pz=pr*math.sin(t); py=ty-pr*math.cos(t)
    assert abs(math.hypot(pz,py-ty)-(G2_RACK_R+G2_PINION))<1e-6
    rx,mx=HX+.20,HX+.62
    for s in (-1,1):
        x=s*G2_RACK_X
        b.cyl('Drive_pinion',(x,py,pz),G2_PINION,.12,iron,axis='x',n=lod_pick(b,18,12,8))
        if not far(b): b.cyl('Drive_pinion_hub',(x,py,pz),.08,.20,iron,axis='x',n=8)
        if near(b):
            for i in range(12):
                a_=i*math.tau/12; b.box('Drive_pinion_tooth',(x,py+(G2_PINION+.02)*math.cos(a_),pz+(G2_PINION+.02)*math.sin(a_)),(.12,.05,.05),iron,bevel=0)
        plate(b,'Drive_pedestal',(x+s*.10,(py-.19+.08)/2,pz+.02),(.44,py-.19-.08,.40),blue)
        if not far(b): plate(b,'Drive_pedestal_foot',(x+s*.10,.10,pz+.02),(.60,.04,.56),iron)
        for dx in ((-.17,.17) if not far(b) else ()): b.box('Pinion_bearing',(x+dx,py-.10,pz),(.06,.20,.20),iron)
        shaft(b,'Drive_shaft',(x,py,pz),(s*rx,py,pz),.05,iron)
        plate(b,'Drive_reducer',(s*rx,py,pz),(.26,.40,.40),blue)
        plate(b,'Drive_reducer_plinth',(s*rx,(py-.20+.08)/2,pz),(.30,py-.20-.08,.34),refractory)
        b.cyl('Drive_motor',(s*mx,py,pz),.18,.45,iron,axis='x',n=lod_pick(b,16,10,8))
        if not far(b):
            for i in range(8 if near(b) else 4): b.box('Motor_rib',(s*mx,py+.18*math.cos(i*math.tau/8),pz+.18*math.sin(i*math.tau/8)),(.40,.03,.03),iron,bevel=0)
        b.box('Motor_terminal_box',(s*mx,py+.22,pz),(.14,.08,.12),cabinet_grey)
        plate(b,'Drive_motor_plinth',(s*mx,(py-.18+.08)/2,pz),(.40,py-.18-.08,.30),refractory)
    # West port block with the square heat throat; uptake to the port nose.
    g2_heat_throat(b)
    plate(b,'West_port_block',(-3.86,1.75,0),(.88,3.5,2.6),brick)
    plate(b,'Uptake_neck_brick',(-4.46,3.03,0),(.32,.95,2.4),brick)
    plate(b,'West_block_cap',(-3.96,3.55,0),(1.40,.10,2.68),refractory)
    plate(b,'West_port_nose',(-(HX+.25),2.55,0),(.34,.80,1.50),refractory)
    for z in (-1.33,1.33):
        for x in (-4.26,-3.46): b.box('Port_block_binding',(x,1.75,z),(.10,3.4,.06),iron)
    # East port block: recuperator housing, flanged air inlet, waste-gas stack.
    ex=4.035
    plate(b,'East_port_block',(ex,1.65,0),(1.23,3.3,2.6),brick)
    plate(b,'East_block_cap',(ex,3.35,0),(1.31,.10,2.68),refractory)
    plate(b,'East_port_nose',(HX+.25,2.55,0),(.34,.80,1.50),refractory)
    for z in (-1.33,1.33):
        for x in (3.46,4.60): b.box('Port_block_binding',(x,1.65,z),(.10,3.2,.06),iron)
    b.box('Recuperator_door',(4.15,1.1,1.33),(.6,.9,.05),iron)
    pipe(b,'Air_inlet',[port_back('air'),(4.64,1.05,0)],.20,iron)   # the kit fits the port
    flange(b,'Air_block_flange',(4.69,1.05,0),'x',.28,.06,8)
    b.cyl('Air_butterfly_body',(4.83,1.05,0),.23,.10,iron,axis='x',n=lod_pick(b,14,10,6))
    b.beam('Air_butterfly_lever',(4.83,1.30,0),(4.83,1.30,.42),.03,iron)
    b.cyl('Air_butterfly_spindle',(4.83,1.22,0),.025,.18,iron,n=6)
    # Lined steel stack with damper, on the waste-gas side of the east block.
    sx,sz=ex,-.50
    b.cyl('Stack_base_flange',(sx,3.45,sz),.62,.10,iron,n=lod_pick(b,20,14,8))
    tube(b,'Waste_gas_stack',[(sx,3.45,sz),(sx,7.0,sz)],.48,.06,iron)
    tube(b,'Stack_lining_lip',[(sx,6.86,sz),(sx,7.0,sz)],.42,.08,refractory)
    for y in (4.6,5.8): riveted_band(b,'Stack_band',(sx,y,sz),'y',.49,.08,20,iron)
    b.cyl('Stack_damper_spindle',(sx,4.1,sz),.03,1.08,iron,axis='x',n=6)
    b.beam('Stack_damper_lever',(sx+.52,4.1,sz),(sx+.52,3.55,sz+.45),.035,iron)
    # Lagged hot-air main from the recuperator block to the west port block, routed south clear of the body.
    mz,my=3.30,4.95
    main=[(ex,3.40,.80),(ex,my,.80),(ex,my,mz),(-3.86,my,mz),(-3.86,my,.80),(-3.86,3.60,.80)]
    pipe(b,'Hot_air_main_lagged',main,.26,refractory,bend=.55)
    for p in [(ex,3.46,.80),(-3.86,3.66,.80)]: b.cyl('Hot_main_block_flange',p,.36,.08,iron,n=lod_pick(b,16,12,8))
    for x in ((-2.6,-1.6,2.2) if not far(b) else ()): b.cyl('Hot_main_band',(x,my,mz),.275,.06,iron,axis='x',n=lod_pick(b,16,10,6))
    for dx in ((-.08,0,.08) if not far(b) else (0,)): b.cyl('Hot_main_bellows',(dx,my,mz),.33,.04,iron,axis='x',n=lod_pick(b,16,12,8))
    for x in (-1.3,1.3):
        column(b,'Main_portal_column',x,mz,.08,my-.28,.18,blue)
        plate(b,'Main_saddle',(x,my-.30,mz),(.34,.08,.50),iron)
    # Tap: the spout lip on the hearth pours into the launder head below it (stream), launder to the port.
    lip=tilt_point((0,1.52,G2_TAP_LIP_Z-.05),ty,0)
    molten_launder(b,lip,1.28,iron,piers=(3.80,4.50))
    # Slag pot on a bogie under the slag spout (waste path kept apart from the metal).
    px,pz_=-2.3,3.35
    for dx in (-.35,.35): b.box('Slag_bogie_rail',(px+dx,.07,pz_+.10),(.07,.06,1.5),iron,bevel=0)
    plate(b,'Slag_bogie',(px,.24,pz_),(.9,.16,.9),iron)
    lathe(b,'Slag_pot',(px,pz_),[(.32,.30),(.40,.44),(.98,.52),(1.02,.56),(1.02,.48),(.60,.30)],iron,n=lod_pick(b,20,14,8),cap_bottom=True)
    b.cyl('Slag_crust',(px,.96,pz_),.47,.03,dark,n=lod_pick(b,20,14,8))
    for s in (-1,1): b.cyl('Slag_pot_trunnion',(px+s*.58,.86,pz_),.06,.12,iron,axis='x',n=8)
    # Floor charging machine on rails along the north side, peel at the west door.
    for z in (-3.45,-4.25): b.box('Charger_rail',(-.4,.07,z),(6.2,.07,.08),iron,bevel=0)
    cx=G2_DOOR_X[0]
    plate(b,'Charger_carriage',(cx,.52,-3.85),(1.40,.48,1.18),blue)
    for dx in (-.5,.5):
        for z in (-3.45,-4.25): b.cyl('Charger_wheel',(cx+dx,.25,z),.17,.12,iron,axis='z',n=lod_pick(b,14,10,6))
    plate(b,'Charger_mast',(cx,1.75,-4.05),(.46,1.90,.46),blue)
    plate(b,'Charger_peel_head',(cx,2.62,-3.80),(.42,.36,.95),blue)
    b.box('Charger_peel',(cx,2.62,-3.02),(.14,.14,.90),iron)
    plate(b,'Charging_box',(cx,2.62,-2.66),(.62,.36,.36),iron)
    if not far(b):
        for i in range(5 if near(b) else 2): b.lump('Charge_scrap',(cx-.2+i*.1,2.84,-2.66),(.08,.06,.07),dark)
    plate(b,'Charger_cab',(cx,1.05,-4.30),(.80,.60,.28),blue)
    b.box('Charger_cab_window',(cx,1.15,-4.45),(.52,.26,.02),dark,bevel=0)
    b.cyl('Charger_travel_motor',(cx+.45,.86,-3.62),.13,.34,iron,axis='x',n=lod_pick(b,12,8,6))
    # Charging floor at door-sill level, end rails and a ladder.
    fy=2.05
    platform(b,'Charging_floor',-2.9,2.6,-3.20,-2.62,fy,iron)
    for x in (-2.8,-.9,1.0,2.5): column(b,'Floor_column',x,-3.15,.08,fy-.06,.12,iron,base=False)
    handrail(b,'Floor_rail',[(2.6,-2.62),(2.6,-3.20)],fy,1.05,iron)
    handrail(b,'Floor_rail',[(-2.9,-2.62),(-2.9,-2.85)],fy,1.05,iron)
    ladder(b,'Floor_ladder',-2.95,-3.02,.08,fy,'x',.30,iron)
    # Iron charge (loose scrap and pig): iron-plated receiving chute at the north edge (lip 0.80 m) with wear
    # liners, on a brick pier, dropping into a charging box on skids. The floor charger slews its peel to pick
    # up the filled box and pushes it through a charging door; a spare empty box waits beside it.
    top=Vector((-4.0,.77,-4.95)); low=Vector((-4.0,.40,-4.18))
    span(b,'Charge_chute_floor',tuple(top),tuple(low),.92,.06,iron)
    for s in (-1,1):
        off=Vector((s*.49,.20,0))
        span(b,'Charge_chute_cheek',tuple(top+off+Vector((0,-.10,.14))),tuple(low+off),.07,.46,iron)
    if not far(b):
        for dx in (-.26,0,.26):
            span(b,'Chute_wear_liner',tuple(top+Vector((dx,.04,.02))),tuple(low+Vector((dx,.04,-.02))),.16,.03,dark)
    for s in (-1,1):
        b.box('Chute_mouth_post',(-4.0+s*.55,.66,-4.93),(.10,1.32,.10),iron)
    b.box('Chute_mouth_sill',(-4.0,.71,-4.93),(1.20,.10,.10),iron)
    if near(b):
        for s in (-1,1):
            for y in (.35,.95): b.cyl('Chute_rivet',(-4.0+s*.61,y,-4.93),.025,.03,iron,axis='x',n=6)
    brick_pier(b,'Chute_brick_pier',-4.0,-4.72,.0,.50,1.06,.46)
    for s in (-1,1): column(b,'Chute_leg',-4.0+s*.42,-4.35,.0,.38,.08,iron,base=False)
    for x,full in ((-4.0,True),(-4.62,False)):
        for dz in (-.14,.14): b.box('Box_skid',(x,.03,-3.98+dz),(.66,.06,.08),iron,bevel=0)
        plate(b,'Charging_box',(x,.21,-3.98),(.58,.30,.40),iron)
        b.box('Charging_box_socket',(x+.31,.24,-3.98),(.06,.14,.14),dark,bevel=0)
        if full and not far(b):
            for i in range(5 if near(b) else 2): b.lump('Charge_scrap',(x-.2+i*.1,.40,-3.98+(-.08 if i%2 else .08)),(.08,.05,.07),dark)
    # Carbon (Pure Carbon, loose): riveted iron receiving hopper at the north edge (rim 1.20 m), short chute into a
    # carbon charging box on skids; the floor charger takes it to a door like the iron boxes.
    frustum(b,'Carbon_hopper',0,-4.74,.92,1.20,(.26,.18),(1.0,.46),iron)
    b.box('Carbon_hopper_rim',(0,1.175,-4.74),(1.06,.05,.52),iron)
    port_fitting(b,'carbon',own_body=True,width=1.06)
    if near(b):
        for dx in (-.42,-.14,.14,.42): b.cyl('Carbon_hopper_rivet',(dx,1.12,-4.505),.02,.03,iron,axis='z',n=6)
    for s in (-1,1): column(b,'Carbon_hopper_leg',s*.40,-4.74,.08,1.16,.08,iron,base=False)
    span(b,'Carbon_chute',(.10,.92,-4.74),(.76,.50,-4.72),.26,.06,iron)
    for s in (-1,1): span(b,'Carbon_chute_cheek',(.10,1.00,-4.74+s*.14),(.76,.58,-4.72+s*.14),.03,.16,iron)
    for dz in (-.14,.14): b.box('Carbon_box_skid',(1.02,.03,-4.72+dz),(.66,.06,.08),iron,bevel=0)
    plate(b,'Carbon_charging_box',(1.02,.21,-4.72),(.58,.30,.40),iron)
    if not far(b): b.box('Carbon_box_fill',(1.02,.37,-4.72),(.46,.03,.30),dark,bevel=0)
    # TL3 electrics inside the module: grey cast junction box fed from a floor trench, black cables to both motors.
    plate(b,'Cable_trench_cover',(3.95,.03,1.70),(.36,.04,.36),iron)
    plate(b,'Junction_box',(3.62,1.30,1.36),(.34,.40,.12),cabinet_grey)
    pipe(b,'Supply_cable',[(3.95,.05,1.70),(3.95,.60,1.55),(3.78,1.20,1.44)],.028,cable_black,bend=.12)
    pz=G2_RACK_R+G2_PINION; pzz=pz*math.sin(math.radians(G2_RACK_ANGLE)); tby=py+.22
    pipe(b,'Motor_cable_east',[(3.62,1.10,1.44),(3.62,.60,1.60),(3.62,.60,pzz-.30),(3.62,tby,pzz-.30),(3.62,tby,pzz-.08)],.025,cable_black,bend=.10)
    pipe(b,'Motor_cable_west',[(3.50,1.12,1.44),(3.30,.12,1.80),(-3.40,.12,1.80),(-3.62,.12,pzz-.30),(-3.62,tby,pzz-.30),(-3.62,tby,pzz-.08)],.025,cable_black,bend=.12)
    if not far(b):
        for p in [(3.62,.80,1.45)]: b.box('Cable_cleat',p,(.06,.05,.05),iron,bevel=0)
    # Tilting-drive switchgear on the pouring side, where both cameras see it: a cast-grey control cubicle and a
    # driver's desk on a plinth, fed by black cables on a ladder tray from the junction box. TL3 is first
    # electrification, and on a 5x5 brick furnace one junction box does not read at all (accents were 0.2 %).
    plate(b,'Drive_switchgear_plinth',(3.35,.06,4.12),(2.30,.12,.74),refractory)
    plate(b,'Drive_control_cubicle',(2.85,1.02,4.12),(1.24,1.80,.52),cabinet_grey)
    plate(b,'Drive_control_desk',(4.02,.58,4.12),(.84,.92,.56),cabinet_grey)
    if not far(b):
        for dx in (-.31,.31): b.box('Cubicle_door_handle',(2.85+dx,1.05,4.39),(.03,.22,.03),cable_black,bevel=0)
        b.box('Cubicle_door_gap',(2.85,1.02,4.383),(.015,1.64,.006),cable_black,bevel=0)
        for i,dx in enumerate((-.24,0,.24)): b.cyl('Desk_controller_handle',(4.02+dx,1.10,4.12),.035,.12,cable_black,n=6)
    for z in (3.55,2.60,1.75): column(b,'Cable_ladder_post',4.74,z,.0,2.30,.08,iron,base=False)
    b.box('Cable_ladder',(4.74,2.33,2.66),(.36,.04,2.10),iron,bevel=.004)
    for dx in (-.11,0,.11): pipe(b,'Ladder_cable',[(4.74+dx,2.385,3.70),(4.74+dx,2.385,1.62)],.04,cable_black)
    pipe(b,'Cubicle_riser_cable',[(3.30,1.92,4.12),(3.30,2.385,4.12),(4.74,2.385,4.12),(4.74,2.385,3.70)],.05,cable_black,bend=.18)
    pipe(b,'Ladder_drop_cable',[(4.74,2.385,1.62),(4.74,1.60,1.50),(3.80,1.40,1.44)],.04,cable_black,bend=.15)
    # Port-temperature pyrometer: thermocouple in the west uptake, lead to a recorder on a post.
    b.cyl('Thermocouple_head',(-3.86,2.80,-1.36),.05,.10,cabinet_grey,axis='z',n=8)
    pipe(b,'Thermocouple_lead',[(-3.86,2.80,-1.40),(-3.86,2.20,-1.75),(-3.86,1.62,-2.15)],.016,cable_black,bend=.15)
    column(b,'Recorder_post',-3.86,-2.25,.08,1.20,.08,iron)
    plate(b,'Pyrometer_recorder',(-3.86,1.42,-2.25),(.42,.48,.20),cabinet_grey)
    gauge(b,'Recorder_dial',(-3.86,1.46,-2.37),'-z',.12,.04,iron,face=refractory)

def process_chamber_g2(b):
    moving(b,'Tilt',(0,G2_TY,0),lambda: g2_body(b))
    g2_static(b)
    if b.lod=='medium':
        swing_check(b,'Tilt_',G2_TY,list(range(G2_TILT[0],G2_TILT[1]+1,5)),exclude=('Roller','Drive_pinion','Pinion_bearing','Foundation','West_port_nose','East_port_nose','Tap_stream'))

# ================================================================ G3: top-blown oxygen converter (TL4)
G3_TY=2.75      # trunnion axis (x) height
G3_S=1.25       # vessel scale over the v5 converter (owner: the vessel dominates the composition)
G3_TILT=(-110,110)  # charging/slagging north .. tapping south
G3_TAPHOLE=((0,1.40,1.47),(0,1.59,1.80))   # upright taphole block (x, dy, dz) inner and outer ends, scaled
G3_POSE=None    # solved at build time: the tapping angle that brings the taphole lip to ~1.30 m

def g3_pose():
    (_,dy0,dz0),(_,dy1,dz1)=G3_TAPHOLE
    best=None
    for a10 in range(600,1101):
        a=a10/10; p=tilt_point((0,G3_TY+dy1,dz1),G3_TY,a)
        if p.z>0 and (best is None or abs(p.y-1.42)<abs(best[1].y-1.42)): best=(a,p)
    return best

def g3_vessel(b):
    T='Tilt_'; S=G3_S; ty=G3_TY
    n=lod_pick(b,36,22,12)
    shell=[(-1.75,.95),(-1.50,1.25),(-1.15,1.45),(.75,1.45),(1.55,.95),(1.80,.78)]
    lining=[(1.80,.78),(1.88,.74),(1.88,.60),(1.60,.66),(.80,1.10),(-.80,1.10),(-1.05,.80)]
    lathe(b,T+'Converter_shell',(0,0),[(ty+dy*S,r*S) for dy,r in shell],dark,n=n,cap_bottom=True)
    lathe(b,T+'Converter_lining',(0,0),[(ty+dy*S,r*S) for dy,r in lining],refractory,n=n,cap_top=True)
    b.cyl(T+'Bath_glow',(0,ty-.70*S,0),1.06*S,.02,ember,n=n)
    for dy in (-1.13,.73): lathe(b,T+'Shell_band',(0,0),[(ty+dy*S-.06,1.47*S),(ty+dy*S+.06,1.47*S)],iron,n=n)
    # Trunnion ring with a visible radial gap to the shell (thermal growth) and bolted brackets.
    annulus(b,T+'Trunnion_ring',(0,ty,0),'y',1.62*S,1.95*S,.70,blue,n=lod_pick(b,40,24,14))
    k=lod_pick(b,8,6,4)
    for i in range(k):
        t=(i+.5)*math.tau/k; c,s=math.cos(t),math.sin(t)
        span(b,T+'Ring_bracket',(1.40*S*c,ty,1.40*S*s),(1.66*S*c,ty,1.66*S*s),.26,.40,iron)
    for s in (-1,1):
        b.cyl(T+'Trunnion_pin',(s*2.85,ty,0),.24,.80,iron,axis='x',n=lod_pick(b,16,12,8))
        b.box(T+'Trunnion_boss',(s*2.46,ty,0),(.12,.72,.82),blue)
    # Taphole on the south cone with its nozzle block.
    (_,dy0,dz0),(_,dy1,dz1)=G3_TAPHOLE
    span(b,T+'Taphole_block',(0,ty+dy0,dz0),(0,ty+dy1,dz1),.36,.36,iron)
    span(b,T+'Taphole_lining',(0,ty+dy1-.01,dz1-.02),(0,ty+dy1+.03,dz1+.04),.18,.18,refractory)
    if near(b):
        for i in range(28):
            t=i*math.tau/28; b.cyl(T+'Shell_rivet',(1.46*S*math.cos(t),ty+.30*S,1.46*S*math.sin(t)),.02,.04,iron,axis='y',n=6)

def g3_static(b,pose,lip):
    ty=G3_TY
    plate(b,'Converter_foundation',(0,.05,0),(9.6,.10,5.2),refractory)
    # Trunnion bearings: west fixed, east floating on a slide plate with guides.
    bx=3.15
    for s in (-1,1):
        x=s*bx
        plate(b,'Bearing_plinth',(x,.55,0),(.70,1.0,1.20),refractory)
        plate(b,'Bearing_pedestal',(x,1.72,0),(.50,1.34,.80),blue)
        b.cyl('Trunnion_bearing',(x,ty,0),.36,.38,iron,axis='x',n=lod_pick(b,18,12,8))
        plate(b,'Trunnion_bearing_cap',(x,ty+.33,0),(.40,.12,.88),iron)
    b.box('Floating_slide_plate',(bx,1.07,0),(.62,.04,1.0),iron)
    for z in (-.46,.46): b.box('Floating_guide',(bx,1.11,z),(.66,.08,.06),safety_yellow)
    # Shaft-mounted tilt drive on the east trunnion: bull gear case, two motors, guards, torque arm.
    gx=3.75
    b.cyl('Bull_gear_case',(gx,ty,0),1.05,.60,blue,axis='x',n=lod_pick(b,28,18,10))
    b.cyl('Bull_gear_case_cover',(gx+.32,ty,0),.60,.06,iron,axis='x',n=lod_pick(b,20,12,8))
    if near(b):
        for p in circle_points((gx+.32,ty,0),'x',.98,16): b.cyl('Gear_case_bolt',p,.025,.05,iron,axis='x',n=6)
    for z in (-.65,.65):
        b.cyl('Drive_tilt_motor',(4.45,2.10,z),.25,.56,iron,axis='x',n=lod_pick(b,16,10,8))
        if not far(b):
            for i in range(8 if near(b) else 4): b.box('Motor_rib',(4.45,2.10+.25*math.cos(i*math.tau/8),z+.25*math.sin(i*math.tau/8)),(.50,.03,.03),iron,bevel=0)
        hazard_band(b,'Coupling_guard',(4.11,2.10,z),'x',.20,.12,6)
        b.cyl('Motor_brake',(4.79,2.10,z),.18,.10,safety_yellow,axis='x',n=lod_pick(b,14,10,6))
    plate(b,'Torque_arm',(gx,1.03,0),(.26,1.30,.36),blue)
    b.cyl('Torque_arm_damper',(gx,.36,0),.11,.34,iron,n=lod_pick(b,12,8,6))
    plate(b,'Torque_arm_anchor',(gx,.14,0),(.60,.08,.60),iron)
    # Oxygen (air port): flanged main, isolating valve, flow orifice, riser, hose to the lance.
    oz=-1.30
    o2=[port_back('air'),(4.55,1.05,0),(4.55,1.05,oz),(4.55,7.20,oz),(1.30,7.20,oz)]
    pipe(b,'Oxygen_main',o2,.09,iron,bend=.30)
    valve(b,'Oxygen_isolating_valve',(4.55,1.05,-.70),'z',.09,'y',.26,.16,iron)
    for y in (2.1,2.5): flange(b,'Oxygen_orifice_flange',(4.55,y,oz),'y',.16,.05,8)
    gauge(b,'Oxygen_pressure_gauge',(4.34,2.30,oz),'-x',.10,.12,iron)
    column(b,'Oxygen_riser_post',4.80,oz,.10,6.70,.12,blue)
    for y in (4.2,6.6): b.box('Oxygen_riser_clamp',(4.68,y,oz),(.24,.08,.10),iron)
    flange(b,'Oxygen_hose_flange',(1.30,7.20,oz),'x',.14,.05,6)
    pipe(b,'Oxygen_lance_hose',[(1.28,7.20,oz),(.90,7.30,-.80),(.40,7.34,-.30),(.16,7.30,-.02)],.055,cable_black,bend=.30)
    b.beam('Oxygen_pipe_hanger',(2.60,7.20,oz),(2.60,7.20,-2.72),.06,iron)
    # Water-cooled hood (skirt, tube panels, headers) over the vessel mouth position, offgas duct to the tower.
    n=lod_pick(b,28,18,10); hs=5.20
    lathe(b,'Hood_skirt',(0,0),[(hs,1.48),(hs+.22,1.48),(hs+.22,1.35),(hs,1.35)],iron,n=n)
    lathe(b,'Water_cooled_hood',(0,0),[(hs+.22,1.38),(6.05,.80),(6.05,.75),(hs+.22,1.28)],iron,n=n)
    if near(b):
        for i in range(24):
            t=i*math.tau/24; c,s=math.cos(t),math.sin(t)
            b.beam('Hood_cooling_tube',(1.39*c,hs+.23,1.39*s),(.81*c,6.05,.81*s),.035,iron)
    tube(b,'Hood_header_lower',[(0,hs+.22,0),(0,hs+.30,0)],1.50,.07,iron)
    face,ax=square_nozzle(b,'Hood_offgas_collar',(0,6.05,0),(0,1,0),.55,collar=.14)
    duct=[tuple(face),(0,6.80,0),(0,6.80,-1.0),(2.25,6.80,-3.00)]
    assert_square_entry('offgas duct on hood collar',duct,face,ax,at_start=True)
    pipe(b,'Offgas_duct',duct,.55,iron,bend=.55,sides=lod_pick(b,20,14,8))
    span(b,'Explosion_relief_flap',(-.10,7.37,-.55),(.10,7.37,-.95),.60,.06,safety_yellow)
    for s in (-1,1): b.box('Relief_flap_hinge',(s*.28,7.35,-.55),(.06,.06,.08),iron)
    tx,tz=2.60,-3.40
    lathe(b,'Dust_catcher_tower',(tx,tz),[(.95,.18),(1.55,.70),(7.18,.70),(7.40,.52)],iron,n=lod_pick(b,24,16,10))
    tube(b,'Tower_bleeder_lip',[(tx,7.32,tz),(tx,7.46,tz)],.46,.07,refractory)
    tube(b,'Offgas_tower_inlet_collar',[(1.95,6.80,-2.78),(2.14,6.80,-2.95)],.66,.10,iron)
    for y in ((2.6,4.4,6.0) if not far(b) else ()): tube(b,'Tower_band',[(tx,y-.04,tz),(tx,y+.04,tz)],.72,.03,iron)
    for i in range(4):
        t=(i+.5)*math.tau/4; column(b,'Tower_leg',tx+.62*math.cos(t),tz+.62*math.sin(t),.10,1.62,.14,blue)
    b.cyl('Dust_valve',(tx,.84,tz),.16,.18,iron,n=lod_pick(b,12,8,6))
    plate(b,'Dust_skip',(tx,.40,tz),(.70,.52,.62),iron)
    b.beam('Dust_valve_lever',(tx,.84,tz+.16),(tx+.35,1.05,tz+.45),.035,safety_yellow)
    # Oxygen lance (raised) and sub-lance through the hood elbow, on guide posts.
    b.cyl('Oxygen_lance',(0,6.35,0),.08,1.90,iron,n=lod_pick(b,12,8,6))
    b.box('Lance_head',(0,7.30,0),(.30,.18,.30),blue)
    for x in (-.36,.36): column(b,'Lance_guide_post',x,0,7.30,7.46,.08,iron,base=False)
    b.box('Lance_guide_crosshead',(0,7.44,0),(.84,.06,.12),iron)
    b.box('Lance_carriage',(0,7.12,0),(.66,.14,.26),safety_yellow)
    b.cyl('Sub_lance',(.45,6.20,.30),.055,1.70,iron,n=8)
    b.box('Sub_lance_head',(.45,7.05,.30),(.20,.14,.20),blue)
    # Heat inlet: square throat, boot, lined riser with bellows, into the hood side.
    heat_throat(b,refractory,iron,iron,dark,depth=.70)
    plate(b,'Heat_riser_boot',(-4.0,1.00,0),(.92,1.96,1.24),refractory)
    hy=5.72
    hn=cone_normal(1.38,hs+.22,.80,6.05); hr=1.38-(1.38-.80)*(hy-(hs+.22))/(6.05-(hs+.22))
    face,ax=square_nozzle(b,'Hood_heat_nozzle',(-hr,hy,0),(-hn.x,hn.y,0),.45,collar=.20,m=iron)
    riser=[(-4.0,1.9,0),(-4.0,5.30,0),tuple(face+ax*1.45),tuple(face)]
    assert_square_entry('heat riser on hood nozzle',riser,face,ax)
    pipe(b,'Heat_riser_lined',riser,.45,refractory,bend=.75,sides=lod_pick(b,18,12,8))
    b.cyl('Heat_riser_base_flange',(-4.0,2.0,0),.58,.10,iron,n=lod_pick(b,18,12,8))
    for dy in ((-.10,0,.10) if not far(b) else (0,)): b.cyl('Heat_riser_bellows',(-4.0,3.6+dy,0),.55,.05,iron,n=lod_pick(b,18,12,8))
    for z in (-.63,.63): column(b,'Heat_riser_support',-4.0,z,.10,4.80,.12,blue,base=False)
    # Iron charge: boot hopper at the iron port, bucket elevator, two bins (iron/flux and carbon), chute to the hood.
    ex,ez=-4.0,-4.25
    plate(b,'Elevator_boot_hopper',(ex,.64,-4.82),(.62,.32,.34),iron)   # top at the 0.8 m iron port
    port_fitting(b,'iron',own_body=True,width=.62)
    plate(b,'Bucket_elevator_casing',(ex,3.78,ez),(.52,7.34,.86),blue)
    plate(b,'Elevator_head',(ex,7.22,ez),(.66,.42,1.0),blue)
    b.cyl('Elevator_head_motor',(ex+.48,7.22,ez+.20),.14,.34,iron,axis='x',n=lod_pick(b,12,8,6))
    if not far(b):
        for y in (1.6,3.2,4.8): b.box('Elevator_inspection_door',(ex+.265,y,ez),(.02,.40,.50),iron)
    bins=((-4.20,.84),(-3.10,.72))
    span(b,'Elevator_discharge_chute',(ex-.10,7.02,ez+.45),(-4.20,6.98,-3.25),.24,.16,iron)
    span(b,'Elevator_diverter_chute',(ex+.20,7.02,ez+.45),(-3.10,6.98,-3.25),.20,.14,iron)
    for bx_,size in bins:
        plate(b,'Additions_bin',(bx_,6.64,-3.00),(size,.70,size),blue)
        obox(b,'Additions_bin_cone',(bx_,6.12,-3.00),(0,1,0),(1,0,0),(.34,size*.5,size*.5),iron)
        b.box('Weigh_feeder',(bx_,5.90,-3.00),(.26,.12,.26),iron)
    for x in (-4.72,-2.62):
        for z in (-2.50,-3.50): column(b,'Bin_frame_column',x,z,.10,6.28,.14,blue)
    for z in (-2.50,-3.50): b.box('Bin_frame_beam',(-3.67,6.28,z),(2.24,.14,.12),blue)
    span(b,'Bin_collector_chute',(-4.20,5.84,-3.00),(-3.15,5.80,-2.95),.24,.14,iron)
    span(b,'Additions_chute',(-3.10,5.84,-2.92),(-.60,5.52,-1.05),.26,.16,iron)
    # Carbon (Pure Carbon, loose): steel receiving hopper with a slide gate at the north edge (rim 1.20 m),
    # short screw conveyor into the bucket elevator boot, then the diverter chute to the carbon bin.
    frustum(b,'Carbon_hopper',0,-4.74,.94,1.20,(.30,.22),(1.0,.46),iron)
    b.box('Carbon_hopper_rim',(0,1.175,-4.74),(1.06,.05,.52),iron)
    port_fitting(b,'carbon',own_body=True,width=1.06)
    plate(b,'Carbon_slide_gate',(0,.90,-4.74),(.42,.06,.34),iron)
    b.beam('Carbon_gate_lever',(.21,.90,-4.74),(.60,1.10,-4.74),.035,iron)   # no safety yellow within 1 m of a port
    for s in (-1,1): column(b,'Carbon_hopper_leg',s*.44,-4.74,.10,1.16,.08,iron,base=False)
    b.cyl('Carbon_screw_trough',(-1.92,.74,-4.55),.13,3.96,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Carbon_screw_drive',(.30,.74,-4.55),.14,.36,iron,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Carbon_screw_motor',(.62,.74,-4.55),.13,.30,iron,axis='x',n=lod_pick(b,12,8,6))
    plate(b,'Carbon_gate_spout',(0,.84,-4.62),(.24,.08,.24),iron)
    for x in (-3.0,-1.6,-.4): plate(b,'Carbon_screw_saddle',(x,.33,-4.55),(.16,.52,.26),iron)
    # Slag pot on a bogie under the turned-down mouth (north).
    for dx in (-.40,.40): b.box('Slag_bogie_rail',(dx,.13,-3.40),(.07,.06,1.9),iron,bevel=0)
    plate(b,'Slag_bogie',(0,.32,-3.40),(1.10,.18,1.10),iron)
    lathe(b,'Slag_pot',(0,-3.40),[(.42,.36),(.50,.52),(1.38,.72),(1.44,.76),(1.44,.66),(.70,.34)],iron,n=lod_pick(b,22,14,8),cap_bottom=True)
    b.cyl('Slag_crust',(0,1.36,-3.40),.66,.03,dark,n=lod_pick(b,22,14,8))
    # Tap: the taphole lip, at the tapping angle, pours into the launder head (stream), launder to the port.
    molten_launder(b,lip,lip.y-.26,iron,piers=(3.55,4.45))
    # Hood cooling water from coolant_in S[1,4] (0.65 m): flanged inlet, isolating valve, header under the
    # launder, two risers to the lower hood header.
    cz=3.00
    pipe(b,'Coolant_inlet_main',[port_back('coolant_in'),(-2.0,.65,cz),(.80,.65,cz)],.065,iron,bend=.25)
    valve(b,'Coolant_isolating_valve',(-2.0,.65,4.10),'z',.065,'y',.22,.13,iron)
    b.box('Coolant_pipe_shoe',(-2.0,.30,4.40),(.18,.52,.16),refractory)
    for x in (-.80,.80):
        pipe(b,'Hood_cooling_riser',[(x,.65,cz),(x,hs+.26,cz),(x,hs+.26,1.24)],.065,iron,bend=.25)
        b.box('Coolant_riser_clamp',(x,3.0,cz+.10),(.14,.08,.14),iron)
    # Lance platform (y 6.3) beside the hood: yellow rails, caged ladder, stack light, probe magazine.
    py=6.30
    platform(b,'Lance_platform',.55,2.45,.88,2.80,py,iron)
    for x in (.65,2.35): column(b,'Platform_column',x,2.72,.10,py-.06,.14,blue)
    handrail(b,'Platform_rail',[(.55,.95),(.55,2.80),(2.00,2.80)],py,1.05,safety_yellow)
    handrail(b,'Platform_rail',[(2.45,2.30),(2.45,.95)],py,1.05,safety_yellow)
    ladder(b,'Platform_ladder',2.60,2.55,.10,py,'x',.42,safety_yellow)
    if near(b):
        for y in (3.0,3.7,4.4,5.1,5.8): annulus(b,'Ladder_cage_hoop',(2.83,y,2.55),'y',.34,.37,.04,safety_yellow,n=10)
    # Safety-yellow kick plates under every platform rail, and a yellow barrier that keeps people out of the pouring
    # pit on both sides of the launder: TL4 guards. On a 5x5 converter the rails alone read as 2 % of the model.
    for x0,x1,z0,z1 in ((.55,.57,.95,2.80),(.55,2.00,2.78,2.80),(2.43,2.45,.95,2.30)):
        b.box('Platform_kick_plate',((x0+x1)/2,py+.09,(z0+z1)/2),(x1-x0,.18,z1-z0),safety_yellow,bevel=0)
    handrail(b,'Pouring_pit_barrier',[(-3.5,3.35),(-.9,3.35)],.10,1.05,safety_yellow)
    handrail(b,'Pouring_pit_barrier',[(.9,3.35),(2.2,3.35)],.10,1.05,safety_yellow)
    for x0,x1 in ((-3.5,-.9),(.9,2.2)): b.box('Pit_barrier_kick_plate',((x0+x1)/2,.19,3.35),(x1-x0,.18,.02),safety_yellow,bevel=0)
    plate(b,'Probe_magazine',(1.55,py+.30,1.35),(.50,.60,.30),iron)
    stack_light(b,'Stack_light',(2.30,py,2.20))
    # TL4 electrics inside the module: yellow isolator on a post, striped cable to both tilt motors.
    plate(b,'Cable_trench_cover',(4.35,.12,1.85),(.46,.04,.40),iron)
    column(b,'E_box_post',4.35,2.10,.10,1.30,.10,iron,base=False)
    plate(b,'Drive_isolator_box',(4.35,1.55,2.00),(.42,.52,.22),safety_yellow)
    striped_cable(b,'Drive_supply_cable',[(4.35,.14,1.85),(4.35,.8,1.95),(4.35,1.28,2.00)],.03)
    striped_cable(b,'Drive_motor_cable',[(4.35,1.80,2.00),(4.40,2.10,1.40),(4.45,2.10,.90)],.03)
    striped_cable(b,'Drive_motor_cable_north',[(4.45,2.35,.65),(4.45,2.50,0),(4.45,2.35,-.65)],.03)

def process_chamber_g3(b):
    moving(b,'Tilt',(0,G3_TY,0),lambda: g3_vessel(b))
    pose,tip=g3_pose()
    (_,dy1,dz1)=G3_TAPHOLE[1]
    lip=tilt_point((0,G3_TY+dy1,dz1),G3_TY,pose)
    lip=Vector((0,lip.y-.16,lip.z))
    print('G3_TAPPING_POSE',round(pose,1),'lip',tuple(round(v,3) for v in lip))
    g3_static(b,pose,lip)
    if b.lod=='medium':
        swing_check(b,'Tilt_',G3_TY,list(range(G3_TILT[0],G3_TILT[1]+1,10)),exclude=('Trunnion_bearing','Bearing_pedestal','Bull_gear','Converter_foundation','Tap_stream'))

# ================================================================ G4: sealed AOD-VCR refining converter (TL5)
G4_TY=2.45

def g4_vessel(b):
    T='Tilt_'
    n=lod_pick(b,32,20,12); ty=G4_TY
    lathe(b,T+'AOD_shell',(0,0),[(.90,.85),(1.10,1.10),(1.30,1.25),(3.30,1.25),(4.05,.72),(4.20,.72)],stainless,n=n,cap_bottom=True)
    lathe(b,T+'AOD_lining',(0,0),[(4.20,.72),(4.26,.68),(4.26,.54),(4.00,.60),(3.35,.95),(1.60,.95),(1.35,.70)],refractory,n=n,cap_top=True)
    b.cyl(T+'Bath_glow',(0,1.75,0),.93,.02,ember,n=n)
    for y in (1.34,3.26): lathe(b,T+'Shell_stiffener',(0,0),[(y-.05,1.28),(y+.05,1.28)],blue,n=n)
    # Trunnion ring and pendulum-link suspension: the shell hangs free and grows radially into the gap.
    annulus(b,T+'Trunnion_ring',(0,ty,0),'y',1.45,1.78,.50,blue,n=lod_pick(b,40,24,14))
    for i in range(4):
        t=(i+.5)*math.tau/4; c,s=math.cos(t),math.sin(t)
        b.box(T+'Suspension_lug',(1.31*c,3.05,1.31*s),(.16,.22,.16),blue)
        b.beam(T+'Pendulum_link',(1.36*c,3.02,1.36*s),(1.58*c,2.72,1.58*s),.07,stainless)
        if not far(b):
            b.cyl(T+'Link_pin',(1.36*c,3.02,1.36*s),.05,.20,iron,axis='x' if abs(c)<abs(s) else 'z',n=8)
            b.cyl(T+'Link_pin',(1.58*c,2.72,1.58*s),.05,.20,iron,axis='x' if abs(c)<abs(s) else 'z',n=8)
    for s in (-1,1):
        b.cyl(T+'Trunnion_pin',(s*2.18,ty,0),.18,.80,stainless,axis='x',n=lod_pick(b,16,12,8))
        b.box(T+'Trunnion_boss',(s*1.82,ty,0),(.10,.52,.60),blue)
    # Side-wall tuyeres (north flank) fed through the hollow east trunnion.
    for a_ in (-30,-15,0,15,30):
        t=math.radians(a_-90); c,s=math.cos(t),math.sin(t)
        b.cyl(T+'Tuyere_boss',(1.30*c,1.32,1.30*s),.07,.14,stainless,axis='x' if abs(c)>abs(s) else 'z',n=8)
    arc=[(1.40*math.cos(math.radians(a_-90)),1.55,1.40*math.sin(math.radians(a_-90))) for a_ in range(-30,31,lod_pick(b,5,15,30))]
    for a_ in ((-30,-15,0,15,30) if not far(b) else ()):
        t=math.radians(a_-90)
        b.beam(T+'Tuyere_pigtail',(1.40*math.cos(t),1.56,1.40*math.sin(t)),(1.36*math.cos(t),1.31,1.36*math.sin(t)),.05,stainless)
    pipe(b,T+'Tuyere_manifold',arc,.05,stainless,bend=.1)
    pipe(b,T+'Tuyere_feed',[arc[-1],(1.00,1.90,-.95),(1.38,2.20,-.40),(1.42,ty,-.10),(1.80,ty,-.10)],.05,stainless,bend=.2)
    span(b,T+'Taphole_block',(0,3.72,.98),(0,3.86,1.22),.26,.26,stainless)
    b.cyl(T+'Taphole_mouth',(0,3.88,1.24),.06,.04,iron,axis='z',n=8)

def g4_static(b,lip):
    ty=G4_TY; cover_parts=[]
    plate(b,'Converter_foundation',(0,.05,0),(9.6,.10,5.2),refractory)
    for s in (-1,1):
        x=s*2.35
        plate(b,'Bearing_plinth',(x,.50,0),(.64,.90,1.10),refractory)
        plate(b,'Bearing_pedestal',(x,1.50,0),(.46,1.10,.74),stainless)
        b.cyl('Trunnion_bearing',(x,ty,0),.30,.34,blue,axis='x',n=lod_pick(b,18,12,8))
    for z in (-.42,.42): b.box('Floating_bearing_guide',(2.35,.99,z),(.60,.08,.06),stainless)
    # Shaft-mounted tilting drive on the west trunnion: gearbox, four motors, torque arm with damper.
    plate(b,'Tilt_gearbox_housing'.replace('Tilt_','Drive_'),(-3.00,ty,0),(.62,1.60,1.50),blue)
    for y in (1.95,2.95):
        for z in (-.45,.45):
            b.cyl('Drive_motor',(-3.62,y,z),.20,.62,stainless,axis='x',n=lod_pick(b,16,10,8))
            if not far(b): b.cyl('Drive_motor_fan_cowl',(-3.97,y,z),.16,.08,iron,axis='x',n=lod_pick(b,12,8,6))
    plate(b,'Torque_arm',(-3.00,1.05,0),(.22,1.20,.30),blue)
    b.cyl('Drive_vibration_damper',(-3.00,.38,0),.12,.36,stainless,n=lod_pick(b,12,8,6))
    plate(b,'Torque_arm_anchor',(-3.00,.14,0),(.56,.10,.56),iron)
    # Process gas: air port -> glass-fronted valve cabinet -> rotary union on the east trunnion.
    pipe(b,'Process_gas_inlet',[port_back('air'),(4.40,1.05,0),(4.40,1.05,-1.70),(4.40,1.30,-1.82)],.07,stainless,bend=.22)
    cab=(4.15,1.05,-2.12)
    plate(b,'Gas_valve_cabinet',cab,(.90,1.90,.56),cabinet_grey)
    b.box('Cabinet_glass_door',(cab[0]+.46,1.20,cab[2]),(.02,1.30,.44),glass,bevel=0)
    if not far(b):
        for y in (.75,1.10,1.45): b.box('Cabinet_valve_block',(cab[0]+.30,y,cab[2]),(.16,.14,.30),stainless)
    b.box('Cabinet_led_strip',(cab[0]+.47,1.96,cab[2]),(.02,.04,.46),led_teal,bevel=0)
    b.box('Cabinet_hmi_pane',(cab[0]+.47,1.72,cab[2]+.12),(.02,.16,.14),led_teal,bevel=0)
    stack_light(b,'Stack_light',(cab[0],2.00,cab[2]-.18),lamps=('teal',),pole=.40)
    for dy,r in ((.0,.065),(-.22,.045)):
        path=[(cab[0]-.46,1.55+dy,-1.95),(3.05,1.55+dy,-1.95),(3.05,ty+dy,-1.95),(3.05,ty+dy,-.25),(3.05,ty+dy*.3,0.0),(2.82,ty,0.0)]
        pipe(b,'Rotary_union_line',path,r,stainless,bend=.25)
    b.cyl('Rotary_union',(2.72,ty,0),.17,.22,stainless,axis='x',n=lod_pick(b,16,10,8))
    column(b,'Gas_line_support',3.05,-1.95,.10,1.45,.10,iron,base=False)
    # Heat inlet: square throat, boot, clad riser with bellows, into the sealed cover.
    heat_throat(b,refractory,stainless,iron,iron,depth=.70)
    plate(b,'Heat_riser_boot',(-4.42,1.00,-.55),(.86,1.96,2.30),refractory)
    dn=cone_normal(.84,4.80,.62,5.05)
    u=Vector((-.878,0,-.479)); dr=.84-(.84-.62)*(4.95-4.80)/.25
    hn_pt=tuple(u*dr+Vector((0,4.95,0))); hn_ax=tuple(u*dn.x+Vector((0,dn.y,0)))
    face,ax=nozzle_face(hn_pt,hn_ax,.12)
    cover_parts.append(lambda: square_nozzle(b,'Cover_heat_nozzle',hn_pt,hn_ax,.38,collar=.12,m=stainless))
    sliding_sleeve(b,'Cover_heat_sleeve',hn_pt,hn_ax,.38,.12)
    heat=[(-4.45,1.9,-1.20),(-4.45,4.80,-1.20),(-1.62,4.80,-1.20),tuple(face+ax*.20),tuple(face)]
    assert_square_entry('heat riser on cover nozzle',heat,face,ax)
    pipe(b,'Heat_riser_clad',heat,.38,refractory,bend=.45,sides=lod_pick(b,18,12,8))
    b.cyl('Heat_riser_base_flange',(-4.45,2.0,-1.20),.50,.10,iron,n=lod_pick(b,18,12,8))
    for dy in ((-.09,0,.09) if not far(b) else (0,)): b.cyl('Heat_riser_bellows',(-4.45,3.3+dy,-1.20),.46,.05,iron,n=lod_pick(b,18,12,8))
    if not far(b): b.cyl('Heat_riser_band',(-3.2,4.80,-1.20),.40,.10,blue,axis='x',n=lod_pick(b,18,12,8))
    column(b,'Heat_riser_support',-4.45,-2.00,.10,4.40,.12,blue)
    # Sealed cover with clamp ring, lifted by two hydraulic cylinders from a four-post frame.
    n=lod_pick(b,28,18,10)
    cover_parts.append(lambda: lathe(b,'Cover_clamp_ring',(0,0),[(4.29,.96),(4.46,.96),(4.46,.70),(4.29,.70)],blue,n=n))
    cover_parts.append(lambda: lathe(b,'Sealed_cover_dome',(0,0),[(4.46,.92),(4.80,.84),(5.05,.62),(5.18,.36)],stainless,n=n,cap_top=True))
    if near(b):
        cover_parts.append(lambda: [b.cyl('Cover_clamp_bolt',p,.03,.06,iron,n=6) for p in circle_points((0,4.47,0),'y',.83,16)])
    for s in (-1,1):
        column(b,'Lift_frame_post',s*1.35,-2.30,.10,5.88,.18,stainless)
        column(b,'Lift_frame_post',s*1.35,2.30,.10,5.88,.18,stainless)
        b.box('Lift_frame_beam',(s*1.35,5.95,0),(.16,.14,4.78),blue)
        b.cyl('Cover_lift_cylinder',(0,5.73,s*.70),.08,.30,blue,n=lod_pick(b,12,8,6))
        cover_parts.append(lambda s=s: b.cyl('Cover_lift_rod',(0,5.30,s*.70),.035,.56,stainless,n=8))
        cover_parts.append(lambda s=s: b.box('Cover_lift_lug',(0,5.02,s*.70),(.18,.12,.10),blue))
    b.box('Lift_frame_crossbeam',(0,5.95,0),(.16,.14,4.74),blue)
    for z in (-2.30,2.30): b.box('Lift_frame_beam',(0,5.95,z),(2.86,.14,.14),blue)
    # Fume extraction: cover -> duct with bellows -> cartridge filter -> fan -> stack with CEMS.
    fr=.84-(.84-.62)*(4.98-4.80)/.25
    fn_pt=(fr,4.98,0); fn_ax=(dn.x,dn.y,0)
    face,ax=nozzle_face(fn_pt,fn_ax,.12)
    cover_parts.append(lambda: square_nozzle(b,'Cover_fume_nozzle',fn_pt,fn_ax,.36,collar=.12,m=stainless))
    sliding_sleeve(b,'Cover_fume_sleeve',fn_pt,fn_ax,.36,.12)
    fc=face+ax*.20
    fume=[tuple(face),tuple(fc),(2.75,fc.y,0),(2.75,fc.y,-3.35),(2.75,4.05,-3.35)]
    assert_square_entry('fume duct on cover nozzle',fume,face,ax,at_start=True)
    assert fc.y+.36<5.88-.03,'fume duct must pass under the lift frame beams'
    b.cyl('Fume_relief_disc_nozzle',(2.10,fc.y+.40,0),.12,.12,stainless,n=lod_pick(b,12,8,6))
    b.cyl('Fume_relief_disc_cap',(2.10,fc.y+.48,0),.17,.05,blue,n=lod_pick(b,12,8,6))
    cover_parts.append(lambda: b.cyl('Cover_thermocouple_well',(-.20,5.15,.20),.04,.30,stainless,n=8))
    cover_parts.append(lambda: b.box('Cover_temperature_transmitter',(-.20,5.35,.20),(.14,.12,.10),cabinet_grey))
    b.cyl('Riser_thermocouple_well',(-4.45,4.40,-.78),.04,.14,stainless,axis='z',n=8)
    b.box('Riser_temperature_transmitter',(-4.45,4.40,-.66),(.14,.12,.10),cabinet_grey)
    pipe(b,'Fume_duct',fume,.36,stainless,bend=.40,sides=lod_pick(b,16,12,8))
    for dx in ((-.08,0,.08) if not far(b) else (0,)): b.cyl('Fume_duct_bellows',(1.75+dx,fc.y,0),.42,.05,iron,axis='x',n=lod_pick(b,16,12,8))
    fx,fz=2.75,-3.35
    fb,ft=1.55,4.05                      # filter body bottom and top
    plate(b,'Cartridge_filter',(fx,(fb+ft)/2,fz),(1.10,ft-fb,1.10),iron)
    plate(b,'Filter_roof',(fx,ft+.05,fz),(1.18,.10,1.18),blue)
    plate(b,'Filter_base_ring',(fx,fb+.06,fz),(1.18,.12,1.18),blue)
    for s in (-1,1):
        for t in (-.22,.22):
            b.box('Filter_rib',(fx+s*.57,(fb+ft)/2,fz+t),(.05,ft-fb,.08),blue)
            b.box('Filter_rib',(fx+t,(fb+ft)/2,fz+s*.57),(.08,ft-fb,.05),blue)
    for y in (2.25,3.30):
        b.box('Filter_access_door',(fx+.575,y,fz),(.03,.72,.34),stainless)
        b.box('Filter_access_door',(fx,y,fz+.575),(.34,.72,.03),stainless)
        if not far(b):
            b.box('Filter_door_handle',(fx+.60,y,fz+.12),(.03,.20,.03),cable_black,bevel=0)
            b.box('Filter_door_handle',(fx+.12,y,fz+.60),(.03,.20,.03),cable_black,bevel=0)
    b.box('Filter_led_strip',(fx+.60,ft-.18,fz),(.02,.04,.90),led_teal,bevel=0)
    hopper_pts=[(fx+s1*r,y,fz+s2*r) for y,r in ((fb,.55),(fb-.62,.16)) for s1,s2 in ((-1,-1),(1,-1),(1,1),(-1,1))]
    b.volume('Filter_hopper',hopper_pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],iron)
    for s in (-1,1):
        for t in (-1,1): column(b,'Filter_leg',fx+s*.50,fz+t*.50,.10,fb,.12,blue)
    b.cyl('Dust_rotary_valve',(fx,fb-.70,fz),.13,.14,stainless,n=lod_pick(b,12,8,6))
    b.cyl('Dust_drop_pipe',(fx,.66,fz),.08,.18,stainless,n=8)
    b.cyl('Dust_drum',(fx,.32,fz),.26,.48,cabinet_grey,n=lod_pick(b,14,10,6))
    pipe(b,'Filter_clean_gas',[(fx+.55,1.90,fz-.35),(3.95,1.90,fz-.35)],.18,stainless)
    b.cyl('Extraction_fan',(4.20,1.90,fz-.35),.40,.34,stainless,axis='x',n=lod_pick(b,18,12,8))
    plate(b,'Fan_plinth',(4.20,.80,fz-.35),(.50,1.40,.60),refractory)
    b.cyl('Fan_motor',(4.20,1.90,fz+.26),.17,.40,stainless,axis='z',n=lod_pick(b,12,8,6))
    pipe(b,'Clean_gas_stack',[(4.20,2.20,fz-.35),(4.20,7.40,fz-.35)],.22,stainless)
    tube(b,'Stack_open_top',[(4.20,7.30,fz-.35),(4.20,7.42,fz-.35)],.25,.04,stainless)
    plate(b,'CEMS_analyser',(4.20,5.10,fz+.05),(.36,.46,.20),cabinet_grey)
    platform(b,'CEMS_platform',3.75,4.75,fz-.05,fz+.55,4.70,iron)
    handrail(b,'CEMS_rail',[(3.75,fz+.55),(4.75,fz+.55),(4.75,fz-.05)],4.70,1.05,stainless)
    ladder(b,'CEMS_ladder',4.88,fz+.25,.10,4.70,'x',.40,stainless)
    # Charge: receiving hopper at the iron port, tubular drag conveyor, lock hopper on the cover.
    plate(b,'Receiving_hopper',(-4.0,.55,-4.62),(.80,.50,.70),stainless)
    p0=Vector((-4.0,.62,-4.25)); p1=Vector((-.95,5.62,-1.05))
    pipe(b,'Tubular_drag_conveyor',[tuple(p0),tuple(p1)],.16,stainless)
    for t in ((.18,.5,.82) if not far(b) else (.5,)):
        p=p0+(p1-p0)*t; b.cyl('Conveyor_joint',tuple(p),.21,.08,blue,n=lod_pick(b,12,8,6))
    for t in (.35,.70):
        p=p0+(p1-p0)*t; column(b,'Conveyor_trestle',p.x,p.z,.10,p.y-.16,.12,blue)
    b.cyl('Conveyor_drive',(-.95,5.95,-1.05),.18,.30,stainless,axis='z',n=lod_pick(b,12,8,6))
    lathe(b,'Lock_hopper',(-.45,-.80),[(5.70,.12),(5.95,.34),(6.45,.34)],blue,n=lod_pick(b,16,12,8),cap_top=True)
    b.cyl('Lock_valve',(-.45,5.62,-.80),.12,.16,stainless,n=8)
    pipe(b,'Lock_hopper_chute',[(-.45,5.55,-.80),(-.20,5.12,-.45)],.08,stainless)
    lean_tube(b,'Cover_additions_sleeve',[(-.24,5.20,-.50),(-.14,4.90,-.36)],.18,lod_pick(b,14,10,8),stainless)
    cover_parts.append(lambda: lean_tube(b,'Cover_additions_port',[(-.18,5.02,-.42),(-.10,4.78,-.30)],.11,lod_pick(b,12,10,8),stainless))
    pipe(b,'Conveyor_discharge',[tuple(p1),(-.72,6.20,-.95)],.10,stainless)
    # Carbon (Pure Carbon, loose): enclosed stainless receiving hopper at the north edge (rim 1.20 m) with a rotary
    # valve, and a short enclosed screw rising into the charge receiving hopper of the drag conveyor.
    frustum(b,'Carbon_hopper',.10,-4.70,.92,1.20,(.34,.26),(.90,.50),stainless)
    b.box('Carbon_hopper_grate',(.10,1.19,-4.70),(.86,.03,.46),iron)
    for s in (-1,1): column(b,'Carbon_hopper_leg',.10+s*.40,-4.70,.10,1.16,.08,stainless,base=False)
    b.cyl('Carbon_rotary_valve',(.10,.84,-4.62),.13,.20,stainless,axis='x',n=lod_pick(b,14,10,6))
    b.box('Carbon_valve_motor',(.30,.84,-4.62),(.18,.16,.16),cabinet_grey)
    q0=Vector((.10,.62,-4.55)); q1=Vector((-3.62,1.02,-4.55))
    pipe(b,'Carbon_screw_casing',[tuple(q0),tuple(q1)],.11,stainless)
    b.cyl('Carbon_screw_end',(.10,.66,-4.62),.13,.12,stainless,n=lod_pick(b,12,8,6))
    pipe(b,'Carbon_screw_downspout',[tuple(q1),(-3.78,.78,-4.58)],.08,stainless)
    for t in (.30,.70):
        p=q0+(q1-q0)*t; column(b,'Carbon_screw_support',p.x,p.z,.10,p.y-.10,.08,iron,base=False)
    # Slag pot on a carrier under the turned-down mouth (north).
    plate(b,'Slag_carrier',(0,.30,-3.05),(1.30,.24,1.40),blue)
    for dx in (-.5,.5):
        for dz in (-.5,.5): b.cyl('Carrier_wheel',(dx,.18,-3.05+dz),.14,.10,iron,axis='x',n=lod_pick(b,12,8,6))
    lathe(b,'Slag_pot',(0,-3.05),[(.42,.34),(.50,.50),(1.30,.68),(1.36,.72),(1.36,.62),(.68,.32)],iron,n=lod_pick(b,22,14,8),cap_bottom=True)
    # Tap: the taphole lip, at the tapping angle, pours into the covered launder head (stream), launder to the port.
    molten_launder(b,lip,lip.y-.26,stainless,piers=(3.55,4.45),cover_m=stainless)
    # Cooling water from coolant_in S[3,4] (0.65 m): flanged inlet, valve, riser beside the lift frame, hose to the
    # water-cooled cover jacket nozzle.
    pipe(b,'Coolant_inlet_main',[port_back('coolant_in'),(2.0,.65,2.30),(1.62,.65,2.30),(1.62,5.25,2.30),(.97,5.25,2.30)],.06,stainless,bend=.22)
    valve(b,'Coolant_isolating_valve',(2.0,.65,3.80),'z',.06,'y',.22,.12,iron)
    b.box('Coolant_pipe_shoe',(2.0,.30,4.40),(.16,.52,.14),refractory)
    b.box('Coolant_riser_clamp',(1.49,3.0,2.30),(.20,.08,.08),iron)
    flange(b,'Coolant_hose_flange',(.95,5.25,2.30),'x',.11,.04,6)
    pipe(b,'Cover_cooling_hose',[(.93,5.25,2.30),(.70,5.33,1.60),(.46,5.27,.80),(.40,5.25,.54)],.045,cable_black,bend=.25)
    cover_parts.append(lambda: b.cyl('Cover_cooling_nozzle',(.40,5.21,.52),.07,.14,stainless,n=8))
    moving(b,'CoverLift',(0,4.46,0),lambda: [fn() for fn in cover_parts])
    # Robot sampling cell on a raised platform south-west of the cover: probe robot, magazine, glass guards.
    platform(b,'Robot_platform',-2.35,-.55,2.15,3.05,3.30,iron)
    for x in (-2.25,-.65):
        for z in (2.22,2.98): column(b,'Robot_platform_post',x,z,.10,3.24,.12,blue,base=False)
    handrail(b,'Robot_platform_rail',[(-.55,2.15),(-.55,3.05)],3.30,1.05,stainless)
    ladder(b,'Robot_platform_ladder',-2.52,2.60,.10,3.30,'x',.40,stainless)
    for p,size in (((-1.45,3.86,3.03),(1.70,1.00,.03)),((-2.33,3.86,2.60),(.03,1.00,.86))):
        b.box('Robot_glass_guard',p,size,glass,bevel=0)
        b.box('Guard_frame_top',(p[0],4.38,p[2]),(size[0]+.04 if size[0]>.1 else .05,.04,size[2]+.04 if size[2]>.1 else .05),stainless,bevel=0)
    base=Vector((-.95,3.30,2.72))
    b.cyl('Robot_base',tuple(base+Vector((0,.12,0))),.26,.24,robot_orange,n=lod_pick(b,16,10,8))
    shoulder=base+Vector((0,.62,0)); elbow=Vector((-.70,4.60,2.05)); wrist=Vector((-.40,4.95,1.55)); tip=Vector((-.10,4.86,1.05))
    b.box('Robot_turret',tuple(base+Vector((0,.40,0))),(.34,.34,.34),robot_orange)
    b.beam('Robot_upper_arm',tuple(shoulder),tuple(elbow),.26,robot_orange)
    b.beam('Robot_forearm',tuple(elbow),tuple(wrist),.19,robot_orange)
    b.cyl('Robot_elbow_joint',tuple(elbow),.13,.24,robot_orange,axis='x',n=lod_pick(b,12,8,6))
    b.cyl('Robot_shoulder_joint',tuple(shoulder),.16,.30,robot_orange,axis='x',n=lod_pick(b,12,8,6))
    b.beam('Robot_probe_lance',tuple(wrist),tuple(tip),.05,stainless)
    # Clearance: every robot link stays at least 50 mm off the lift-frame posts and beams.
    links=[(base,shoulder,.26),(shoulder,elbow,.16),(elbow,wrist,.13),(wrist,tip,.04)]
    members=[((sx*1.35,.10,sz*2.30),(sx*1.35,5.88,sz*2.30),.13) for sx in (-1,1) for sz in (-1,1)]
    members+=[((sx*1.35,5.95,-2.39),(sx*1.35,5.95,2.39),.11) for sx in (-1,1)]+[((-1.43,5.95,sz*2.30),(1.43,5.95,sz*2.30),.10) for sz in (-1,1)]+[((0,5.95,-2.37),(0,5.95,2.37),.11)]
    worst=min(segment_gap(p0,p1,q0,q1)-r1-r2 for p0,p1,r1 in links for q0,q1,r2 in members)
    assert worst>=.05,'sampling robot within %.3f m of the lift frame'%worst
    print('ROBOT_CLEARANCE',SPEC['id'],b.lod,'min %.3f m'%worst)
    cover_parts.append(lambda: span(b,'Cover_sampling_port',(-.02,4.78,.86),(-.14,4.90,1.02),.30,.22,stainless))
    plate(b,'Probe_magazine',(-2.00,3.62,2.40),(.40,.64,.36),stainless)
    if not far(b):
        for i in range(5): b.cyl('Probe_cartridge',(-2.12+i*.06,4.00,2.40),.02,.20,cabinet_grey,n=6)
    plate(b,'Robot_controller',(-1.85,.62,3.40),(.60,1.04,.40),cabinet_grey)
    b.box('Controller_led',(-1.85,1.02,3.61),(.44,.04,.02),led_teal,bevel=0)
    plate(b,'Cable_trench_cover',(-1.85,.12,3.85),(.40,.04,.36),iron)
    pipe(b,'Controller_supply_cable',[(-1.85,.14,3.85),(-1.85,.40,3.62)],.03,cable_black,bend=.1)
    pipe(b,'Robot_cable',[(-1.85,1.14,3.30),(-1.85,1.60,3.05),(-2.25,2.00,3.05),(-2.25,3.20,2.98),(-1.60,3.30,2.70),(-1.22,3.33,2.72)],.03,cable_black,bend=.15)

G4_TAPHOLE=((0,1.27,.98),(0,1.41,1.22))

def g4_pose():
    (_,dy1,dz1)=G4_TAPHOLE[1]; best=None
    for a10 in range(600,1101):
        a=a10/10; p=tilt_point((0,G4_TY+dy1,dz1),G4_TY,a)
        if p.z>0 and (best is None or abs(p.y-1.46)<abs(best[1].y-1.46)): best=(a,p)
    return best

G4_COVER_LIFT=.30

def process_chamber_g4(b):
    moving(b,'Tilt',(0,G4_TY,0),lambda: g4_vessel(b))
    pose,tip=g4_pose()
    lip=Vector((0,tip.y-.13,tip.z))
    print('G4_TAPPING_POSE',round(pose,1),'lip',tuple(round(v,3) for v in lip))
    g4_static(b,lip)
    if b.lod=='medium':
        cover=('Cover_clamp','Sealed_cover','Cover_lift_rod','Cover_lift_lug','Cover_heat_nozzle','Cover_fume_nozzle','Cover_thermocouple','Cover_temperature','Cover_sampling','Cover_cooling_nozzle','Cover_additions_port')
        swing_check(b,'Tilt_',G4_TY,list(range(-180,181,15)),exclude=('Trunnion_bearing','Bearing_pedestal','Rotary_union','Drive_gearbox','Converter_foundation','Tap_stream')+cover)
        lift_then_tilt_check(b,'Tilt_',cover,G4_COVER_LIFT,G4_TY,list(range(-180,181,15)))

BUILD={'process_chamber_g2':process_chamber_g2,'process_chamber_g3':process_chamber_g3,'process_chamber_g4':process_chamber_g4}
def finished_module(b):
    BUILD[SPEC['id']](b)
    from metallurgy_finishes import apply
    apply(b,project,SPEC,'process_chambers',a.output)

export_candidate(finished_module,port_markers())
