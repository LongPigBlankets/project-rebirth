"""Adjust the assembled regular pickup against the hub-aligned approved drawing."""
from bisect import bisect_right

def interpolate(value, keys, values):
    i=max(0,min(len(keys)-2,bisect_right(keys,value)-1))
    fraction=max(0,min(1,(value-keys[i])/(keys[i+1]-keys[i])))
    return values[i]+fraction*(values[i+1]-values[i])

stations=(nose,firewall,cabend,tail)
heights=(0,.40,.52,.85,1.19,1.89,2.0)

def position(p):
    x,y,z=p
    # Raise the scuttle and rear box shoulder. Retain the front grille height
    # and lower the roof crown slightly. Interpolate continuously through all
    # adjoining panels, seals, wipers and lamps in vehicle coordinates.
    sill=interpolate(y,stations,(.03,.056,.056,.062))
    shoulder=interpolate(y,stations,(.011,.132,.125,.108))
    lift=interpolate(z,heights,(0,.012,sill,.065,shoulder,-.044,-.044))
    taper=interpolate(z,(1.19,1.85),(1,.922)) if y<cabend+.02 else 1
    return Vector((x*taper,y,z+lift))

bpy.context.view_layer.update()
for ob in coll.objects:
    if ob.parent!=root or ob.type not in ('CURVE','MESH'):
        continue
    if ob.name.startswith(('Upholstered seat back','Inset pleat piping','Seat cushion')):
        ob.location.y-=.097
    if ob.name.startswith(('Axle housing','Differential')):
        ob.location.z+=.038
bpy.context.view_layer.update()
for ob in coll.objects:
    if ob.parent!=root or ob.type not in ('CURVE','MESH'):
        continue
    world=ob.matrix_world.copy()
    local=world.inverted_safe()
    if ob.type=='MESH':
        for v in ob.data.vertices:
            v.co=local @ position(world @ v.co)
        ob.data.update()
    else:
        for spline in ob.data.splines:
            for v in spline.points:
                v.co=(* (local @ position(world @ v.co.xyz)),v.co.w)
