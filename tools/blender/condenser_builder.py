"""Pipe-only condenser and coolant tank. Fluid-appropriate metals, three LODs.
The process and coolant circuits are deliberately distinct, with real open docks.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/exhaust_builder.py').read_text()
exec(compile(source.split("\nexport_asset('exhaust_tower'")[0],'condenser_shared','exec'))
from mathutils import noise
pipe_metal=mat('Condenser_SatinSteel',(.34,.355,.37),.43,.88)
tank_metal=mat('Coolant_TankGrey',(.19,.215,.23),.67,.24)
bands=mat('Cooling_SteelFittings',(.21,.23,.24),.44,.82)
oxide=mat('Cooling_DarkFittings',(.055,.065,.07),.65,.5)
iron=mat('Cooling_GreyFrame',(.065,.073,.078),.77,.38)

def finish_maps(material,label,base,roughness,metallic):
    # Fine rolled-metal grain, not the Retort's coarse hammered copper finish.
    width=512; colour=[]; orm=[]; normal=[]
    srgb=lambda v:12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
    for y in range(width):
        v=y/width
        for x in range(width):
            u=x/width
            grain=noise.noise(Vector((u*100,v*3,7.3)))
            cloud=noise.fractal(Vector((u*7,v*7,1.9)),1,2,3)
            shade=1+.035*grain+.025*cloud
            colour.extend([srgb(c*shade) for c in base]+[1])
            orm.extend([1,roughness+.045*grain,metallic,1])
            normal.extend([.5+.012*grain,.5+.006*cloud,1,1])
    nodes=material.node_tree.nodes; links=material.node_tree.links; bs=nodes.get('Principled BSDF')
    for suffix,pixels in [('color',colour),('orm',orm),('normal',normal)]:
        image=bpy.data.images.new(label+'_'+suffix,width=width,height=width,alpha=True)
        image.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color'
        image.pixels.foreach_set(pixels); image.pack()
        tex=nodes.new('ShaderNodeTexImage'); tex.image=image
        if suffix=='color': links.new(tex.outputs[0],bs.inputs['Base Color'])
        elif suffix=='orm':
            split=nodes.new('ShaderNodeSeparateColor'); links.new(tex.outputs[0],split.inputs[0])
            links.new(split.outputs['Green'],bs.inputs['Roughness']); links.new(split.outputs['Blue'],bs.inputs['Metallic'])
        else:
            nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.20
            links.new(tex.outputs[0],nm.inputs['Color']); links.new(nm.outputs[0],bs.inputs['Normal'])
finish_maps(pipe_metal,'condenser_satin_steel',(.34,.355,.37),.43,.88)
finish_maps(tank_metal,'coolant_tank_grey',(.19,.215,.23),.67,.24)

def rounded(points, radius=.22, steps=6):
    out=[points[0]]
    for i in range(1,len(points)-1):
        p=Vector(points[i]); before=Vector(points[i-1]); after=Vector(points[i+1])
        distance=min(radius,(before-p).length*.45,(after-p).length*.45)
        start=p+(before-p).normalized()*distance; end=p+(after-p).normalized()*distance
        for j in range(steps+1):
            t=j/steps; out.append(tuple((1-t)**2*start+2*(1-t)*t*p+t*t*end))
    out.append(points[-1]); return out

def pipe(b,name,points,r=.07,m=bands,bend=.23):
    tube(b,name,rounded(points,bend,{'near':7,'medium':4,'far':2}[b.lod]),r,min(.018,r*.2),m)

def coolant_dock(b,north):
    edge=-3 if north else 3
    inner=edge+(.18 if north else -.18)
    for x in [-.16,.16]:
        tube(b,'Coolant_dock',[(x,.65,inner),(x,.65,edge)],.105,.040,bands)
    plate(b,'Dock_support',(0,.25,inner),(.72,.50,.26),iron)

def small_coil(b,points):
    # Tiny water tubing needs no invisible inner wall. Six sides at close LOD.
    n={'near':6,'medium':5,'far':4}[b.lod]; verts=[]
    for i,point in enumerate(points):
        p=Vector(point)
        tangent=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
        guide=Vector((0,0,1)) if abs(tangent.z)<.9 else Vector((0,1,0))
        u=tangent.cross(guide).normalized(); v=tangent.cross(u).normalized()
        for j in range(n): verts.append(tuple(p+.037*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n))))
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(points)-1) for j in range(n)]
    surface(b,'Separate_coolant_coils',verts,faces,bands,True)

def condenser(b):
    # Open, inspectable pipe rack. No giant casing or second tank.
    for x in [-1.55,1.55]:
        for z in [-.65,.65]:
            plate(b,'Rack_foot',(x,.06,z),(.42,.12,.38),iron)
            b.beam('Rack_upright',(x,.12,z),(x,3.67,z),.07,iron)
        b.beam('Rack_top',(x,3.67,-.65),(x,3.67,.65),.07,iron)
        b.beam('Rack_brace',(x,.20,-.65),(x,3.6,.65),.035,iron)
    path=[(-3,.45,0),(-2.28,.45,0),(-2.28,.90,0),(1.95,.90,0),
          (1.95,1.70,0),(-1.95,1.70,0),(-1.95,2.50,0),(1.95,2.50,0),
          (1.95,3.30,0),(-2.35,3.30,0),(-2.35,3.30,-.85),(-2.35,.45,-.85),(-1.85,.45,-.85)]
    pipe(b,'Continuous_process_coil',path,.255,pipe_metal,.30)
    tube(b,'Retort_mating_flange',[(-3,.45,0),(-2.84,.45,0)],.43,.175,bands)
    # Condensate end is blanked until a downstream process is specified.
    b.cyl('Blanked_condensate_end',(-1.84,.45,-.85),.29,.065,bands,axis='x')
    # A separate, smaller water circuit wraps the four hot process runs.
    # Helices are swept tubes, not alpha cards; topology reduces at each LOD.
    samples={'near':90,'medium':50,'far':25}[b.lod]
    points=[]
    for row in range(4):
        y=.90+row*.80
        helix=[]
        for i in range(samples+1):
            t=i/samples; x=(-1.35+2.70*t) if row%2==0 else (1.35-2.70*t)
            angle=t*math.tau*5
            helix.append((x,y+.305*math.sin(angle),.305*math.cos(angle)))
        if row==0:
            points=rounded([(-.16,.65,3),(-.16,.65,1.35),(-1.35,.65,1.35),helix[0]],.15,4)
        else:
            points+=rounded([points[-1],(helix[0][0],y-.30,.50),helix[0]],.12,3)[1:]
        points+=helix[1:]
    points+=rounded([points[-1],(-1.35,3.30,1.10),(.16,3.30,1.10),(.16,.65,1.10),(.16,.65,3)],.19,5)[1:]
    small_coil(b,points)
    coolant_dock(b,False)
    for x in [-1.55,1.55]:
        for y in [.90,1.70,2.50,3.30]:
            b.beam('Pipe_saddle',(x,y-.3,-.65),(x,y-.3,.65),.045,iron)
    if b.lod=='near':
        for i in range(8):
            t=math.tau*i/8
            b.cyl('Gas_flange_bolt',(-2.98,.45+.36*math.sin(t),.36*math.cos(t)),.027,.07,iron,axis='x',n=6)

def coolant_valve(b):
    # Elevated riveted tank supplies a small-bore loop, not a second process pipe.
    for x in [-.85,.85]:
        for z in [-.75,.75]:
            plate(b,'Tank_foot',(x,.06,z),(.38,.12,.38),iron)
            b.beam('Tank_leg',(x,.12,z),(x,.91,z),.10,iron)
    body=b.cyl('Coolant_tank',(0,2.03,0),1.15,2.48,tank_metal,n={'near':64,'medium':40,'far':24}[b.lod])
    for polygon in body.data.polygons: polygon.use_smooth=abs(polygon.normal.z)<.5
    for y in [.82,1.55,3.23]:
        tube(b,'Tank_seam',[(0,y-.045,0),(0,y+.045,0)],1.177,.035,bands)
    b.cyl('Tank_lid',(0,3.30,0),1.20,.10,tank_metal,n=b.n*2)
    b.cyl('Fill_hatch',(0,3.40,0),.34,.12,oxide)
    b.beam('Hatch_handle',(-.12,3.50,0),(.12,3.50,0),.04,iron)
    for y in [1.12,2.83]:
        pipe(b,'Sight_glass_tap',[(.5,y,1.04),(.5,y,1.28)],.04,bands)
    pipe(b,'Level_tube',[(.5,1.12,1.28),(.5,2.83,1.28)],.046,iron)
    for i in range(6): b.beam('Level_tick',(.56,1.30+i*.25,1.28),(.64,1.30+i*.25,1.28),.014,bands)
    pipe(b,'Gravity_feed',[(-.16,1.0,-.96),(-.16,1.0,-1.55),(-.16,.65,-1.55),(-.16,.65,-3)],.065,bands)
    pipe(b,'Return_line',[(.16,.65,-3),(.16,.65,-1.75),(.16,2.94,-1.75),(.16,2.94,-1.1)],.065,bands)
    tube(b,'Valve_body',[(-.16,1,-1.23),(-.16,1,-1.51)],.13,.055,oxide)
    b.beam('Valve_spindle',(-.16,1,-1.37),(-.56,1,-1.37),.035,iron)
    b.wheel('Coolant_control_handwheel',(-.63,1,-1.37),.20,axis='x')
    coolant_dock(b,True)
    if b.lod=='near':
        for y in [.82,1.55,3.23]:
            for i in range(20):
                t=math.tau*i/20
                b.lump('Tank_rivet',(1.184*math.cos(t),y,1.184*math.sin(t)),(.022,.022,.022),bands)

if a.kind=='condenser':
    export_asset('condenser',condenser,{'Port_gas_in':(-3,.45,0),'Port_coolant_in':(0,.65,3)})
else:
    export_asset('coolant_valve',coolant_valve,{'Port_coolant_out':(0,.65,-3),'Valve_control':(-.63,1,-1.37)})
