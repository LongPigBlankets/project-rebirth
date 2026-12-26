"""Rear dispatch court. One twin-drum travelling bridge spanning both lanes."""
from equipment import *
from metals_bridges import hoist, Y, LIP, WEB

GRADE=.109
RAIL=7.18
BRIDGE=54.40
LANES={'pickup':(-3.84,53.11,.835),'lorry':(3.84,47.84,1.492)}
# Common bundle size fits the smaller cargo bed.
BUNDLE=(1.03,1.42)


def dock_markers(scene):
    data={}
    for name,(x,y,bed) in LANES.items():
        pos=[x,y,GRADE+bed]
        data[name]=dict(point=pos,mode=name,bed_m=bed,hook_target=[x,BRIDGE,GRADE+bed])
        ob=bpy.data.objects.new('Dispatch_'+name,None)
        scene.collection.objects.link(ob)
        ob.empty_display_size=.23
        ob.location=pos
        ob['direction']='+Y'
        ob['mode']=name
        ob['kind']='out'
    scene['dispatch']=json.dumps(data)
    rig(scene)
    return data


def bundle(m,x,y,z,k):
    for s in SIDES:
        m.box(x,y+s*.48,z,1.03,.137,.103,'oak')
    for j in range(4):
        for i in (-1,0,1):
            m.box(x+i*.319,y,z+.104+.137*j,.31,1.38,.131,m.vary(k),.031,.93)
    for v in (-.48,.48):
        m.box(x,y+v,z+.645,1.017,.071,.029,'iron')
        for s in SIDES:m.box(x+s*.493,y+v,z+.072,.031,.071,.594,'iron')


def outfeed(m):
    m.group('Dispatch / roller line')
    for s in SIDES:
        x=s*1.88
        m.box(x,46.83,.11,.246,.57,6.36,'graphite')
        for j in range(5):
            m.box(x,47.13,.33+j*.54,.232,.035,.22,Y)
        m.box(x,47.133,5.38,.195,.112,.52,'gun')
        m.box(x,47.198,5.47,.136,.037,.33,'teal')
        m.box(s*.91,48.07,.84,.19,11.58,.36,'gun')
        m.box(s*.91,48.07,1.16,.193,11.58,.073,Y)
        for i in range(7):
            v=42.67+1.79*i
            m.box(s*.91,v,.11,.291,.29,.8,'steel')
            m.beam((s*.91,v,.26),(s*.91,v+.41,.91),.118,.113,'graphite')
        for v in (47.39,50.17,53.24):
            m.box(s*1.28,v,.11,.16,.183,1.22,'gun')
            m.cyl(s*1.28,v,1.32,.099,.21,'yellow')
        for z in (.68,1.21):m.rod((s*1.28,47.39,z),(s*1.28,53.24,z),.055,Y)
    m.box(0,46.92,6.17,4.32,.68,.48,'steel',.082)
    for j in range(7):m.box(0,46.8,5.04+.157*j,3.64,.19,.142,'peacock')
    m.box(0,46.81,4.97,3.69,.23,.103,'iron')
    for i in range(46):
        v=42.48+.247*i
        m.rod((-.88,v,1.11),(.88,v,1.11),.108,'galv',16)
    m.box(0,53.86,.89,2.1,.15,.62,'iron')
    m.box(0,53.95,1.22,2.05,.05,.21,'gantry')
    for j in range(6):bundle(m,0,52.92-j*1.84,1.22,'copper' if j%3==0 else 'inox')
    m.lamp(0,45.47,4.72,212)
    m.box(0,47.59,5.92,.15,1.18,.14,'graphite')
    m.lamp(0,48.07,5.65,148)


def runway(m):
    m.group('Dispatch / runway')
    for s in SIDES:
        x=s*RAIL
        for v in (48.08,53.68,59.27):
            plinth(m,x,v,1.49,1.36)
            m.box(x,v,.49,1.14,1.21,.23,'gun')
            m.box(x,v,.72,.26,.83,10.27,'graphite')
            for q in SIDES:
                m.box(x,v+q*.39,.69,.814,.142,10.43,'iron')
                for t in SIDES:m.cyl(x+t*.443,v+q*.49,.724,.076,.143,'galv',6)
                if 47<v+q*2<60:
                    m.beam((x,v,8.32),(x,v+q*1.97,11.21),.37,.34,'gun')
            for z in (1,4.79,8,10.71):m.box(x,v,z,.92,.986,.134,'steel')
            m.box(x,v,10.82,1.033,1.18,.306,'graphite')
            for i in range(4):m.box(x,v+.472,1.21+i*.41,.787,.048,.205,Y)
            m.beam((x,v,8.13),(x-s*1.12,v,11.03),.263,.27,'graphite')
            m.box(x-s*.571,v,10.95,1.39,.333,.28,'gun')
        for v in (48.08,53.68):
            for j in SIDES:
                m.beam((x+.095*j,v,5.66+j*4.33),(x+.095*j,v+5.59,5.66-j*4.33),.17,.15,'gun')
        m.box(x,53.61,11.13,.36,12.49,.97,'graphite')
        for z in (11.14,12.04):m.box(x,53.61,z,.961,12.49,.153,'steel')
        m.box(x,53.61,12.187,.192,12.49,.151,'stainless')
        for v in (47.54,59.66):
            m.box(x,v,12.33,.507,.264,.491,'red')
        # A landing outside the runway keeps the wheels clear of the ladder.
        a=x+s*1.034
        cage(m,a,59.51,.109,12.37,1)
        deck(m,a-.482,a+.482,57.1,59.412,12.37,'fl' if s<0 else 'fr')
        for v in (57.34,59.27):
            m.box(x+s*.831,v,12.04,1.4,.22,.185,'gun')
            m.beam((x,v,11.22),(x+s*1.42,v,12.08),.166,.157,'graphite')
        for h in (2.07,5.3,8.5,10.45):
            m.box(x+.59*s,59.51,h,1.47,.146,.127,'gun')


def bridge(m):
    m.group('Dispatch / heavy bridge')
    x,y=LANES['lorry'][0],BRIDGE
    for s in SIDES:
        u=s*RAIL
        m.box(u,y,12.58,.955,5.44,.632,Y,.065)
        for q in SIDES:
            v=y+q*2.113
            m.rod((u-.403,v,12.613),(u+.403,v,12.613),.277,'iron',24)
            m.box(u,v,12.551,1.094,.862,.44,WEB)
            m.rod((u-.592,v,12.641),(u+.592,v,12.641),.156,'steel',16)
        v=y+s*1.92
        m.box(0,v,12.47,13.51,.897,1.33,Y)
        for z in (12.43,13.71):m.box(0,v,z,13.6,1.096,.147,LIP)
        m.box(0,v,13.849,13.46,.166,.151,'stainless')
        for i in range(15):
            a=(i-7)*.937
            m.box(a,v,12.581,.093,1.011,1.147,WEB)
            for q in SIDES:m.box(a,v+q*.508,12.587,.138,.053,1.112,Y)
        deck(m,-6.73,6.73,min(v+s*.562,v+s*1.45),max(v+s*.562,v+s*1.45),
             13.82,'lrf' if s<0 else 'lrb')
        for a in (-5.29,0,5.29):
            m.box(a,v,12.31,.74,.55,.141,'iron')
            m.box(a,v,12.28,.65,.484,.047,'cool')
            m.lamp(a,v,12.04,141,'cool')
    # Reuse the same two hoist drums as the cell bridges. Offset the trolley
    # to the rail elevation on the heavier box girders.
    hoist(m,x,y,5.03)
    part=m.parts.pop('Crab and twin drums %g'%y)
    m.parts['Dispatch / lifting gear']=part
    part.vertices=[(u,v,h+.64) for u,v,h in part.vertices]
    m.group('Dispatch / spreader')
    for s in SIDES:
        m.rod((x,y,7.36),(x,y+s*.63,6.21),.066,'iron')
        m.rod((x-.093,y+s*.63,6.22),(x+.093,y+s*.63,6.22),.131,'galv')
        for a in SIDES:
            m.rod((x,y+s*.51,6.11),(x+a*.53,y+s*.51,5.42),.047,'gun')
            m.box(x+a*.536,y+s*.51,4.62,.063,.119,.851,'graphite')
        m.box(x,y+s*.51,4.593,1.15,.117,.096,'gun')
    m.box(x,y,5.911,.446,1.62,.285,Y,.041)
    bundle(m,x,y,4.679,'copper')


def dispatch(m):
    runway(m)
    bridge(m)
    outfeed(m)
    m.group('Dispatch / lane fittings')
    for name,(x,y,bed) in LANES.items():
        width=2.13 if name=='lorry' else 1.68
        for s in SIDES:
            m.box(x+s*width,(y+60)/2,.109,.113,60-y,.012,'white')
            m.box(x+s*(width+.16),y+.93,.109,.159,1.84,.204,'yellow',.036)
            a=x+s*(.91 if name=='lorry' else .66)
            m.box(a,y-.358,.11,.424,.631,bed-.16,'gun')
            m.box(a,y-.109,bed-.257,.394,.218,.348,'rubber',.035)
            for i in range(3):
                m.box(a,y-.289,.16+.163*i,.446,.272,.078,Y)
        m.box(x,y-.41,.112,width*2,.111,.016,Y)
        for i in range(9):m.rot(x+(i-4)*width*.19,y-.498,.122,.131,.694,.014,'yellow',(0,0,.41))


def rig(scene):
    """Drive the lower block and its eight cable ends together, leaving drums rigid."""
    crab=scene.objects['Dispatch / lifting gear']
    spreader=scene.objects['Dispatch / spreader']
    crab.shape_key_add(name='Raised')
    lowered=crab.shape_key_add(name='Pay out rope')
    for v in lowered.data:
        if v.co.z < 10:v.co.z-=4
    # Blender 5.2 initialises new keys at full influence. One control drives
    # the rope payout and transverse trolley travel in every inspection pose.
    lowered.value=0.
    for curve,axis,factor in [(lowered.driver_add('value'),'LOC_Z',-.25),
                              (crab.driver_add('location',0),'LOC_X',1.)]:
        driver=curve.driver
        var=driver.variables.new()
        var.name='travel'
        var.type='TRANSFORMS'
        var.targets[0].id=spreader
        var.targets[0].transform_type=axis
        var.targets[0].transform_space='LOCAL_SPACE'
        driver.expression='travel * %g'%factor
    for ob in (crab,spreader):
        ob['travel_x_m']=[-3.84,3.84]
    return crab,spreader


def stage_hook(scene,vehicle,clearance):
    crab=scene.objects['Dispatch / lifting gear']
    spreader=scene.objects['Dispatch / spreader']
    x,y,z=json.loads(scene['dispatch'])[vehicle]['hook_target']
    drop=4.593-z-clearance
    assert 0<=drop<=4
    spreader.location.x=x-LANES['lorry'][0]
    spreader.location.z=-drop
    bpy.context.view_layer.update()
    assert abs(crab.location.x-spreader.location.x)<.001
    assert abs(crab.data.shape_keys.key_blocks['Pay out rope'].value-drop/4)<.001
