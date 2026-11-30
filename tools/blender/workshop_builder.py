"""Two editable workshop tiers with three merged, opaque runtime LODs each.
Blender -Y is the entrance (Godot +Z). Run with --output and --project.
The existing storage texture set is shared in Godot, not duplicated in each GLB.
"""
import argparse
import json
import math
import os
import random
import sys
from pathlib import Path
from types import SimpleNamespace
import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument('--output', required=True)
p.add_argument('--project', required=True)
p.add_argument('--kit', default='/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
os.makedirs(a.output, exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
import workshop_g2_shell
import workshop_finishes
import curved_shapes
scope = {}
with open(a.kit) as f: exec(compile(f.read(), a.kit, 'exec'), scope)
Kit = scope['Kit']
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene

def material(name, color, roughness=0.9, metallic=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = roughness
    bs.inputs['Metallic'].default_value = metallic
    v = m.node_tree.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Weathering'
    mix = m.node_tree.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1; mix.inputs[1].default_value = (*color, 1)
    m.node_tree.links.new(v.outputs['Color'], mix.inputs[2])
    # Keep a simple Principled constant for glTF's baseColorFactor. Forced
    # COLOR_0 carries variation; wire Blender's preview multiply after export.
    return m

wood = material('Workshop_Timber', (0.31, 0.255, 0.19))
metal = material('Workshop_Iron', (0.085, 0.095, 0.10), 0.66, 0.6)
brick = material('Workshop_Brick', (0.235, 0.125, 0.085), 0.97)
glass = material('Workshop_Monitor_Glass', (.055,.10,.11), .28, .05)
roof = material('Workshop_Reclaimed_Roof', (0.16, 0.19, 0.175), 0.91, 0.15)
embers = material('Workshop_Hot_Grate', (.12,.028,.004), .85)
embers.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(1,.065,.003,1)
embers.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.25
textures = []

def decorate(ob, tint=1, bevel=0, grain=2):
    mesh = ob.data
    uv = mesh.uv_layers.new(name='Grain')
    colors = mesh.color_attributes.new(name='Weathering', type='FLOAT_COLOR', domain='CORNER')
    off = (random.random(), random.random())
    for face in mesh.polygons:
        axis = (grain + 1) % 3
        if abs(face.normal[axis]) > 0.9: axis = (grain + 2) % 3
        other = grain
        if abs(face.normal[other]) > 0.9: other = next(i for i in range(3) if i != axis and abs(face.normal[i]) < 0.9)
        for li in face.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv = (co[axis] * 0.8 + off[0], co[other] * 0.32 + off[1])
            colors.data[li].color = (tint, tint, tint, 1)
    if bevel:
        mod = ob.modifiers.new('Worn_edge', 'BEVEL'); mod.width = bevel; mod.segments = 1
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob

def box(K, name, pos, size, lod, mat=wood, tint=None, rot=None, bevel=0.008):
    ob = K.box(name, 0, 0, 0, *size, mat)
    decorate(ob, tint if tint is not None else random.uniform(0.75, 1.08), bevel if lod == 'near' else 0, max(range(3), key=lambda i: size[i]))
    ob.location = pos
    if rot: ob.rotation_euler = rot
    return ob

def beam(K, name, start, end, width, lod, mat=wood):
    start, end = Vector(start), Vector(end)
    ob = box(K, name, (start + end) / 2, (width, width, (end-start).length), lod, mat)
    ob.rotation_euler = (end-start).to_track_quat('Z','Y').to_euler()
    return ob

def cylinder(K, name, pos, radius, depth, lod, mat=metal, axis='Z'):
    count=curved_shapes.segments(radius,lod) if name=='Grinding_stone' else (12 if lod=='near' else 8)
    ob=decorate(K.cyl(name, *pos, radius, depth, mat, axis=axis, segments=count), 0.95)
    if name=='Grinding_stone': curved_shapes.smooth(ob)
    return ob

def bench(K, x, y, lod, improved=False):
    box(K,'Workbench_top',(x,y,1.03),(1.65,0.75,0.12),lod,tint=1.18)
    for dx in [-0.66,0.66]:
        for dy in [-0.25,0.25]: box(K,'Bench_leg',(x+dx,y+dy,0.61),(0.11,0.11,0.73),lod)
    box(K,'Bench_stretcher',(x,y,0.41),(1.40,0.12,0.11),lod)
    if lod=='far': return
    # Bench vise: fixed/moving jaws, screw and cross handle.
    box(K,'Vise_base',(x+0.44,y-0.29,1.16),(0.35,0.30,0.14),lod,metal)
    for yy in [-0.44,-0.24]: box(K,'Vise_jaw',(x+0.44,y+yy,1.28),(0.32,0.055,0.18),lod,metal)
    cylinder(K,'Vise_screw',(x+0.44,y-0.48,1.16),0.035,0.39,lod,axis='Y')
    if lod=='near':
        cylinder(K,'Vise_handle',(x+0.44,y-0.67,1.16),0.014,0.27,lod)
        box(K,'Hammer_handle',(x-0.25,y,1.13),(0.038,0.40,0.035),lod)
        box(K,'Hammer_head',(x-0.25,y+0.17,1.15),(0.22,0.08,0.07),lod,metal)
        for i in range(3): box(K,'Metal_stock',(x-0.55+i*0.12,y+0.10,1.15),(0.075,0.30,0.07),lod,metal)
    if improved:
        box(K,'Bench_drawer',(x,y,0.83),(1.25,0.60,0.23),lod,tint=0.80)
        box(K,'Drawer_pull',(x,y-0.32,0.83),(0.22,0.025,0.04),lod,metal)

def build(kind, lod):
    random.seed(892 + (10 if kind=='workshop' else 0))
    advanced = kind=='workshop'
    col=bpy.data.collections.new(kind+'_'+lod+'_editable'); scene.collection.children.link(col); K=Kit(col); K.workshop_g1=not advanced
    B=lambda name,pos,size,**kw: box(K,name,pos,size,lod,**kw)
    # Low brick footings and timber floor, kept entirely inside the old footprint.
    if advanced:
        B('Plinth_mortar',(0,0,0.12),(7.02,6.72,0.24),mat=brick,tint=0.65)
        if lod!='far':
            for side in [-1,1]:
                for i in range(16): B('Plinth_brick',(side*3.50,-3.16+i*0.42,0.14),(0.12,0.39,0.20),mat=brick,bevel=0)
                for i in range(17): B('Plinth_brick',(-3.32+i*0.415,side*3.34,0.14),(0.39,0.12,0.20),mat=brick,bevel=0)
    else:
        for x in [-3.25,0,3.25]:
            for y in [-2.9,2.9]: B('Salvaged_brick_footing',(x,y,0.10),(0.42,0.40,0.20),mat=brick)
    if lod=='near':
        for i in range(27): B('Floor_board',(0,-3.19+i*0.245,0.25),(6.86,0.237,0.10),bevel=0.002)
    else: B('Floor',(0,0,0.25),(6.86,6.62,0.10))
    # Both tiers share a single-pitch roof, falling 1.46m toward the entrance.
    slope = .20
    # Load-bearing posts and knee bracing follow the same slope.
    for x in [-3.25,3.25]:
        for y in [-2.90,0,2.90]:
            top=2.79+y*slope
            B('Upright',(x,y,(top+0.20)/2),(0.18,0.18,top-0.20))
            if lod!='far':
                beam(K,'Knee_brace',(x,y,top-0.60),(x-math.copysign(0.52,x),y,top-0.10),0.095,lod)
    for x in [-3.25,3.25]:
        B('Eave_beam',(x,0,2.82),(0.16,6.40*math.sqrt(1+slope*slope),0.18),rot=(math.atan(slope),0,0))
    if advanced:
        # Left when facing the entrance (-X). Mortar core and running-bond bricks
        # are clipped to the same roof line, so no wall can poke through it.
        wall=B('Left_brick_core',(-3.43,0,1.65),(.20,6.56,2.70),mat=brick,tint=.60,bevel=0)
        for v in wall.data.vertices:
            if v.co.z>0: v.co.z=3.11+v.co.y*slope-.11-wall.location.z
        wall.data.update()
        if lod!='far':
            columns=16 if lod=='near' else 4
            for row in range(19):
                bottom=.30+row*.18
                for col_index in range(columns+1):
                    start=max(-3.28,-3.28+(col_index-(row%2)*.5)*6.56/columns)
                    end=min(3.28,-3.28+(col_index+1-(row%2)*.5)*6.56/columns)
                    if end-start<.02 or bottom>3.11+start*slope-.14: continue
                    stone=B('Left_wall_brick',(-3.43,(start+end)/2,bottom+.078),(.26,end-start-.012,.156),mat=brick,bevel=0)
                    for v in stone.data.vertices:
                        if v.co.z>0:
                            v.co.z=min(v.co.z,3.11+(v.co.y+stone.location.y)*slope-.12-stone.location.z)
                    stone.data.update()
    # Open front/right, low rear splashboards; identical shelter silhouette.
    for i in range(20 if lod=='near' else 5):
        count=20 if lod=='near' else 5
        height=1.12+(.10*math.sin(i*2.3) if lod=='near' else 0)
        B('Rear_splash_board',(-3.22+(i+.5)*6.44/count,3.02,.30+height/2),(6.44/count-.018,.075,height))
    for side in [-1,1]:
        for y in [-2.90,2.90]: beam(K,'Cross_beam',(side*3.25,y,2.80+y*slope),(0,y,2.80+y*slope),.14,lod)
    angle=math.atan(slope)
    for i in range(8 if lod!='far' else 1):
        count=8 if lod!='far' else 1
        xx=-3.70+(i+.5)*7.40/count
        B('Salvaged_sheet',(xx,0,3.11),(7.40/count-.015,7.28*math.sqrt(1+slope*slope),.055),rot=(angle,0,0),mat=roof,tint=random.uniform(.74,1.12))
        if lod=='near':
            for rib in range(6):
                B('Sheet_rib',(xx-7.40/count/2+(rib+.5)*7.40/count/6,0,3.15),(.027,7.28*math.sqrt(1+slope*slope),.033),rot=(angle,0,0),mat=roof,bevel=.002)
            for y in [-3.1,0,3.1]: cylinder(K,'Roof_fastener',(xx,y,3.17+y*slope),.022,.025,lod)
    for x in [-3.72,3.72]: B('Roof_edge',(x,0,3.10),(.065,7.34*math.sqrt(1+slope*slope),.12),rot=(angle,0,0),mat=roof)
    for y in [-3.66,3.66]: B('Roof_drip_edge',(0,y,3.10+y*slope),(7.48,.06,.13),mat=roof)
    # Four stations are visible through open bays; central entrance stays clear.
    for x in [-2.28,0,2.28]: bench(K,x,2.37,lod,advanced)
    # Keep the improved workshop's kiln mouth visible from the front aisle.
    # Its drill bench is the fourth station; the basic shelter keeps four benches.
    if not advanced: bench(K,-2.25,-2.45,lod,False)
    B('Entry_step',(0,-3.52,.10),(2.10,.64,.20))
    if lod!='far':
        # Tool rack and a hand-powered grinding wheel, no implied powered machinery.
        B('Tool_board',(2.45,.65,1.60),(1.50,.085,1.10),tint=.86)
        if not advanced:
            for x in [1.85,3.05]: B('Tool_rack_post',(x,.72,1.06),(.075,.075,1.52))
        for i in range(5):
            x=1.90+i*.26
            B('Hanging_handle',(x,.57,1.58),(.04,.04,.55),tint=1.12)
            B('Hanging_tool',(x,.56,1.82),(.18,.055,.09),mat=metal)
        for x in [1.70,2.42]: B('Grinder_leg',(x,-1.50,.69),(.12,.12,.78))
        cylinder(K,'Grinding_stone',(2.05,-1.50,1.14),.42,.18,lod,brick,axis='X')
        cylinder(K,'Grinder_axle',(2.05,-1.50,1.14),.045,.94,lod,axis='X')
        B('Hand_crank',(2.56,-1.50,1.03),(.05,.05,.28),mat=metal)
        if not advanced:
            for x in [1.70,2.42]:
                B('Grinder_bearing',(x,-1.50,1.115),(.15,.16,.095),mat=metal)
                B('Grinder_foot',(x,-1.50,.345),(.16,.64,.09))
            B('Grinder_tie',(2.06,-1.50,.52),(.72,.10,.10))
        if advanced:
            # Manual drill press and hand lathe make the improved capability
            # readable without implying an engine/electricity upgrade.
            B('Drill_table',(2.25,-2.55,.92),(1.15,.72,.12))
            for x in [1.80,2.70]:
                for y in [-2.81,-2.29]: B('Drill_table_leg',(x,y,.60),(.10,.10,.63))
            B('Drill_foot',(2.35,-2.48,1.05),(.42,.38,.12),mat=metal)
            cylinder(K,'Drill_column',(2.35,-2.30,1.57),.055,1.05,lod)
            B('Drill_head',(2.35,-2.48,2.04),(.30,.48,.21),mat=metal)
            cylinder(K,'Drill_spindle',(2.35,-2.65,1.76),.035,.38,lod)
            B('Drill_work_rest',(2.35,-2.60,1.43),(.45,.38,.055),mat=metal)
            beam(K,'Drill_feed_lever',(2.55,-2.48,2.02),(2.76,-2.48,1.70),.035,lod,metal)
            B('Lathe_bed',(-2.20,-.90,1.03),(.60,1.50,.13),mat=metal)
            for y in [-1.45,-.35]: B('Lathe_stand',(-2.20,y,.63),(.62,.18,.70))
            for y in [-1.50,-.30]: B('Lathe_headstock',(-2.20,y,1.24),(.32,.23,.40),mat=metal)
            cylinder(K,'Lathe_spindle',(-2.20,-.90,1.32),.10,1.06,lod,axis='Y')
            cylinder(K,'Lathe_handwheel',(-2.20,-1.73,1.32),.24,.06,lod,axis='Y')
            cylinder(K,'Lathe_crank',(-2.03,-1.83,1.32),.028,.18,lod,wood,axis='Y')
            # The kiln now occupies the former lathe position under the hood.
            for ob in list(col.objects):
                if ob.name.startswith('Lathe_'): ob.location+=Vector((1.55,.95,0))
            # Shelves against the inside of the brick wall, with parts bins.
            for z in [.78,1.65]:
                B('Equipment_shelf',(-3.0,.45,z),(.62,1.95,.07))
                for y in [-.20,.42,1.02]: B('Parts_bin',(-3.0,y,z+.14),(.43,.43,.23),mat=metal)
            if lod=='near':
                for i in range(6): cylinder(K,'Bar_stock',(-2.91+i*.07,1.25,1.31),.023,1.80,lod)
            B('Parts_cabinet',(2.10,.50,.70),(1.60,.65,.80))
            for x in [1.70,2.45]:
                for z in [.49,.83]:
                    B('Parts_drawer',(x,.14,z),(.69,.045,.27),tint=1.08)
                    B('Cabinet_pull',(x,.10,z),(.19,.027,.035),mat=metal)
            # Compact metalworker's anvil, heel, waist and tapered horn.
            B('Anvil_stump',(-1.75,.25,.63),(.70,.63,.70))
            B('Anvil_base',(-1.75,.25,1.02),(.66,.43,.12),mat=metal)
            B('Anvil_waist',(-1.75,.25,1.15),(.35,.27,.20),mat=metal)
            B('Anvil_face',(-1.75,.25,1.30),(.75,.36,.13),mat=metal)
            ob=K.cone('Anvil_horn',0,0,0,.17,0,.48,metal,segments=8)
            decorate(ob); ob.rotation_euler.y=math.pi/2; ob.location=(-1.20,.25,1.28)
        else:
            for i in range(4): B('Salvage_stock',(.90+i*.18,.70,.42),(.12,1.4,.18),mat=metal,rot=(0,0,.15))
    if advanced:
        # A brick mini-kiln directly under the extraction canopy; continuous
        # masonry shoulders join the hood, which joins the sheet-metal flue.
        # Front is open (-Y), exposing the hot grate without a black cover card.
        cx=-2.68; cy=-.82
        B('Kiln_hearth',(cx,cy,.49),(1.10,1.10,.38),mat=brick,tint=.66)
        for side in [-1,1]:
            B('Kiln_jamb',(cx+side*.44,cy,1.20),(.23,1.04,1.04),mat=brick,tint=.78)
        B('Kiln_back',(cx,cy+.43,1.20),(.76,.20,1.04),mat=brick,tint=.61)
        B('Kiln_lintel',(cx,cy,1.83),(1.10,1.04,.28),mat=brick,tint=.89)
        for side in [-1,1]:
            B('Kiln_hood_shoulder',(cx+side*.43,cy,2.0),(.23,.84,.20),mat=brick,tint=.76)
        # Recessed firebed and heated bars: shared emissive material, no lights
        # or particles, and visible in every LOD. Does not imply recipe fuel use.
        B('Kiln_firebed',(cx,cy-.02,.77),(.66,.73,.045),mat=metal,bevel=0)
        for i in range(8 if lod!='far' else 3):
            xx=cx-.24+(i%4)*.16
            yy=cy-.17+(i//4)*.26
            B('Kiln_embers',(xx,yy,.81+.012*(i%3)),(.10,.13,.045),mat=embers,bevel=0)
        bars=7 if lod=='near' else 5 if lod=='medium' else 3
        for i in range(bars):
            xx=cx-.27+i*.54/(bars-1)
            B('Kiln_glowing_grill',(xx,cy-.31,.93),(.028,.46,.033),mat=embers,bevel=0)
            B('Kiln_grill_guard',(xx,cy-.47,1.03),(.024,.027,.21),mat=metal,bevel=0)
        B('Kiln_grill_rail',(cx,cy-.48,.93),(.67,.04,.035),mat=metal,bevel=0)
        B('Kiln_ash_lip',(cx,cy-.60,.68),(.78,.20,.07),mat=metal)
        if lod!='far':
            for row in range(6):
                for side in [-1,1]:
                    B('Kiln_facing_brick',(cx+side*.44,cy-.535,.77+row*.167),(.22,.07,.15),mat=brick,bevel=.003)
                    for j in range(3): B('Kiln_side_brick',(cx+side*.565,cy-.34+j*.34,.77+row*.167),(.045,.315,.15),mat=brick,bevel=0)
        # Small scavenged extraction hood beside the brick wall. The duct exits
        # above a low part of the roof, staying below the existing 4m collider.
        # Geometry is static: this does not add a powered ventilation mechanic.
        B('Extraction_canopy',(-2.68,-.82,2.08),(1.08,.84,.13),mat=metal)
        for side in [-1,1]:
            B('Hood_slope',(-2.68+side*.28,-.82,2.25),(.65,.84,.055),mat=metal,rot=(0,side*.46,0))
        # Four plates form a hollow rectangular stovepipe, not a capped cylinder.
        for side in [-1,1]:
            B('Sheet_flue_wall',(-2.68+side*.15,-.82,2.99),(.026,.32,1.34),mat=metal,bevel=.002)
            B('Sheet_flue_wall',(-2.68,-.82+side*.15,2.99),(.28,.026,1.34),mat=metal,bevel=.002)
        B('Roof_flashing',(-2.68,-.82,3.11-.82*slope+.038),(.65,.59,.035),mat=metal,rot=(math.atan(slope),0,0))
        for z in [2.46,3.17,3.55]:
            for side in [-1,1]: B('Flue_join_band',(-2.68+side*.17,-.82,z),(.025,.36,.045),mat=roof,bevel=0)
        for x in [-2.84,-2.52]: B('Rain_cap_support',(x,-.82,3.69),(.025,.025,.20),mat=metal,bevel=0)
        B('Improvised_rain_cap',(-2.68,-.82,3.81),(.64,.62,.065),mat=roof,rot=(.08,0,0))
        if lod=='near':
            for z in [2.65,3.22,3.53]: cylinder(K,'Flue_rivet',(-2.86,-.82,z),.019,.035,lod,axis='X')
    bpy.context.view_layer.update()
    # Roof clearance includes the complete transformed wall/post vertices.
    for ob in col.objects:
        if not ob.name.startswith(('Upright','Left_brick_core','Left_wall_brick','Eave_beam','Knee_brace','Cross_beam')): continue
        for v in ob.data.vertices:
            co=ob.matrix_world@v.co
            underside=3.11+co.y*slope-.029
            assert co.z<underside-.008, (kind,lod,ob.name,tuple(co),underside)
    if advanced:
        workshop_g2_shell.rebuild(col,lod,K,box,beam,cylinder,wood,metal,brick,roof,glass,a.project)
    return col

report={}; source_collections=[]; runtime=[]
for kind in ['rudimentary_workshop','workshop']:
    report[kind]={}; objects=[]; parents={}
    for lod in ['near','medium','far']:
        col=build(kind,lod); source_collections.append(col)
        workshop_finishes.apply(SimpleNamespace(col=col,lod=lod),a.project,a.output,kind)
        groups=sorted(set(o.get('assembly','Static') for o in col.objects))
        totals={'triangles':0,'surfaces':0,'parts':len(col.objects)}
        for group in groups:
            bpy.ops.object.select_all(action='DESELECT'); copies=[]
            for source in col.objects:
                if source.get('assembly','Static')!=group: continue
                ob=source.copy(); ob.data=source.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
            bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); merged=bpy.context.object
            merged.name=(kind if group=='Static' else group)+'_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
            merged.data.calc_loop_triangles()
            totals['triangles']+=len(merged.data.loop_triangles);totals['surfaces']+=len(merged.data.materials)
            if group!='Static':
                if group not in parents:
                    parent=bpy.data.objects.new(group,None);scene.collection.objects.link(parent);parents[group]=parent;objects.append(parent);runtime.append(parent)
                merged.parent=parents[group]
            objects.append(merged);runtime.append(merged)
        report[kind][lod]=totals
        assert totals['triangles']<{'near':30000,'medium':7000,'far':3500}[lod], (kind,lod,totals)
    if kind=='workshop':
        from contract_checks import anchors
        contract=json.loads(Path(a.project,'data/catalog/workshop_attachment_contracts.json').read_text())['hosts']['advanced_workshop']
        markers=[];anchors(contract,markers);objects+=markers;runtime+=markers
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects: ob.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,kind+'.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')

# Source has full wood PBR; runtime factory binds the existing shared maps.
for mat in [wood,metal,brick,roof,embers,glass]:
    mix=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB')
    mat.node_tree.links.new(mix.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
nodes=wood.node_tree.nodes; links=wood.node_tree.links; bs=nodes.get('Principled BSDF')
mix=next(n for n in nodes if n.type=='MIX_RGB')
for suffix,noncolor in [('Color',False),('Roughness',True),('Normal',True)]:
    path=os.path.join(a.project,'assets/buildings/storage/timber_storage_Storage_Timber_'+suffix+'.png')
    img=bpy.data.images.load(path); img.colorspace_settings.name='Non-Color' if noncolor else 'sRGB'; img.pack(); textures.append(img)
    tex=nodes.new('ShaderNodeTexImage'); tex.image=img
    if suffix=='Color':
        tint=nodes.new('ShaderNodeMixRGB'); tint.blend_type='MULTIPLY'; tint.inputs[0].default_value=1; tint.inputs[2].default_value=(.76,.735,.70,1)
        links.new(tex.outputs['Color'],tint.inputs[1]); links.new(tint.outputs[0],mix.inputs[1])
    elif suffix=='Roughness': links.new(tex.outputs['Color'],bs.inputs['Roughness'])
    else:
        nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.4
        links.new(tex.outputs['Color'],nm.inputs['Color']); links.new(nm.outputs['Normal'],bs.inputs['Normal'])
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in source_collections:
    col.hide_render=not col.name.startswith('rudimentary_workshop_near')
    col.hide_viewport=col.hide_render
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=True
scene.view_settings.view_transform='AgX'
scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.40,.48,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='AREA',location=(-5,-7,10)); key=bpy.context.object; key.data.energy=1700; key.data.size=6
key.rotation_euler=(Vector((0,0,1.5))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(11,-15,10)); camera=bpy.context.object; scene.camera=camera
camera.rotation_euler=(Vector((0,0,1.5))-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.lens=48
with open(os.path.join(a.output,'workshop_metrics.json'),'w') as f: json.dump(report,f,indent=2)
contract_path=Path(a.project,'data/catalog/workshop_attachment_contracts.json')
bpy.data.texts.new('Workshop_attachment_contract.json').write(contract_path.read_text())
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'workshops.blend'))
print('WORKSHOP_BUILD_COMPLETE',json.dumps(report))
