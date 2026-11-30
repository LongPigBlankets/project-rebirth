"""Revise the staged wreck, retaining the approved source and first wreck render."""
import ast
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

OUT = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(OUT/'builds/drone-destroyed-v1.blend'))
scene=bpy.context.scene
asset=bpy.data.collections['Utility drone | destroyed']
root=bpy.data.objects['Drone_destroyed']
body=bpy.data.objects['Airframe | right flank settled']
V=Vector
source=ast.parse((OUT/'build_regular.py').read_text())
helpers=[n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in {'empty','mesh','loft','rect','cylinder','beam'}]
exec(compile(ast.Module(body=helpers,type_ignores=[]),'vehicle geometry','exec'))
mats=bpy.data.materials
hardware=mats['Machined dark steel']
jacket=mats['Slotted elastomer and seams']
alloy=mats['Torn shell | dirty aluminium']

def weather(material, palette, metal, roughness, scale, concentrations=()):
    """A graded coating failure mask controls colour, exposed metal and pitting together."""
    tree=material.node_tree
    bs=tree.nodes.get('Principled BSDF')
    link=tree.links.new
    def node(t,label):
        n=tree.nodes.new(t);n.label=label
        return n
    def value(socket,x):
        if isinstance(x,(float,int)): socket.default_value=x
        else: link(x,socket)
    def operation(op,a,b):
        n=node('ShaderNodeMath',op);n.operation=op;value(n.inputs[0],a);value(n.inputs[1],b)
        return n.outputs[0]
    def ramp(label,socket,stops):
        n=node('ShaderNodeValToRGB',label);r=n.color_ramp
        r.interpolation='LINEAR'
        for i,(pos,col) in enumerate(stops):
            e=r.elements[i] if i<2 else r.elements.new(pos)
            e.position=pos
            e.color=(*((col,)*3 if isinstance(col,(int,float)) else col),1)
        link(socket,n.inputs[0]);return n.outputs[0]
    coords=node('ShaderNodeTexCoord','Weathering in metres');coords.object=body
    pos=coords.outputs['Object']
    def noise(label,freq,detail):
        n=node('ShaderNodeTexNoise',label)
        n.inputs['Scale'].default_value=freq;n.inputs['Detail'].default_value=detail
        link(pos,n.inputs['Vector']);return n.outputs['Fac']
    islands=noise('Coherent islands of surviving finish',scale,4.7)
    grit=noise('Flake edges and pits',300,2.4)
    mask=operation('ADD',islands,operation('MULTIPLY',operation('SUBTRACT',grit,.5),.17))
    if concentrations:
        bias=0.
        for point,radius,weight in concentrations:
            d=node('ShaderNodeVectorMath','Impact wear zone');d.operation='DISTANCE'
            link(pos,d.inputs[0]);d.inputs[1].default_value=point
            falloff=operation('MAXIMUM',operation('SUBTRACT',1,operation('DIVIDE',d.outputs['Value'],radius)),0)
            bias=operation('MAXIMUM',bias,operation('MULTIPLY',falloff,weight))
        mask=operation('ADD',mask,bias)
    link(ramp('Paint, primer and exposed surface',mask,palette),bs.inputs['Base Color'])
    link(ramp('Metal exposure',mask,metal),bs.inputs['Metallic'])
    link(ramp('Differential roughness',mask,roughness),bs.inputs['Roughness'])
    pits=node('ShaderNodeBump','Chipped coating relief')
    pits.inputs['Strength'].default_value=.28;pits.inputs['Distance'].default_value=.00065
    link(operation('ADD',ramp('Thickness of remaining paint',mask,[(.40,.95),(.55,.85),(.58,.18),(.7,.08)]),operation('MULTIPLY',grit,.3)),pits.inputs['Height'])
    link(pits.outputs['Normal'],bs.inputs['Normal'])

zones=[((.14,-.14,.29),.21,.19),((-.073,-.184,.365),.074,.18),((.02,-.248,.211),.11,.21),((-.069,.13,.417),.095,.19)]
for name in ['Warm ivory | worn powder coat','Ivory | service panels','Ochre enamel | access hatch']:
    hatch=name.startswith('Ochre')
    paint=(.48,.218,.036) if hatch else (.65,.55,.41)
    chalk=(.35,.151,.027) if hatch else (.48,.397,.284)
    weather(mats[name],[(.20,paint),(.48,paint),(.536,chalk),(.547,(.246,.174,.102)),
        (.553,(.088,.078,.065)),(.571,(.168,.152,.126)),(.607,(.312,.297,.255)),(.74,(.172,.172,.159)),(.9,(.36,.32,.26))],
        [(.35,.22),(.549,.23),(.555,.66),(.70,.81)],[(.35,.54),(.55,.71),(.58,.48),(.80,.66)],11 if hatch else 9,zones)

rust_palette=[(.18,(.045,.043,.041)),(.404,(.055,.052,.047)),(.45,(.10,.087,.067)),
    (.472,(.055,.026,.015)),(.51,(.13,.048,.021)),(.56,(.24,.082,.026)),
    (.603,(.34,.131,.043)),(.664,(.156,.055,.020)),(.76,(.07,.031,.019))]
steel_rust=hardware.copy();steel_rust.name='Wreck | rusted steel tube and fittings'
weather(steel_rust,rust_palette,[(.30,.73),(.46,.67),(.49,.12),(.61,.02)],[(.28,.45),(.48,.7),(.58,.92)],19)
for ob in asset.objects:
    if ob.type!='MESH':continue
    is_steel=any(t in ob.name.lower() for t in ('boom','skid strut','runner','clevis','socket on saddle','clamp','screw head','knuckle','sleeve','hinge','casting seam','bell flange','hub | shaft','bolt','wear collar'))
    for slot in ob.material_slots:
        if is_steel and slot.material and slot.material.name in ('Machined dark steel','Graphite enamel | cast alloy'):
            slot.material=steel_rust
# Cast motor shells show charcoal coating peeling back to a scuffed alloy, with brown staining at the seams.
weather(mats['Graphite enamel | cast alloy'],[(.23,(.050,.046,.041)),(.508,(.06,.055,.049)),(.537,(.120,.084,.051)),(.554,(.21,.167,.117)),(.61,(.29,.27,.22)),(.70,(.132,.11,.080))],
        [(.30,.48),(.53,.47),(.56,.76),(.8,.60)],[(.3,.53),(.54,.71),(.59,.49),(.75,.64)],25)

# Free the front-left boom from its socket. The motor touches ground at its
# outer end while a tensioned lead suspends the broken inner end.
side='Front left'
suspended=empty('Front left boom | hanging from lead',root)
bpy.context.view_layer.update()
socket=bpy.data.objects[side+' | hull socket']
beam_ob=bpy.data.objects[side+' | main square boom']
def centre(ob):
    return sum((V(p) for p in ob.bound_box),V((0,0,0)))/8
start=V((-.147,-.158,.255*.450/.429))
end=V((-.389,-.388,.280*.450/.429))
axis=(end-start).normalized()
cut=start+axis*.091
# Shorten just the inner end, keeping the outer fitted end with its motor.
for v in beam_ob.data.vertices:
    d=(v.co-start).dot(axis)
    if d<.045:v.co+=axis*(.091-d)
for ob in list(body.children):
    if ob==socket: continue
    c=centre(ob) if ob.type=='MESH' else ob.location
    motor_fastener=ob.name.startswith(('Captive screw head','Hex socket')) and c.x<-.27 and c.y<-.24
    if ob.name.startswith(side+' |') or ob.name==side+' rotor pivot' or motor_fastener:
        ob.parent=suspended
# Orient the broken inner end above its heavier motor, with both visibly clear of the socket.
direction=V((-.79,-.40,-.48)).normalized()
rot=axis.rotation_difference(direction).to_matrix().to_4x4()
socket_tip=body.matrix_world @ (start+.074*axis)
hang=socket_tip+V((-.114,-.065,0))
suspended.matrix_basis=Matrix.Translation(hang) @ rot @ Matrix.Translation(-cut)
bpy.context.view_layer.update()

def bottom(group):
    graph=bpy.context.evaluated_depsgraph_get()
    vals=[]
    for ob in group.children_recursive:
        if ob.type!='MESH':continue
        obj=ob.evaluated_get(graph)
        vals.append(min((obj.matrix_world@v.co).z for v in obj.data.vertices))
    return min(vals)
suspended.location.z-=bottom(suspended)
bpy.context.view_layer.update()
# A torn, hollow sleeve lip and rubber feedthrough identify both ends.
perp=axis.cross(V((0,0,1))).normalized();up=axis.cross(perp)
def socket_face(name,center,n,u,v,width,height,parent):
    rings=[]
    for offset,shrink in [(0,1),(.002,.96),(.002,.67),(-.003,.67)]:
        rings.append([center+offset*n+x*u+y*v for x,y in rect(width*shrink,height*shrink,.0014)])
    vs=sum(rings,[]);fs=[]
    for i in range(3):
        for j in range(8):
            a=i*8+j;b=i*8+(j+1)%8;fs.append((a,b,b+8,a+8))
    mesh(name,vs,fs,alloy,.0004,parent)
    face=[center+.0005*n+x*u+y*v for x,y in rect(width*.66,height*.66,.001)]
    mesh(name+' | rubber feedthrough',face,[tuple(range(8))],jacket,parent=parent)
socket_local=start+.078*axis
socket_face('Fractured chassis socket',socket_local,axis,perp,up,.054,.055,body)
socket_face('Sheared inner boom end',cut,-axis,perp,up,.038,.038,suspended)
pa=body.matrix_world @ socket_local
pb=suspended.matrix_world @ cut
chord=pb-pa
assert chord.length>.12 and pb.z<pa.z-.035
# Continuous cable trajectory with small sag and visible strain relief at each end.
points=[]
for i in range(25):
    t=i/24
    points.append(pa.lerp(pb,t)+V((0,0,-.014*4*t*(1-t))))
lead=bpy.data.curves.new('Intact motor lead','CURVE')
lead.dimensions='3D';lead.bevel_depth=.0052;lead.bevel_resolution=4;lead.use_fill_caps=True
sp=lead.splines.new('POLY');sp.points.add(len(points)-1)
for v,p in zip(sp.points,points):v.co=(*p,1)
ob=bpy.data.objects.new('Single hanging motor cable',lead);asset.objects.link(ob);ob.parent=root;lead.materials.append(jacket)
for i,indices in enumerate([(0,2),(24,22)]):
    a,b=(points[j] for j in indices)
    cylinder('Retained cable gland',a,b,.0073,hardware,20,r2=.0060,parent=root)
    for t in (.15,.46,.77):cylinder('Strain relief rib',a.lerp(b,t),a.lerp(b,t+.09),.0077,jacket,20,parent=root)
bpy.context.view_layer.update()
print('Cable endpoints',tuple(pa),tuple(pb),'gap',round(chord.length,3),'m; arm ground',round(bottom(suspended),5),flush=True)
scene.render.filepath='//../renders/drone-destroyed-v2.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'builds/drone-destroyed-v2.blend'),compress=True)
bpy.ops.render.render(write_still=True)
