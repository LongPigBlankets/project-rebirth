"""Build and render the approved regular utility drone in background Blender."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

OUT = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
asset = bpy.data.collections.new('Utility drone | regular')
studio = bpy.data.collections.new('Review studio')
scene.collection.children.link(asset)
scene.collection.children.link(studio)
rng = random.Random(143)
V = Vector

def empty(name, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    asset.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.empty_display_size = .018
    return ob

root = empty('Drone_regular')
root['forward_blender'] = '-Y'
root['reference'] = 'drone-regular-v1.png'

def finish(name, low, high, metal, rough, frequency=34, grain=.12):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*high, 1)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    nodes, link = tree.nodes, tree.links.new
    coords = nodes.new('ShaderNodeTexCoord')
    coords.object = root
    noise = nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = frequency
    noise.inputs['Detail'].default_value = 4.2
    link(coords.outputs['Object'], noise.inputs['Vector'])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .27
    ramp.color_ramp.elements[0].color = (*low, 1)
    ramp.color_ramp.elements[1].position = .60
    ramp.color_ramp.elements[1].color = (*high, 1)
    link(noise.outputs['Fac'], ramp.inputs[0])
    link(ramp.outputs[0], bs.inputs['Base Color'])
    if grain:
        fine = nodes.new('ShaderNodeTexNoise')
        fine.inputs['Scale'].default_value = 1600
        link(coords.outputs['Object'], fine.inputs['Vector'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = grain
        bump.inputs['Distance'].default_value = .00036
        link(fine.outputs['Fac'], bump.inputs['Height'])
        link(bump.outputs[0], bs.inputs['Normal'])
    return m

cream = finish('Warm ivory | worn powder coat', (.48,.393,.295),(.685,.571,.443),.25,.55,64)
cream2 = finish('Ivory | service panels',(.53,.447,.341),(.723,.606,.467),.26,.51,82)
ochre = finish('Ochre enamel | access hatch',(.34,.142,.022),(.47,.205,.028),.27,.51,200)
graphite = finish('Graphite enamel | cast alloy',(.031,.029,.027),(.054,.050,.045),.57,.49,70)
dark = finish('Slotted elastomer and seams',(.009,.009,.009),(.026,.023,.019),.03,.69)
shaft = finish('Machined dark steel',(.085,.075,.062),(.19,.175,.15),.69,.39)
bronze = finish('Thrust bearing | aged bronze',(.10,.062,.028),(.29,.205,.10),.78,.39)
composite = finish('Rotor | satin graphite composite',(.051,.049,.050),(.069,.067,.069),.23,.45,125)
tip = finish('Abraded pale rotor tips',(.31,.25,.19),(.60,.52,.39),.33,.61,230)
rubbed = finish('Exposed primer | small edge chips',(.17,.11,.067),(.34,.27,.19),.52,.60,230)
glass = finish('Optics | smoked violet blue',(.009,.012,.018),(.024,.025,.039),.55,.09,14,0)
glass.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value = .8
floor_mat = finish('Studio | warm stone',(.253,.223,.201),(.290,.260,.240),0,.84,8)

def mesh(name, verts, faces, material, bevel=0, parent=None, collection=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    ob = bpy.data.objects.new(name, data)
    (collection or asset).objects.link(ob)
    ob.parent = root if parent is None else parent
    data.materials.append(material)
    if bevel:
        b = ob.modifiers.new('Machined edge radius','BEVEL')
        b.width, b.segments = bevel, 3
        n = ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
        n.keep_sharp = True
    return ob

def loft(name, rings, mat, bevel=0, parent=None):
    n = len(rings[0])
    verts = [v for ring in rings for v in ring]
    faces = [tuple(reversed(range(n)))]
    for i in range(len(rings)-1):
        for j in range(n):
            a, b = i*n+j, i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(len(verts)-n,len(verts))))
    return mesh(name,verts,faces,mat,bevel,parent)

def rect(w,h,cut):
    a,b=w/2,h/2
    return [(-a+cut,-b),(a-cut,-b),(a,-b+cut),(a,b-cut),(a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-b+cut)]

def axes(u,v):
    u,v=V(u).normalized(),V(v).normalized()
    return u,v,u.cross(v).normalized()

def plate(name, centre, uv, w,h,thick,cut,mat,radius=.0008):
    u,v,n=uv
    rings=[[V(centre)+u*x+v*y+n*z for x,y in rect(w,h,cut)] for z in (-thick/2,thick/2)]
    return loft(name,rings,mat,radius)

def cylinder(name,a,b,r,mat,sides=24,r2=None,bevel=.0006,parent=None):
    a,b=V(a),V(b)
    axis=(b-a).normalized()
    u=axis.cross(V((0,1,0)) if abs(axis.y)<.9 else V((1,0,0))).normalized()
    v=axis.cross(u)
    rings=[[p+rad*(u*math.cos(j*math.tau/sides)+v*math.sin(j*math.tau/sides)) for j in range(sides)] for p,rad in [(a,r),(b,r if r2 is None else r2)]]
    ob=loft(name,rings,mat,bevel,parent)
    if sides>9:
        for poly in list(ob.data.polygons)[1:-1]:
            poly.use_smooth=True
    return ob

def screw(p,normal,r=.0032):
    n=V(normal); p=V(p)
    cylinder('Captive screw head',p,p+n*.0014,r,shaft,16)
    cylinder('Hex socket',p+n*.00140,p+n*.00147,r*.47,dark,6,bevel=0)

def beam(name,a,b,w,h,mat):
    d=(V(b)-V(a)).normalized()
    u=V((0,0,1)).cross(d).normalized()
    v=d.cross(u)
    return loft(name,[[V(p)+u*x+v*y for x,y in rect(w,h,.0025)] for p in (a,b)],mat,.0017)

# Octagonal hull profiles. Each wall is a separate folded sheet with an actual seam.
def outline(width,front,back,cut,z):
    return [(x, (front+back)/2+y,z) for x,y in rect(width,back-front,cut)]

profiles = [outline(*row) for row in [
    (.265,-.185,.185,.026,.152), (.327,-.223,.212,.038,.174),
    (.344,-.234,.218,.040,.225), (.291,-.126,.179,.032,.393)]]
loft('Dark gasketed instrument tub',profiles,dark,.003)
for tier in range(len(profiles)-1):
    for j in range(8):
        k=(j+1)%8
        verts=[V(profiles[tier][j]),V(profiles[tier][k]),V(profiles[tier+1][k]),V(profiles[tier+1][j])]
        cen=sum(verts,V((0,0,0)))/4
        normal=(verts[1]-verts[0]).cross(verts[3]-verts[0]).normalized()
        face=[cen+(pt-cen)*.982+normal*.0011 for pt in verts]
        loft('Pressed ivory hull | strip %d face %d'%(tier,j),[face,[v+normal*.0024 for v in face]],cream,.0011)
top=axes((1,0,0),(0,1,0))
plate('Roof crown', (0,.0265,.393),top,.291,.305,.005,.032,cream,.0018)
plate('Roof service seal',(.010,.039,.396),top,.205,.210,.002,.019,dark)
plate('Roof maintenance lid',(.010,.039,.398),top,.202,.207,.003,.018,cream2,.0015)
for x in (-.072,.091):
    for y in (-.042,.121): screw((x,y,.400),top[2])
for x in (-.120,.120):
    for y in (-.082,.144): screw((x,y,.396),top[2],.0028)
cylinder('Antenna ferrule',(.088,.145,.395),(.088,.145,.404),.013,shaft)
cylinder('Short rubber telemetry cap',(.088,.145,.403),(.088,.145,.429),.009,dark,r2=.0065,bevel=.002)

# Front sloping door, hinge knuckles and inset pull.
front=axes((1,0,0),(0,.108,.168))
u,v,n=front
door=V((-.006,-.180,.309))+n*.004
def at(centre,uv,x,y,z=0):
    return V(centre)+uv[0]*x+uv[1]*y+uv[2]*z
plate('Access hatch | continuous dark seal',door,front,.237,.164,.004,.012,dark)
plate('Ochre front access hatch',door+n*.0037,front,.232,.159,.004,.011,ochre,.0014)
for y in (-.042,.041):
    pt=at(door,front,-.111,y,.007)
    plate('Hinge leaf on hatch',pt,front,.024,.024,.003,.002,shaft)
    plate('Hinge leaf on hull',pt-u*.017,front,.012,.020,.003,.0014,graphite)
    for lo,hi in [(-.014,-.006),(-.005,.005),(.006,.014)]:
        cylinder('Hinge knuckle',pt+v*lo-u*.008+n*.002,pt+v*hi-u*.008+n*.002,.0032,shaft,16)
    screw(pt+u*.005,n,.0018)
pull=at(door,front,.085,-.044,.006)
for width,height,z,mat in [(.027,.040,0,shaft),(.021,.034,.0014,dark),(.011,.024,.0022,graphite)]:
    plate('Recessed flush pull',pull+n*z,front,width,height,.002,.0026,mat)
for x in (-.108,.105):
    for y in (-.068,.067): screw(at(door,front,x,y,.0058),n,.0021)

# Split side service covers, slatted ventilation, retaining screws.
for s in (-1,1):
    side=axes((0,s,0),(-s*.0265,0,.168))
    sn=side[2]
    for yc, length in [(-.088,.133),(.077,.165)]:
        c=V((s*.17,yc,.239))+sn*.0007
        # Lower service plates run on the almost vertical lower tub.
        lower=axes((0,s,0),(0,0,1))
        c=V((s*.172,yc,.217))
        plate('Bay cover gasket',c,lower,length,.080,.004,.007,dark)
        plate('Removable lower cheek panel',c+lower[2]*.0026,lower,length-.002,.077,.0033,.006,cream2)
        for dx in (-1,1):
            for dz in (-1,1):
                screw(at(c,lower,dx*(length/2-.009),dz*.030,.0046),lower[2],.0026)
    vent=V((s*.1518,.068,.354))+sn*.0038
    plate('Pressed ventilation surround',vent,side,.130,.045,.005,.0045,cream2)
    plate('Recess behind side louvres',vent+sn*.0032,side,.119,.037,.002,.002,dark)
    for k in range(3):
        p=at(vent,side,0,-.012+k*.012,.005)
        plate('Raised return on pressed louvre',p,side,.114,.004,.005,.001,graphite)
    latch=V((s*.177,.117,.214))
    plate('Side tool catch',latch,lower,.019,.030,.003,.003,shaft)
    plate('Side catch recess',latch+lower[2]*.002,lower,.012,.022,.002,.002,dark)

nose=axes((1,0,0),(0,-.011,.051))
for x,w in [(0,.070),(-.113,.032),(.113,.032)]:
    c=V((x,-.229,.200))+nose[2]*.003
    plate('Inset bumper vent lip',c,nose,w,.019,.004,.0027,graphite)
    plate('Shadow behind intake',c+nose[2]*.0023,nose,w-.005,.014,.002,.0018,dark)
    if x==0:
        for h in (-.004,.001,.006):
            plate('Front intake slat',at(c,nose,0,h,.004),nose,w-.005,.002,.002,.0006,shaft)
    else:
        screw(at(c,nose,w/2+.006,0,.001),nose[2],.0026)

# Sparse edge chips are fine, irregular exposed lips rather than flat decals all over.
def flecks(centre,uv,w,h,num):
    vertices=[]; polys=[]
    for _ in range(num):
        horizontal=rng.random()<.63
        if horizontal:
            x=rng.uniform(-.44,.44)*w; y=rng.choice([-1,1])*(h/2-rng.uniform(.001,.005))
        else:
            x=rng.choice([-1,1])*(w/2-rng.uniform(.001,.005)); y=rng.uniform(-.42,.42)*h
        length=rng.uniform(.0010,.0053); width=rng.uniform(.00025,.00088)
        ids=[]
        for a,b in [(-1,0),(-.25,-.78),(.65,-.42),(1,.18),(-.35,.88)]:
            dx,dy=(a*length,b*width) if horizontal else (b*width,a*length)
            ids.append(len(vertices));vertices.append(at(centre,uv,x+dx,y+dy))
        polys.append(ids)
    mesh('Chipped enamel along exposed edge',vertices,polys,rubbed)
flecks(door+n*.00588,front,.226,.154,69)
flecks(V((.010,.039,.39958)),top,.199,.204,36)

# Light tooling scratches and screw heads follow the upper formed sheets.
for j in (1,2,3,4,5,6,7):
    k=(j+1)%8
    lo0,lo1=V(profiles[2][j]),V(profiles[2][k])
    hi0,hi1=V(profiles[3][j]),V(profiles[3][k])
    sheet_n=(lo1-lo0).cross(hi0-lo0).normalized()
    for along in (.085,.915):
        for up in (.069,.927):
            point=lo0.lerp(lo1,along).lerp(hi0.lerp(hi1,along),up)
            screw(point+sheet_n*.0039,sheet_n,.00275)
    if j in (2,4,6):
        verts=[]; faces=[]
        for _ in range(75):
            along=rng.uniform(.02,.98)
            up=rng.choice([rng.uniform(.015,.060),rng.uniform(.94,.983)])
            a=lo0.lerp(lo1,along).lerp(hi0.lerp(hi1,along),up)+sheet_n*.0038
            tangent=(lo1-lo0).normalized()
            vertical=sheet_n.cross(tangent)
            length=rng.uniform(.001,.0065); wd=rng.uniform(.00018,.00075)
            start=len(verts)
            verts.extend([a-tangent*length,a+vertical*wd,a+tangent*length*.62,a-vertical*wd*.30])
            faces.append(tuple(range(start,start+4)))
        mesh('Fine chips on panel hem',verts,faces,rubbed)
for sign in (-1,1):
    corner=V(profiles[2][0 if sign<0 else 1])
    screw(corner+V((0,-.0035,.006)),front[2],.0033)

# Feet and splayed struts. End collars and bolted saddle joints follow each tube.
for s in (-1,1):
    x=s*.183
    cylinder('Tubular landing runner',(x,-.231,.012),(x,.236,.012),.012,graphite,32,bevel=.002)
    for sign in (-1,1):
        cylinder('Replaceable skid toe',(x,sign*.213,.0123),(x,sign*.235,.0123),.0123,dark,32,bevel=.002)
        cylinder('Toe wear collar',(x,sign*.196,.0131),(x,sign*.204,.0131),.0131,shaft)
        foot=V((x,sign*.163,.015)); shoulder=V((s*.130,sign*.122,.169))
        delta=shoulder-foot
        cylinder('Splayed leg',foot,shoulder,.0095,graphite)
        cylinder('Lower leg socket',foot,foot+delta*.18,.0128,shaft)
        cylinder('Upper clamp sleeve',shoulder-delta*.20,shoulder,.0141,graphite)
        cylinder('Bushed leg pivot',shoulder-V((.012,0,0)),shoulder+V((.012,0,0)),.014,shaft)
        screw(foot+V((s*.011,0,.008)),(s,0,0),.0034)

# Inspection camera with a suspended yaw ring, two trunnions and a coated convex lens.
cylinder('Yaw isolator',(0,-.093,.144),(0,-.093,.159),.041,graphite)
cylinder('Yaw bearing',(0,-.093,.135),(0,-.093,.146),.033,shaft)
plate('Gimbal bridge',(0,-.100,.133),top,.119,.065,.012,.008,graphite)
for s in (-1,1):
    beam('Camera gimbal cheek',(s*.056,-.094,.133),(s*.056,-.108,.089),.011,.015,shaft)
    cylinder('Pitch trunnion',(s*.044,-.109,.090),(s*.064,-.109,.090),.0126,graphite)
    screw((s*.064,-.109,.090),(s,0,0),.0033)
cam_face=axes((1,0,0),(0,0,1))
plate('Survey camera body',(0,-.110,.090),cam_face,.092,.072,.062,.009,graphite,.003)
plate('Camera bezel surround',(0,-.143,.090),cam_face,.087,.068,.006,.008,shaft)
for rad,y1,y2,mat in [(.032,-.145,-.153,dark),(.028,-.152,-.157,graphite),(.024,-.155,-.1575,dark),(.020,-.157,-.159,glass),(.0155,-.159,-.1604,glass)]:
    cylinder('Coaxial lens housing',(0,y1,.090),(0,y2,.090),rad,mat,48)
# A dished optical stack catches highlights around the outside of the convex glass.
for rad, depth, height, mat in [(.0193,.0024,.090,glass),(.011,.0034,.090,glass)]:
    rings=[]
    for j in range(9):
        angle=(j/8)*math.pi*.499
        rings.append([(rad*math.cos(angle)*math.cos(i*math.tau/48),
                       -.158-depth*math.sin(angle),
                       height+rad*math.cos(angle)*math.sin(i*math.tau/48)) for i in range(48)])
    ob=loft('Domed objective lens',rings,mat)
    for face in ob.data.polygons: face.use_smooth=True
for x in (-.035,.035):
    for z in (.065,.115): screw((x,-.1465,z),(0,-1,0),.0022)

# Interrupted bell skirt with genuine windows through the metal to an inset core.
def vent_ring(name,c,r,low,high,count,opening):
    cx,cy=c; vs=[];fs=[]
    for j in range(count):
        angles=[(j+(1-opening)*k/5)*math.tau/count for k in range(6)]
        a=len(vs)
        for angle in angles:
            for rr,z in [(r,low),(r,high),(r-.0025,high),(r-.0025,low)]:
                vs.append((cx+rr*math.cos(angle),cy+rr*math.sin(angle),z))
        for k in range(5):
            for h in range(4):
                i=a+4*k+h; nxt=a+4*k+(h+1)%4
                fs.append((i,i+4,nxt+4,nxt))
        fs.extend([(a+3,a+2,a+1,a),tuple(a+20+i for i in range(4))])
    return mesh(name,vs,fs,graphite,.00048)

def blade(pivot,side,hand):
    # Tapered, twisted section with a slight sweep and a worn pale tip.
    stations=[(.009,.0065,.000,.0010,.0023),(.025,.009,.000,.0020,.0023),
              (.050,.013,.002,.0040,.0024),(.085,.018,.006,.0046,.0024),
              (.135,.019,.012,.0032,.0020),(.183,.015,.018,.0022,.0016),
              (.200,.013,.020,.0016,.0014),(.208,.010,.021,.0013,.0011),(.212,.006,.021,.001,.0009)]
    rings=[]
    for r,chord,sweep,twist,depth in stations:
        ring=[]
        for t,h in [(-1,0),(-.74,.8),(-.22,1),(.73,.57),(1,.04),(.65,-.4),(-.32,-.50),(-.80,-.37)]:
            ring.append((side*r,side*hand*(sweep+t*chord),.0017-t*twist+h*depth))
        rings.append(ring)
    ob=loft('Blade | swept composite',rings,composite,.00038,pivot)
    ob.data.materials.append(tip)
    for i,poly in enumerate(ob.data.polygons):
        if i>1+(len(stations)-3)*8:
            poly.material_index=1
    return ob

# The longer instrument bay places the mounts ahead of the front and rear service doors.
for part in asset.objects:
    if part.type == 'MESH':
        part.data.transform(Matrix.Diagonal((1,1.15,1,1)))
hub_xy=[]
for sx in (-1,1):
    for sy in (-1,1):
        x,y=sx*.389,sy*.388
        hub_xy.append(V((x,y)))
        label=('Front' if sy<0 else 'Rear')+(' left' if sx<0 else ' right')
        a=V((sx*.147,sy*.158,.255)); b=V((x,y,.280))
        direction=(b-a).normalized()
        beam(label+' | main square boom',a,b,.038,.039,graphite)
        beam(label+' | hull socket',a-direction*.010,a+direction*.074,.055,.056,graphite)
        beam(label+' | distal clevis',b-direction*.085,b,.048,.054,graphite)
        across=V((-direction.y,direction.x,0)).normalized()
        for centre,width in [(a+direction*.052,.019),(b-direction*.060,.016)]:
            for ij in (-1,1):
                screw(centre+across*width*ij+V((0,0,.0275)),(0,0,1),.0035)
        def drum(name,r,z1,z2,mat,r2=None):
            return cylinder(label+' | '+name,(x,y,z1),(x,y,z2),r,mat,48,r2,bevel=.0011)
        drum('underside cap',.037,.222,.235,graphite,.047)
        drum('fan core',.044,.235,.260,dark)
        vent_ring(label+' | ventilated lower cage',(x,y),.051,.236,.260,12,.28)
        drum('lower bell flange',.052,.259,.265,shaft)
        drum('cast motor body',.052,.264,.299,graphite)
        drum('horizontal casting seam',.051,.299,.301,dark)
        drum('upper casting',.051,.301,.313,graphite)
        drum('shadow behind cooling ports',.046,.312,.328,dark)
        vent_ring(label+' | upper cooling slots',(x,y),.051,.312,.328,9,.20)
        drum('bell shoulder',.051,.328,.340,graphite,.046)
        drum('raised bearing shield',.046,.340,.347,shaft,.025)
        drum('hub isolator',.024,.346,.353,dark)
        drum('thrust washer',.023,.352,.356,bronze)
        drum('drive shaft',.009,.353,.370,shaft)
        for k in range(6):
            ang=k*math.tau/6
            outward=V((math.cos(ang),math.sin(ang),0))
            screw(V((x,y,.282))+outward*.052,outward,.0024)
        for k in range(4):
            angle=k*math.pi/2+math.pi/4
            screw((x+.039*math.cos(angle),y+.039*math.sin(angle),.342),(0,0,1),.0021)
        pivot=empty(label+' rotor pivot',root,(x,y,.365))
        pivot['axis']='local Z'
        pivot.rotation_euler.z=math.radians(71 if sx*sy<0 else -13)
        for sign in (-1,1): blade(pivot,sign,sx*sy)
        cylinder('Rotor drive boss',(0,0,-.008),(0,0,.002),.014,graphite,parent=pivot)
        clamp=plate('Twin stud blade clamp',(0,0,.005),top,.045,.020,.006,.006,shaft)
        clamp.parent=pivot
        for off in (-.014,.014):
            cylinder('Rotor clamp bolt',(off,0,.008),(off,0,.011),.005,graphite,6,parent=pivot)
        # Each rotor may turn a full revolution without meeting the next rotor.
for i,xy in enumerate(hub_xy):
    assert all((xy-pt).length>.424 for pt in hub_xy[i+1:])
    assert (xy-V((math.copysign(.172,xy.x),math.copysign(.218,xy.y)))).length>.212

# Raise the full assembly uniformly in Z to the brief's 0.45 m height, leaving
# local rotor axes upright and the skids tangent to the support plane.
height_scale=.450/.429
for part in asset.objects:
    part.location.z *= height_scale
    if part.type == 'MESH':
        part.data.transform(Matrix.Diagonal((1,1,height_scale,1)))

# Studio rig lives outside the editable vehicle collection.
ground=mesh('Review floor',[(-10,-10,-.0006),(10,-10,-.0006),(10,10,-.0006),(-10,10,-.0006)],[(0,1,2,3)],floor_mat,collection=studio)
ground.parent=None
def look(ob,target):
    ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()

def area(name,position,power,size,colour):
    data=bpy.data.lights.new(name,'AREA'); data.energy=power;data.shape='DISK';data.size=size;data.color=colour
    ob=bpy.data.objects.new(name,data);studio.objects.link(ob);ob.location=position;look(ob,(0,0,.19))
area('Large softbox | front left',(-1.5,-2.0,2.9),132,2.25,(1,.91,.81))
area('Sky fill | right',(2,-.70,1.65),77,2.0,(.86,.92,1))
area('Soft edge | rear',(.5,2.1,2.5),126,1.75,(1,.94,.85))
world=bpy.data.worlds.new('Soft studio ambient');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.58,.61,.65,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.35
data=bpy.data.cameras.new('Review lens');cam=bpy.data.objects.new('Front three-quarter',data);studio.objects.link(cam)
cam.location=(.85,-1.92,.98);look(cam,(0,-.030,.192));data.type='PERSP';data.lens=51;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=60;scene.cycles.use_denoising=True
scene.render.resolution_x=1536;scene.render.resolution_y=1024;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.render.filepath='//../renders/drone-regular-v1.png'
bpy.context.preferences.filepaths.save_version=0
for screen in bpy.data.screens:
    for space_area in screen.areas:
        if space_area.type=='VIEW_3D':
            space_area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.view_layer.update()
print('Editable vehicle objects:',len(asset.objects),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'builds/drone-regular-v1.blend'),compress=True)
bpy.ops.render.render(write_still=True)
