"""Build a separate damaged flatbed from the owner-approved regular v4."""
from pathlib import Path
import math
import random
import bmesh
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
approved=base/'builds/flatbed-regular-v4.blend'
bpy.ops.wm.open_mainfile(filepath=str(approved))
scene=bpy.context.scene
trailer=bpy.data.objects['Trailer | kingpin pivot']
tractor=bpy.data.objects['Tractor']
collection=bpy.data.collections['Articulated truck | regular']
collection.name='Articulated truck | damaged'
root=bpy.data.objects['Flatbed_regular'];root.name='Flatbed_damaged'
root['condition']='damaged'
root['approved_base']=approved.name
img=bpy.data.images.load(str(base/'concepts/flatbed-damaged-v1.png'))
img.pack()
rng=random.Random(124)
to_design=tractor.matrix_world.inverted()
def centre(ob):
    pts=[to_design@ob.matrix_world@Vector(v) for v in ob.bound_box]
    return sum(pts,Vector((0,0,0)))/8
def design_matrix(ob):
    return to_design@ob.matrix_world
def surface(name,color,metal=0,rough=.65):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    return m
def sample_material(name,metal,rough):
    m=surface(name,(.34,.25,.15),metal,rough)
    nt=m.node_tree; im=nt.nodes.new('ShaderNodeTexImage');im.image=img
    nt.links.new(im.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m
def apply_uv(ob,pixels):
    uv=ob.data.uv_layers.active or ob.data.uv_layers.new(name='Panel colour')
    for loop in ob.data.loops:
        u,v=pixels[loop.vertex_index];uv.data[loop.index].uv=(u/2048,1-v/683)
def mesh(name,verts,faces,material,parent=trailer,bevel=0):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
    ob=bpy.data.objects.new(name,data);collection.objects.link(ob)
    ob.parent=parent;ob.matrix_parent_inverse=parent.matrix_world.inverted()@tractor.matrix_world
    data.materials.append(material)
    if bevel:
        mod=ob.modifiers.new('Rounded edges','BEVEL');mod.width=bevel;mod.segments=2
        mod=ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return ob
def beam(name,a,b,width,height,material,bevel=.004):
    a,b=Vector(a),Vector(b)
    tangent=(b-a).normalized()
    horizontal=tangent.cross(Vector((0,0,1)))
    if horizontal.length<.01:horizontal=Vector((1,0,0))
    horizontal.normalize();up=tangent.cross(horizontal).normalized()
    verts=[p+horizontal*i*width/2+up*j*height/2 for p in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    return mesh(name,verts,[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)],material,bevel=bevel)
def pin(name,x,y,z,r,length,material):
    verts=[(x+d,y+r*math.cos(j*math.tau/16),z+r*math.sin(j*math.tau/16)) for d in [-length/2,length/2] for j in range(16)]
    return mesh(name,verts,[tuple(reversed(range(16))),tuple(range(16,32))]+[(j,(j+1)%16,16+(j+1)%16,16+j) for j in range(16)],material,bevel=.0015)
def substitute_image(ob,slot):
    m=slot.material.copy();m.name=slot.material.name+' | damaged'
    for node in m.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image:node.image=img
    slot.material=m
    return m

# Strip the door and its drop glass out of the near aperture, keeping the
# cab pillars and roof rail. Bolt a salvage bracket from the mirror into the
# jamb so the lower mirror foot still bears on steel.
remove_parts=('Stamped cab door skin','Rolled lower door seam','Clear drop glass',
              'Flush glass seal','Pressed side window sill','Door latch pull','Recess for horizontal handle')
for ob in list(tractor.children):
    if ob.name.startswith(remove_parts) and centre(ob).x>0:
        bpy.data.objects.remove(ob,do_unlink=True)
rubber=bpy.data.materials['Deep recess and window seals']
jamb_steel=bpy.data.materials['Chassis | dark iron']
def cab_plate(name,outline,thick,material):
    points=[Vector(p) for p in outline];n=len(points)
    return mesh(name,points+[p+Vector((-thick,0,0)) for p in points],
                [tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],
                material,tractor,.004)
cab_plate('Salvage mirror bracket fixed to the jamb',
          [(1.202,.214,2.106),(1.202,.502,2.101),(1.199,.511,2.222),
           (1.200,.405,2.233),(1.202,.231,2.273)],.038,jamb_steel)
cab_plate('Door sill | exposed folded return',
          [(1.189,.190,1.277),(1.189,.704,1.289),(1.189,1.136,1.490),
           (1.189,1.447,1.505),(1.189,1.447,1.465),(1.189,1.12,1.444),
           (1.189,.68,1.244),(1.189,.190,1.234)],.100,jamb_steel)
def tube(name,pts,r,material,closed=False):
    curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D'
    curve.bevel_depth=r;curve.bevel_resolution=2;curve.use_fill_caps=True
    spline=curve.splines.new('POLY');spline.points.add(len(pts)-1)
    for point,co in zip(spline.points,pts):point.co=(*co,1)
    spline.use_cyclic_u=closed
    ob=bpy.data.objects.new(name,curve);collection.objects.link(ob);ob.parent=tractor
    curve.materials.append(material)
    return ob
tarp=surface('Cobalt blue | weathered woven tarpaulin',(.019,.104,.34),.04,.52)
nt=tarp.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Sheen Weight'].default_value=.24
coord=nt.nodes.new('ShaderNodeTexCoord')
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=5.8;noise.inputs['Detail'].default_value=4
nt.links.new(coord.outputs['Object'],noise.inputs['Vector'])
ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.008,.044,.183,1);ramp.color_ramp.elements[1].color=(.050,.237,.58,1)
nt.links.new(noise.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
grain=nt.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=275
nt.links.new(coord.outputs['Object'],grain.inputs['Vector'])
bump_node=nt.nodes.new('ShaderNodeBump');bump_node.inputs['Strength'].default_value=.19;bump_node.inputs['Distance'].default_value=.0013
nt.links.new(grain.outputs[0],bump_node.inputs['Height']);nt.links.new(bump_node.outputs[0],bs.inputs['Normal'])
hem=surface('Doubled blue tarp binding',(.014,.077,.250),.02,.61)
mend=surface('Faded blue sewn repair',(.041,.151,.332),.01,.74)
thread=surface('Faded polyester thread',(.35,.47,.48),0,.83)
cord=surface('Weathered lashing cord',(.251,.202,.132),0,.87)
eyelet=surface('Dull brass eyelets',(.32,.22,.098),.68,.46)
def curtain(u,v):
    # Pulled-back upper leading corner leaves a triangular sight opening.
    lead=.236+.138*v+.458*v**3+.193*math.exp(-((v-.447)/.125)**2)
    back=1.465+.017*math.sin(5*v)
    y=lead+(back-lead)*u+.013*math.sin(5*u+7*v)*math.sin(math.pi*u)
    sill=1.269+.242*max(0,min(1,(y-.69)/.48))
    top=3.337-.046*math.sin(2*math.pi*u)**2
    z=sill*(1-v)+top*v
    z+=.045*(1-v)**5*math.sin(12*u+.4)
    x=1.205-.050*max(0,z-2.15)
    # Loose diagonal folds radiate from the upper forward fastening, then
    # broaden into softer drapery at the middle and lower hem.
    slack=math.sin(math.pi*u)**.62
    x+=.019+.048*slack*math.sin(math.pi*v)
    for pos,tilt,height,width in [(.15,.46,.052,.052),(.46,.28,.076,.087),
                                   (.83,-.23,.054,.063),(.98,-.13,.031,.041)]:
        t=(u-pos-tilt*(1-v)-.041*math.sin(4*v))/width
        x+=slack*(.33+.67*math.sin(.18+2.53*v))*height*(math.exp(-t*t)-.53*math.exp(-((t-1.32)/1.38)**2))
    x+=.016*slack*math.sin(16*u+5*v+1.1*math.sin(5*v))+.016*(1-v)**2*math.sin(22*u)
    return Vector((x,y,z))
def fabric_patch(name,u0,u1,v0,v1,cols,rows,material,lift=0):
    pts=[curtain(u0+(u1-u0)*i/cols,v0+(v1-v0)*j/rows)+Vector((lift,0,0)) for j in range(rows+1) for i in range(cols+1)]
    fs=[(k,k+1,k+cols+2,k+cols+1) for k in range(rows*(cols+1)) if k%(cols+1)<cols]
    ob=mesh(name,pts,fs,material,tractor)
    for p in ob.data.polygons:p.use_smooth=True
    return ob
cloth=fabric_patch('Blue tarp | tied cab doorway',0,1,0,1,68,62,tarp)
solid=cloth.modifiers.new('Fabric thickness','SOLIDIFY');solid.thickness=.002
fabric_patch('Top folded hem',0,1,.973,1,55,3,hem,.0025)
fabric_patch('Lower folded hem',0,1,0,.019,55,3,hem,.0025)
fabric_patch('Forward bound edge',0,.016,.017,.977,2,45,hem,.0025)
fabric_patch('Rear bound edge',.976,1,.017,.977,3,45,hem,.0025)
fabric_patch('Sewn tarp repair',.565,.822,.167,.279,16,10,mend,.004)
for v in (.174,.273):
    for i in range(15):
        u=.574+i*.0157
        tube('Mending stitch',[curtain(u,v)+Vector((.005,0,0)),curtain(u+.009,v)+Vector((.005,0,0))],.0014,thread)
# Tie each backed eyelet to a fixed stud on the header, the rear jamb or
# sill. The upper forward tie spans the open corner to the front header.
tie_points=[(.022,.982,(1.151,.627,3.398)),(.50,.985,(1.150,1.156,3.398)),(.981,.981,(1.150,1.497,3.397)),
            (.981,.562,(1.190,1.510,2.52)),(.977,.029,(1.194,1.511,1.548)),
            (.038,.038,(1.203,.234,1.284)),(.026,.453,(1.203,.493,2.183))]
for u,v,xyz in tie_points:
    middle=curtain(u,v);anchor=Vector(xyz);direction=Vector((1,0,0))
    for name,r,wire,material,dx in [('Eyelet reinforcement',.023,.006,hem,.002),('Rolled eyelet',.015,.0037,eyelet,.008)]:
        tube(name,[middle+Vector((dx,r*math.cos(i*math.tau/24),r*math.sin(i*math.tau/24))) for i in range(24)],wire,material,True)
    # A real metal stud crosses the skin and projects past the wrapped cord.
    tube('Cab lashing stud',[anchor-direction*.026,anchor+direction*.037],.009,jamb_steel)
    loop=[middle+Vector((.009,0,-.009)),middle+Vector((.023,.008,-.006)),
          middle.lerp(anchor,.54)+Vector((.029,.004,-.009)),anchor+Vector((.026,.010,-.005)),
          anchor+Vector((.028,.007,.009)),anchor+Vector((.025,-.009,.007)),
          middle.lerp(anchor,.48)+Vector((.026,-.006,-.008)),middle+Vector((.013,-.006,.006))]
    tube('Tarp tie | doubled cord',loop,.005,cord)

# The crack belongs to the windshield. Its coverage follows the glass UVs.
glass=bpy.data.objects['Laminated curved windscreen']
wind=substitute_image(glass,glass.material_slots[0])
wind.node_tree.nodes.get('Mix Shader').inputs[0].default_value=.27
# Crease the blue corner locally between the grille and the door seam. Keep
# the perimeter, glass and light openings on their approved mounting surfaces.
nose=bpy.data.objects['Pressed cab face and contoured lower bumper']
for slot in nose.material_slots:substitute_image(nose,slot)
def bump(u):
    return math.exp(-u*u)
def dent(p):
    x,y,z=p
    if x<=.69 or x>=1.21 or z<=1.30 or z>=2.21:return 0
    envelope=math.sin(math.pi*(x-.69)/.52)*math.sin(math.pi*(z-1.30)/.91)
    main=.090*bump((x-.965)/.19)*bump((z-1.76)/.33)
    folds=.052*bump((z-1.59-.73*(x-.91))/.050)-.033*bump((z-1.66-.70*(x-.91))/.040)+.034*bump((z-1.93+.53*(x-.98))/.052)
    return max(-.02,main+folds)*envelope
bm=bmesh.new();bm.from_mesh(nose.data)
ed=[e for e in bm.edges if any(v.co.x>.63 and 1.24<v.co.z<2.255 for v in e.verts)]
bmesh.ops.subdivide_edges(bm,edges=ed,cuts=4,use_grid_fill=True)
for v in bm.verts:v.co.y+=dent(v.co)
bm.to_mesh(nose.data);bm.free();nose.data.update()
# The guard pivots down at its original front mounting station. Short broken
# hangers and the exposed hole at the loose end show why it hangs diagonally.
steel=bpy.data.materials['Brushed galvanised rail']
iron=bpy.data.materials['Chassis | dark iron']
rust=surface('Exposed fracture | oxidised steel',(.147,.078,.046),.49,.72)
rail_skin=sample_material('Bent guard | abraded galvanised skin',.49,.58)
for ob in list(trailer.children):
    if ob.name.startswith(('Intact underrun rail','Underrun rail end closure','Underrun corner fastener','Side guard hanger')) and centre(ob).x>0:
        bpy.data.objects.remove(ob,do_unlink=True)
beam('Surviving guard bracket',(1.07,7.17,1.33),(1.14,7.17,.655),.082,.118,iron)
for yy,z in [(9.12,.94),(11.29,1.05)]:
    beam('Sheared guard bracket',(1.07,yy,1.33),(1.13,yy-.048,z),.069,.073,iron)
    beam('Torn end of bracket',(1.13,yy-.048,z+.014),(1.144,yy-.071,z-.032),.038,.055,rust)
start=Vector((1.155,7.16,.655));end=Vector((1.30,11.40,.105))
guard=beam('Hanging underrun channel',start,end,.074,.147,steel,.009)
# Apply the scraped face finish only to the visible face of the channel.
guard.data.materials.append(rail_skin)
uv=guard.data.uv_layers.new(name='Worn face')
for poly in guard.data.polygons:
    if poly.normal.x<.8:continue
    poly.material_index=1
    for li in poly.loop_indices:
        co=guard.data.vertices[guard.data.loops[li].vertex_index].co
        t=(co.y-start.y)/(end.y-start.y)
        h=(co.z-start.z-(end.z-start.z)*t)/.147
        uv.data[li].uv=((1087+t*458)/2048,1-(443+t*48-15*h)/683)
pin('Remaining guard pivot pin',1.19,7.17,.655,.036,.173,iron)
pin('Missing guard bolt | dark opening',1.339,11.315,.116,.014,.006,iron)
# Replace a length of each of the two outside boards with a lifted, jagged
# end. The open cleft exposes the real joists below the planks.
broken_wood=surface('Fresh splintered timber fibres',(.196,.12,.065),.01,.85)
deck_top=bpy.data.materials['Deck timber | weathered plank faces']
def wood_uv(x,y):
    t=.22+.70*(y-4.29)/(16-4.29);s=(x+1.225)/2.45
    return ((538+1293*t+190*s)/2048,1-(310-89*t+(28+2*t)*s)/683)
def board_piece(name,xmin,xmax,rows,material):
    verts=[];faces=[];topfaces=[]
    for bottom in [False,True]:
        for row in rows:
            for j,(y,z) in enumerate(row):
                verts.append((xmin+(xmax-xmin)*j/(len(row)-1),y,z-(.078 if bottom else 0)))
    stride=len(rows[0]);n=len(rows)*stride
    for i in range(len(rows)-1):
        for j in range(stride-1):
            k=i*stride+j;topfaces.append(len(faces))
            faces.extend([(k,k+1,k+stride+1,k+stride),(n+k+stride,n+k+stride+1,n+k+1,n+k)])
        for j in [0,stride-1]:
            k=i*stride+j;faces.append((k,k+stride,k+stride+n,k+n))
    for row in [0,len(rows)-1]:
        for j in range(stride-1):
            k=row*stride+j;faces.append((k,k+n,k+n+1,k+1))
    ob=mesh(name,verts,faces,material);ob.data.materials.append(deck_top);ob.data.materials.append(broken_wood)
    uv=ob.data.uv_layers.new(name='Weathered face')
    for i in topfaces:
        p=ob.data.polygons[i];p.material_index=1
        for li in p.loop_indices:
            x,y,z=verts[ob.data.loops[li].vertex_index];uv.data[li].uv=wood_uv(x,y)
    for poly in list(ob.data.polygons)[-2*(stride-1):]:poly.material_index=2
for ob in list(trailer.children):
    if not ob.name.startswith('Weathered deck plank'):continue
    c=centre(ob)
    if c.x<.89:continue
    p=[design_matrix(ob)@v.co for v in ob.data.vertices]
    lo=min(v.y for v in p);hi=max(v.y for v in p)
    if not lo<7.34<hi:continue
    xmin=min(v.x for v in p);xmax=max(v.x for v in p)
    cut=7.48 if c.x>1.07 else 7.83
    jag=[rng.uniform(-.068,.012) for j in range(10)]
    rows=[]
    for fraction in (0,.35,.64,.84,1.):
        row=[]
        for j,offset in enumerate(jag):
            y=lo if fraction==0 else cut-1.17+(1.17+offset)*fraction
            z=1.488+(.208 if c.x>1.07 else .157)*fraction**2*(.94+.12*j/9)
            row.append((y,z))
        rows.append(row)
    material=ob.data.materials[0];board_piece('Lifted and split deck plank',xmin,xmax,rows,material)
    # Expose torn fibres where the raised plank pulls free at its jagged end.
    # Each sliver starts embedded in the end grain and tapers independently.
    for j in (1,4,7):
        xx=xmin+(xmax-xmin)*j/9
        yy,zz=rows[-1][j]
        zz-=rng.uniform(.017,.051)
        wide=rng.uniform(.006,.012);length=rng.uniform(.047,.116)
        vv=[(xx-wide,yy-.022,zz-.006),(xx+wide,yy-.022,zz-.006),(xx,yy-.022,zz+.008),
            (xx+rng.uniform(-.007,.007),yy+length,zz+rng.uniform(.007,.032))]
        mesh('Torn grain at plank end',vv,[(0,2,1),(0,1,3),(1,2,3),(2,0,3)],broken_wood)
    if hi>cut+.1:
        board_piece('Remaining fractured deck plank',xmin,xmax,[[(cut+v+.030,1.488) for v in jag],[(hi,1.488)]*10],material)
    bpy.data.objects.remove(ob,do_unlink=True)
# Tear the rolled lip away from the riveted rail below it over this short run.
for ob in list(trailer.children):
    if not ob.name.startswith('Bed perimeter upper rolled edge') or centre(ob).x<0:continue
    bpy.data.objects.remove(ob,do_unlink=True)
    break
beam('Straight rolled edge | forward',(1.256,4.29,1.475),(1.256,6.37,1.475),.038,.024,steel)
beam('Straight rolled edge | aft',(1.256,7.51,1.475),(1.256,16,1.475),.038,.024,steel)
path=[(1.256,6.37,1.475),(1.256,6.70,1.488),(1.266,7.00,1.517),(1.284,7.24,1.553),(1.305,7.47,1.610)]
verts=[]
for x,y,z in path:
    verts.extend([(x-.019,y,z-.012),(x+.019,y,z-.012),(x+.019,y,z+.012),(x-.019,y,z+.012)])
faces=[(3,2,1,0),tuple(range(len(verts)-4,len(verts)))]
faces.extend((k+j,k+(j+1)%4,k+(j+1)%4+4,k+j+4) for k in range(0,len(verts)-4,4) for j in range(4))
mesh('Peeled steel lip',verts,faces,steel,bevel=.003)
# The board fasteners in the lifted ends pull out with the timber.
for ob in list(trailer.children):
    if ob.name.startswith('Countersunk deck fixing'):
        p=centre(ob)
        if p.x>1.07 and 7.36<p.y<7.47:ob.location.z+=.190
# Salvaged boards keep their original grain and fixing marks beneath the
# paint. The stripped, broken faces expose the unpainted timber.
def salvaged_finish(name,colour):
    mat=deck_top.copy();mat.name='Reclaimed boards | '+name
    nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    raw=bs.inputs['Base Color'].links[0].from_socket
    # Keep the photographic wood grain. Pigment coverage breaks up in long
    # streaks parallel to the actual plank rather than along the deck width.
    tex=nt.nodes.new('ShaderNodeTexCoord')
    scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(38,2.4,10);nt.links.new(tex.outputs['Object'],scale.inputs[0])
    weather=nt.nodes.new('ShaderNodeTexNoise');weather.inputs['Scale'].default_value=1.1
    weather.inputs['Detail'].default_value=4.5;nt.links.new(scale.outputs[0],weather.inputs['Vector'])
    mask=nt.nodes.new('ShaderNodeValToRGB')
    mask.color_ramp.elements[0].position=.30;mask.color_ramp.elements[0].color=(.05,.05,.05,1)
    mask.color_ramp.elements[1].position=.53;mask.color_ramp.elements[1].color=(.93,.93,.93,1)
    nt.links.new(weather.outputs[0],mask.inputs[0])
    grain=nt.nodes.new('ShaderNodeRGBToBW');nt.links.new(raw,grain.inputs[0])
    pigment=nt.nodes.new('ShaderNodeValToRGB')
    pigment.color_ramp.elements[0].color=(*(c*.43 for c in colour),1)
    pigment.color_ramp.elements[1].position=.42;pigment.color_ramp.elements[1].color=(*(min(1,c*1.42) for c in colour),1)
    nt.links.new(grain.outputs[0],pigment.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(mask.outputs[0],mix.inputs[0]);nt.links.new(raw,mix.inputs[1]);nt.links.new(pigment.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    return mat
finishes={key:salvaged_finish(key,col) for key,col in {
    'brick red':(.36,.058,.036),'old jade':(.047,.240,.168),'workshop blue':(.049,.150,.320),
    'mustard':(.430,.242,.043),'chalk grey':(.34,.365,.345)}.items()}
# Each entry is a row across the deck, from headboard to tail.
r,j,b,m,g='brick red','old jade','workshop blue','mustard','chalk grey'
layout=[(None,j,r),(b,None,None),(g,m,None),(None,None,b),(j,r,None),(None,g,m),
        (r,None,j),(None,b,g),(m,None,None),(b,j,r),(None,g,j),(r,None,b),(j,m,None)]
bpy.context.view_layer.update()
for ob in trailer.children:
    if not ob.name.startswith(('Weathered deck plank','Lifted and split deck plank','Remaining fractured deck plank')):continue
    p=centre(ob);row=min(12,max(0,int((p.x+1.2245)/(2.449/13))))
    first=4.29+3.2+(row%3)*.66
    second=4.29+7.6+((row*2)%3)*.54
    section=0 if p.y<first else 1 if p.y<second else 2
    finish=layout[row][section]
    if finish:
        for slot in ob.material_slots:
            if slot.material==deck_top:slot.material=finishes[finish]

scene.render.filepath='//../renders/flatbed-damaged-v2.png'
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/flatbed-damaged-v2.blend'),compress=True)
bpy.ops.render.render(write_still=True)
