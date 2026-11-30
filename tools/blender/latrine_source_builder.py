"""Editable three-LOD recovery of the existing procedural dark timber latrine.

Dimensions and assembly names follow scripts/latrine_factory.gd. Godot coordinates.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

def plank(b,name,size,p,rotation=None,m=None):
    ob=plate(b,name,p,size,m or wood)
    if rotation:
        # Conjugate Godot rotation by the shared Godot -> Blender axis basis.
        from mathutils import Matrix,Euler
        basis=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
        transform=basis@Euler(rotation,'XYZ').to_matrix()@basis.transposed()
        centre=Vector(xyz(p))
        for vertex in ob.data.vertices:
            vertex.co=centre+transform@(vertex.co-centre)
        ob.data.update()
    return ob

def boards(b,name,n,span,axis,fixed,size):
    for i in range(n):
        p=list(fixed);p[axis]=-span/2+(i+.5)*span/n
        s=list(size);s[axis]=span/n-.006
        plank(b,name,s,p)

def build(b):
    n=lod_pick(b,9,6,3)
    for x in [-.59,.59]:plank(b,'Sleeper',(.18,.14,1.64),(x,.07,0))
    boards(b,'Floor',n,1.62,2,(0,.17,0),(1.47,.08,0))
    for side in [-1,1]:
        for z in [-.71,.71]:
            height=2.28 if z<0 else 2.14
            plank(b,'Corner_post',(.11,height,.11),(side*.68,.12+height/2,z))
        for i in range(n):
            z=-.81+(i+.5)*1.62/n;top=2.34-z*.12
            plank(b,'Wall_side',(.065,top-.21,1.62/n-.006),(side*.72,(top+.21)/2,z))
    boards(b,'Wall_rear',n,1.485,0,(0,1.31,-.765),(0,2.20,.065))
    for x in [-.65,.65]:plank(b,'Door_jamb',(.17,2.05,.10),(x,1.24,.74))
    boards(b,'Door',lod_pick(b,7,5,2),1.092,0,(0,1.14,.77),(0,1.80,.07))
    for y in [.45,1.88]:plank(b,'Door_rail',(1.07,.095,.055),(0,y,.827))
    plank(b,'Door_brace',(.09,1.70,.05),(0,1.16,.832),(0,0,-.51))
    for y in [2.10,2.22]:plank(b,'Vent_louvre',(1.21,.060,.10),(0,y,.74))
    # Side top plates bridge the inherited wall-to-roof gap; front louvres stay open.
    for x in [-.68,.68]:
        plank(b,'Roof_bearing_plate',(.12,.18,1.56),(x,2.36,0),(.12,0,0))
    for z in [-.64,.60]:
        plank(b,'Roof_cross_bearer',(1.36,.14,.12),(0,2.37-z*.12,z))
    nr=lod_pick(b,10,6,3)
    for i in range(nr):
        plank(b,'Roof_plank',(1.70/nr-.002,.095,1.83),(-.85+(i+.5)*1.70/nr,2.49,0),(.12,0,0))
    for x in [-.85,.85]:plank(b,'Roof_fascia',(.055,.12,1.86),(x,2.45,0),(.12,0,0))
    plank(b,'Roof_front_edge',(1.75,.12,.065),(0,2.345,.92))
    plank(b,'Entry_step',(.95,.10,.20),(0,.05,.87))
    for y in [.46,1.87]:plank(b,'Door_hinge',(.28,.045,.025),(-.43,y,.87),m=iron)
    plank(b,'Door_latch',(.15,.045,.04),(.43,1.14,.88),m=iron)
    assert .97<=HALF_Z and .878<HALF_X,'Preserve the one-tile footprint'

export_candidate(build,{})
