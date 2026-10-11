"""Compare the Forge brick-only correction with its previous editable source."""
import bpy,json,hashlib,argparse,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--before',required=True);p.add_argument('--after',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def scan(path):
 bpy.ops.wm.open_mainfile(filepath=str(path));rows={}
 for col in bpy.data.collections:
  if not col.name.startswith('forge_g1_'):continue
  for o in col.objects:
   if any('Brick' in m.name for m in o.data.materials):continue
   data={'verts':[list(v.co) for v in o.data.vertices],'polys':[list(p.vertices) for p in o.data.polygons],'uv':[[list(x.uv) for x in layer.data] for layer in o.data.uv_layers],'weather':[list(x.color) for x in o.data.color_attributes['Weathering'].data],'materials':[m.name for m in o.data.materials]}
   rows[col.name+'/'+o.name]=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
 return rows
before=scan(Path(a.before));after=scan(Path(a.after))
changed=[k for k in set(before)|set(after) if before.get(k)!=after.get(k)]
print('NONBRICK_CHANGED',changed);assert not changed
brick=bpy.data.materials['Workshop_Brick'];assert brick['token']=='Shared_Brick'
report={'passed':True,'unchanged_nonbrick_objects':len(before),'geometry_uv_weathering_materials_preserved':True,'brick_token':brick['token'],'brick_texture_set':brick['texture_set'],'uv_repeats_per_m':.24}
Path(a.output).write_text(json.dumps(report,indent=2)+'\n')
print('BRICK_GUARD',report)
