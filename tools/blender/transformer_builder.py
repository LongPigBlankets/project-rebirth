"""Direct 8x8 m transformer candidates; shared PBR finishes, three editable LODs."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workshop_mesh import Build,xyz
from electrical_shapes import turned
from curved_shapes import smooth
from pipe_shapes import rounded_path,linear
import shared_materials
p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
ROOT=Path(__file__).resolve().parents[2];OUT=Path(a.output).resolve();OUT.mkdir(parents=True,exist_ok=False)
SPEC=json.loads((ROOT/'docs/asset-workflow/reviews/transformers/scoped-contract.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
M={key:shared_materials.material(ROOT,token,'workshop') for key,token in {'concrete':'Local_FineConcrete','steel':'Local_SatinSteel','polish':'Local_PolishedMetal','dark':'Local_DarkAlloy','sheet':'Local_SheetGrey','enamel':'Local_NeutralEnamel','paint':'Local_CleanEnamel','ceramic':'Local_ElectricalPorcelain','cable':'Accent_CableBlack','yellow':'Accent_SafetyYellow','copper':'Shared_Copper'}.items()}
# Portable baked tint, preserving the common enamel roughness and normal maps.
M['paint']=M['paint'].copy();M['paint'].name='Transformer_Power_Burgundy';nt=M['paint'].node_tree;bs=nt.nodes.get('Principled BSDF');socket=bs.inputs['Base Color']
for link in list(socket.links):nt.links.remove(link)
bs.inputs['Base Color'].default_value=(*linear('731712'),1)

def tube(b,n,p,r,m='steel'):return b.tube(n,rounded_path(p,max(.065,r*2),8 if b.lod=='near' else 5),r,M[m])
def torus(b,n,p,R,r,m='polish',axis='y'):
    count={'near':40,'medium':28,'far':18}[b.lod];k={'near':8,'medium':6,'far':5}[b.lod];verts=[]
    axis_i='xyz'.index(axis);j,l=[q for q in range(3) if q!=axis_i]
    for i in range(count):
        t=i*math.tau/count
        for q in range(k):
            f=q*math.tau/k;v=list(p);v[axis_i]+=r*math.sin(f);v[j]+=(R+r*math.cos(f))*math.cos(t);v[l]+=(R+r*math.cos(f))*math.sin(t);verts.append(v)
    faces=[(i*k+q,((i+1)%count)*k+q,((i+1)%count)*k+(q+1)%k,i*k+(q+1)%k) for i in range(count) for q in range(k)]
    return smooth(b.mesh(n,verts,faces,M[m]))
def bolt(b,n,p,axis='y'):
    if b.lod=='far':return
    b.cyl(n,p,.028 if b.lod=='near' else .035,.035,M['steel'],axis)
def ribbed_bushing(b,n,p,height,r):
    sheds=round(height/(.115 if b.lod=='near' else .18 if b.lod=='medium' else .28));profile=[(0,r*.8),(.10,r*.8),(.15,r*.48)]
    for i in range(sheds):
        y=.18+(height-.35)*i/sheds
        profile.extend([(y,r*.48),(y+.012,r),(y+.046,r*.92),(y+.07,r*.48)])
    profile.extend([(height-.08,r*.43),(height,r*.43)])
    return turned(b,n,p,profile,M['ceramic'])
def hazard(b,p):
    x,y,z=p;b.mesh('Electrical_warning_triangle',[(x-.11,y-.10,z),(x+.11,y-.10,z),(x,y+.10,z)],[(0,1,2)],M['yellow'])
    b.mesh('Lightning_symbol',[(x+.025,y+.067,z+.004),(x-.035,y-.006,z+.004),(x+.002,y-.006,z+.004),(x-.027,y-.072,z+.004),(x+.049,y+.014,z+.004),(x+.009,y+.014,z+.004)],[(0,1,2,3,4,5)],M['cable'])
def fan(b,x,y,z):
    b.cyl('Fan_motor',(x,y,z-.08),.115,.25,M['dark'],'z')
    torus(b,'Fan_guard_outer',(x,y,z+.075),.39,.025,'steel','z')
    for R in [.13,.23,.32]:torus(b,'Fan_guard_ring',(x,y,z+.088),R,.011,'steel','z')
    for j in range(6):
        t=j*math.tau/6
        b.beam('Fan_guard_spoke',(x,y,z+.10),(x+.385*math.cos(t),y+.385*math.sin(t),z+.10),.014,M['steel'])
        if b.lod!='far':
            u=Vector((math.cos(t),math.sin(t),0));v=Vector((-math.sin(t),math.cos(t),0));c=Vector((x,y,z))
            points=[tuple(c+u*r+v*w) for r,w in [(.10,-.04),(.35,-.08),(.37,.06),(.14,.07)]]
            b.mesh('Fan_blade',points,[(0,1,2,3)],M['dark'])

def build(grade,lod):
    random.seed(32100+grade);col=bpy.data.collections.new(f'transformer_g{grade}_{lod}_editable');bpy.context.scene.collection.children.link(col);b=Build(lod,col,M['steel'],M['concrete']);B=b.box
    b.group='Foundation';B('Shared_concrete_slab',(0,.15,0),(8,.30,8),M['concrete'])
    # Low containment upstand, with the front personnel aisle outside the bund.
    for x in [-3.62,3.62]:B('Bund_side',(x,.43,-.5),(.16,.26,5.2),M['concrete'])
    for z in [-3.02,2.02]:B('Bund_end',(0,.43,z),(7.08,.26,.16),M['concrete'])
    B('Oil_bund_floor',(0,.325,-.5),(7.08,.05,4.92),M['sheet'])
    width=4.2 if grade==1 else 4.65;depth=2.4 if grade==1 else 2.7;low=.72;top=3.25 if grade==1 else 4.18;zc=-.40
    b.group='Tank'
    for x in [-1.35,1.35]:
        B('Steel_base_rail',(x,.535,zc),(.24,.37,3.5),M['dark'])
        for z in [-1.85,1.05]:
            B('Tank_mounting_foot',(x,.63,z),(.54,.18,.30),M['steel'])
            for dx in [-.18,.18]:bolt(b,'Anchor_nut',(x+dx,.74,z))
    tank=B('Oil_filled_tank',(0,(low+top)/2,zc),(width,top-low,depth),M['enamel'])
    mod=tank.modifiers.new('Pressed_tank_edges','BEVEL');mod.width=.09;mod.segments=3 if lod=='near' else 2;bpy.context.view_layer.objects.active=tank;bpy.ops.object.modifier_apply(modifier=mod.name)
    # Shallow exterior band, separate from all fins and porcelain.
    for z in [zc-depth/2-.006,zc+depth/2+.006]:B('Burgundy_tank_band',(0,low+(top-low)*.52,z),(width-.18,.62 if grade==1 else 2.10,.016),M['paint'])
    for x in [-width/2-.006,width/2+.006]:B('Burgundy_end_band',(x,low+(top-low)*.52,zc),(.016,.62 if grade==1 else 2.10,depth-.18),M['paint'])
    B('Bolted_tank_lid',(0,top+.06,zc),(width+.16,.12,depth+.16),M['steel'])
    B('Lid_gasket',(0,top-.006,zc),(width+.11,.025,depth+.11),M['dark'])
    for x in [-width/2+.10,width/2-.10]:
        for z in [zc-depth/2+.14+i*(depth-.28)/7 for i in range(8)]:bolt(b,'Lid_bolt',(x,top+.135,z))
    for z in [zc-depth/2+.04,zc+depth/2-.04]:
        for x in [-1.55,-.8,0,.8,1.55]:bolt(b,'Lid_bolt',(x,top+.135,z))
    for x in [-1.8,1.8]:
        for z in [zc-depth/2-.025,zc+depth/2+.025]:
            B('Tank_stiffener',(x,(low+top)/2,z),(.085,top-low-.2,.06),M['steel'])
    # Paired radiator banks have headers entering their thin hollow cooling panels.
    b.group='Cooling';rx=2.65 if grade==1 else 3.02;finwidth=.70 if grade==1 else .84;radtop=top-.28
    fin_count={'near':18 if grade==1 else 22,'medium':12 if grade==1 else 15,'far':7 if grade==1 else 9}[lod]
    for sign in [-1,1]:
        x=sign*rx
        for zz in [-1.58,.83]:
            B('Radiator_support_foot',(x,.43,zz),(.52,.18,.35),M['steel'])
            B('Radiator_support_leg',(x,.69,zz),(.10,.42,.12),M['dark'])
        B('Radiator_lower_bearer',(x,.86,-.37),(finwidth,.10,2.80),M['dark'])
        for i in range(fin_count):
            z=-1.67+i*2.6/(fin_count-1)
            B('Pressed_cooling_panel',(x,(.87+radtop)/2,z),(finwidth,radtop-.87,.052 if lod!='far' else .085),M['sheet'])
            if lod=='near':
                for dx in [-finwidth*.28,0,finwidth*.28]:B('Radiator_pressed_rib',(x+dx,(.91+radtop)/2,z+.03),(.035,radtop-.97,.018),M['steel'])
        for y in [1.02,radtop-.12]:
            tube(b,'Radiator_oil_header',[(x,y,-1.8),(x,y,1.08)],.09)
            for z in [-1.45,.70]:
                tube(b,'Radiator_tank_connection',[(sign*(width/2-.03),y,z),(x,y,z)],.08)
                b.cyl('Oil_union_flange',(sign*(width/2+.18),y,z),.14,.045,M['steel'],'x')
        if grade==2:
            for y in [1.32,2.27,3.22]:
                B('Fan_mounting_bar',(x,y,1.11),(.82,.06,.10),M['steel']);fan(b,x,y,1.28)
                torus(b,'Fan_duct_lip',(x,y,1.355),.452,.037,'paint','z')
            # TL5 cooling cassettes: open louvres outside the existing fins.
            # Capped frames attach to the lower bearer; openings retain airflow.
            outer=sign*3.50
            for z in [-1.84]:
                ob=B('Cooling_cassette_end',(x,2.38,z),(1.00,3.10,.13),M['paint'])
                mod=ob.modifiers.new('Folded_cassette_edges','BEVEL');mod.width=.055;mod.segments=3 if lod=='near' else 2
                bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
            for dx in [-.46,.46]:
                B('Fan_cassette_front_post',(x+dx,2.38,1.10),(.08,3.10,.13),M['paint'])
            for y in [.86,3.98]:
                B('Cooling_cassette_cap',(x,y,-.37),(1.00,.12,3.07),M['paint'])
            for y in [1.13+i*.235 for i in range(12)]:
                B('Cooling_air_louvre',(outer,y,-.37),(.06,.085,2.85),M['dark'])
            for z in [-1.75,1.0]:
                B('Louvre_retainer',(outer,2.37,z),(.07,2.78,.055),M['steel'])
    # Supported expansion conservator, with closed dished end caps and oil line.
    b.group='Conservator';cy=top+.85;cz=-2.10;r=.36 if grade==1 else .44;length=3.4 if grade==1 else 3.8
    turned(b,'Oil_conservator',(-length/2,cy,cz),[(0,.05),(.07,r*.55),(.18,r),(length-.18,r),(length-.07,r*.55),(length,.05)],M['enamel'],'x')
    for x in [-1.12,1.12]:
        b.beam('Conservator_outrigger',(x,top+.16,-1.05),(x,top+.16,cz),.12,M['dark'])
        b.beam('Conservator_brace',(x,top-.60,zc-depth/2),(x,top+.16,cz),.075,M['steel'])
        B('Conservator_saddle_post',(x,(top+.16+cy-r)/2,cz),(.17,cy-r-top-.16,.24),M['steel'])
        # Curved band contacts tank circumference; support is not a flat slab through it.
        torus(b,'Conservator_saddle_band',(x,cy,cz),r+.017,.023,'dark','x')
    tube(b,'Oil_expansion_line',[(-.55,top+.10,-1.0),(-.55,top+.40,-1.0),(-.55,top+.40,cz),(-.55,cy-r+.03,cz)],.075)
    tube(b,'Breather_pipe',[(length/2-.22,cy,cz),(length/2+.22,cy,cz),(length/2+.22,1.95,cz)],.028)
    b.cyl('Silica_breather',(length/2+.22,1.77,cz),.105,.34,M['ceramic'])
    b.cyl('Breather_cap',(length/2+.22,1.97,cz),.125,.07,M['dark'])
    b.cyl('Breather_oil_cup',(length/2+.22,1.56,cz),.11,.08,M['steel'])
    # Six independent terminal towers. External lines attach later; no dangling spans.
    b.group='Bushings';hv=2.1 if grade==1 else 3.35;lv=1.02 if grade==1 else 1.72
    terminal=[]
    for side,z,height,rad in [('Input',-.94,lv,.16 if grade==1 else .21),('Output',.43,hv,.23 if grade==1 else .31)]:
        for phase,x in enumerate([-1.52,0,1.52]):
            y=top+.12;b.cyl(side+'_bushing_socket',(x,y+.12,z),rad*1.35,.24,M['steel']);ribbed_bushing(b,side+'_porcelain_sheds',(x,y+.24,z),height,rad)
            tip=y+.24+height;b.cyl(side+'_terminal_cap',(x,tip+.045,z),rad*.6,.09,M['polish'])
            b.cyl(side+'_terminal_stud',(x,tip+.13,z),.055,.13,M['polish'])
            B(side+'_terminal_palm',(x,tip+.205,z),(.22,.035,.13),M['steel'])
            if side=='Output' or grade==2:
                R=rad*1.55;torus(b,side+'_corona_ring',(x,tip-.08,z),R,.035)
                for dx in [-R*.7,R*.7]:b.beam('Corona_ring_support',(x,tip+.06,z),(x+dx,tip-.08,z),.025,M['steel'])
            terminal.append({'id':side.lower()+'_'+str(phase+1),'position':[x,tip+.22,z]})
    # On-load tap-changer housing, bolted into front of tank, accessible motor box.
    b.group='TapChanger';tx=1.35;tz=1.34;th=top-.3
    b.cyl('Tap_changer_chamber',(tx,(.75+th)/2,tz),.27,th-.75,M['enamel'])
    b.cyl('Tap_changer_lid',(tx,th+.035,tz),.32,.07,M['steel'])
    for y in [1.1,th-.25]:tube(b,'Tap_changer_tank_stub',[(tx,y,zc+depth/2-.02),(tx,y,tz)],.10)
    B('Tap_motor_cabinet',(tx,1.21,1.70),(.64,.76,.36),M['sheet']);B('Tap_motor_door',(tx,1.21,1.89),(.57,.69,.03),M['paint']);hazard(b,(tx,1.31,1.913))
    for y in [.90,1.53]:B('Tap_motor_mount',(tx,y,1.44),(.45,.08,.43),M['steel'])
    # Reachable control box outside the containment lip. Clear route in front.
    b.group='Controls';cx=-1.0;cz=2.80
    B('Control_plinth',(cx,.43,cz),(1.45,.26,.73),M['concrete']);B('Marshalling_cabinet',(cx,1.34,cz),(1.25,1.55,.57),M['sheet'])
    B('Control_roof',(cx,2.145,cz),(1.38,.09,.68),M['enamel'])
    for x in [cx-.30,cx+.30]:
        B('Control_door',(x,1.35,cz+.300),(.57,1.42,.035),M['paint']);B('Door_handle',(x+.19,1.32,cz+.33),(.025,.19,.035),M['steel'])
        if lod!='far':
            for y in [.81,.88,.95]:B('Cabinet_vent',(x,y,cz+.327),(.40,.018,.016),M['dark'])
    hazard(b,(cx-.30,1.70,cz+.327))
    if grade==2:
        B('Monitoring_display_bezel',(cx+.26,1.73,cz+.337),(.48,.36,.028),M['dark'])
        B('Monitoring_display',(cx+.26,1.74,cz+.356),(.39,.25,.014),M['cable'])
        for y in [1.67,1.74,1.81]:B('Display_readout',(cx+.22,y,cz+.366),(.21,.015,.004),M['ceramic'])
        for x in [cx+.16,cx+.26,cx+.36]:b.cyl('Status_lamp',(x,1.55,cz+.35),.018,.018,M['ceramic'],'z')
    # Sealed low-level trench and cabinet conduits, never mistaken for HV air conductors.
    B('Covered_control_trench',(-1,.335,1.89),(.32,.04,1.32),M['dark'])
    tube(b,'Cabinet_cable_conduit',[(-1,.35,2.55),(-1,.65,2.55)],.035,'cable')
    for x in [-1.8,1.8]:
        tube(b,'Tank_earth_strap',[(x,.80,zc+depth/2+.04),(x,.38,zc+depth/2+.04),(x,.38,2.02)],.018,'copper')
    # Surface guards and measurable footprint/access checks, all LODs.
    errors=[];count=0
    for ob in col.objects:
        count+=1
        assert ob.data.uv_layers and ob.data.color_attributes.get('Weathering'),ob.name
        for v in ob.data.vertices:
            q=ob.matrix_world@v.co
            assert abs(q.x)<=4.001 and abs(q.y)<=4.001 and -.001<=q.z<=SPEC['grades'][grade-1]['height_limit_m'],(ob.name,tuple(q))
    assert 4-(cz+.34)>=.8
    assert (cz-.37)-2.10>=.30 # cabinet is outside oil bund, main access from south
    return col,terminal,{'checks':count+2,'failures':errors}

manifest={'spec':SPEC,'grades':{},'usage':{'builder':'primary assistant','child_agents':[],'tokens':None},'sources':{}}
for grade in [1,2]:
    sources=[];runtime=[];metrics={};checks={};terminals=[]
    for lod in ['near','medium','far']:
        col,terminals,checks[lod]=build(grade,lod);sources.append(col);bpy.ops.object.select_all(action='DESELECT');copies=[]
        for src in col.objects:
            ob=src.copy();ob.data=src.data.copy();bpy.context.scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=f'transformer_g{grade}_{lod}';ob.data.calc_loop_triangles();metrics[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)};runtime.append(ob)
        assert metrics[lod]['triangles']<=SPEC['budget'][lod] and metrics[lod]['surfaces']<=SPEC['budget']['surfaces'],metrics[lod]
    for rec in SPEC['interfaces']+terminals:
        ob=bpy.data.objects.new(('Port_' if 'position_m' in rec else 'Terminal_')+rec['id'],None);bpy.context.scene.collection.objects.link(ob);ob.location=xyz(rec.get('position_m',rec.get('position')));runtime.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime:ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0];file=OUT/f'transformer_g{grade}.glb';bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
    for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
    for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
    # Only this grade is visible in its editable Blender source.
    for c in bpy.data.collections:
        if c.name.startswith('transformer_') and not c.name.startswith(f'transformer_g{grade}_'):c.hide_render=c.hide_viewport=True
    bpy.data.texts.new(f'transformer_g{grade}_contract.json').write(json.dumps(SPEC,indent=2))
    blend=OUT/f'transformer_g{grade}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    manifest['grades'][str(grade)]={'metrics':metrics,'checks':checks,'terminals':terminals,'artifacts':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [file,blend]}}
for file in [Path(__file__),ROOT/'tools/blender/workshop_mesh.py',ROOT/'tools/blender/electrical_shapes.py',ROOT/'tools/blender/shared_materials.py',ROOT/'tools/blender/curved_shapes.py',ROOT/'docs/asset-workflow/reviews/transformers/scoped-contract.json']:
    manifest['sources'][str(file.relative_to(ROOT))]=hashlib.sha256(file.read_bytes()).hexdigest()
manifest['textures']={str(Path(im.filepath).resolve()):hashlib.sha256(Path(im.filepath).read_bytes()).hexdigest() for im in bpy.data.images if im.filepath and Path(im.filepath).is_file()}
manifest['blender_version']=bpy.app.version_string
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('TRANSFORMERS_COMPLETE',json.dumps({g:d['metrics'] for g,d in manifest['grades'].items()}))
