"""Shared furnace staging export; expects builder globals and editable collections."""
contract=json.loads((ROOT/'docs/asset-workflow/reviews/furnace-g3/CONTRACT.json').read_text())['grades'][a.kind]
assert FOOTPRINT==contract['footprint_m'] and HEIGHT==contract['height_max']
assert {k:list(v) for k,v in markers.items()}==contract['markers_godot_metres']
assert {k:list(v) for k,v in PIVOTS.items()}==contract['pivots_godot_metres']
runtime=[];metrics={}
for lod,col in zip(['near','medium','far'],cols):
 obs=list(col.objects);metrics[lod]={'triangles':0,'surfaces':0,'assemblies':{}}
 for name in sorted({o.get('assembly','Steel') for o in obs}):
  bpy.context.view_layer.update()
  originals=[o for o in obs if o.get('assembly','Steel')==name]
  vertices=[];faces=[];face_materials=[];smooth=[];uvs=[];colours=[];materials=[];sharp=set()
  for original in originals:
   offset=len(vertices);vertices.extend(original.matrix_world@v.co for v in original.data.vertices)
   indices=[]
   for mat in original.data.materials:
    if mat not in materials:materials.append(mat)
    indices.append(materials.index(mat))
   uv=original.data.uv_layers.active;colour=original.data.color_attributes.get('Weathering')
   for f in original.data.polygons:
    faces.append([offset+i for i in f.vertices]);face_materials.append(indices[f.material_index]);smooth.append(f.use_smooth)
    for i in f.loop_indices:
     uvs.append(tuple(uv.data[i].uv) if uv else (0,0));colours.append(tuple(colour.data[i].color) if colour else (1,1,1,1))
   for e in original.data.edges:
    if e.use_edge_sharp:sharp.add(tuple(sorted(offset+i for i in e.vertices)))
  mesh=bpy.data.meshes.new(name+'_'+lod);mesh.from_pydata(vertices,[],faces);mesh.update()
  for mat in materials:mesh.materials.append(mat)
  uv=mesh.uv_layers.new(name='Surface');colour=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
  for i,f in enumerate(mesh.polygons):f.material_index=face_materials[i];f.use_smooth=smooth[i]
  for i in range(len(mesh.loops)):uv.data[i].uv=uvs[i];colour.data[i].color=colours[i]
  for e in mesh.edges:e.use_edge_sharp=tuple(sorted(e.vertices)) in sharp
  ob=bpy.data.objects.new(name+'_'+lod,mesh);scene.collection.objects.link(ob);ob.data.calc_loop_triangles()
  t=len(ob.data.loop_triangles);s=len(ob.data.materials);metrics[lod]['triangles']+=t;metrics[lod]['surfaces']+=s;metrics[lod]['assemblies'][name]={'triangles':t,'surfaces':s}
  for v in ob.data.vertices:assert abs(v.co.x)<=FOOTPRINT[0]/2+.001 and abs(v.co.y)<=FOOTPRINT[1]/2+.001 and -.001<=v.co.z<=HEIGHT+.001,(lod,ob.name,tuple(v.co))
  if name!='Steel':
   parent=next((o for o in runtime if o.name==name),None)
   if parent is None:parent=bpy.data.objects.new(name,None);scene.collection.objects.link(parent);parent.location=xyz(PIVOTS[name]);runtime.append(parent)
   for v in ob.data.vertices:v.co-=parent.location
   ob.parent=parent
  runtime.append(ob)
 ceiling=({'near':18000,'medium':9000,'far':5000} if GRADE==1 else {'near':100000,'medium':55000,'far':30000})[lod]
 assert metrics[lod]['triangles']<=ceiling,(lod,metrics[lod]);assert metrics[lod]['surfaces']<=(8 if GRADE==1 else 60),metrics[lod]
for name,p in markers.items():
 ob=bpy.data.objects.new(name,None);scene.collection.objects.link(ob);ob.location=xyz(p);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in runtime if o.type=='MESH')
bpy.ops.export_scene.gltf(filepath=str(OUT/(a.kind+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in cols:col.hide_render=col.hide_viewport=col!=cols[0]
scene.view_settings.view_transform='AgX';bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(a.kind+'.blend')))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
paths=['tools/blender/furnace_service_geometry.py','tools/blender/furnace_twin_export.py','tools/blender/furnace_arc_g2.py','tools/blender/furnace_finishes.py','tools/blender/curved_shapes.py','tools/blender/ventilation_builder.py','tools/blender/chamber_gasholder_finishes.py','tools/blender/tokens.py','docs/asset-workflow/reviews/furnace-g3/CONTRACT.json','docs/asset-workflow/reviews/furnace-finishes/source-brief-g2.json','tools/blender/'+('furnace_twin_g3.py'),'tools/blender/blast_furnace_builder.py','tools/blender/steel_builder.py','tools/blender/ventilation_ladder_builder.py','tools/blender/candidate_kit.py','tools/blender/industrial_finishes.py','data/catalog/style_tokens.json','docs/asset-workflow/reviews/furnace-g3/BRIEF.md']
report={'id':a.kind,'grade':GRADE,'tech_level':TL,'height_max':HEIGHT,'footprint_m':FOOTPRINT,'metrics':metrics,'markers':markers,'pivots':PIVOTS,'checks':CHECKS,'surface_guards':guards,'blender_version':bpy.app.version_string,'sources':{p:sha(ROOT/p) for p in paths},'kit_sha256':sha(a.kit),'artifacts':{ext:sha(OUT/(a.kind+ext)) for ext in ['.blend','.glb']},'textures':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file}}
(OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');print('FURNACE_COMPLETE',a.kind,json.dumps(metrics))
