"""Regression: Blender BVH may repeat the same triangle after a 10um ray advance."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/blender'))
from contract_checks import inside
from mathutils import Vector
class Ray:
    def __init__(self,events):self.events=iter(events)
    def ray_cast(self,start,direction):
        event=next(self.events,None)
        if event is None:return None,None,None,None
        triangle,distance=event
        return start+direction*distance,Vector((1,0,0)),triangle,distance
assert not inside(Ray([(105,.146),(83,.371),(83,.00000165)]),Vector()),'Duplicate exit is not a third crossing'
assert inside(Ray([(83,.371),(83,.00000165)]),Vector()),'One distinct exit means inside'
assert not inside(Ray([(1,.1),(2,.00004)]),Vector()),'Close but distinct thin-shell faces both count'
assert not inside(Ray([]),Vector()),'Empty ray is outside'
# Overlapping solid parts are a union. Joined-soup parity incorrectly cancels
# their common interior and is ambiguous where their outer faces coincide.
import bpy
from contract_checks import geometry
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,0));a=bpy.context.object
bpy.ops.mesh.primitive_cube_add(size=2,location=(.5,0,0));b=bpy.context.object
bpy.context.view_layer.update()
_,tree,_,_=geometry([a,b])
assert inside(tree,Vector((0,0,0))), 'Shared interior remains solid'
assert inside(tree,Vector((1.25,0,0))), 'Second component interior remains solid'
assert not inside(tree,Vector((-2,0,0))), 'Outside a joined union remains outside'
print('CONTAINMENT_REGRESSION: 7 checks passed')
