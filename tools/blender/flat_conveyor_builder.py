"""G1–G4 flat belts: real closed loops, aligned transfers and paired large-goods routes."""
import argparse, hashlib, json, math, random, sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workshop_mesh import Build, xyz
from pipe_shapes import linear
import shared_materials, curved_shapes

ROOT=Path(__file__).resolve().parents[2]
OUT=None
SPEC={}
M={}
def simple(name,color,rough,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*linear(color),1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal;return m
def belt_material(name,color,canvas):
    m=simple(name,color,.92 if canvas else .72);image=bpy.data.images.new(name+'_Weave' if canvas else name+'_Grain',width=128,height=128)
    random.seed(43 if canvas else 47);pixels=[];base=linear(color)
    for y in range(128):
        for x in range(128):
            weave=(.84 if (x//2+y//2)%2 else 1.08) if canvas else 1+random.uniform(-.06,.06)
            pixels.extend([min(1,v*weave) for v in base]+[1])
    image.pixels=pixels;image.filepath_raw=str(OUT/(name+'.png'));image.file_format='PNG';image.save();image.pack()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image;m.node_tree.links.new(tex.outputs['Color'],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);return m
def setup(output):
    global OUT,SPEC,M
    OUT=Path(output).resolve();OUT.mkdir(parents=True,exist_ok=False)
    SPEC=json.loads((ROOT/'data/catalog/flat_conveyor_visuals.json').read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M={k:shared_materials.material(ROOT,t,'workshop') for k,t in {'wood':'Shared_Timber','iron':'Shared_Iron','steel':'Local_SatinSteel','alloy':'Local_DarkAlloy','paint':'Local_CleanEnamel','black':'Accent_CableBlack','yellow':'Accent_SafetyYellow','green':'Emissive_BeaconGreen'}.items()}
    M['orange']=simple('Conveyor_Manufacturing_Orange','b96424',.43,.25)
    M['sheet']=simple('Conveyor_Clean_Grey_Guard','b0b7b5',.58,.4)
    M['canvas']=belt_material('Conveyor_Canvas','9b8260',True);M['rubber']=belt_material('Conveyor_Rubber','252b2d',False)

R=.134;C=2-R-.010;YC=.8-R;THICK=.018

def bevel(ob,width=.025):
    mod=ob.modifiers.new('Machined_edge','BEVEL');mod.width=width;mod.segments=3
    bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);ob.select_set(False)
    return ob

def belt(b,x,mat):
    n={'near':16,'medium':10,'far':6}[b.lod];profile=[]
    # Starts at rear top, moves +Z along the carrying run, wraps the head,
    # returns -Z beneath the deck, then wraps the tail back to the top.
    for j in range(n+1):profile.append((YC+R*math.cos(j*math.pi/n),C+R*math.sin(j*math.pi/n)))
    for j in range(n+1):profile.append((YC-R*math.cos(j*math.pi/n),-C-R*math.sin(j*math.pi/n)))
    distances=[0.0]
    for i in range(1,len(profile)):distances.append(distances[-1]+math.dist(profile[i],profile[i-1]))
    circumference=distances[-1]+math.dist(profile[-1],profile[0]);verts=[]
    for i,(y,z) in enumerate(profile):
        centerz=C if i<=n else -C;dy=y-YC;dz=z-centerz
        for radius in [R,R-THICK]:
            for dx in [-.4,.4]:verts.append((x+dx,YC+dy*radius/R,centerz+dz*radius/R))
    faces=[]
    for i in range(len(profile)):
        j=(i+1)%len(profile);a=i*4;c=j*4
        faces.extend([(a,a+1,c+1,c),(a+2,c+2,c+3,a+3),(a,c,c+2,a+2),(a+1,a+3,c+3,c+1)])
    ob=b.mesh('Endless_flat_belt',verts,faces,mat);curved_shapes.smooth(ob)
    uv=ob.data.uv_layers.active
    for face in ob.data.polygons:
        indices=[ob.data.loops[li].vertex_index for li in face.loop_indices]
        seam=any(v//4==0 for v in indices) and any(v//4==len(profile)-1 for v in indices)
        for li in face.loop_indices:
            v=ob.data.loops[li].vertex_index;i=v//4
            uv.data[li].uv=((ob.data.vertices[v].co.x-x)*4, (circumference if seam and i==0 else distances[i]))
    ob['belt_loop_length_m']=circumference;return ob

def build(grade,variant,lod):
    random.seed(640+grade);col=bpy.data.collections.new(f'g{grade}_{variant}_{lod}_editable');bpy.context.scene.collection.children.link(col)
    b=Build(lod,col,M['steel'],None);lanes=SPEC['variants'][variant]['lane_centres_x_m'];outer=max(lanes)+.49
    frame=M['wood'] if grade==1 else M['steel'] if grade==2 else M['alloy'];beltmat=M['canvas'] if grade==1 else M['rubber']
    for x in lanes:
        belt(b,x,beltmat)
        # Bedplate sits directly under the carrying run; the return runs clear.
        b.box('Slider_bed',(x,.770,0),(.76,.020,2*C),M['iron'] if grade==1 else M['steel'])
        for z in [-C,C]:b.cyl('End_drum',(x,YC,z),(R-THICK)*math.cos(math.pi/(2*{'near':16,'medium':10,'far':6}[lod]))-.001,.83,M['iron'] if grade==1 else M['steel'],axis='x')
        for z in [-1.15,0,1.15]:b.cyl('Return_idler',(x,.502,z),.030,.82,M['iron'],axis='x')
    for sign in [-1,1]:
        finish=M['iron'] if grade==1 else M['steel']
        b.box('Nose_transfer_lip',(0,.7975,sign*1.9775),(2*outer+.08,.005,.045),finish)
        b.box('Nose_lip_stiffener',(0,.773,sign*1.996),(2*outer+.08,.050,.008),finish)
        for x in [-outer,outer]:b.box('Nose_lip_mount',(x,.775,sign*1.956),(.070,.045,.045),finish)
    # Common head/tail shaft synchronizes the pair without a centre cargo rail.
    for z in [-C,C]:b.cyl('Common_pulley_axle',(0,YC,z),.032,2*outer+.10,M['steel'],axis='x')
    for z in [-1.15,0,1.15]:
        b.cyl('Return_roller_axle',(0,.502,z),.015,2*outer+.05,M['steel'],axis='x')
        for sign in [-1,1]:b.box('Return_bearing_hanger',(sign*outer,.53,z),(.09,.13,.09),M['iron'] if grade==1 else M['alloy'])
    for sign in [-1,1]:
        x=sign*outer
        b.box('Longitudinal_frame',(x,.658,0),(.105,.215,3.91),frame)
        for z in [-1.38,1.38]:
            b.box('Support_leg',(x,.38 if grade>=3 else .31,z),(.14,.48 if grade>=3 else .62,.18),frame)
            b.box('Ground_shoe',(x,.028,z),(.24,.055,.28),M['iron'] if grade==1 else M['alloy'])
            if grade>=3:
                b.cyl('Levelling_screw',(x,.09,z),.041,.12,M['steel'])
                b.box('Leg_mounting_plate',(x,.50,z),(.14,.10,.25),M['orange'])
        for z in [-C,C]:
            b.box('Bearing_pillow',(x,YC,z),(.15,.19,.23),M['iron'] if grade<3 else M['alloy'])
            b.cyl('Bearing_cap',(x+sign*.083,YC,z),.069,.025,M['steel'],axis='x')
            if lod!='far':
                for dz in [-.078,.078]:b.cyl('Bearing_bolt',(x,.774,z+dz),.018,.016,M['steel'])
        for z in [-1.55,1.55]:
            b.box('Tension_screw_block',(x,.63,z),(.12,.09,.10),M['iron'])
            b.cyl('Takeup_screw',(x,.63,z+(-.12 if z<0 else .12)),.018,.24,M['steel'],axis='z')
        # Low outer guides only; double belt has an unobstructed shared deck.
        if grade==1:
            b.box('Iron_edge_guide',(x,.81,0),(.045,.10,3.55),M['iron'])
            for z in [-1.20,1.20]:b.box('Frame_iron_band',(x,.658,z),(.12,.23,.07),M['iron'])
        else:
            b.box('Outer_guide',(x,.822,0),(.045,.105,3.55),M['steel'])
            for z in [-1.45,0,1.45]:b.box('Guide_standoff',(x,.75,z),(.10,.12,.065),M['alloy'])
        if grade==2:
            b.box('Drive_guard_orange',(x+sign*.065,.663,.80),(.040,.17,1.30),M['orange'])
        elif grade>=3:
            for z in [-1.12,0,1.12]:
                guard=b.box('Removable_guard',(x+sign*.068,.64,z),(.060,.225,.94),M['sheet'] if grade==4 else M['steel'])
                if lod=='near':bevel(guard,.018)
                b.box('Orange_panel_inlay',(x+sign*.102,.598,z),(.010,.070,.75),M['orange'])
                if lod=='near':
                    for zz in [-.32,.32]:b.cyl('Quarter_turn_fastener',(x+sign*.109,.700,z+zz),.017,.008,M['alloy'],axis='x')
                if grade==4 and lod!='far':
                    for zz in [-.25,0,.25]:b.box('Panel_reinforcement_rib',(x+sign*.103,.655,z+zz),(.025,.075,.035),M['alloy'])
    for z in [-1.38,1.38]:
        b.box('Low_cross_tie',(0,.24,z),(2*outer,.10,.12),frame)
        for sign in [-1,1]:b.beam('Frame_knee_brace',(sign*outer,.25,z),(sign*(outer-.30),.46,z),.055,M['iron'] if grade==1 else M['steel'])
    # Low longitudinal diagonals leave both the carrying and return belt clear.
    for sign in [-1,1]:b.beam('Side_diagonal',(sign*outer,.20,-1.3),(sign*outer,.52,1.3),.045,M['iron'] if grade==1 else M['alloy'])
    if grade==1:
        b.cyl('External_shaft_coupling',(outer+.17,YC,C),.063,.28,M['iron'],axis='x')
        b.cyl('Shaft_end_flange',(outer+.30,YC,C),.085,.03,M['steel'],axis='x')
        b.box('Shaft_guard',(outer+.16,.80,C),(.30,.03,.24),M['orange'])
        b.box('Shaft_guard_mount',(outer+.05,.775,C),(.03,.05,.24),M['iron'])
    elif grade in [2,3]:
        housing=b.box('Reduction_gearbox',(outer+.16,.625,C-.10),(.19,.33,.35),M['orange'] if grade==2 else M['alloy'])
        if lod=='near':bevel(housing,.035)
        b.cyl('Electric_gearmotor',(outer+.34,.56,C-.24),.13,.25,M['alloy'],axis='x')
        b.cyl('Motor_end_cover',(outer+.48,.56,C-.24),.12,.035,M['steel'],axis='x')
        if lod!='far':
            for j in range(6):b.cyl('Motor_cooling_ring',(outer+.27+j*.035,.56,C-.24),.138,.009,M['alloy'],axis='x')
        b.box('Motor_mount',(outer+.29,.41,C-.22),(.42,.04,.26),M['steel'])
        b.beam('Motor_support',(outer,.49,C-.22),(outer+.29,.41,C-.22),.07,M['alloy'])
    else:
        # Drum drive lives inside the head pulley; only its sealed end cap shows.
        b.cyl('Sealed_drum_motor_end',(outer+.10,YC,C),.10,.08,M['steel'],axis='x')
        cap=b.box('Drive_electronics',(outer+.15,.58,1.32),(.19,.26,.46),M['sheet'])
        if lod=='near':bevel(cap,.035)
        b.box('Drive_status_strip',(outer+.25,.62,1.32),(.008,.025,.21),M['green'])
    if grade>=3:
        for z in [-1.50,1.10]:
            for sign in [-1,1]:
                x=sign*(outer+.035);b.box('Photoeye_bracket',(x,.876,z),(.09,.14,.08),M['alloy'])
                b.cyl('Photoeye_lens',(x-sign*.048,.910,z),.022,.009,M['green'] if sign==1 else M['black'],axis='x')
        b.tube('Control_conduit',[(outer+.13,.55,-1.5),(outer+.13,.48,-1.5),(outer+.13,.48,1.32)],.016,M['black'])
    for ob in col.objects:
        assert ob.data.uv_layers and ob.data.color_attributes.get('Weathering'),ob.name
        env=SPEC['variants'][variant]['envelope_m']
        for v in ob.data.vertices:
            q=ob.matrix_world@v.co;assert abs(q.x)<=env[0]/2+.001 and abs(q.y)<=env[2]/2+.001 and -.001<=q.z<=env[1],(grade,variant,ob.name,tuple(q))
    return col

def export_all():
    manifest={'contract':SPEC,'assets':{},'blender_version':bpy.app.version_string,'usage':{'builder':'primary assistant','child_agents':[],'image_api_calls':0,'tokens':None}}
    for grade in [1,2,3,4]:
        for variant in ['single','double']:
            name=f'flat_conveyor_g{grade}_{variant}';runtime=[];metrics={}
            for lod in ['near','medium','far']:
                col=build(grade,variant,lod);bpy.ops.object.select_all(action='DESELECT');copies=[]
                for src in col.objects:
                    ob=src.copy();ob.data=src.data.copy();bpy.context.scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
                bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=f'{name}_{lod}';ob.data.calc_loop_triangles()
                metrics[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)};runtime.append(ob)
                assert metrics[lod]['triangles']<=SPEC['lod_budget'][lod] and metrics[lod]['surfaces']<=SPEC['lod_budget']['surfaces']
            for port,pos in SPEC['ports'].items():
                ob=bpy.data.objects.new('Port_'+port,None);ob.location=xyz(pos);bpy.context.scene.collection.objects.link(ob);runtime.append(ob)
            bpy.ops.object.select_all(action='DESELECT')
            for ob in runtime:ob.select_set(True)
            bpy.context.view_layer.objects.active=runtime[0];glb=OUT/(name+'.glb')
            bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
            for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
            for col in bpy.data.collections:col.hide_render=col.hide_viewport=col.name!=f'g{grade}_{variant}_near_editable'
            blend=OUT/(name+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(blend))
            manifest['assets'][name]={'grade':grade,'variant':variant,'metrics':metrics,'artifacts':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [glb,blend]}}
    manifest['sources']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['tools/blender/flat_conveyor_builder.py','tools/blender/workshop_mesh.py','tools/blender/shared_materials.py','tools/blender/curved_shapes.py','data/catalog/flat_conveyor_visuals.json']}
    manifest['textures']={im.name:hashlib.sha256(Path(im.filepath).read_bytes()).hexdigest() for im in bpy.data.images if im.filepath and Path(im.filepath).is_file()}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('FLAT_CONVEYORS_COMPLETE',json.dumps({k:v['metrics'] for k,v in manifest['assets'].items()}))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);setup(a.output);export_all()
