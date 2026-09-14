"""Opt-in heat-source pilot. Reuses original dimensions, never overwrites baseline.
Run with Blender --background --python this.py -- --kind heat_source --output DIR --project PROJECT
Surface noise is baked by Cycles, not evaluated at runtime. No light is baked in.
"""
from pathlib import Path
import sys
project = sys.argv[sys.argv.index('--project') + 1]
source = Path(project, 'tools/blender/steel_builder.py').read_text()
exec(compile(source.split('\nBUILDERS=')[0], 'steel_builder_shared', 'exec'))
scene.render.engine='CYCLES'; scene.cycles.samples=8
scene.cycles.device='CPU'; scene.render.bake.margin=8

def ramp(nodes, links, value, stops):
    n=nodes.new('ShaderNodeValToRGB')
    for i,(pos,color) in enumerate(stops):
        e=n.color_ramp.elements[i] if i<2 else n.color_ramp.elements.new(pos)
        e.position=pos; e.color=(*color,1)
    links.new(value,n.inputs[0]); return n.outputs['Color']

def bake_surface(material, colors, roughness, bump_distance):
    material.name='Pilot_'+material.name
    nodes=material.node_tree.nodes; links=material.node_tree.links
    bs=nodes.get('Principled BSDF'); output=nodes.get('Material Output')
    uv=nodes.new('ShaderNodeTexCoord')
    # A periodic torus maps UVs into noise, giving seamless tiles on all four edges.
    sep=nodes.new('ShaderNodeSeparateXYZ'); links.new(uv.outputs['UV'],sep.inputs[0])
    wave=[]
    for axis in ['X','Y']:
        mul=nodes.new('ShaderNodeMath'); mul.operation='MULTIPLY'; mul.inputs[1].default_value=math.tau; links.new(sep.outputs[axis],mul.inputs[0])
        pair=[]
        for op in ['SINE','COSINE']:
            v=nodes.new('ShaderNodeMath'); v.operation=op; links.new(mul.outputs[0],v.inputs[0]); pair.append(v.outputs[0])
        wave.extend(pair)
    vector=nodes.new('ShaderNodeCombineXYZ')
    for i in range(3): links.new(wave[i],vector.inputs[i])
    noise=[]
    for scale in [5.0,22.0,85.0]:
        n=nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=3
        links.new(vector.outputs[0],n.inputs['Vector']); links.new(wave[3],n.inputs['W']); noise.append(n.outputs['Fac'])
    mix=nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=.78
    links.new(noise[0],mix.inputs[1]); links.new(noise[1],mix.inputs[2])
    color=ramp(nodes,links,mix.outputs[0],colors)
    rough=ramp(nodes,links,noise[1],[(.25,(roughness-.12,)*3),(.75,(min(1,roughness+.07),)*3)])
    bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.42; bump.inputs['Distance'].default_value=bump_distance
    links.new(noise[1],bump.inputs['Height']); links.new(bump.outputs[0],bs.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=2); plane=bpy.context.object; plane.name='Bake_only'; plane.data.materials.append(material)
    emission=nodes.new('ShaderNodeEmission'); baked={}
    for suffix,socket in [('color',color),('roughness',rough),('normal',None)]:
        resolution={'color':1024,'normal':512,'roughness':256}[suffix]
        img=bpy.data.images.new(material.name+'_'+suffix,resolution,resolution,alpha=False)
        img.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color'
        tex=nodes.new('ShaderNodeTexImage'); tex.image=img; nodes.active=tex
        for link in list(output.inputs['Surface'].links): links.remove(link)
        if socket:
            links.new(socket,emission.inputs['Color']); links.new(emission.outputs[0],output.inputs['Surface'])
        else: links.new(bs.outputs[0],output.inputs['Surface'])
        bpy.ops.object.bake(type='EMIT' if socket else 'NORMAL')
        img.filepath_raw=os.path.join(a.output,material.name+'_'+suffix+'.png'); img.file_format='PNG'; img.save(); img.pack(); baked[suffix]=img
    bpy.data.objects.remove(plane,do_unlink=True)
    # Preserve the authored procedural network in a separate material for future rebakes.
    source_mat=material.copy(); source_mat.name=material.name+'_ProceduralSource'; source_mat.use_fake_user=True
    metal=bs.inputs['Metallic'].default_value
    nodes.clear(); out=nodes.new('ShaderNodeOutputMaterial'); bs=nodes.new('ShaderNodeBsdfPrincipled'); links.new(bs.outputs[0],out.inputs['Surface']); bs.inputs['Metallic'].default_value=metal
    for suffix,img in baked.items():
        tex=nodes.new('ShaderNodeTexImage'); tex.image=img
        if suffix=='normal':
            nm=nodes.new('ShaderNodeNormalMap'); links.new(tex.outputs[0],nm.inputs['Color']); links.new(nm.outputs[0],bs.inputs['Normal'])
        else: links.new(tex.outputs[0],bs.inputs['Base Color' if suffix=='color' else 'Roughness'])

bake_surface(brick,[(.13,(.045,.018,.009)),(.37,(.18,.070,.030)),(.60,(.29,.14,.073))],.94,.020)
bake_surface(iron,[(.15,(.015,.021,.022)),(.40,(.044,.051,.050)),(.65,(.12,.062,.031))],.76,.013)
bake_surface(concrete,[(.13,(.12,.108,.090)),(.37,(.24,.222,.194)),(.60,(.34,.32,.285))],.94,.022)
bake_surface(accent,[(.14,(.029,.026,.021)),(.37,(.13,.065,.028)),(.62,(.25,.115,.040))],.85,.016)

original_box=Build.box
def pilot_box(self,name,p,s,m=iron,tint=None,bevel=.01):
    if name in ['Facing_brick','Side_brick']: bevel=0
    if name=='Refractory_cap_slab': bevel=.035
    ob=original_box(self,name,p,s,m,tint,bevel)
    # Modest colour variation is multiplied into the baked material by Godot.
    if name=='Refractory_core' and self.lod!='far': ob.data.materials[0]=concrete
    return ob
Build.box=pilot_box
report={}; runtime=[]; cols=[]
for lod in ['near','medium','far']:
    random.seed(824); b=Build(lod); heat_source(b); cols.append(b.col)
    if lod!='far':
        # Front masonry wraps the jambs rather than leaving two featureless pillars.
        for row in range(9):
            y=.36+(row+.5)*1.94/9
            for side in [-1,1]:
                for col in range(3):
                    lo=max(.83,.83+col*.48-(.24 if row%2 else 0))
                    hi=min(1.79,.83+(col+1)*.48-(.24 if row%2 else 0))
                    if hi-lo<.04: continue
                    x=side*(lo+hi)/2
                    b.box('Front_facing',(x,y,-1.984),(hi-lo-.020,.196,.034),brick,bevel=0)
        for y in [1.19,1.79]:
            b.box('Door_hinge_leaf',(.56,y,-1.97),(.40,.08,.035),iron,tint=1.1,bevel=.005)
            b.cyl('Hinge_barrel',(.77,y,-2.015),.046,.16,iron,n=8)
        b.box('Door_latch',(-.52,1.43,-2.012),(.22,.048,.055),iron,bevel=.005)
        b.box('Ash_in_apron',(0,.478,-2.49),(1.45,.016,.84),concrete,tint=.39,bevel=0)
    if lod=='near':
        for x in [-.57,.57]:
            for y in [1.10,1.43,1.78,1.93]: b.cyl('Door_fastener',(x,y,-1.975),.024,.035,accent,axis='z',n=6)
        for i in range(16):
            # Residue accumulates against the firebox and apron cheeks.
            cx,cz=((-0.48,-2.22) if i<9 else (0.46,-2.34))
            b.lump('Ash_clinker',(max(-.68,min(.68,random.gauss(cx,.11))),.502,max(-2.82,min(-2.10,random.gauss(cz,.10)))),(.03,.012,.04),dark if i%4 else concrete)
    # Non-uniform brick face tint plus subtle heat darkening around the door.
    for ob in b.col.objects:
        if any(s in ob.name for s in ['Facing_brick','Side_brick','Front_facing']):
            fac=random.uniform(.76,1.15)
            for index,c in enumerate(ob.data.color_attributes['Weathering'].data):
                v=ob.data.vertices[ob.data.loops[index].vertex_index].co
                soot=1.0
                if 'Front_facing' in ob.name:
                    # Localized heat/soot near the aperture, not uniform all-over dirt.
                    soot=1-.33*max(0,1-abs(abs(v.x)-.80)/.65)*max(0,1-abs(v.z-1.83)/.95)
                t=fac*soot; c.color=(t,t,t,1)
        elif 'Firebox_lintel' in ob.name:
            for c in ob.data.color_attributes['Weathering'].data: c.color=(.52,.52,.52,1)
    bpy.ops.object.select_all(action='DESELECT'); copies=[]
    for source_ob in b.col.objects:
        ob=source_ob.copy(); ob.data=source_ob.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
    ob.name='Steel_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
    report[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
    assert report[lod]['triangles']<{'near':16000,'medium':8000,'far':4000}[lod]
    assert all(abs(v.co.x)<=3.001 and abs(v.co.y)<=3.001 and -.001<=v.co.z<4 for v in ob.data.vertices)
    runtime.append(ob)
for name,point in {'fuel':(0,.8,-3),'heat_e':(3,1.05,0),'heat_s':(0,1.05,3),'heat_w':(-3,1.05,0)}.items():
    ob=bpy.data.objects.new('Port_'+name,None); scene.collection.objects.link(ob); ob.location=xyz(point); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,'heat_source_pilot.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'heat_source_pilot.blend'))
with open(os.path.join(a.output,'heat_source_pilot_metrics.json'),'w') as f: json.dump(report,f,indent=2)
print('HEAT_PILOT_COMPLETE',json.dumps(report))
