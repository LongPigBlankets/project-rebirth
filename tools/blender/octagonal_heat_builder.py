"""Approved octagonal soot-vault. Metres; cardinal brick-only channels.
Blender --background --python this.py -- --kind heat_source --output DIR --project PROJECT
Editable source and three merged shipping LODs. No changes to gameplay/catalogue.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
shared=Path(project,'tools/blender/heat_pilot_builder.py').read_text()
exec(compile(shared.split('\nbake_surface(brick,')[0],'shared_baking','exec'))

def bake_masonry():
    # Authored generated albedo; micro-normal is deliberately restrained because
    # albedo luminance is not a physically measured height map.
    fn=shared[shared.index('def bake_surface('):shared.index('\nbake_surface(brick,')]
    fn=fn.replace("    color=ramp(nodes,links,mix.outputs[0],colors)", """    texture=nodes.new('ShaderNodeTexImage')
    source_path=os.path.join(a.project,'art_source/steelworks/octagonal/sooty_brick_source.png')
    texture.image=bpy.data.images.load(source_path); texture.image.pack()
    links.new(uv.outputs['UV'],texture.inputs['Vector']); color=texture.outputs['Color']""")
    fn=fn.replace("    links.new(noise[1],bump.inputs['Height']);", """    relief=nodes.new('ShaderNodeRGBToBW'); links.new(color,relief.inputs[0])
    links.new(relief.outputs[0],bump.inputs['Height']);""")
    scope=globals().copy(); exec(compile(fn,'masonry_bake','exec'),scope)
    scope['bake_surface'](brick,[(.1,(.1,.1,.1)),(.8,(.8,.8,.8))],.96,.004)
    brick.name='Vault_Brick'
bake_masonry()
bake_surface(iron,[(.14,(.012,.016,.017)),(.37,(.040,.044,.042)),(.65,(.10,.05,.025))],.83,.009); iron.name='Vault_Iron'
bake_surface(concrete,[(.13,(.07,.067,.059)),(.37,(.17,.155,.126)),(.65,(.26,.238,.20))],.98,.012); concrete.name='Vault_Stone'
dark.name='Vault_Charcoal'; ember.name='Vault_Ember'
# Keep the coating's darkness in the material, not only vertex attributes:
# Blender/Godot multi-surface exports can supply white colors on this surface.
dark.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.006,.006,.006,1)

AP=1.78; TOP=3.08; BASE=.10; HALF=AP*math.tan(math.pi/8)
CHANNEL_R=.64; CHANNEL_OUTER=.81; SPRING=1.00
FACES=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]

def paint(ob,material,uvfn=None,soot=True):
    mesh=ob.data
    bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(mesh); bm.free(); mesh.update()
    uv=mesh.uv_layers.new(name='Surface'); attr=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
    for face in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i])); axes=[i for i in range(3) if i!=axis]
        for li in face.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index].co; x,y,z=v.x,v.z,-v.y
            uv.data[li].uv=uvfn((x,y,z)) if uvfn else (v[axes[0]]*.8,v[axes[1]]*.8)
            color=(1,1,1,1)
            if soot and material==brick:
                # Coherent large soot sweep, with uneven fringes (not random bricks).
                wave=math.sin(x*5+z*3)*.10+math.sin(x*13-z*8)*.05
                upper=max(0,min(1,(y-1.05+wave)/1.75))
                front=max(0,1-abs(x)/1.40)*max(0,min(1,(-z-.8)/.7))
                burn=max(upper*.55,front*max(0,min(1,(y-.65)/1.2))*.65)
                if y>3.0: burn=.53+.08*math.sin(x*11+z*7)
                color=(1-burn*.96,1-burn*.84,1-burn*.63,1)
            attr.data[li].color=color
    return ob

def meshpart(b,name,points,faces,material=brick,uvfn=None,soot=True):
    mesh=bpy.data.meshes.new(name); mesh.from_pydata([xyz(p) for p in points],[],faces); mesh.update()
    return paint(b.k.obj(name,mesh,material),material,uvfn,soot)

def prism(b,name,quad,depth,normal,material=brick,uvfn=None):
    pts=[(p[0]-normal[0]*d,p[1],p[2]-normal[1]*d) for d in [0,depth] for p in quad]
    ob=meshpart(b,name,pts,FACES,material,uvfn)
    # End grain/coping UVs must have two dimensions, not a collapsed wall UV.
    for face in ob.data.polygons:
        if abs(face.normal.x*normal[0]-face.normal.y*normal[1])>.8: continue
        for li in face.loop_indices:
            v=ob.data.vertices[ob.data.loops[li].vertex_index].co
            ob.data.uv_layers.active.data[li].uv=(v.x*.8,v.y*.8) if abs(face.normal.z)>.8 else ((v.x*normal[0]-v.y*normal[1])*.8,v.z*.8)
    return ob

def panel(b,name,u0,u1,y0,y1,apothem,normal,depth=.18,material=brick):
    nx,nz=normal; tx,tz=-nz,nx
    q=[(nx*apothem+tx*u,y,nz*apothem+tz*u) for y in [y0,y1] for u in [u0,u1]]
    return prism(b,name,q,depth,normal,material,lambda p:((p[0]*tx+p[2]*tz)*.8,p[1]*.8))

def opening_width(y,r,spring,bottom):
    if y<bottom or y>=spring+r: return 0.0
    if y<=spring: return r
    return math.sqrt(max(0,r*r-(y-spring)**2))

def octagonal_body(b):
    rows={'near':20,'medium':10,'far':5}[b.lod]
    for side in range(8):
        angle=side*math.pi/4; normal=(math.cos(angle),math.sin(angle)); nx,nz=normal; tx,tz=-nz,nx
        # Side 6 is the north firing door; 0/2/4 are cardinal heat channels.
        r,spring,bottom=(.64,1.58,.68) if side==6 else ((CHANNEL_R,SPRING,.10) if side in [0,2,4] else (0,0,0))
        knots=[bottom,spring,spring+r]+[spring+r*math.sin(i*math.pi/12) for i in range(1,6)] if r else []
        levels=sorted(set(round(min(TOP-.006,y),7) for y in [BASE+i*(TOP-BASE)/rows for i in range(rows+1)]+knots))
        for low,high in zip(levels,levels[1:]):
            if high<=BASE or low>=TOP: continue
            mid=(low+high)/2
            if r and bottom<=mid<spring+r:
                wl=opening_width(max(bottom,low),r,spring,bottom); wh=opening_width(min(spring+r-1e-6,high),r,spring,bottom)
                sections=[(-HALF,-HALF,-wl,-wh),(wl,wh,HALF,HALF)]
            else: sections=[(-HALF,-HALF,HALF,HALF)]
            for l0,l1,h0,h1 in sections:
                subdivisions=1
                for j in range(subdivisions):
                    aa=j/subdivisions; bb=(j+1)/subdivisions
                    us=[l0+(h0-l0)*aa,l0+(h0-l0)*bb,l1+(h1-l1)*aa,l1+(h1-l1)*bb]
                    q=[(nx*AP+tx*u,y,nz*AP+tz*u) for u,y in zip(us,[low,low,high,high])]
                    prism(b,'Masonry_face_%d'%side,q,.24,normal,brick,lambda p,tx=tx,tz=tz:((p[0]*tx+p[2]*tz+HALF)*.8,(p[1]-.1)*.8))
    # Flat, exactly eight-sided top, completely coated in matte black soot.
    verts=[(0,TOP,0)]; rings=3 if b.lod!='far' else 1
    for ring in range(1,rings+1):
        for i in range(8):
            a0=math.pi/8+i*math.pi/4; r0=(AP+.07)/math.cos(math.pi/8)*ring/rings
            verts.append((math.cos(a0)*r0,TOP,math.sin(a0)*r0))
    faces=[(0,1+i,1+(i+1)%8) for i in range(8)]
    for ring in range(1,rings):
        for i in range(8): faces.append((1+(ring-1)*8+i,1+ring*8+i,1+ring*8+(i+1)%8,1+(ring-1)*8+(i+1)%8))
    # Reuse the opaque neutral charcoal surface: no extra draw call or texture.
    meshpart(b,'Flat_octagonal_roof',verts,faces,dark,soot=False)
    for side in range(8):
        a0=side*math.pi/4; n=(math.cos(a0),math.sin(a0))
        # Keep exposed brick coping below the coating: no coplanar flicker.
        panel(b,'Coping',-HALF-.027,HALF+.027,TOP-.15,TOP-.003,AP+.07,n,.18)
        # Small irregular stone foundation, no full square slab.
        panel(b,'Octagonal_footing',-HALF-.055,HALF+.055,.0,.16,AP+.13,n,.30,concrete)

def arch(b,name,normal,start,end,r,outer,spring,segments,soot=True):
    nx,nz=normal; tx,tz=-nz,nx
    courses={'near':5,'medium':3,'far':1}[b.lod]
    for j in range(courses):
        along0=start+(end-start)*j/courses; along1=start+(end-start)*(j+1)/courses
        for i in range(segments):
            t0=i*math.pi/segments; t1=(i+1)*math.pi/segments
            points=[]
            for d in [along0,along1]:
                for rr in [r,outer]:
                    for t in [t0,t1]: points.append((nx*d+tx*rr*math.cos(t),spring+rr*math.sin(t),nz*d+tz*rr*math.cos(t)))
            # Arc length UV keeps brick courses running around the vaulted section.
            ob=meshpart(b,name,points,FACES,brick,lambda p,nx=nx,nz=nz,tx=tx,tz=tz:((p[0]*nx+p[2]*nz)*.8,math.atan2(p[1]-spring,p[0]*tx+p[2]*tz)*outer*.8),soot)
            for face in ob.data.polygons:
                if abs(face.normal.x*nx-face.normal.y*nz)<.9: continue
                for li in face.loop_indices:
                    v=ob.data.vertices[ob.data.loops[li].vertex_index].co
                    cross=v.x*tx-v.y*tz; dy=v.z-spring
                    ob.data.uv_layers.active.data[li].uv=(math.atan2(dy,cross)*outer*.8,math.hypot(cross,dy)*.8)
            ob['channel']=name.startswith('Channel')

def channel(b,normal,index):
    nx,nz=normal; tx,tz=-nz,nx
    # Ground channels are continuous right to the existing x/z=3m mating plane.
    for side in [-1,1]:
        for row in range(4 if b.lod=='near' else 2):
            count=4 if b.lod=='near' else 2; lo=.03+row*(SPRING-.03)/count; hi=.03+(row+1)*(SPRING-.03)/count
            u0,u1=sorted([side*CHANNEL_R,side*CHANNEL_OUTER])
            pts=[(nx*d+tx*u,y,nz*d+tz*u) for d in [AP-.08,3] for y in [lo,hi] for u in [u0,u1]]
            ob=meshpart(b,'Channel_%d_wall'%index,pts,FACES,brick,lambda p:((p[0]*nx+p[2]*nz)*.8,p[1]*.8)); ob['channel']=True
            for face in ob.data.polygons:
                if abs(face.normal.x*nx-face.normal.y*nz)<.9: continue
                for li in face.loop_indices:
                    v=ob.data.vertices[ob.data.loops[li].vertex_index].co
                    ob.data.uv_layers.active.data[li].uv=((v.x*tx-v.y*tz)*.8,v.z*.8)
    arch(b,'Channel_%d_arch'%index,normal,AP-.08,3,CHANNEL_R,CHANNEL_OUTER,SPRING,{'near':16,'medium':10,'far':6}[b.lod])
    # Brick floor: no metal, collars or caps in these channels.
    pts=[(nx*d+tx*u,y,nz*d+tz*u) for d in [AP-.1,3] for y in [0,.04] for u in [-CHANNEL_OUTER,CHANNEL_OUTER]]
    meshpart(b,'Channel_%d_floor'%index,pts,FACES,brick)

def arched_plate(b,name,width,bottom,spring,depth,z,material=iron):
    n={'near':16,'medium':10,'far':6}[b.lod]; r=width/2
    outline=[(-r,bottom),(r,bottom)]+[(r*math.cos(i*math.pi/n),spring+r*math.sin(i*math.pi/n)) for i in range(n+1)]
    pts=[(x,y,z+d) for d in [0,depth] for x,y in outline]; k=len(outline)
    faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
    return meshpart(b,name,pts,faces,material,soot=False)

def doorway(b):
    arch(b,'Fire_door_refractory',(0,-1),AP-.02,AP+.12,.64,.80,1.58,{'near':18,'medium':12,'far':8}[b.lod])
    for x in [-.72,.72]: b.box('Door_refractory_jamb',(x,1.13,-AP-.07),(.16,.90,.22),brick,tint=.50,bevel=.015)
    # Black interior is inset well behind the real arch hole; coals occupy the floor.
    arched_plate(b,'Interior_shadow',1.27,.68,1.58,.02,-.85,dark)
    b.box('Interior_hearth',(0,.72,-1.31),(1.22,.10,.92),dark,bevel=0)
    for i in range({'near':28,'medium':12,'far':4}[b.lod]):
        b.lump('Coal_and_embers',(random.uniform(-.51,.51),random.uniform(.80,.94),random.uniform(-1.70,-1.03)),(.10,.055,.09),ember if i%3 else dark)
    # A genuine arched door, part-open about its side hinge, not a rectangular slab.
    before=set(b.col.objects)
    arched_plate(b,'Arched_iron_door',1.21,.72,1.55,.085,-AP-.16)
    for y in [1.04,1.55]:
        b.box('Door_hinge_strap',(.04,y,-AP-.19),(1.11,.085,.04),iron,bevel=.009)
        for x in [-.46,0,.46]: b.cyl('Door_rivet',(x,y,-AP-.222),.026,.025,iron,axis='z',n=6)
    b.box('Door_latch',(-.35,1.29,-AP-.22),(.21,.045,.06),iron)
    pivot=Vector(xyz((.64,0,-AP-.12))); rot=__import__('mathutils').Matrix.Rotation(math.radians(-50),4,'Z')
    for ob in set(b.col.objects)-before:
        # Helpers bake position into mesh vertices. Rotate the actual mesh around hinge.
        for v in ob.data.vertices: v.co=pivot+rot@(v.co-pivot)
    for y in [1.02,1.62]: b.cyl('Fixed_hinge',(.66,y,-AP-.15),.052,.20,iron,n=10)
    b.box('Ash_cleanout',(0,.38,-AP-.085),(.90,.40,.12),iron,tint=.68,bevel=.018)
    b.beam('Ash_handle',(-.18,.4,-AP-.18),(.18,.4,-AP-.18),.045)
    b.wheel('Damper_handwheel',(1.00,1.12,-AP-.16),.20)
    b.beam('Damper_link',(1.00,.45,-AP-.10),(1.00,1.9,-AP-.10),.035)
    b.cyl('Damper_knob',(1.00,1.94,-AP-.10),.052,.085,iron,n=10)
    # Apron is confined to the existing fuel tile and does not block the workers.
    b.box('Worn_stoking_apron',(0,.04,-2.36),(1.70,.08,1.20),concrete,tint=.55,bevel=.022)
    for i in range({'near':26,'medium':8,'far':2}[b.lod]):
        b.lump('Ash_accumulation',(max(-.72,min(.72,random.gauss(0,.33))),.10,random.uniform(-2.27,-1.99)),(.055,.027,.048),dark if i%4 else concrete)

def straps(b):
    for side in range(8):
        a0=side*math.pi/4; n=(math.cos(a0),math.sin(a0)); tx,tz=-n[1],n[0]
        panel(b,'Top_iron_restraint',-HALF,HALF,2.83,2.91,AP+.022,n,.025,iron)
        for u in [-HALF+.055]:
            panel(b,'Vertical_restraint',u-.028,u+.028,.20,2.87,AP+.026,n,.03,iron)
        if b.lod=='near':
            for u in [-.55,0,.55]:
                # Low-profile bolt heads on restraint, never on brick channels.
                p=(n[0]*(AP+.045)+tx*u,2.87,n[1]*(AP+.045)+tz*u)
                b.lump('Band_rivet',p,(.027,.027,.027),iron)

report={}; runtime=[]; cols=[]
for lod in ['near','medium','far']:
    random.seed(1064); b=Build(lod); cols.append(b.col)
    octagonal_body(b)
    for index,n in enumerate([(1,0),(0,1),(-1,0)]): channel(b,n,index)
    doorway(b); straps(b)
    # Catch accidental metal materials or non-cardinal channels before export.
    for ob in b.col.objects:
        if ob.get('channel'): assert all(m==brick for m in ob.data.materials)
    bpy.ops.object.select_all(action='DESELECT'); copies=[]
    for source_ob in b.col.objects:
        ob=source_ob.copy(); ob.data=source_ob.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
    ob.name='Steel_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
    report[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials),'editable_parts':len(b.col.objects)}
    assert report[lod]['triangles']<{'near':16000,'medium':8000,'far':4000}[lod],report[lod]
    bounds=[(min(v.co[i] for v in ob.data.vertices),max(v.co[i] for v in ob.data.vertices)) for i in range(3)]
    assert all(abs(v.co.x)<=3.001 and abs(v.co.y)<=3.001 and -.001<=v.co.z<4 for v in ob.data.vertices),bounds
    runtime.append(ob)
for name,point in {'fuel':(0,.8,-3),'heat_e':(3,1.05,0),'heat_s':(0,1.05,3),'heat_w':(-3,1.05,0)}.items():
    ob=bpy.data.objects.new('Port_'+name,None); scene.collection.objects.link(ob); ob.location=xyz(point); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,'heat_source_octagonal.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'heat_source_octagonal.blend'))
with open(os.path.join(a.output,'heat_source_octagonal_metrics.json'),'w') as f: json.dump(report,f,indent=2)
print('OCTAGONAL_HEAT_COMPLETE',json.dumps(report))
