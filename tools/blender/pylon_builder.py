"""Overground pylon G1–G4 candidates: editable sources, three LODs and wire anchors."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workshop_mesh import Build,xyz
from electrical_shapes import turned
from lattice_shapes import tower,cross_truss,angle_member
from pipe_shapes import linear
import shared_materials
p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
ROOT=Path(__file__).resolve().parents[2];OUT=Path(a.output).resolve();OUT.mkdir(parents=True,exist_ok=False)
SPEC=json.loads((ROOT/'docs/asset-workflow/reviews/pylons/scoped-contract.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
M={key:shared_materials.material(ROOT,token,'workshop') for key,token in {'timber':'Shared_Timber','iron':'Shared_Iron','steel':'Local_SatinSteel','dark':'Local_DarkAlloy','porcelain':'Local_ElectricalPorcelain','concrete':'Local_FineConcrete','paint':'Local_CleanEnamel','yellow':'Accent_SafetyYellow','black':'Accent_CableBlack'}.items()}
def tint(source,name,hex):
    m=source.copy();m.name=name;bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for link in list(bs.inputs['Base Color'].links):m.node_tree.links.remove(link)
    bs.inputs['Base Color'].default_value=(*linear(hex),1);return m
M['paint']=tint(M['paint'],'Pylon_Power_Burgundy','731712')
M['brown_ceramic']=tint(M['porcelain'],'Pylon_Glazed_Brown_Porcelain','654a30')

def ring(b,name,p,R,r,mat,axis='y'):
    n={'near':36,'medium':24,'far':14}[b.lod];k=8 if b.lod=='near' else 5;verts=[];ai='xyz'.index(axis);j,l=[i for i in range(3) if i!=ai]
    for i in range(n):
        t=i*math.tau/n
        for q in range(k):
            u=q*math.tau/k;v=list(p);v[ai]+=r*math.sin(u);v[j]+=(R+r*math.cos(u))*math.cos(t);v[l]+=(R+r*math.cos(u))*math.sin(t);verts.append(v)
    ob=b.mesh(name,verts,[(i*k+q,((i+1)%n)*k+q,((i+1)%n)*k+(q+1)%k,i*k+(q+1)%k) for i in range(n) for q in range(k)],mat)
    for f in ob.data.polygons:f.use_smooth=True
    return ob
def insulator(b,name,start,end,radius,grade):
    """Ceramic long rod with isolated metal end fittings; any orientation."""
    start,end=Vector(start),Vector(end);length=(end-start).length
    count=max(3,round(length/({'near':.14,'medium':.22,'far':.38}[b.lod])))
    profile=[(0,radius*.33),(.08,radius*.33)]
    for i in range(count):
        d=.10+(length-.24)*i/count;profile.extend([(d,radius*.35),(d+.025,radius),(d+.06,radius*.82),(d+.09,radius*.35)])
    profile.extend([(length-.04,radius*.32),(length,radius*.32)])
    ob=turned(b,name,(0,0,0),profile,M['brown_ceramic'] if grade==1 else M['porcelain'])
    direction=Vector(xyz(end-start));rotation=Vector((0,0,1)).rotation_difference(direction.normalized())
    for v in ob.data.vertices:v.co=rotation@v.co+Vector(xyz(start))
    # Short metal couplings at the ends, never a rod across the porcelain length.
    delta=(end-start).normalized()*.09
    b.beam(name+'_top_eye',start-delta,start+delta,.07,M['steel'])
    b.beam(name+'_bottom_eye',end-delta,end+delta,.07,M['steel'])
    return ob
def clamp(b,p,name,anchors):
    x,y,z=p
    b.box('Conductor_saddle',(x,y+.06,z),(.16,.12,.44),M['steel'])
    for zz in [-.13,.13]:ring(b,'Clamp_collar',(x,y,z+zz),.045,.018,M['dark'],'z')
    anchors.append({'id':name,'position_m':list(p),'axis':[0,0,1],'kind':'phase'})
def bundle(b,phase,p,count,anchors):
    x,y,z=p
    if count==1:clamp(b,p,'Wire_'+phase+'_1',anchors);return
    radius=.34 if count==2 else .62
    pts=[(x+radius*math.cos(i*math.tau/count),y+radius*math.sin(i*math.tau/count),z) for i in range(count)]
    # Rigid suspension yoke belongs to this phase only.
    for i,q in enumerate(pts):
        b.beam('Bundle_yoke',(x,y+.35,z),q,.065,M['steel']);clamp(b,q,'Wire_'+phase+'_'+str(i+1),anchors)
    if count>2:
        for i,q in enumerate(pts):b.beam('Hex_bundle_yoke',q,pts[(i+1)%count],.055,M['steel'])
def footing(b,x,z,size):
    b.box('Individual_concrete_footing',(x,.20,z),(size,.40,size),M['concrete'])
    b.box('Steel_base_plate',(x,.44,z),(size*.72,.08,size*.72),M['steel'])
    if b.lod!='far':
        for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]:b.cyl('Foundation_anchor_nut',(x+dx*size*.25,.51,z+dz*size*.25),.045,.08,M['dark'])
def identity_plate(b,p,grade):
    x,y,z=p;b.box('Power_ID_plate',(x,y,z),(.46,.50,.055),M['paint'])
    b.mesh('Electrical_warning',[(x-.15,y-.14,z+.032),(x+.15,y-.14,z+.032),(x,y+.15,z+.032)],[(0,1,2)],M['yellow'])
    b.mesh('Lightning_symbol',[(x+.04,y+.10,z+.035),(x-.05,y-.005,z+.035),(x+.01,y-.005,z+.035),(x-.04,y-.1,z+.035),(x+.07,y+.02,z+.035),(x+.02,y+.02,z+.035)],[(0,1,2,3,4,5)],M['black'])
def shield(b,x,y,anchors):
    b.box('Shield_wire_clamp',(x,y,0),(.18,.12,.34),M['dark']);anchors.append({'id':'Shield_'+('L' if x<0 else 'R'),'position_m':[x,y,0],'axis':[0,0,1],'kind':'earth'})
def build(grade,lod):
    random.seed(26100+grade);col=bpy.data.collections.new(f'pylon_g{grade}_{lod}_editable');bpy.context.scene.collection.children.link(col)
    b=Build(lod,col,M['steel'],M['concrete']);anchors=[];b.group='Structure'
    if grade==1:
        ob=turned(b,'Timber_pole',(0,0,0),[(0,.25),(1,.24),(3,.22),(5,.205),(7.37,.18)],M['timber'])
        # Axial grain, small deterministic irregularity without a visibly leaning support.
        uv=ob.data.uv_layers.active
        for face in ob.data.polygons:
            for li in face.loop_indices:
                v=ob.data.vertices[ob.data.loops[li].vertex_index].co;uv.data[li].uv=(math.atan2(v.y,v.x)/math.tau,v.z*.18)
        b.box('Timber_crossarm',(0,7.25,0),(4.35,.25,.24),M['timber'])
        for x in [-1.60,1.60]:b.beam('Timber_knee_brace',(0,6.3,0),(x,7.15,0),.14,M['timber'])
        for y in [1.1,6.28,7.25]:ring(b,'Pole_iron_strap',(0,y,0),.255 if y<2 else .22 if y<7 else .204,.027,M['iron'])
        for x in [-1.75,0,1.75]:
            start=(x,7.40,0);end=(x,8.12,0);insulator(b,'Pin_insulator',start,end,.17,grade)
            b.beam('Insulator_mounting_pin',(x,7.25,0),start,.065,M['iron']);clamp(b,end,'Wire_'+['A','B','C'][[-1.75,0,1.75].index(x)]+'_1',anchors)
        identity_plate(b,(0,1.70,.25),grade)
    elif grade==2:
        for x in [-1.75,1.75]:
            for z in [-1.75,1.75]:footing(b,x,z,.85)
        tower(b,'Compact_tower',[(.48,1.75,1.75),(4,1.4,1.4),(8,1.02,1.02),(12,.67,.67),(15.75,.47,.47),(17,.36,.36)],M['steel'],M['dark'],member=.20)
        cross_truss(b,'Basic_crossarm',-4.8,4.8,15.15,16.05,.50,8,M['steel'],M['dark'],.18)
        for x,phase in [(-4.5,'A'),(4.5,'C')]:
            b.beam('Insulator_attachment',(x,15.15,-.5),(x,15.15,.5),.12,M['steel'])
            insulator(b,'Suspension_'+phase,(x,15.08,0),(x,13.62,0),.19,grade);clamp(b,(x,13.53,0),'Wire_'+phase+'_1',anchors)
        b.box('Centre_insulator_seat',(0,17.02,0),(.80,.12,.80),M['steel'])
        insulator(b,'Centre_post',(0,17.08,0),(0,18.25,0),.20,grade);clamp(b,(0,18.34,0),'Wire_B_1',anchors)
        for x in [-1.8,1.8]:
            b.beam('Shield_horn',(x*.45,15.80,0),(x,19.25,0),.11,M['steel']);shield(b,x,19.25,anchors)
        b.beam('Sign_backing',(-1.6,1.9,1.60),(1.6,1.9,1.60),.08,M['steel']);identity_plate(b,(0,1.90,1.64),grade)
    elif grade==3:
        for x in [-2.6,2.6]:
            for z in [-2.6,2.6]:footing(b,x,z,1.10)
        tower(b,'Cathead_stem',[(.48,2.6,2.6),(4,2.3,2.3),(8,2.05,1.95),(12,1.8,1.55),(15,1.65,1.25),(17,1.55,1.05)],M['steel'],M['dark'],member=.34)
        # Broad, four-chord box forks bear onto a reinforced mast head. Each
        # fork has a finite-width root rather than converging to a single point.
        for zsign in [-1,1]:
            angle_member(b,'Cathead_root_header',(-1.55,17,zsign*1.05),(1.55,17,zsign*1.05),.36,M['steel'])
        for sign in [-1,1]:
            levels=[]
            for j in range(5):
                t=j/4;y=17+7.1*t;inside=.65+2.05*t;outside=1.55+2.95*t;depth=1.05-.25*t
                points=[(sign*x,y,z*depth) for x,z in [(inside,-1),(outside,-1),(outside,1),(inside,1)]]
                levels.append(points)
                for i in range(4):angle_member(b,'Fork_panel_tie',points[i],points[(i+1)%4],.20,M['steel'])
            for row in range(4):
                for i in range(4):
                    angle_member(b,'Cathead_fork_chord',levels[row][i],levels[row+1][i],.38 if i in (1,2) else .30,M['steel'])
                    j=(i+1)%4
                    a,c=(levels[row][i],levels[row+1][j]) if row%2==0 else (levels[row][j],levels[row+1][i])
                    angle_member(b,'Fork_diagonal',a,c,.18,M['dark'])
            for zsign in [-1,1]:
                # Knee braces deliver the inner chord load into the mast legs
                # below the head ring; paired gussets distribute the root load.
                angle_member(b,'Cathead_root_knee',(sign*1.65,15,zsign*1.25),(sign*.65,17,zsign*1.05),.27,M['steel'])
                for dz in [-.21,.21]:
                    outline=[(.50,16.70),(1.70,16.70),(1.94,17.90),(.86,17.90)]
                    verts=[(sign*x,y,zsign*(1.05-.25*max(0,y-17)/7.1)+dz+thickness) for thickness in [-.022,.022] for x,y in outline]
                    b.mesh('Cathead_root_gusset',verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M['steel'])
                if lod=='near':
                    for x,y in [(.70,16.96),(1.48,16.96),(.99,17.65),(1.63,17.65)]:
                        b.cyl('Fork_root_bolt',(sign*x,y,zsign*(1.05-.25*max(0,y-17)/7.1+.26)),.052,.05,M['dark'],axis='z')
        cross_truss(b,'Wide_crossarm',-8.2,8.2,24.1,26,.8,10,M['steel'],M['dark'],.24)
        for x,phase in [(-7.4,'A'),(0,'B'),(7.4,'C')]:
            b.beam('Suspension_anchor',(x,24.1,-.8),(x,24.1,.8),.16,M['steel'])
            insulator(b,'Long_suspension_'+phase,(x,24.02,0),(x,20.95,0),.23,grade)
            ring(b,'Grading_ring',(x,21.15,0),.39,.035,M['steel'])
            for dx in [-.39,.39]:b.beam('Grading_ring_support',(x,20.95,0),(x+dx,21.15,0),.035,M['steel'])
            bundle(b,phase,(x,20.51,0),2,anchors)
        for sign in [-1,1]:
            for dx in [-.55,.55]:b.beam('Peak_mounting_beam',(sign*4.5+dx,26,-.8),(sign*4.5+dx,26,.8),.16,M['steel'])
            tower(b,'Shield_peak',[(26,.55,.55),(27.8,.30,.30),(29.7,.07,.07)],M['steel'],M['dark'],centre_x=sign*4.5,member=.14)
            shield(b,sign*4.5,29.75,anchors)
        b.beam('Sign_backing',(-2.4,1.9,2.44),(2.4,1.9,2.44),.10,M['steel']);identity_plate(b,(0,1.90,2.50),grade)
    else:
        for centre in [-7,7]:
            for dx in [-1.75,1.75]:
                for z in [-2.25,2.25]:footing(b,centre+dx,z,1.20)
            tower(b,'Portal_leg',[(.48,1.75,2.25),(5,1.58,2.04),(10,1.38,1.8),(15,1.19,1.58),(20,1.04,1.35),(25,.92,1.13),(30,.80,.98),(34,.72,.90),(36,.68,.88)],M['steel'],M['dark'],centre_x=centre,member=.31)
        cross_truss(b,'Portal_crossbeam',-13,13,34,36,.90,14,M['steel'],M['dark'],.30)
        for x,phase in [(-11,'A'),(0,'B'),(11,'C')]:
            for dx in [-1.5,1.5]:
                b.beam('V_string_anchor',(x+dx,34,-.9),(x+dx,34,.9),.19,M['steel'])
                insulator(b,'V_suspension_'+phase,(x+dx,33.92,0),(x,28.8,0),.28,grade)
            ring(b,'HV_grading_ring',(x,29.05,0),.72,.045,M['steel'])
            for dx in [-.72,.72]:b.beam('HV_ring_support',(x,28.8,0),(x+dx,29.05,0),.04,M['steel'])
            b.beam('Bundle_yoke_drop',(x,28.8,0),(x,28.35,0),.12,M['steel'])
            bundle(b,phase,(x,28.0,0),6,anchors)
        for x in [-7,7]:
            tower(b,'Portal_shield_peak',[(36,.68,.88),(38,.36,.36),(40.5,.08,.08)],M['steel'],M['dark'],centre_x=x,member=.18);shield(b,x,40.56,anchors)
        b.beam('Sign_backing',(-8.7,1.9,2.17),(-5.3,1.9,2.17),.12,M['steel']);identity_plate(b,(-7,1.90,2.23),grade)
    # A visible, grounded earthing lead; no invented dangling power conductor.
    if grade>1:
        x,z=((-1.75,1.75) if grade==2 else (-2.6,2.6) if grade==3 else (-8.75,2.25))
        b.tube('Earthing_downlead',[(x,.1,z),(x,.8,z),(x+.10,1.8,z-.1)],.018,M['dark'])
    limit=SPEC['grades'][grade-1]['visual_envelope_m']
    for ob in col.objects:
        assert ob.data.uv_layers and ob.data.color_attributes.get('Weathering'),ob.name
        for v in ob.data.vertices:
            q=ob.matrix_world@v.co;assert abs(q.x)<=limit[0]/2+.001 and abs(q.y)<=limit[2]/2+.001 and -.001<=q.z<=limit[1],(grade,ob.name,tuple(q))
    assert len([a for a in anchors if a['kind']=='phase'])==3*SPEC['grades'][grade-1]['bundle_count']
    return col,anchors

manifest={'contract':SPEC,'grades':{},'sources':{},'blender_version':bpy.app.version_string,'usage':{'builder':'primary assistant','child_agents':[],'image_api_requests':0,'tokens':None}}
for grade in [1,2,3,4]:
    cols=[];runtime=[];metrics={};anchor_set=None
    for lod in ['near','medium','far']:
        col,anchors=build(grade,lod);cols.append(col)
        assert anchor_set is None or anchor_set==anchors;anchor_set=anchors
        bpy.ops.object.select_all(action='DESELECT');copies=[]
        for src in col.objects:
            ob=src.copy();ob.data=src.data.copy();bpy.context.scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=f'pylon_g{grade}_{lod}';ob.data.calc_loop_triangles();metrics[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)};runtime.append(ob)
        assert metrics[lod]['triangles']<=SPEC['budget'][lod] and metrics[lod]['surfaces']<=SPEC['budget']['surfaces']
    for rec in anchor_set:
        ob=bpy.data.objects.new(rec['id'],None);bpy.context.scene.collection.objects.link(ob);ob.location=xyz(rec['position_m']);runtime.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime:ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0];glb=OUT/f'pylon_g{grade}.glb'
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
    for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
    for c in bpy.data.collections:c.hide_render=c.hide_viewport=c.name!=f'pylon_g{grade}_near_editable'
    blend=OUT/f'pylon_g{grade}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    manifest['grades'][str(grade)]={'metrics':metrics,'anchors':anchor_set,'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [glb,blend]}}
for f in ['tools/blender/pylon_builder.py','tools/blender/lattice_shapes.py','tools/blender/electrical_shapes.py','tools/blender/workshop_mesh.py','tools/blender/shared_materials.py','tools/blender/curved_shapes.py','tools/blender/pipe_shapes.py','docs/asset-workflow/reviews/pylons/scoped-contract.json']:
    manifest['sources'][f]=hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
manifest['textures']={str(Path(im.filepath).resolve()):hashlib.sha256(Path(im.filepath).read_bytes()).hexdigest() for im in bpy.data.images if im.filepath and Path(im.filepath).is_file()}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('PYLONS_COMPLETE',json.dumps({g:v['metrics'] for g,v in manifest['grades'].items()}))
