"""Dry refining line. All heights in metres from pad datum."""
from equipment import *
from metals_launder import launder

POT = 5.89
ROWS = (-4.363,7.547,19.457)
WASH = 13.701
WALK = 7.48


def bath_material():
    # Keep the bright vertex colour in the game mesh as well as radiance in Cycles.
    palette['molten'] = 'FFB52E'
    bs = material('molten').node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value = (1, .225, .009, 1)
    bs.inputs['Emission Strength'].default_value = 14
    bs.inputs['Roughness'].default_value = .26


def furnace(m, x, y):
    m.group('Furnace %g %g' % (x, y))
    m.cyl(x, y, .1, 3.037, .52, 'concrete', 48)
    m.cyl(x, y, .62, 2.846, .21, 'graphite', 48)
    m.cyl(x, y, .83, 1.821, .92, 'gun', 48, 2.678)
    m.cyl(x, y, 1.75, 2.678, 2.81, 'iron', 48, 2.486)
    for z, r in ((1.76, 2.754), (3.55, 2.647), (4.38, 2.632)):
        collar(m, x, y, z, r, 'oxide', .205, 16)
    for j in range(16):
        a = tau * (j + .5) / 16
        m.beam((x+2.678*cos(a), y+2.678*sin(a), 1.82),
               (x+2.509*cos(a), y+2.509*sin(a), 4.36), .109, .12, 'gun')
    for s in SIDES:
        u = x + s*2.785
        m.box(u, y, .1, .38, 1.24, .54, 'concrete')
        m.box(u, y, .64, .30, 1.1, 2.41, 'graphite', .035, .68)
        m.rod((x+s*2.387, y, 2.96), (x+s*3.029, y, 2.96), .39, 'steel', 24)
        m.rod((u, y-.48, 2.96), (u, y+.48, 2.96), .135, 'brass', 12)
    # Radial lining blocks leave the bath just below the lip.
    for i in range(32):
        a = i*tau/32
        arc = (a-.096, a+.096)
        m.m.solid([[(x+r*cos(t), y+r*sin(t), z)
                    for r,t in ((2.111,arc[0]), (2.509,arc[0]), (2.509,arc[1]), (2.111,arc[1]))]
                   for z in (4.54, 4.73)], ('clay','oxide','brick')[i%3])
    m.cyl(x, y, 4.56, 2.133, .085, 'ember', 48)
    m.cyl(x, y, 4.645, 1.913, .014, 'molten', 48)
    for i in range(11):
        t = i*2.4 + y
        r = .52 + .127*i
        m.rot(x+r*cos(t), y+r*sin(t), 4.659, .068, .16+.032*i,
              .015, 'ember' if i%3 else 'oxide', (0,0,t))
    # A broad source approximates spill from the pool at low review sample counts.
    light = bpy.data.lights.new('Bath reflection', 'POINT')
    light.energy = 1970
    light.color = (1, .124, .012)
    light.shadow_soft_size = 1.47
    ob = bpy.data.objects.new('Bath reflection', light)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x, y, 5.06)


def hood(m, x, y):
    m.group('Extraction hood %g %g' % (x, y))
    # Four sloping sheets, open below, with a rolled skirt and corner stays.
    for s in SIDES:
        for axis in (0,1):
            def edge(a, b, z):
                return (x+s*a, y+b, z) if axis else (x+b, y+s*a, z)
            a,b = (2.992,2.58) if axis else (2.58,2.992)
            m.box(*edge(a,0,6.65), .105 if axis else 2*b, 2*b if axis else .105,
                  .24, 'gun')
            for i in range(-2,3):
                p = edge(a, .4*b*i, 6.86)
                q = edge(.76, .4*.76*i, 8.65)
                m.beam(p,q,.059,.06,'steel')
        for t in SIDES:
            u,v = x+s*2.96,y+t*2.54
            m.beam((u,v,6.67), (u,v,13.69), .082,.082,'gun')
            m.box(u,v,7.07,.152,.152,.55,'galv')
            m.beam((u,v,6.86),(x+s*.76,y+t*.76,8.65),.087,.088,'gun')
    # Loft hollow sheet-metal sections around a clear central throat.
    for i in range(4):
        corners = [(-1,-1),(1,-1),(1,1),(-1,1)]
        a,b = corners[i], corners[(i+1)%4]
        m.m.solid([[(x+u*(w-d), y+v*(h-d), z)
                    for (u,v),d in ((a,0),(b,0),(b,.05),(a,.05))]
                   for w,h,z in ((2.992,2.58,6.85),(.76,.76,8.65))], 'inox')
    m.box(x,y,8.62,1.61,1.61,.19,'gun',.089)
    m.cyl(x,y,8.81,.69,5.75,'steel',32)
    for z in (9.07, 10.81, 12.95):
        collar(m,x,y,z,.75,'galv',.135,8)
    # Electrodes and their water-cooled clamps enter from the back of the hood.
    for s in SIDES:
        u,v = x+s*1.04,y+.48
        m.cyl(u,v,4.63,.151,2.25,'graphite',16)
        m.cyl(u,v,4.656,.158,.23,'ember',16)
        m.cyl(u,v,6.29,.23,.34,'copper',16)
        m.box(u,y+1.47,6.34,.26,2,.22,'steel')
        m.roundpipe([(u,y+2.37,6.45),(u,y+2.37,8.02),(u,y+2.79,8.02)],.086,'copper')


def header(m, y):
    m.group('Exhaust header %g' % y)
    # Full-radius gores turn upwards from the central hood and down at the scrubber.
    for x, s in ((POT,1),(WASH,-1)):
        for i in range(7):
            t = i*pi/12
            u,z = x+s*1.16*(1-cos(t)),15.32+1.16*sin(t)
            rings = []
            for d in (-.032,.032):
                rings.append([(u+s*d*sin(t)+.728*cos(t)*cos(a), y+.728*sin(a),
                               z+d*cos(t)-s*.728*sin(t)*cos(a))
                              for a in (j*tau/32 for j in range(32))])
            m.m.solid(rings,'steel')
        m.cyl(x,y,14.18,.698,1.15,'inox',32)
        collar(m,x,y,15.12,.78,'gun',.14,12)
        rings = []
        for i in range(19):
            t = i*pi/36
            rings.append([(x+s*(1.16*(1-cos(t)))+.698*cos(t)*cos(a),
                           y+.698*sin(a),15.32+1.16*sin(t)-s*.698*sin(t)*cos(a))
                          for a in (j*tau/32 for j in range(32))])
        m.m.solid(rings,'inox')
    m.rod((POT+1.16,y,16.48),(WASH-1.16,y,16.48),.698,'inox',32)
    for x in (7.45,8.97,10.63,12.09):
        m.rod((x-.05,y,16.48),(x+.05,y,16.48),.751,'steel',32)
    m.box(POT,y,14.11,1.91,1.91,.19,'graphite',.14)
    m.cyl(POT,y,14.3,.88,.31,'steel',32,.74)
    collar(m,POT,y,14.61,.80,'gun',.13)
    for s in SIDES:
        m.box(10.63,y+s*.57,14.12,.19,.17,2.37,'gun')
        m.beam((10.63,y+s*1.44,14.12),(10.63,y+s*.57,15.5),.096,.096,'steel')
    m.box(10.63,y,15.64,.24,1.38,.13,'gun')


def dry_bay(m,y):
    m.group('Dry bay %g'%y)
    frame(m,2.179,10.78,y-5.38,y+5.38,[WALK,13.82],ends=(0,),back=False)
    for s in SIDES:
        v=y+s*5.38
        m.box(6.48,v,12.91,8.63,.19,.18,'gun')
        for i in range(8):
            a=2.18+i*1.075
            m.beam((a,v,13.04 if i%2 else 13.76),
                   (a+1.075,v,13.76 if i%2 else 13.04),.11,.107,'steel')
        for x in (2.18,10.78):
            m.box(x,y+s*2.98,13.59,.255,5.96,.23,'gun')
            m.beam((x,v,11.77),(x,v-s*1.97,13.68),.179,.17,'steel')
        m.box(6.48,y+s*2.54,13.53,8.66,.184,.29,'gun')
    # Sheet roof with openings at two louvred ridge vents per bay.
    m.box(6.44,y,13.82,9.09,5.18,.297,'zincpanel')
    for s in SIDES:
        v=y+s*3.39
        m.box(6.44,y+s*5.0725,13.82,9.09,1.765,.297,'zincpanel')
        for q in SIDES:
            m.box(6.44+q*3.36,v,13.82,2.37,1.6,.297,'zincpanel')
            m.box(6.44+q*2.175,v,14.08,.105,1.76,.41,'gun')
            m.box(6.44,v+q*.80,14.08,4.41,.097,.41,'steel')
            for i in range(2):
                m.rot(6.44,v+q*.86,14.285+i*.171,4.32,.16,.047,'galv',(-q*.55,0,0))
        for i in range(17):
            m.rot(4.41+i*.254,v,14.43,.327,1.64,.059,'steel',(0,.61,0))
    for i in range(-9,10):
        if abs(i) in (5,6):continue
        m.box(6.44,y+.631*i,14.101,9.09,.065,.082,'galv')
    # Unobstructed gallery on the back side with openings onto the ring walk.
    v=y+3.47
    deck(m,2.18,WASH+.51,v-.71,v+.71,WALK,'lrb')
    rail(m,(2.18,v-.71,WALK),(10.88,v-.71,WALK))
    rail(m,(11.8,v-.71,WALK),(WASH-.51,v-.71,WALK))
    deck(m,WASH-.51,WASH+.51,y+2.32,v-.71,WALK,'lr')
    for x in (2.18,10.78,WASH):
        m.box(x,v,.1,.52,.52,.35,'concrete')
        m.box(x,v,.45,.194,.194,WALK-.55,'graphite')
        for s in SIDES:
            m.beam((x,v,WALK-1.04),(x,v+s*.67,WALK-.14),.12,.12,'steel')
    m.box(8.16,v,WALK-.35,11.95,.19,.23,'gun')
    # Caged ladder reaches the outer (front side) of the service platform.
    cage(m,11.34,v-.84,.1,WALK)
    for z in (1.3,3.8,6.4):
        m.beam((10.78,v,z),(11.06,v-.84,z),.091,.093,'gun')
    panel(m,POT,v-.56,WALK,2.75,1.31)
    m.box(POT,v-.57,6.07,2.12,.255,1.31,'gun')
    for s in SIDES:m.lamp(POT+s*2.23,y+2.05,13.28,76)


def wash_column(m,y):
    m.group('Vent extraction and wash column %g'%y)
    x=WASH
    m.cyl(x,y,.1,1.945,.46,'concrete',48)
    m.cyl(x,y,.56,1.75,1.62,'viridian',48)
    m.cyl(x,y,2.18,1.723,10.47,'sage',48)
    m.cyl(x,y,12.65,1.723,1.43,'sage',48,.813)
    m.cyl(x,y,14.08,.813,.385,'steel',32)
    for z in (.67,2.17,7.16,12.64,14.14):
        collar(m,x,y,z,.90 if z>13 else 1.79,'gun',.16,16)
    for z in (4.56,9.53,11.34):
        m.cyl(x,y,z,1.748,.065,'viridian',48)
    for j in range(16):
        a=tau*j/16
        m.beam((x+1.72*cos(a),y+1.72*sin(a),12.65),
               (x+.813*cos(a),y+.813*sin(a),14.08),.052,.052,'viridian')
        m.rot(x+1.72*cos(a),y+1.72*sin(a),1.38,.138,.115,1.41,'gun',(0,0,a))
    balcony(m,x,y,WALK,1.723,.8,.22,True)
    for z in (1.74,8.34):
        m.rod((x,y-1.61,z),(x,y-1.93,z),.421,'steel',28)
        m.rod((x,y-1.93,z),(x,y-2,z),.34,'graphite',28)
        for i in range(8):
            a=i*pi/4
            u,h=x+.378*cos(a),z+.378*sin(a)
            m.rod((u,y-1.93,h),(u,y-1.99,h),.033,'brass',6)
    # Local recirculation skid and spray return up the outside of the gallery.
    v=y-3.93
    pump(m,x,v,'viridian',.76)
    u=x+1.31
    m.roundpipe([(x-.98,v,1.13),(x-.98,v+.91,1.13),(u,v+.91,1.13),
                 (u,v+.91,11.02),(u,y-.97,11.02)],.148,'galv',.49)
    for z in (3.46,6.93,9.84):
        collar(m,u,v+.91,z,.211,'steel',.118,8)
        m.box(u,y-2.01,z-.21,.152,2.11,.135,'gun')
    m.rod((x,y-1.49,1.12),(x,v+.91,1.12),.18,'steel')


def thermal(m):
    bath_material()
    for y in ROWS:
        dry_bay(m,y)
        furnace(m,POT,y)
        hood(m,POT,y)
        header(m,y)
        wash_column(m,y)
    launder(m,POT,ROWS)
