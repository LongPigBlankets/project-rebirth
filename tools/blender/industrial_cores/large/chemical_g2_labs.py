"""Split laboratory block and instrument bridge for the TL6 chemical plant."""
from equipment import *
from chemical_halls import GRADE,RISE,BACK,STEP,EDGE,facade,frame as floor_frame,terrace,offices
from chemical_g2_storage import HALL
from envelope import flat_seams


def gallery(m):
    z=12.48
    m.group('Glazed control gallery')
    m.box(0,4.57,z-.346,30.68,4.84,.347,'ink',.072)
    m.box(0,4.57,z,30.42,4.71,.035,'zinc')
    open_wall(m,0,2.24,-15.21,-.859,z,z+3.795,'pearl',
              [(p,z+.596,4.383,2.711,4,2) for p in (-12.746,-8.037,-3.326)])
    open_wall(m,0,2.24,.859,15.21,z,z+3.795,'pearl',
              [(p,z+.596,4.383,2.711,4,2) for p in (3.326,8.037,12.746)])
    m.box(0,2.24,z+2.69,1.733,.172,1.105,'pearl')
    deck(m,-.86,.86,.78,2.21,z,'lr')
    m.box(0,6.891,z,30.4,.18,3.795,'pearl')
    for s in SIDES:
        m.box(.827*s,2.224,z,.116,.313,2.717,'ink')
        m.box(.394*s,2.311,z,.788,.062,2.698,'smoked')
        m.box(.12*s,2.26,z+.944,.044,.061,.469,'silver')
        open_wall(m,s,s*15.195,2.23,6.916,z,z+3.795,'pearl',[(4.572,z+.596,4.22,2.711,4,2)])
        for v in (2.056,7.062):
            m.box(15.219*s,v,z-.228,.249,.289,4.418,'ink')
    for v in (2.076,7.026):
        m.box(0,v,z+.177,30.588,.166,.308,'ink')
        m.box(0,v,z+.484,30.59,.167,.073,'aqua')
        m.box(0,v,z+3.508,30.68,.196,.464,'ink')
        m.box(0,v,z+3.858,30.716,.212,.081,'aqua')
    m.box(0,4.57,z+3.789,30.581,4.953,.196,'titanium')
    flat_seams(m,0,4.57,z+3.985,30.52,4.91)
    for x in (-14.78,-7.03,0,7.03,14.78):
        for v in (1.818,6.79):
            m.box(x,v,.108,.611,.599,.437,'concrete')
            m.box(x,v,.54,.287,.274,11.43,'ink')
            m.beam((x,v,10.63),(x,4.56,12.02),.202,.184,'steel')
        m.box(x,4.297,11.861,.371,5.434,.308,'ink')
    for s in SIDES:
        for j in range(3):
            u=s*(3.326+4.71*j)
            m.box(u,4.82,z+.038,3.939,.972,.855,'ink',.054)
            m.box(u,4.82,z+.891,4.066,1.081,.105,'pearl')
            m.box(u,5.91,z+1.151,3.986,.119,1.89,'oxidegrey')
            for i in (-1,0,1):
                w=u+1.286*i
                m.box(w,4.613,z+.993,.11,.113,.542,'gun')
                m.box(w,4.541,z+1.325,1.186,.109,.777,'ink')
                m.box(w,4.478,z+1.388,1.069,.039,.617,'teal' if (i+j)%2 else 'lightglass')
                for k in range(4):
                    m.box(w-.142,4.451,z+1.499+k*.105,.581,.018,.047,'navy')
                m.box(w,5.83,z+1.229,1.156,.074,1.732,'steel')
                for k in range(5):
                    m.box(w,5.78,z+1.529+k*.253,.864,.085,.088,'graphite')
            m.box(u,3.012,z+3.361,3.51,.153,.085,'cool')
    for s in SIDES:
        u=s*15.412
        m.box(u,6.61,z+3.615,.427,.432,.37,'steel')
        m.cyl(u,6.61,.132,.103,z+3.532,'galv')
        for j in range(7):m.box(u-s*.296,6.61,.751+j*2.16,.599,.16,.094,'gun')


def laboratories(m):
    m.group('Process building / slab')
    m.box(0,(HALL+BACK)/2,.106,2*EDGE,BACK-HALL,GRADE-.106,'concrete')
    for level in range(4):
        # Four occupied floors with a full-height front facade below the first roof.
        row=max(level,2)
        plane=BACK-(4-row)*STEP
        base=GRADE+level*RISE
        top=base+RISE
        m.group('Storey %d / skin'%(level+1))
        facade(m,0,plane,-EDGE,EDGE,base,landing=level==3,seam=1.44)
        facade(m,2,BACK,-EDGE,EDGE,base,seam=1.44)
        for s in SIDES:
            for j in range(row,4):
                v=BACK-(4-j)*STEP
                facade(m,s,s*EDGE,v,v+STEP,base,seam=1.44)
            for v in (plane,BACK):m.box(s*EDGE,v,base,.209,.231,RISE,'ink')
            m.box(s*(EDGE+.191),(plane+BACK)/2,top-.405,.101,BACK-plane,.366,'ink')
            m.box(s*(EDGE+.199),(plane+BACK)/2,top-.416,.109,BACK-plane,.062,'aqua')
        for v in (plane-.219,BACK+.219):
            m.box(0,v,top-.456,31.88,.132,.433,'ink')
            m.box(0,v,top-.455,31.923,.149,.068,'aqua')
        m.group('Storey %d / frame and stair'%(level+1))
        floor_frame(m,row,plane,base)
        # Work benches and cabinets behind the recessed ribbon glazing.
        for s in SIDES:
            for j in range(3):
                u=s*(4.36+j*4.37)
                for v in (plane+2.42,BACK-2.35):
                    if level==0 and j==2:continue
                    m.box(u,v,base,3.11,.973,1.45,'steel',.092)
                    m.box(u,v,base+1.44,3.297,1.099,.103,'pearl')
                    m.box(u,v,base+1.54,1.269,.43,1.034,'ink')
                    m.box(u,v+(.21 if v>51 else -.21),base+1.73,1.021,.043,.634,'lightglass')
        if level<2:continue
        m.group('Terrace %d / deck and rainwater'%(level+1))
        terrace(m,plane,top,level==3)
        for s in SIDES:
            m.box(s*(EDGE+.182),plane+STEP/2,top-.219,.125,STEP,.553,'ink')
            m.box(s*(EDGE+.218),plane+STEP/2,top+.26,.089,STEP,.079,'aqua')
        m.box(0,plane-.147,top-.133,31.982,.159,.514,'ink')
        m.box(0,plane-.222,top+.257,31.981,.033,.095,'aqua')
        if level==2:
            offices(m,plane+STEP/2,top,False)
            for s in SIDES:
                u=s*8.374
                m.box(u,plane+STEP/2,top+1.22,1.542,5.231,1.104,'titanium',.058)
                for j in range(5):
                    m.box(u,plane+4.03+j*1.14,top+1.182,1.631,.064,1.211,'steel')
                for t in SIDES:
                    v=plane+STEP/2+t*2.293
                    m.box(u,v,top+.058,1.955,1.411,.389,'ink')
                    m.box(u,v,top+.417,1.506,1.149,1.309,'galv')
        else:
            for s in SIDES:
                u=s*9.266
                v=plane+STEP/2
                m.group('Cooling plenum %d'%s)
                m.box(u,v,top+.059,7.917,7.914,.331,'ink',.091)
                m.box(u,v,top+.368,7.639,7.639,1.205,'steel')
                for j in range(7):
                    for t in SIDES:
                        m.box(u,v+t*3.836,top+.389+j*.157,7.486,.118,.084,'graphite')
                        m.box(u+t*3.836,v,top+.389+j*.157,.118,7.486,.084,'graphite')
                for i in SIDES:
                    for j in SIDES:fan(m,u+i*1.918,v+j*1.918,top+2.131)
            m.group('Roof access hatch')
            from chemical_halls import HATCH_X,HATCH_Y,BAY
            m.box(HATCH_X,HATCH_Y,top+.014,1.632,BAY/2+.22,.326,'ink',.067)
            m.box(HATCH_X,HATCH_Y,top+.334,1.748,BAY/2+.29,.137,'titanium',.069)
