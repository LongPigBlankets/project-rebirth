"""Copper pyrolysis retort: visual-first asset, no invented gameplay recipe.
Godot metres/Y-up; low east gas outlet at (4,.45,0), 8x6m envelope.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/exhaust_builder.py').read_text()
exec(compile(source.split("\nexport_asset('exhaust_tower'")[0],'retort_shared','exec'))
from mathutils import noise
copper=mat('Retort_HammeredCopper',(.45,.19,.065),.4,.8)
bands=mat('Retort_CopperSeams',(.30,.105,.035),.46,.72)
oxide=mat('Retort_DarkCopper',(.095,.038,.016),.67,.48)
dark.name='Retort_Soot'; iron.name='Retort_Fittings'; brick.name='Retort_Brick'; refractory.name='Retort_Stone'
ember=mat('Retort_Ember',(.16,.016,.002),.95)
ember.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(.30,.025,.002,1)
ember.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.5
def copper_maps():
    # Shared 512px tiling finish; micro-relief, not additional geometry.
    width=512; colour=[]; orm=[]; normal=[]
    srgb=lambda v: 12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
    def height(x,y): return noise.noise(Vector((x*48,y*48,1.24)))
    for y in range(width):
        v=y/width
        for x in range(width):
            u=x/width
            cloud=noise.fractal(Vector((u*5,v*5,2.15)),1,2,3)
            grain=height(u,v); tarnish=max(0,min(.28,(cloud-.10)*.7))
            base=[.46,.175,.059]; shade=.92+.11*grain+.09*cloud
            colour.extend([srgb(max(.001,c*shade*(1-tarnish))) for c in base]+[1])
            orm.extend([1,.37+.15*tarnish+.045*grain,.82-.15*tarnish,1])
            dx=(height(u+.002,v)-height(u-.002,v))*.18
            dy=(height(u,v+.002)-height(u,v-.002))*.18
            n=Vector((-dx,-dy,1)).normalized(); normal.extend([.5+.5*n.x,.5+.5*n.y,.5+.5*n.z,1])
    nodes=copper.node_tree.nodes; links=copper.node_tree.links; bs=nodes.get('Principled BSDF')
    for label,pixels in [('copper_color',colour),('copper_orm',orm),('copper_normal',normal)]:
        image=bpy.data.images.new(label,width=width,height=width,alpha=True)
        image.colorspace_settings.name='sRGB' if label.endswith('color') else 'Non-Color'
        image.pixels.foreach_set(pixels); image.pack()
        tex=nodes.new('ShaderNodeTexImage'); tex.image=image
        if label.endswith('color'): links.new(tex.outputs[0],bs.inputs['Base Color'])
        elif label.endswith('orm'):
            split=nodes.new('ShaderNodeSeparateColor'); links.new(tex.outputs[0],split.inputs[0]); links.new(split.outputs['Green'],bs.inputs['Roughness']); links.new(split.outputs['Blue'],bs.inputs['Metallic'])
        else:
            nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.4; links.new(tex.outputs[0],nm.inputs['Color']); links.new(nm.outputs[0],bs.inputs['Normal'])
copper_maps()
CX=-.95
# Continuous belly-to-beak centreline, following the user's traditional retort
# silhouette. Each sample is x, height, radius: no separate side nozzle or lid.
PROFILE=[(CX,.78,.62),(CX,.95,1.04),(CX,1.25,1.34),(CX,1.65,1.55),
         (CX,2.10,1.66),(CX,2.60,1.63),(CX,3.05,1.40),(-.92,3.52,1.10),
         (-.72,3.93,.85),(-.30,4.15,.64),(.20,4.18,.54),(.70,4.02,.46),
         (1.30,3.55,.39),(2.15,2.55,.32),(3.00,1.55,.26),
         (3.60,.75,.23),(3.80,.48,.245),(4.0,.45,.255)]
def shell(b):
    n={'near':64,'medium':40,'far':24}[b.lod]; steps={'near':3,'medium':2,'far':1}[b.lod]
    rings=[]
    for i in range(len(PROFILE)-1):
        p0=Vector(PROFILE[max(0,i-1)]); p1=Vector(PROFILE[i]); p2=Vector(PROFILE[i+1]); p3=Vector(PROFILE[min(len(PROFILE)-1,i+2)])
        for j in range(steps):
            t=j/steps
            p=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
            rings.append(p)
    rings.append(Vector(PROFILE[-1]))
    # A single loft shares every ring between body and neck. Ring planes follow
    # the centreline; constant Z binormal avoids twists as the crown curls over.
    verts=[]; distance=0; lengths=[]
    for j,p in enumerate(rings):
        before=rings[max(0,j-1)]; after=rings[min(len(rings)-1,j+1)]
        tangent=Vector((after.x-before.x,after.y-before.y,0)).normalized()
        if j==0: tangent=Vector((0,1,0))
        if j==len(rings)-1: tangent=Vector((1,0,0))
        radial=Vector((tangent.y,-tangent.x,0))
        if j>0: distance+=Vector((p.x-before.x,p.y-before.y)).length
        lengths.append(distance)
        for i in range(n):
            t=i*math.tau/n
            point=Vector((p.x,p.y,0))+p.z*(radial*math.cos(t)+Vector((0,0,1))*math.sin(t))
            verts.append(tuple(point))
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    faces.append(tuple(range(n-1,-1,-1))) # Vessel base closed; distal mouth open.
    ob=surface(b,'Continuous_copper_body_and_top_neck',verts,faces,copper,True)
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            vi=ob.data.loops[li].vertex_index; y=verts[vi][1]
            u=(vi%n)/n
            if max((v%n)/n for v in poly.vertices)-min((v%n)/n for v in poly.vertices)>.5 and u<.5: u+=1
            ob.data.uv_layers.active.data[li].uv=(u*4,lengths[vi//n]*.80)
            soot=max(0,min(.55,(1.7-y)*.55))
            ob.data.color_attributes['Weathering'].data[li].color=(1-soot,1-soot,1-soot,1)
    return ob
def ring(b,name,y,r,depth,material=bands):
    return tube(b,name,[(CX,y-depth/2,0),(CX,y+depth/2,0)],r,.045,material)
def retort(b):
    plate(b,'Masonry_footing',(CX,.10,0),(3.80,.20,3.60),refractory)
    # Side supports and rear wall leave a genuinely recessed firing aperture.
    for x in [CX-1.20,CX+1.20]: plate(b,'Firebox_side',(x,.50,0),(.80,.80,3.02),brick)
    plate(b,'Firebox_back',(CX,.5,-1.28),(2.5,.80,.45),brick)
    plate(b,'Hearth_soot',(CX,.25,0),(1.65,.12,2.5),dark)
    plate(b,'Refractory_saddle',(CX,.84,0),(3.06,.18,2.7),dark)
    plate(b,'Fire_door_recess',(CX,.44,1.32),(1.66,.57,.1),dark)
    plate(b,'Fire_coals',(CX,.39,1.38),(1.48,.18,.08),ember)
    for i in range(11 if b.lod=='near' else 7):
        n=11 if b.lod=='near' else 7
        b.beam('Fire_grille',(CX-.7+i*1.4/(n-1),.24,1.43),(CX-.7+i*1.4/(n-1),.67,1.43),.035,iron)
    shell(b)
    ring(b,'Bottom_reinforcing_seam',1.27,1.37,.085,oxide)
    ring(b,'Equatorial_copper_band',2.1,1.70,.115)
    if b.lod!='far':
        for y,r in [(2.1,1.714)]:
            for i in range(36 if b.lod=='near' else 18):
                t=i*math.tau/(36 if b.lod=='near' else 18)
                b.lump('Copper_rivet',(CX+r*math.cos(t),y,r*math.sin(t)),(.026,.026,.026),bands)
    # The front hatch now handles charging; the crown is entirely the neck.
    tube(b,'Service_hatch_flange',[(CX,2.35,1.49),(CX,2.35,1.80)],.48,.045,bands)
    b.cyl('Sealed_service_hatch',(CX,2.35,1.81),.45,.08,copper,axis='z',n=b.n*2)
    b.beam('Hatch_locking_bar',(CX-.44,2.35,1.89),(CX+.44,2.35,1.89),.06,iron)
    b.wheel('Hatch_handwheel',(CX+.16,2.35,1.98),.14,axis='z')
    for dx in [-.36,.36]:
        for dy in [-.26,.26]: b.cyl('Hatch_bolt',(CX+dx,2.35+dy,1.88),.036,.065,bands,axis='z',n=6)
    # Only the terminal connector is separate from the seamless tapered neck.
    for x in [3.72]:
        plate(b,'Low_pipe_foot',(x,.11,0),(.40,.22,.66),brick)
        plate(b,'Pipe_saddle',(x,.26,0),(.20,.15,.57),oxide)
    tube(b,'Connector_flange',[(3.84,.45,0),(4,.45,0)],.43,.175,bands)
    tube(b,'Dark_connector_bore',[(3.69,.45,0),(3.99,.45,0)],.255,.012,dark)
    if b.lod!='far':
        for i in range(8):
            t=i*math.tau/8
            b.cyl('Connector_bolt',(3.98,.45+.36*math.sin(t),.36*math.cos(t)),.034,.07,iron,axis='x',n=6)
    # Hand-height temperature gauge remains on the vessel, not the beak.
    tube(b,'Gauge_stem',[(CX+.75,1.84,1.34),(CX+.75,1.84,1.67)],.035,.01,bands)
    b.cyl('Temperature_gauge',(CX+.75,1.84,1.72),.115,.10,bands,axis='z')
    b.cyl('Gauge_face',(CX+.75,1.84,1.78),.093,.01,refractory,axis='z')
    if b.lod=='near': b.beam('Gauge_needle',(CX+.75,1.84,1.795),(CX+.78,1.89,1.795),.011,dark)

def finished_retort(b):
    retort(b)
    sys.path.insert(0,str(Path(project,'tools/blender')))
    import industrial_finishes,retort_finishes
    make=lambda name:industrial_finishes.material(project,name,'retort','retorts',2)
    retort_finishes.apply(b,project,make,1)

export_asset('copper_retort',finished_retort,{'Port_gas_out':(4,.45,0),'Retort_charge':(CX,2.35,1.81),'Retort_body':(CX,2.6,0),'Retort_top_neck':(-.30,4.15,0)})
