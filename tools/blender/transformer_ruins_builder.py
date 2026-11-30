"""Damage the approved transformer source meshes; variants retain grade and footprint."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy,bmesh
import numpy as np
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workshop_mesh import Build,xyz
from electrical_shapes import turned
from pipe_shapes import rounded_path,linear
p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);source=Path(a.source).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
manifest={'state':'ruined','grades':{},'source_build':str(source),'source_sha256':{},'scope':'Static appearance variants of the same grades; no extra technology tiers or functioning terminals.'}
def gp(ob):
    vs=[ob.matrix_world@v.co for v in ob.data.vertices];v=sum(vs,Vector())/len(vs);return Vector((v.x,v.z,-v.y))
def truncate(ob,height):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,0,height),plane_no=(0,0,1),clear_outer=True)
    edges=[e for e in bm.edges if e.is_boundary]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
def shader(mat):return next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def flatcopy(mat,name,color,rough,metal):
    m=mat.copy();m.name=name;s=shader(m)
    for key,value in [('Base Color',(*linear(color),1)),('Roughness',rough),('Metallic',metal)]:
        for link in list(s.inputs[key].links):m.node_tree.links.remove(link)
        s.inputs[key].default_value=value
    return m
def weathered(mat,name,color,coverage=.27):
    """Packed, exportable mottled/chipped albedo; no unsupported procedural GLB shader."""
    m=flatcopy(mat,name,color,.88,.24);size=512
    y,x=np.mgrid[0:size,0:size]/size;field=np.zeros((size,size))
    rng=np.random.default_rng(422)
    for cells,amplitude in [(4,1),(11,.50),(29,.22),(79,.09)]:
        grid=rng.random((cells,cells));xx=x*cells;yy=y*cells
        ix=xx.astype(int);iy=yy.astype(int);fx=xx-ix;fy=yy-iy
        fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
        field+=amplitude*((1-fy)*((1-fx)*grid[iy%cells,ix%cells]+fx*grid[iy%cells,(ix+1)%cells])+fy*((1-fx)*grid[(iy+1)%cells,ix%cells]+fx*grid[(iy+1)%cells,(ix+1)%cells]))
    threshold=np.quantile(field,1-coverage*.70);mask=np.clip((field-threshold)*7+.35,0,1)
    base=np.array([int(color[i:i+2],16)/255 for i in (0,2,4)]);oxide=np.array([.37,.21,.12])
    rgb=(base[None,None,:]*(1-mask[:,:,None])+oxide[None,None,:]*mask[:,:,None])
    fine=.87+.13*rng.random((size,size))
    rgb*=fine[:,:,None];pixels=np.concatenate([rgb,np.ones((size,size,1))],axis=2).astype(np.float32)
    im=bpy.data.images.new(name+'_Patina',width=size,height=size);im.pixels.foreach_set(pixels.ravel());im.pack()
    node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;m.node_tree.links.new(node.outputs['Color'],shader(m).inputs['Base Color'])
    return m
def damaged_porcelain(mat):
    """Soot, grey dirt and cracks on ceramic, with no metal/rust treatment."""
    m=flatcopy(mat,'Ruin_Sooted_Cracked_Porcelain','aca897',.87,0);size=512
    y,x=np.mgrid[0:size,0:size]/size;rng=np.random.default_rng(671)
    # Long runoff streaks cross the rib stack; broader smoke deposit faces the rupture.
    streak=np.zeros_like(x)
    for centre,width,weight in [(.10,.021,.45),(.24,.055,.80),(.43,.018,.48),(.64,.065,.90),(.80,.025,.65)]:
        path=centre+.008*np.sin(y*9+centre*13)
        streak+=weight*np.exp(-((x-path)/width)**2)
    soot=np.clip(.12+streak*(.80-.35*y)+.18*(.5+.5*np.sin(x*math.tau*2+.8))*(1-y),0,.90)
    base=np.array([.70,.69,.62]);dirt=np.array([.13,.14,.135])
    rgb=base[None,None,:]*(1-soot[:,:,None])+dirt[None,None,:]*soot[:,:,None]
    for centre,start,end in [(.32,.08,.83),(.72,.26,.96),(.91,.18,.59)]:
        zig=centre+.018*np.sin(y*61)+.012*np.sin(y*113)
        crack=(abs(x-zig)<.0035)&(y>start)&(y<end)
        rgb[crack]=[.13,.125,.11]
    rgb*=(.93+.07*rng.random((size,size)))[:,:,None]
    im=bpy.data.images.new('Porcelain_Soot_Runoff_Cracks',width=size,height=size)
    im.pixels.foreach_set(np.concatenate([rgb,np.ones((size,size,1))],axis=2).astype(np.float32).ravel());im.pack()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;m.node_tree.links.new(tex.outputs['Color'],shader(m).inputs['Base Color'])
    return m
def chip_bushing(ob,centre):
    """Remove sectors of several ceramic sheds; keep the central insulator intact."""
    cx,cy=centre.x,-centre.z;bottom=min(v.co.z for v in ob.data.vertices);top=max(v.co.z for v in ob.data.vertices);height=top-bottom
    radius=max(math.hypot(v.co.x-cx,v.co.y-cy) for v in ob.data.vertices);changed=set()
    for v in ob.data.vertices:
        dx,dy=v.co.x-cx,v.co.y-cy;r=math.hypot(dx,dy);theta=math.atan2(dy,dx)
        for fraction,angle in [(.22,-2.2),(.48,-.8),(.76,-2.7)]:
            diff=abs((theta-angle+math.pi)%math.tau-math.pi)
            if r>radius*.70 and diff<.60 and abs(v.co.z-(bottom+height*fraction))<.105:
                scale=radius*.52/r;v.co.x=cx+dx*scale;v.co.y=cy+dy*scale;changed.add(v.index);break
    uv=ob.data.uv_layers.active
    for face in ob.data.polygons:
        coords=[]
        for li in face.loop_indices:
            v=ob.data.vertices[ob.data.loops[li].vertex_index].co
            coords.append(((math.atan2(v.y-cy,v.x-cx)/math.tau)%1,(v.z-bottom)/max(height,.01)))
        wrap=max(u for u,v in coords)-min(u for u,v in coords)>.5
        for li,(u,v) in zip(face.loop_indices,coords):uv.data[li].uv=(u+1 if wrap and u<.5 else u,v)
        if any(i in changed for i in face.vertices):face.use_smooth=False
    ob.data.update()
for grade in (1,2):
    file=source/f'transformer_g{grade}.blend';manifest['source_sha256'][file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(file));cols=[];metrics={};audit=[]
    # Locate materials through source geometry, preserving the approved finish texture set.
    near=bpy.data.collections[f'transformer_g{grade}_near_editable']
    def material(prefix):return next(ob.data.materials[0] for ob in near.objects if ob.name.startswith(prefix))
    concrete=material('Shared_concrete_slab');steel=material('Bolted_tank_lid');enamel=material('Oil_filled_tank');paint=material('Burgundy_tank_band');ceramic=material('Input_porcelain_sheds');cable=material('Cabinet_cable_conduit');copper=material('Tank_earth_strap')
    rust=weathered(steel,'Ruin_Oxidised_Steel','493526',.68);char=flatcopy(enamel,'Ruin_Charred_Metal','252421',.96,.08);exposed=weathered(steel,'Ruin_Torn_Steel','6e706b',.38)
    faded=weathered(paint,'Ruin_Burgundy_Remnant','65272a',.34);dirtywhite=damaged_porcelain(ceramic)
    old_enamel=enamel;enamel=weathered(enamel,'Ruin_Chipped_Enamel','a1a397',.24)
    material_copies={old_enamel.name:enamel,paint.name:faded}
    for lod in ('near','medium','far'):
        random.seed(47100+grade);col=bpy.data.collections[f'transformer_g{grade}_{lod}_editable'];col.hide_viewport=False;col.hide_render=False;cols.append(col)
        b=Build(lod,col,steel,concrete);b.group='Ruin';B=b.box
        width=4.2 if grade==1 else 4.65;depth=2.4 if grade==1 else 2.7;top=3.25 if grade==1 else 4.18;low=.72;front=-.4+depth/2;mid=(low+top)/2
        removed=0
        for ob in list(col.objects):
            n=ob.name;q=gp(ob)
            delete=n.startswith(('Oil_filled_tank','Bolted_tank_lid','Lid_gasket','Lid_bolt'))
            if n.startswith('Burgundy_tank_band') and q.z>0:delete=True
            if n.startswith('Tank_stiffener') and q.z>0:delete=True
            # One shattered output and one shattered input. Surviving sockets identify the lost parts.
            broken=(abs(q.x)<.55 and q.z>0 and q.y>top) or (abs(q.x-1.52)<.45 and -.99<q.z<-.89 and q.y>top)
            if ob.get('assembly')=='Bushings' and broken:
                if 'porcelain_sheds' in n:
                    truncate(ob,top+.72)
                    for v in ob.data.vertices:
                        if v.co.z>top+.68:v.co.z+=.045*math.sin(v.co.x*71+v.co.y*53)
                elif 'socket' not in n:delete=True
            if n.startswith(('Pressed_cooling_panel','Radiator_pressed_rib')) and q.x<0:
                if -.85<q.z<.10:delete=True
                else:
                    for v in ob.data.vertices:
                        height=max(0,(v.co.z-.9)/(top-.9));v.co.x-=.18*height*height;v.co.y+=.12*math.sin(v.co.y*9)*height
            if grade==2:
                if n.startswith('Cooling_air_louvre') and q.x<0 and q.y>1.70:delete=True
                if n.startswith('Cooling_cassette_cap') and q.x<0 and q.y>3:delete=True
                if n.startswith(('Fan_motor','Fan_guard','Fan_blade','Fan_duct_lip','Fan_mounting_bar')) and q.x<0 and q.y>2.8:delete=True
            if n.startswith('Control_door') and q.x<-.9:delete=True
            if n.startswith(('Door_handle','Cabinet_vent','Electrical_warning','Lightning_symbol')) and q.x<-.9 and q.z>2.4:delete=True
            if delete:bpy.data.objects.remove(ob,do_unlink=True);removed+=1;continue
            if 'porcelain_sheds' in n:chip_bushing(ob,q)
            if n.startswith('Oil_conservator'):
                for v in ob.data.vertices:
                    if v.co.x>.40 and v.co.z>top+.85:v.co.z-=.20*min(1,(v.co.x-.40)*2)
            # Retain material identities, with local corrosion patches rather than a uniform recolour.
            if ob.get('assembly')!='Foundation' and not n.startswith('Control_plinth'):
                old=ob.data.materials[0]
                if old==ceramic:ob.data.materials[0]=dirtywhite
                if old not in (ceramic,cable,copper):
                    if old.name not in material_copies:
                        dark='Dark' in old.name or 'Black' in old.name
                        material_copies[old.name]=weathered(old,'Ruin_'+old.name,'373c39' if dark else '8c928c',.32)
                    ob.data.materials[0]=material_copies[old.name]
                weather=ob.data.color_attributes.get('Weathering')
                if weather:
                    for face in ob.data.polygons:
                        tone=random.uniform(.48,.82)
                        for li in face.loop_indices:weather.data[li].color=(tone,tone*.97,tone*.92,1)
        # Hollow surviving tank: real jagged aperture, no intact box behind the hole.
        B('Ruptured_tank_back',(0,mid,-.4-depth/2),(width,top-low,.10),enamel)
        for x in [-width/2,width/2]:B('Ruptured_tank_side',(x,mid,-.4),(.09,top-low,depth),enamel)
        B('Exposed_tank_floor',(0,low+.05,-.4),(width,.10,depth),char)
        angles=sorted(set([i*math.tau/24 for i in range(24)]+[math.atan2(dy*(top-low)/2,dx*width/2)%math.tau for dx in (-1,1) for dy in (-1,1)]))
        verts=[];count=len(angles)
        for inner in (False,True):
            for i,t in enumerate(angles):
                c,s=math.cos(t),math.sin(t)
                if inner:
                    jitter=1+.12*math.sin(i*8.3);x=1.30*c*jitter;y=mid+(top-low)*.32*s*jitter;z=front+(.10+.22*(.5+.5*math.sin(i*4.7)))
                else:
                    r=min(width*.5/max(abs(c),.00001),(top-low)*.5/max(abs(s),.00001));x=r*c;y=mid+r*s;z=front
                verts.append((x,y,z))
        shell=b.mesh('Jagged_blast_aperture',verts,[(i,(i+1)%count,count+(i+1)%count,count+i) for i in range(count)],faded if grade==2 else enamel)
        shell.data.materials.append(rust);shell.data.materials.append(char)
        for f in shell.data.polygons:f.material_index=0
        solid=shell.modifiers.new('Torn_plate_thickness','SOLIDIFY');solid.thickness=.07;bpy.context.view_layer.objects.active=shell;bpy.ops.object.modifier_apply(modifier=solid.name)
        for i in range(0,count,3):
            p=verts[count+i];q=verts[count+(i+1)%count];b.beam('Rusted_rupture_edge',p,q,.04,rust)
        # Burst roof: perimeter rim, surviving rear strip and curled front flap.
        for x in [-width/2,width/2]:B('Roof_surviving_rim',(x,top+.04,-.4),(.15,.10,depth+.10),exposed)
        B('Roof_rear_strip',(0,top+.04,-.4-depth*.34),(width,.10,depth*.32),exposed)
        for x in [-1.52,0,1.52]:B('Surviving_bushing_crossbearer',(x,top+.06,-.4),(.22,.12,depth),exposed)
        flap=b.mesh('Peeled_roof_panel',[(-width*.48,top,front),(-width*.48,top+.28,front+.20),(-.2,top+.60,front+.25),(.7,top+.45,front+.13),(width*.48,top+.15,front),(width*.48,top,front-.35),(.4,top+.23,front-.45),(-.7,top+.34,front-.3)],[(0,1,2,3,4,5,6,7)],rust)
        solid=flap.modifiers.new('Bent_sheet_thickness','SOLIDIFY');solid.thickness=.055;bpy.context.view_layer.objects.active=flap;bpy.ops.object.modifier_apply(modifier=solid.name)
        # Core and three copper winding columns are visible through the opening.
        for y in [1.0,top-.50]:B('Transformer_core_yoke',(0,y,-.55),(3.1,.22,.55),char)
        for x in [-.95,0,.95]:
            B('Transformer_core_limb',(x,(1.0+top-.5)/2,-.55),(.25,top-1.5,.34),char)
            turns=12 if lod=='near' else 8;steps=turns*(14 if lod=='near' else 10)
            points=[(x+.35*math.cos(i*math.tau*turns/steps),1.18+(top-1.9)*i/steps,-.55+.35*math.sin(i*math.tau*turns/steps)) for i in range(steps+1)]
            b.tube('Exposed_copper_winding',points,.033,copper)
        # Two snapped leads remain attached at roof sockets, with gravity-sagging loose ends.
        for x,z,end in [(0,.43,(-.70,.54,2.1)),(1.52,-.94,(2.18,.62,-2.48))]:
            path=[(x,top+.43,z),(x+.25,top+.15,z+.35),(x+.35,top-1.1,z+.65),end]
            if x>1:path=[(x,top+.43,z),(2.52,top+.40,-2.05),(2.62,top-1.1,-2.50),end]
            b.tube('Torn_insulated_lead',rounded_path(path,.15,7),.055,cable)
            for j in range(4):
                tip=(end[0]+(j-1.5)*.035,end[1]-.10,end[2]+.10+.02*j)
                b.tube('Frayed_copper_strand',[end,tip],.008,copper)
        # Detached porcelain rests on the slab, away from the still-standing cooling feet.
        for i,(x,z) in enumerate([(2.3,2.80),(.35,2.75),(-2.4,2.95)]):
            radius=.17 if grade==1 else .23;profile=[(0,.08)]
            for k in range(5):profile.extend([(k*.10+.01,.075),(k*.10+.025,radius),(k*.10+.07,.075)])
            profile.append((.54,.07));turned(b,'Fallen_bushing_segment',(x,.30+radius,z),profile,dirtywhite,'x')
        # Angular torn panels, fallen control door and ceramic chips, grounded individually.
        door=B('Fallen_control_door',(-1.05,.36,3.40),(.57,.07,.80),faded)
        for i in range(15 if lod!='far' else 8):
            x=random.uniform(-3.25,3.1);z=random.uniform(2.25,3.7);w=random.uniform(.12,.35);h=random.uniform(.05,.19)
            b.mesh('Grounded_shrapnel',[(x-w,.30,z-.10),(x+w,.30,z-.1),(x+w*.7,.30+h,z+.05),(x-w*.5,.30,z+.17)],[(0,1,2),(0,2,3),(0,3,1),(1,3,2)],[rust,exposed,dirtywhite][i%3])
        # Local scorch stains are separate from the common concrete finish.
        for x,z,r in [(0,1.70,.80),(-2.3,1.9,.50)]:
            points=[(x,.304,z)]+[(x+r*(1+.13*math.sin(i*4))*math.cos(i*math.tau/16),.304,z+r*.65*math.sin(i*math.tau/16)) for i in range(16)]
            b.mesh('Local_scorch_on_slab',points,[(0,1+i,1+(i+1)%16) for i in range(16)],char)
        # Opaque exterior faces, UVs and retained ground contact across all LODs.
        for ob in col.objects:
            assert ob.data.uv_layers,ob.name
            assert ob.data.color_attributes.get('Weathering'),ob.name
            for v in ob.data.vertices:
                q=ob.matrix_world@v.co;assert abs(q.x)<=4.001 and abs(q.y)<=4.001 and -.001<=q.z<=9.5,(ob.name,tuple(q))
        assert removed>12 # far LOD has no lid bolts or small guard/blade parts
        audit.append({'lod':lod,'removed_source_parts':removed,'real_tank_aperture':True,'source_grade':grade})
        # Copy editable parts for joined LOD exports.
        bpy.ops.object.select_all(action='DESELECT');copies=[]
        for src in col.objects:
            ob=src.copy();ob.data=src.data.copy();bpy.context.scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=f'transformer_g{grade}_ruined_{lod}';ob.data.calc_loop_triangles();metrics[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
        assert metrics[lod]['triangles']<{'near':160000,'medium':90000,'far':45000}[lod]
    runtime=[ob for ob in bpy.context.scene.objects if ob.name.startswith(f'transformer_g{grade}_ruined_') and ob.type=='MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime:ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0];glb=out/f'transformer_g{grade}_ruined.glb'
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
    for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
    for col in bpy.data.collections:col.hide_render=col.hide_viewport=col.name!=f'transformer_g{grade}_near_editable'
    blend=out/f'transformer_g{grade}_ruined.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    manifest['grades'][str(grade)]={'grade':grade,'technology_level':grade+3,'metrics':metrics,'checks':audit,'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [glb,blend]}}
manifest['builder_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();manifest['blender_version']=bpy.app.version_string
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('TRANSFORMER_RUINS_COMPLETE',json.dumps(manifest['grades']))
