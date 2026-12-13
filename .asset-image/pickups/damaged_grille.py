"""Additional condition detail for the damaged pickup review variant."""
from math import cos, sin, tau

def difference(panel,tool):
    modifier=panel.modifiers.new('Cut through sheet','BOOLEAN')
    modifier.operation='DIFFERENCE'
    modifier.solver='EXACT'
    modifier.object=tool
    bpy.context.view_layer.objects.active=panel
    bpy.ops.object.modifier_move_to_index(modifier=modifier.name,index=0)
    bpy.ops.object.modifier_apply(modifier=modifier.name)

def solid(name,rings,mat):
    n=len(rings[0])
    faces=[tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                 for j in range(len(rings)-1) for i in range(n))
    return mesh(name,[p for ring in rings for p in ring],faces,mat)

shadow=material('Shadow inside torn metal',(.015,.014,.013),.16,.82)
tear=material('Dull exposed sheet edge',(.252,.226,.187),.64,.55)
oxide=bpy.data.materials['Thin oxide at old paint breaks']
# Puncture the outer door and bed panels. Use the surface hit at each rim
# vertex so that the edge sits on the actual pressed panel, including swages.
door=next(ob for ob in find('Swaged door skin') if bounds(ob)[0][0]>0)
holes=[(door,-.579,1.112,.017),(door,-.401,1.035,.023),(door,-.248,1.162,.018),
       (rear,.859,1.142,.020),(rear,1.072,1.181,.017),(rear,1.811,1.061,.021)]
irregular=random.Random(91)
for i,(panel,y,z,r) in enumerate(holes):
    outline=[]
    count=17
    for j in range(count):
        a=tau*j/count
        rad=r*irregular.uniform(.84,1.16)
        outline.append((rad*cos(a)*1.05,rad*sin(a)))
    def surface_ring(scale):
        ring=[]
        for dy,dz in outline:
            yy,zz=y+dy*scale,z+dz*scale
            p=surface_hit(panel,(1.4,yy,zz),(-1,0,0))
            assert p is not None, (panel.name,yy,zz)
            ring.append(p)
        return ring
    outer=surface_ring(1.48)
    edge=surface_ring(1.00)
    cut=solid('Temporary irregular punch',
              [[(x,y+dy,z+dz) for dy,dz in outline] for x in (.68,1.21)],shadow)
    bpy.context.view_layer.update()
    difference(panel,cut)
    bpy.data.objects.remove(cut,do_unlink=True)
    bpy.context.view_layer.update()
    assert surface_hit(panel,(1.4,y,z),(-1,0,0)) is None, 'Puncture did not clear the panel'
    # The narrow flaked transition and the turned lip break the round silhouette.
    vs=[(p.x+.0013,p.y,p.z) for p in outer]
    vs.extend((p.x+.0022+irregular.uniform(-.0008,.0018),p.y,p.z) for p in edge)
    vs.extend((p.x-.009,y+dy*.77,z+dz*.77) for p,(dy,dz) in zip(edge,outline))
    fs=[(k*count+j,k*count+(j+1)%count,(k+1)*count+(j+1)%count,(k+1)*count+j)
        for k in range(2) for j in range(count)]
    lip=mesh('Chipped edge and recessed lip',vs,fs,tear)
    lip.data.materials.append(oxide)
    lip.data.materials.append(shadow)
    for j,face in enumerate(lip.data.polygons):
        face.material_index=(1 if (j+i)%5 in (0,1,4) else 0) if j<count else 2
    # Dark inner surface behind the opening leaves the side visibly hollow.
    back_x=min(p.x for p in edge)-.024
    mesh('Dark inner panel behind puncture',[(back_x,y+dy*1.3,z+dz*1.3) for dy,dz in outline],
         [tuple(range(count))],shadow)

# Open the pressed nose and its grille surround so the crushed slats have space
# to fold back and the broken-out section reveals the cooling fins.
window=[(-.579,.874),(.577,.874),(.577,1.134),(-.579,1.134)]
tool=solid('Temporary grille aperture',
           [[(x,y,z) for x,z in reversed(window)] for y in (-2.32,-1.965)],shadow)
bpy.context.view_layer.update()
for panel in (one('Single recessed front panel'),one('Stamped front header')):
    difference(panel,tool)
bpy.data.objects.remove(tool,do_unlink=True)
fins=material('Dusty radiator fins',(.085,.078,.067),.55,.70)
solid('Radiator behind torn grille',
      [[(x,y,z) for x,z in reversed(window)] for y in (-2.014,-1.987)],shadow)
verts=[]; faces=[]
for j in range(42):
    x=-.566+j*.0275
    offset=len(verts)
    for k in range(17):
        z=.879+k*.0156
        y=-2.023-.0036*(k%2)
        verts.extend([(x-.0028,y,z),(x+.0032,y-.002,z)])
    faces.extend((offset+2*k,offset+2*k+1,offset+2*k+3,offset+2*k+2) for k in range(16))
mesh('Fine ribbed radiator core',verts,faces,fins)
# Each louvre retains its original pressed cross-section. Torn ends splay
# apart at different angles on the same side as the previously crumpled wing.
blades=sorted(find('Louvred grille blade'),key=lambda ob:bounds(ob)[2][0])
spans=[[(-.594,.594)],[(-.594,-.012),(.375,.594)],
       [(-.594,.154),(.292,.594)],[(-.594,.594)]]
for level,old in enumerate(blades):
    cross=[old.matrix_world@v.co for v in old.data.vertices[:5]]
    mat=old.data.materials[0]
    for left,right in spans[level]:
        ringlist=[]
        for j in range(39):
            t=j/38
            x=left+(right-left)*t
            envelope=max(0,1-abs(x-.22)/.54)
            fold=max(0,1-abs(x-.31)/.20)
            dy=(.079*envelope+.038*fold)*[.85,.96,.93,.75][level]
            dz=[-.059,-.025,-.075,-.049][level]*envelope-.023*fold
            if level in (1,2):
                free=t**2.5 if left<0 else (1-t)**2.5
                dz+=free*(-.048 if left<0 else .021)
                dy+=free*.024
            ring=[]
            for k,p in enumerate(cross):
                tip=(.016 if k in (0,1) else -.007) if (j==38 and right<.59 or j==0 and left>-.59) else 0
                roll=(p.y+2.19)*envelope*(.72 if level==2 else -.39)
                ring.append((x+tip,p.y+dy,p.z+dz+roll))
            ringlist.append(ring)
        ob=solid('Bent grille louvre' if level in (0,3) else 'Broken grille louvre',ringlist,mat)
        if level in (1,2):
            ob.data.materials.append(tear)
            ob.data.polygons[1 if left<0 else 0].material_index=1
        bevel=ob.modifiers.new('Worn louvre edges','BEVEL')
        bevel.width=.0018; bevel.segments=2
        ob.modifiers.new('Pressed face normals','WEIGHTED_NORMAL')
    bpy.data.objects.remove(old,do_unlink=True)
for ob in list(find('Recessed divider')):
    x=sum(bounds(ob)[0])*.5
    if .06<x<.33:
        bpy.data.objects.remove(ob,do_unlink=True)
    elif -.22<x<.54:
        inv=ob.matrix_world.inverted_safe()
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co
            amount=max(0,1-abs(x-.22)/.54)
            lean=min(1,max(0,(p.z-.923)/.195))
            v.co=inv@Vector((p.x-.045*amount*lean,p.y+.098*amount,p.z-.049*amount*lean))
        ob.data.update()
