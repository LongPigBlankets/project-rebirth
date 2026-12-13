"""Check that future straight conductors do not run through pylon structural steel/wood."""
import json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
folder=Path(sys.argv[sys.argv.index('--')+1]).resolve();manifest=json.loads((folder/'manifest.json').read_text());checks=0;failures=[]
prefixes=('Timber_pole','Timber_crossarm','Timber_knee_brace','Compact_tower','Basic_crossarm','Centre_insulator_seat','Shield_horn','Cathead_','Fork_','Wide_crossarm','Portal_leg','Portal_crossbeam','Portal_shield_peak','Shield_peak','Peak_mounting_beam')
for grade in (1,2,3,4):
    bpy.ops.wm.open_mainfile(filepath=str(folder/f'pylon_g{grade}.blend'))
    for lod in ('near','medium','far'):
        col=bpy.data.collections[f'pylon_g{grade}_{lod}_editable']
        trees=[]
        for ob in col.objects:
            if ob.name.startswith(prefixes):
                tree=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons])
                trees.append((ob.name,tree))
        for anchor in manifest['grades'][str(grade)]['anchors']:
            if anchor['kind']!='phase':continue
            x,y,z=anchor['position_m']
            for name,tree in trees:
                # Blender X,-Z,Y: run the future span through the support along +/- local Z.
                hit=tree.ray_cast(Vector((x,-z-10,y)),Vector((0,1,0)),20)[0]
                checks+=1
                if hit is not None:failures.append(f'G{grade}/{lod}/{anchor["id"]} span intersects {name}')
result={'checks':checks,'failures':failures,'scope':'Straight conductor centreline versus structural members in all LODs. Intended conductor fittings excluded; not certified electrical clearance, wind swing or tension-load analysis.'}
(folder/'geometry-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('PYLON_GEOMETRY',json.dumps(result));assert not failures
