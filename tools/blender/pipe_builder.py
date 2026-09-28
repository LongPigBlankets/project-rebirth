"""Build G2 modular pipe geometry and assembled review scenarios; never installs it.
blender -b --factory-startup --python-exit-code 1 --python tools/blender/pipe_builder.py -- --output DIR
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/blender'))
from pipe_shapes import PipeShapes, finishes, rounded_path, xyz, material, linear

p=argparse.ArgumentParser();p.add_argument('--output',required=True)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
OUT=Path(args.output).resolve();OUT.mkdir(parents=True,exist_ok=True)
assert not (OUT/'manifest.json').exists(), 'Use a new staging folder'
C=json.loads((ROOT/'data/catalog/pipe_visuals.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
M=finishes(ROOT,C); reports={}; templates={}; checks=[]; source_collections={}


def route(s,name,points,ports=True):
    path=rounded_path(points,C['bend_radius_m'],{'near':18,'medium':12,'far':8}[s.lod])
    ob=s.tube(name,path)
    if ports:
        s.endpoint('a',path[0],(path[0]-path[1]).normalized())
        s.endpoint('b',path[-1],(path[-1]-path[-2]).normalized())
    return ob


def build(s,kind):
    h=.65
    if kind=='grade_g1_clay_lead':
        # Clay wall outside a continuous lead lining; no painted shell faces.
        shell=s.tube('Brown_clay_shell',[(-.7+1.4*i/48,h,0) for i in range(49)],outer=.09,inner=.079,bands=False,role='Clay')
        s.rough_clay(shell)
        s.tube('Lead_inner_lining',[(-.7,h,0),(.7,h,0)],outer=.079,inner=.074,bands=False,role='Lead')
        s.paths.append({'name':'Lead_lined_bore','points':[[-.7,h,0],[.7,h,0]],'outer':.09,'inner':.074})
        for x in (-.7,0):
            socket=s.sleeve('Clay_socket',(x,h,0),(1,0,0),[(0,.121),(.045,.122),(.09,.121),(.14,.093)],.089,'Clay')
            s.rough_clay(socket)
        for x in (-.38,.35):s.cloth_tie(x,h)
    elif kind=='grade_g2_copper':
        s.tube('Copper_body',[(-.7,h,0),(.7,h,0)],role='Copper')
        s.sleeve('Brazed_copper_socket',(0,h,0),(1,0,0),[(-.06,.095),(-.05,.105),(.05,.105),(.06,.095)],.089,'Copper')
        for x in (-.055,.055):s.sleeve('Braze_seam',(x,h,0),(1,0,0),[(-.003,.105),(.003,.105)],.093,'WorkingSteel')
    elif kind.startswith('joint_tl'):
        s.tech_level=int(kind[-1])
        role='Copper' if s.tech_level<3 else 'WorkingSteel' if s.tech_level==3 else 'SatinSteel'
        for a,b in [(-1.4,0),(0,1.4)]:
            s.tube('Joint_test_pipe',[(a,h,0),(b,h,0)],role=role)
            if s.tech_level>=4:s.section_ribs([(a,h,0),(b,h,0)])
        s.flange((0,h,0),(1,0,0));s.flange((0,h,0),(-1,0,0))
        s.endpoint('a',(-1.4,h,0),(-1,0,0));s.endpoint('b',(1.4,h,0),(1,0,0))
    elif kind=='clear_span_5m':
        # 5 m opening between inner foundation faces, no interior columns.
        route(s,'Vehicle_crossing_pipe',[(-3,5,0),(3,5,0)])
        for x in (-2.75,2.75):
            for z in (-.43,.43):
                s.box('End_foundation',(x,.08,z),(.5,.16,.5),'FineConcrete')
                s.box('End_base_plate',(x,.18,z),(.34,.04,.34))
                s.box('End_column',(x,2.49,z),(.18,4.58,.18))
                for dx in (-.12,.12):
                    for dz in (-.12,.12):s.cylinder('End_anchor',(x+dx,.20,z+dz),(x+dx,.23,z+dz),.017,vertices=6)
            s.box('End_crosshead',(x,4.798,0),(.22,.08,1.12))
            for y in (.3,1.7,3.1):
                s.beam('End_frame_brace',(x,y,-.43),(x,min(y+1.25,4.7),.43),.055,.055)
        # Shallow twin trusses carry the pipe without reducing headroom below 4.5 m.
        for z in (-.43,.43):
            for y in (4.54,4.80):s.box('Span_chord',(0,y,z),(5.5,.08,.09))
            for i in range(10):
                x=-2.75+i*.55
                s.beam('Span_web',(x,4.58,z),(x+.55,4.76,z),.04,.04)
        for x in (-2.75,-1.375,0,1.375,2.75):
            s.box('Pipe_bearer',(x,4.798,0),(.16,.08,.95))
            s.saddle(x,5)
    elif kind.startswith('straight_'):
        length=int(kind.split('_')[1])/100
        route(s,'Straight',[(-length/2,h,0),(length/2,h,0)])
    elif kind=='corner':route(s,'Swept_elbow',[(-1,h,0),(0,h,0),(0,h,1)])
    elif kind in ('tee','cross'):
        ob=s.junction(kind)
        # Rays through the union test that no crossed pipe wall blocks the bore.
        bpy.context.view_layer.update()
        inverse=ob.matrix_world.inverted()
        rays=[((-1.01,h,0),(1,0,0),2.02)]
        rays.append(((0,h,-1.01 if kind=='cross' else .01),(0,0,1),2.02 if kind=='cross' else 1.0))
        for origin,d,length in rays:
            hit=ob.ray_cast(inverse@xyz(origin),(inverse.to_3x3()@xyz(d)).normalized(),distance=length)
            assert not hit[0], (kind,'blocked bore',hit)
            checks.append(kind+' '+s.lod+' bore clear '+str(d))
    elif kind=='endcap':
        route(s,'End_run',[(-1,h,0),(1,h,0)],False)
        s.endpoint('a',(-1,h,0),(-1,0,0))
        s.endpoint('sealed',(1,h,0),(1,0,0),True)
        s.cylinder('Blind_plate',(.96,h,0),(1,h,0),.145,'Copper')
    elif kind=='valve':
        route(s,'Valve_line',[(-1,h,0),(1,h,0)])
        s.tube('Valve_body',[(-.24,h,0),(.24,h,0)],.16,.074,False)
        for x in (-.25,.25):s.flange((x,h,0),(-1 if x<0 else 1,0,0),'Valve_flange',outer=.21,bolt_circle=.182)
        s.cylinder('Bonnet',(0,h+.10,0),(0,h+.26,0),.08,'Copper')
        s.cylinder('Stem',(0,h+.26,0),(0,h+.51,0),.018)
        # Wheel centre at 1.16 m, reachable from the ground.
        ring=[(.19*math.cos(i*math.tau/48),h+.51,.19*math.sin(i*math.tau/48)) for i in range(49)]
        s.tube('Handwheel',ring,.016,.008,False)
        for a in (0,math.tau/3,2*math.tau/3):
            s.cylinder('Wheel_spoke',(0,h+.51,0),(.18*math.cos(a),h+.51,.18*math.sin(a)),.012,'ForgedIron')
    elif kind.startswith('riser_') and kind.split('_')[1].isdigit():
        height=int(kind.split('_')[1]);delta=height-h
        # Continuous tangent bends; the low 1 m tier uses a gentler offset across 2 m.
        if delta<.8:
            points=[(-1,h,0)]+[(-.7+1.4*i/40,h+delta*(3*(i/40)**2-2*(i/40)**3),0) for i in range(41)]+[(1,height,0)]
            s.tube('Low_offset',points)
            s.endpoint('a',points[0],(-1,0,0));s.endpoint('b',points[-1],(1,0,0))
        else:route(s,'Upright_feed',[(-1,h,0),(0,h,0),(0,height,0),(1,height,0)])
    elif kind=='support_low':s.support(0,.65)
    elif kind.startswith('support_'):s.support(0,int(kind.split('_')[1]))
    elif kind=='bank_rack':
        for x in (-.72,.72):
            for z in (-1,1):
                s.box('Rack_pad',(x,.075,z),(.36,.15,.36),'FineConcrete')
                s.box('Rack_post',(x,.73,z),(.10,1.16,.10))
            for height in (.65,1.25):
                s.box('Rack_crossbeam',(x,height-.2,0),(.15,.075,2.15))
                for z in (-.6,0,.6):s.saddle(x,height,z)
        for z in (-1,1):
            s.beam('Rack_side_diagonal',(-.72,.2,z),(.72,1.08,z),.045,.045)
    elif kind=='riser_braces':
        for h in (1.7,3.5):
            s.tube('Riser_clamp',[(0,h-.025,0),(0,h+.025,0)],.112,.0905,False,role='WorkingSteel')
            for side in (-1,1):s.beam('Riser_tie',(0,h,side*.1),(.8,h,side*.43),.045,.045)
    elif kind=='adapter_upper':
        points=[(-.5,1.05,0)]+[(-.35+.7*i/32,1.05+.2*(3*(i/32)**2-2*(i/32)**3),0) for i in range(33)]+[(.5,1.25,0)]
        s.tube('Exact_upper_row_offset',points);s.endpoint('a',points[0],(-1,0,0));s.endpoint('b',points[-1],(1,0,0))
    else:raise ValueError(kind)


def joined(objects,name):
    meshes=[ob for ob in objects if ob.type=='MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for ob in meshes:ob.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.object.join();ob=bpy.context.object;ob.name=name
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    ob.data.calc_loop_triangles()
    return ob


def export(kind,collections,objects,report):
    for ob in bpy.data.objects:ob.hide_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/(kind+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_extras=True)
    source_collections[kind]=collections
    reports[kind]=report
    for col in collections:col.hide_render=True;col.hide_viewport=True


kinds=['straight_050','straight_100','straight_200','corner','tee','cross','endcap','valve','adapter_upper','support_low','bank_rack','riser_braces','clear_span_5m','joint_tl2','joint_tl3','joint_tl5','grade_g1_clay_lead','grade_g2_copper']
kinds += [f'{prefix}_{h}' for prefix in ('riser','support') for h in range(1,6)]
for kind in kinds:
    cols=[];all_objects=[];report={'lods':{},'ports':[],'paths':[]}
    for lod in ('near','medium','far'):
        col=bpy.data.collections.new(kind+'_'+lod);bpy.context.scene.collection.children.link(col);cols.append(col)
        bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[col.name]
        s=PipeShapes(M,C,lod);build(s,kind)
        originals=list(s.objects)
        # Keep editable unjoined source objects in a source-only collection.
        source=bpy.data.collections.new(kind+'_'+lod+'_source');col.children.link(source)
        runtime=[]
        for ob in originals:
            cp=ob.copy()
            if ob.data is not None:cp.data=ob.data.copy()
            col.objects.link(cp);runtime.append(cp)
            col.objects.unlink(ob);source.objects.link(ob)
        markers=[ob for ob in runtime if ob.type=='EMPTY']
        mesh=joined(runtime,kind+'_'+lod)
        all_objects += [mesh]+markers
        source.hide_render=True;source.hide_viewport=True
        report['lods'][lod]={'triangles':len(mesh.data.loop_triangles),'surfaces':len({p.material_index for p in mesh.data.polygons})}
        if lod=='near':
            templates[kind]=(mesh,markers);report['ports']=s.ports;report['paths']=s.paths
        # Mesh positions are baked and measured, not inferred from dimensions.
        bpy.context.view_layer.update()
        report['lods'][lod]['bounds_blender']=[list(map(min,zip(*(v.co for v in mesh.data.vertices)))),list(map(max,zip(*(v.co for v in mesh.data.vertices))))]
    export(kind,cols,all_objects,report)


def scenario(name,placements):
    col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col)
    bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[col.name]
    obs=[]
    for i,(kind,pos,rot,contents) in enumerate(placements):
        ob=templates[kind][0].copy();ob.data=ob.data.copy();ob.name=f'{kind}_{i}_near';col.objects.link(ob)
        ob.location=xyz(pos);ob.rotation_euler.z=-math.radians(rot);obs.append(ob)
        # Make the review's colour and gas band pattern portable in the GLB itself.
        entry=C['indicators'][contents]
        color=material('Contents_'+contents,linear(entry['color']),.48)
        for slot in ob.material_slots:
            if slot.material and slot.material.name=='Pipe_Contents':slot.material=color
        if entry['phase']=='gas':
            for face in ob.data.polygons:
                if ob.data.materials[face.material_index]!=color:continue
                ys=[ob.data.uv_layers.active.data[li].uv.y for li in face.loop_indices]
                phase=(sum(ys)/len(ys)+.5)%1-.5
                if abs(phase)<C['gas_band_gap_m']/2:
                    face.material_index=next((j for j,m in enumerate(ob.data.materials) if m.name=='Pipe_Copper'),0)
    # Leave scenario subcomponents separate to retain the shared kit's boundaries.
    tri=sum(len(o.data.loop_triangles) for o in obs)
    export(name,[col],obs,{'placements':placements,'triangles':tri})


P=lambda kind,x=0,y=0,z=0,rot=0,c='water':(kind,(x,y,z),rot,c)
for kind in ('straight_200','corner','tee','cross'):
    supports=[P('support_low',x=-.72),P('support_low',x=.72)] if kind=='straight_200' else [P('support_low',x=-.72),P('support_low',z=.72,rot=90)]
    if kind in ('tee','cross'):supports.append(P('support_low',x=.72))
    if kind=='cross':supports.append(P('support_low',z=-.72,rot=90))
    scenario('review_'+kind,[P(kind)]+supports)
for h in range(1,6):
    scenario('review_pillars_'+str(h),[P('straight_200',x=x,y=h-.65) for x in (-2,0,2)]+[P('support_'+str(h),x=x) for x in (-2,0,2)])
scenario('review_upward_feed',[P('riser_5'),P('riser_braces'),P('support_low',x=-.8),P('support_5',x=.8),P('straight_200',x=2,y=4.35),P('support_5',x=2.8)])
# Exact end-to-end mating: the tee's east arm and corner's west arm share (1,.65,0).
scenario('review_branching_network',[P('straight_200',x=-2),P('tee'),P('corner',x=2),P('straight_200',z=2,rot=90),P('straight_200',x=2,z=2,rot=90)]+[P('support_low',x=x) for x in (-2,.65)]+[P('support_low',x=x,z=2,rot=90) for x in (0,2)])
scenario('review_isolated_crossing',[P('straight_200',x=-1),P('straight_200',x=1),P('straight_200',z=-1,y=.35,rot=90,c='oxygen'),P('straight_200',z=1,y=.35,rot=90,c='oxygen'),P('support_low',x=-1.4),P('support_low',x=1.4),P('support_1',z=-1.4,rot=90),P('support_1',z=1.4,rot=90)])
# Six independent runs remain spaced at the exact bank rows/pitch. Upper row uses
# the authored 0.2 m offset; lower row never merges into it.
bank=[]
for i,z in enumerate((-.6,0,.6)):
    for upper in (False,True):
        good=('water','acid','diesel')[i] if not upper else ('oxygen','hydrogen','nitrogen')[i]
        bank += [P('straight_200',y=.6 if upper else 0,z=z,c=good)]
scenario('review_connector_bank',bank+[P('bank_rack')])
for kind,cols in source_collections.items():
    scene=bpy.data.scenes.new(kind)
    for col in cols:
        scene.collection.children.link(col)
        col.hide_render=False;col.hide_viewport=False
        if col.name.endswith(('_medium','_far')):
            col.hide_render=True;col.hide_viewport=True
bpy.context.window.scene=bpy.data.scenes['review_upward_feed']
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'pipe_g1_sources.blend'))
manifest={'contract':C,'assets':reports,'checks':checks,'builder':'primary assistant; no child agents','token_usage':None,'approval':'candidate for owner review','scope':'visuals and geometry; no routed hydraulic simulation or placement','sources':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),ROOT/'tools/blender/pipe_shapes.py',ROOT/'tools/blender/industrial_finishes.py',ROOT/'data/catalog/pipe_visuals.json']}}
manifest['artifacts']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.suffix in ('.glb','.blend')}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('PIPE_BUILD_COMPLETE',len(reports),'assets;',len(checks),'bore checks')
