"""The food and its ice crystal share a camera, a mesh collection and one ink pass."""
from math import cos, sin, tau
from mathutils import Vector, Matrix


def frozen_cut():
    e = MarketGoods('frozen_meat', 49)
    supply_paint(e, 'beef', '751924', 'b92b33', 'ea4039')
    # Kidney-shaped steaks with a continuous fat cap and branching intramuscular fat.
    for j in range(2):
        previous = set(e.k.col.objects)
        def edge(a, r):
            w = r*(1+.09*sin(3*a)+.073*cos(2*a+.2))
            return (.62*w*cos(a), .41*w*sin(a)+.11*cos(2*a), 0)
        for lab, tone, profile in [(1,'beef',[(.81,0),(.98,.025),(1,.124),(.94,.17)]),
                                   (2,'paper',[(.94,.128),(1,.14),(1,.195),(.96,.21)]),
                                   (3,'scarlet',[(.86,.181),(.92,.209),(.87,.221),(.74,.226)])]:
            e.soft_loft('cut', [[Vector(edge(i*tau/48,r))+Vector((0,0,z)) for i in range(48)]
                               for r,z in profile], tone, lab+3*j, 1)
        for a,b,c,w in [((-.41,.118),(-.28,-.16),(.4,.12),.017),
                        ((-.14,-.022),(.1,.12),(.12,.161),.012),
                        ((.031,.035),(.18,-.048),(.27,-.151),.009)]:
            path = [Vector(a)*(1-t)**2+Vector(b)*2*t*(1-t)+Vector(c)*t*t for t in [k/21 for k in range(22)]]
            e.pipe('marbling',[(x,y,.228) for x,y in path],w,'paper',3+3*j)
        e.layout(previous,(-.08*j,.27-.65*j,.083*j),.26 if not j else -.41)
    return e.done('Two marbled beef steaks', [1,4])


def frozen_label(good, build):
    info = build()
    objects = bpy.data.collections['ICON_'+good].objects
    right, up, back = (RB_VIEW[k] for k in ('right','up','back'))
    if good == 'frozen_fish':
        # Tip the pair up, keeping the lower eye clear of the badge.
        for ob in objects:
            ob.data.transform(Matrix.Rotation(1.123,4,back))
    points = [ob.matrix_world @ v.co for ob in objects for v in ob.data.vertices]
    def extent(axis):
        values = [axis.dot(p) for p in points]
        return min(values),max(values)
    left,x = extent(right)
    bottom,y = extent(up)
    size = max(x-left,y-bottom)
    # Give the crystal a little more space on the shallow pair of fish.
    radius = .289*size
    inset = .103 if good == 'frozen_fish' else .14
    centre = right*(x-inset*size)+up*(bottom+(.045 if good in ('frozen_meat','frozen_fish') else .19)*size)+back*(extent(back)[1]+.08*size)
    kit = Kit(bpy.data.collections['ICON_'+good])
    blue = pw_toon_rgb('glacier', ((.65,rb_lin((0,100,180))),(.92,rb_lin((8,183,242))),(9,rb_lin((106,230,255)))))
    def arm(a):
        return right*cos(a)+up*sin(a)
    def crystal(a,b,r):
        ob = kit.dircyl('ice_crystal', a,b,r,blue,segments=20)
        ob['part_label'] = 15
        noink(ob)
    for j in range(6):
        a = tau*(j+.5)/6
        v = radius*arm(a)
        crystal(centre,centre+v,.095*radius)
        for sign in (-1,1):
            p = centre+v*.457
            crystal(p,p+radius*.425*arm(a+sign*.89),radius*.078)
            crystal(centre+v*.23,centre+radius*.23*arm(a+sign*tau/6),radius*.044)
    z = min((ob.matrix_world @ v.co).z for ob in objects for v in ob.data.vertices)
    for ob in objects:
        ob.data.transform(Matrix.Translation((0,0,-z)))
    info['revision'] = good+'_crystal'
    info['objects'] = len(objects)
    info['topology'] += ' with large six-arm ice crystal'
    return info


def build_frozen_meat(): return frozen_label('frozen_meat', frozen_cut)
def build_frozen_fish(): return frozen_label('frozen_fish', lambda: fish_pair('frozen_fish',False))
def build_frozen_fruit(): return frozen_label('frozen_fruit', lambda: build_fruit('frozen_fruit'))
def build_frozen_vegetables(): return frozen_label('frozen_vegetables', lambda: build_vegetables('frozen_vegetables'))
def build_frozen_starches(): return frozen_label('frozen_starches', lambda: build_starch_roots('frozen_starches'))
def build_frozen_cooked_food(): return frozen_label('frozen_cooked_food', lambda: build_cooked_food('frozen_cooked_food'))
