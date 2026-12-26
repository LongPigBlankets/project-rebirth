"""North dispatch. All coordinates are in the plant frame, with output along +Y."""
from polymer_finish import *

GRADE=.109
FACE=57.63
STOP=FACE+.208
BAYS={'pickup':(-11.785,.835,3.52,2.63),'lorry':(-4.965,1.492,4.24,2.65)}
BELT=-1.
PIPE=5.

def dock_markers(scene):
    data={}
    for vehicle,(x,h,_,_) in BAYS.items():
        data[vehicle]=dict(point=[x,STOP,GRADE+h],mode=vehicle,bed_m=h)
    for name,mode,x,z in [('belt_out','bulk',BELT,.8),('pipe_out','liquid',PIPE,.65)]:
        data[name]=dict(point=[x,60,z],mode=mode)
    for key,spec in data.items():
        ob=bpy.data.objects.new('Dispatch_'+key,None)
        scene.collection.objects.link(ob)
        ob.empty_display_size=.23
        ob.location=spec['point']
        ob['direction']='+Y'
        ob['mode']=spec['mode']
        ob['kind']='out'
    scene['dispatch']=json.dumps(data)
    return data

def pallet(m,x,y,z):
    # Runners and two fork pockets under a strapped timber shipping case.
    for i in [-1,0,1]:m.box(x+i*.424,y,z,.104,.826,.109,'oak')
    for i in range(6):m.box(x,y+(i-2.5)*.138,z+.108,.99,.127,.037,'board')
    crate(m,x,y,z+.145,.93,.778,.744)
    for i in [-1,1]:m.box(x+i*.291,y,z+.141,.039,.823,.757,'enamel')
    m.box(x,y+.411,z+.602,.227,.022,.152,'cream')

def stair(m,u,z):
    n=round((z-GRADE)/.165)
    rise=(z-GRADE)/n
    for i in range(n):
        y=FACE+(i+.5)*.247
        m.box(u,y,z-(i+1)*rise-.052,.928,.245,.052,'galv')
        m.box(u,y+.108,z-(i+1)*rise-.034,.928,.031,.044,'yellow')
    for s in SIDES:
        x=u+s*.452
        m.beam((x,FACE,z-.106),(x,FACE+.247*n,GRADE+.038),.074,.158,'gun')
        rail(m,(x,FACE,z),(x,FACE+.247*n,GRADE),.96)

def dock(m,name,a):
    u,h,w,span=BAYS[name]
    z=h+GRADE
    s=1 if name=='pickup' else -1
    door_top=5.093
    m.group('Dispatch / '+name+' platform')
    # Real opening, raised dock and staged freight just inside the envelope.
    wall(m,u,a,door_top,w,6-door_top,'brick',False,False)
    m.box(u,a-1.29,z-.24,w,2.58,.24,'concrete')
    m.box(u,a-1.29,.164,w,2.58,z-.404,'concrete')
    # Hydraulic pallet lift at the inside edge of each raised platform.
    v=a-3.516
    m.box(u,v,.165,1.732,1.821,.082,'graphite')
    m.box(u,v,z-.133,1.719,1.853,.133,'ochre')
    for j in SIDES:
        for t in SIDES:
            b=u+j*.622+t*.053
            m.beam((b,v+t*.783,.244),(b,v-t*.783,z-.131),.092,.114,'steel')
        m.rod((u+j*.513,v,(z+.113)/2),(u+j*.747,v,(z+.113)/2),.067,'gun',16)
        rail(m,(u+j*w/2,a-2.521,z),(u+j*w/2,a-.171,z))
        rail(m,(u+j*.889,a-2.55,z),(u+j*w/2,a-2.55,z))
    for i in range(12):
        b=v+(i-5.5)*.15
        m.rod((u-.807,b,z-.031),(u+.807,b,z-.031),.044,'steel',16)
    m.box(u,(a+FACE)/2,.109,span*2,FACE-a,z-.109,'concrete',.042)
    m.box(u,FACE-.015,z-.157,span*2,.083,.16,'gun')
    for j in [-1,1]:
        m.box(u+j*(w/2+.089),a+.052,z,.187,.28,door_top-z,'steel')
        m.box(u+j*(w/2+.089),a+.212,z,.13,.068,door_top-z,'enamel')
        for i in range(4):m.box(u+j*(w/2+.089),a+.251,z+.115+.235*i,.136,.018,.129,'yellow')
    m.box(u,a+.093,door_top,w+.64,.401,.336,'concrete')
    m.box(u,a+.218,door_top-.18,w+.343,.39,.363,'gun',.068)
    # The smaller door is raised further. Leave a visible pallet transfer path.
    bottom=z+(2.35 if name=='pickup' else 2.64)
    n=ceil((door_top-bottom)/.113)
    for i in range(n):
        step=(door_top-bottom)/n
        m.box(u,a-.011,bottom+i*step,w,.121,step-.009,'galv' if i>1 else 'enamel')
    m.box(u,a,bottom-.039,w,.128,.052,'rubber')
    for j in range(2):
        for i in range(2):pallet(m,u-s*(w/2-.579),a-1.938+i*.908,z+j*.898)
    pallet(m,u-s*1.671,a+.961,z)
    # Recessed dock plate, rubber buffers and replaceable edge angles.
    half=.719 if name=='pickup' else 1.027
    m.box(u,FACE-.841,z+.001,2*half+.134,1.706,.016,'iron')
    m.box(u,FACE-.815,z+.017,2*half,1.624,.022,'steel')
    for i in range(19):m.box(u,FACE-.074-i*.081,z+.039,2*half-.087,.014,.009,'galv')
    m.box(u,FACE+.048,z-.055,2*half,.22,.097,'yellow')
    for j in SIDES:
        x=u+j*(half+.142)
        m.box(x,FACE+.052,z-.58,.245,.131,.547,'steel')
        m.box(x,FACE+.132,z-.566,.222,.152,.502,'rubber',.021)
        for i in range(4):m.box(x,FACE+.206,z-.52+.128*i,.197,.014,.022,'iron')
        m.box(u+j*(half+.423),FACE+.041,.188,.129,.086,z-.352,'yellow')
        for i in range(3):m.box(u+j*(half+.423),FACE+.089,.219+i*(z-.396)/3,.133,.022,.082,'gun')
        m.box(u+j*1.84,(FACE+60)/2,.11,.084,60-FACE,.009,'ivory')
        # Keep posts and rail outside the trailer envelope.
        rail(m,(u+j*span,a+.301,z),(u+j*span,FACE,z))
    stair(m,u+s*(span-.46),z)
    rail(m,(u-s*span,FACE,z),(u-s*(half+.338),FACE,z))
    rail(m,(u+s*(span-.916),FACE,z),(u+s*(half+.338),FACE,z))
    m.box(u-s*span,a+1.3,z,.089,2.12,.118,'yellow')
    # Stack light, bay floodlights, guides and operator controls.
    x=u+s*(w/2+.25)
    m.box(x,a+.163,z+.964,.249,.151,.426,'gun')
    for i,k in enumerate(['green','red']):m.rod((x,a+.218,z+1.109+.142*i),(x,a+.271,z+1.109+.142*i),.052,k,16)
    m.box(x,a+.178,z+1.727,.278,.173,.693,'iron',.04)
    for i,k in enumerate(['teal','red']):
        q=z+1.93+i*.298
        m.rod((x,a+.24,q),(x,a+.294,q),.104,k,24)
        m.box(x,a+.322,q+.103,.243,.226,.031,'gun')
    for j in SIDES:
        m.box(u+j*1.23,a+.32,4.974,.657,.376,.103,'gun')
        m.box(u+j*1.23,a+.404,4.898,.584,.21,.096,'lamp')

def canopy(m,a):
    m.group('Dispatch / braced canopy')
    x=-8.38
    # Cantilevered eave with tension rods anchored in the three gable piers.
    for u in [-15.17,-8.377,-1.681]:
        m.box(u,a+.198,4.728,.279,.259,2.962,'gun')
        m.beam((u,a+.234,5.956),(u,58.61,5.638),.172,.244,'graphite')
        for v,h in [(a+.331,7.462),(58.236,5.828)]:
            m.box(u,v,h-.132,.182,.207,.264,'steel')
            m.rod((u-.137,v,h),(u+.137,v,h),.063,'brass',8)
        m.rod((u,a+.331,7.462),(u,58.236,5.828),.045,'gun')
    for j in range(26):
        u=x+(j-12.5)*.532
        m.rot(u,a+1.664,5.956,.533,3.386,.092,'patina',(-.102,0,0))
        m.rot(u+.243,a+1.664,6.017,.044,3.386,.061,'enamel',(-.102,0,0))
    for i in range(4):m.box(x,a+.395+i*.96,5.901-i*.098,13.766,.103,.119,'gun')
    m.box(x,58.609,5.584,13.88,.173,.232,'enamel')
    m.box(x,58.71,5.768,13.93,.062,.095,'galv')
    m.roundpipe([(-15.183,58.596,5.65),(-15.183,58.596,.369),(-15.183,59.05,.155)],.069,'steel',.18)
    for i in range(3):m.box(-15.183,58.596,.343+i*1.79,.21,.193,.092,'gun')
    m.box(-15.183,58.596,.109,.29,.253,.133,'steel')
    m.box(-15.183,58.97,.113,.372,.438,.036,'iron')
    # Short runway beams and manual chain blocks lift over the tailgates.
    for u,h,_,_ in BAYS.values():
        m.box(u,57.377,5.221,.119,4.36,.249,'ochre')
        for dz in [5.19,5.455]:m.box(u,57.377,dz,.218,4.36,.042,'yellow')
        for v in [55.67,57.59,58.56]:
            m.box(u,v,5.493,.151,.129,5.92-(v-a)*.102-5.493,'gun')
        m.box(u,59.483,5.172,.319,.105,.372,'gun')
        v=58.58
        for s in SIDES:
            m.rod((u+s*.064,v,5.314),(u+s*.161,v,5.314),.087,'gun',20)
            m.box(u+s*.136,v,5.033,.064,.303,.311,'gun')
        m.box(u,v,4.804,.293,.412,.291,'yellow',.058)
        for s in SIDES:m.cyl(u+s*.062,v,4.082,.017,.732,'iron')
        m.rod((u,v-.066,4.075),(u,v+.066,4.075),.112,'yellow',20)
        pts=[(u+.087*cos(j*.36),v,3.89+.087*sin(j*.36)) for j in range(5,20)]
        m.tube(pts,.026,'gun')


def belt(m,a,*,loads=(56.257,58.13)):
    m.group('Dispatch / belt out')
    x=BELT
    # The packing line emerges through a framed slot with strip curtains.
    m.box(x,a+.087,2.109,2.21,.475,.244,'concrete')
    for s in SIDES:
        m.box(x+s*.811,a+.148,.109,.169,.242,2.035,'enamel')
        m.box(x+s*.811,a+.148,.109,.247,.357,.61,'yellow')
    for i in range(12):
        m.box(x+(i-5.5)*.12,a+.082,1.011,.108,.059,1.106,'iron' if i%2 else 'gun')
    m.box(x,a+.349,2.086,1.815,.681,.117,'enamel')
    for v in [54.23,55.779,57.55,59.61]:
        for s in SIDES:
            u=x+s*.497
            m.box(u,v,.109,.201,.213,.068,'steel')
            m.box(u,v,.173,.085,.099,.479,'gun')
            m.beam((u,v,.24),(u-s*.257,v,.589),.055,.061,'steel')
        m.box(x,v,.531,1.08,.104,.081,'gun')
    for j in range(21):
        v=53.98+j*.294
        m.rod((x-.535,v,.709),(x+.535,v,.709),.061,'galv',16)
    for v in [53.97,59.846]:
        m.rod((x-.641,v,.649),(x+.641,v,.649),.148,'rubber',28)
        m.rod((x-.664,v,.649),(x+.664,v,.649),.058,'steel',20)
    m.box(x,56.907,.77,.996,5.878,.03,'rubber')
    m.box(x,56.907,.495,.996,5.878,.026,'rubber')
    m.box(x,59.921,.776,.985,.158,.024,'galv')
    for s in SIDES:
        m.box(x+s*.551,56.955,.56,.093,6.026,.198,'enamel')
        for j in range(13):
            v=54.21+j*.467
            m.rod((x+s*.581,v,.692),(x+s*.617,v,.692),.029,'silver',6)
            if j%2==0:m.box(x+s*.569,v,.733,.042,.061,.213,'gun')
        m.box(x+s*.561,56.941,.907,.063,5.85,.056,'yellow')
    m.rod((x+.552,59.78,.649),(x+.85,59.78,.649),.176,'gun',24)
    m.box(x+.778,59.537,.487,.223,.592,.313,'steel',.034)
    m.rod((x+.778,58.676,.656),(x+.778,59.31,.656),.165,'motorblue',24)
    for i in range(6):m.rod((x+.778,58.744+i*.072,.656),(x+.778,58.769+i*.072,.656),.181,'china',20)
    for v in loads:
        crate(m,x,v,.802,.764,.648,.586)
        for s in SIDES:m.box(x+s*.231,v,.802,.032,.695,.599,'enamel')

def liquid(m,a):
    m.group('Dispatch / pipe out')
    x=PIPE
    m.rod((x,a-.18,3.78),(x,a+.207,3.78),.339,'gun',32)
    m.roundpipe([(x,a-.78,3.78),(x,56.246,3.78),(x,56.246,.65),(x,59.986,.65)],.158,'stainless',.378)
    for z in [1.414,3.143]:union(m,(x,56.246,z),(0,0,1),.158,8)
    for z in [1.114,2.918]:
        m.box(x,a+.513,z,.18,1.037,.128,'gun')
        m.ring(x,56.246,z+.118,.185,.034,'enamel','Z',24)
    for v in [57.055,58.311,59.497]:
        m.box(x,v,.109,.484,.397,.281,'concrete',.036)
        m.box(x,v,.39,.282,.224,.121,'gun')
        m.ring(x,v,.65,.175,.024,'enamel','Y',24)
    for v in [57.218,57.972,59.112]:union(m,(x,v,.65),(0,1,0),.158,8)
    m.rod((x,57.419,.65),(x,57.813,.65),.223,'enamel',24)
    m.cyl(x,57.619,.695,.156,.261,'enamel',20,.081)
    m.cyl(x,57.619,.943,.061,.311,'brass')
    valve(m,x,57.619,1.254,.275,'railred','Z')
    m.cyl(x,58.767,.766,.038,.321,'brass')
    m.rod((x,58.679,1.154),(x,58.835,1.154),.134,'gun',24)
    m.rod((x,58.832,1.154),(x,58.842,1.154),.106,'white',24)
    m.rod((x,58.847,1.154),(x-.049,58.847,1.213),.012,'iron')
    # Open flanged pipe mouth. The annular lip is the mating plane at +60.
    m.rod((x,59.872,.65),(x,59.987,.65),.282,'yellow',32)
    m.rod((x,59.987,.65),(x,59.992,.65),.138,'black',32)
    m.ring(x,59.975,.65,.159,.025,'steel','Y',32)
    for i in range(10):
        t=tau*i/10
        u=x+.227*cos(t);h=.65+.227*sin(t)
        m.rod((u,59.855,h),(u,59.999,h),.027,'gun',6)
    for v in [56.174,59.64]:
        m.cyl(x-.755,v,.11,.097,1.068,'yellow')
        for j in range(2):m.cyl(x-.755,v,.584+j*.254,.1,.119,'gun')

def dispatch(m,x,a,l,r):
    m.group('Dispatch / masonry and access')
    p=x+6.815
    # Rebuild the infill around both openings and the conveyor throat.
    cursor=l
    for u,_,w,_ in BAYS.values():
        wall(m,(cursor+u-w/2)/2,a,.164,u-w/2-cursor,5.836,'brick',False,False)
        cursor=u+w/2
    for left,right in [(cursor,BELT-.793),(BELT+.793,p-.605),(p+.605,r)]:
        wall(m,(left+right)/2,a,.164,right-left,5.836,'brick',False,False)
    wall(m,p,a,2.61,1.21,3.39,'brick',False,False)
    wall(m,BELT,a,2.119,1.586,3.881,'brick',False,False)
    m.box(p,a-.033,.146,1.21,.139,2.477,'enamel')
    m.box(p,a+.042,1.482,.766,.048,.61,'gun')
    m.box(p+.341,a+.112,1.16,.223,.136,.077,'brass')
    m.box(p,a,2.61,1.64,.44,.184,'concrete')
    m.box(p,a+.366,2.946,1.797,1.03,.145,'enamel')
    for j in range(8):m.box(p,a+.46+.562*j,.116,1.443,.25,.016,'ivory')
    for s in SIDES:
        u=p+s*.982
        rail(m,(u,a+.515,.109),(u,59.64,.109))
    for u in [p,PIPE]:
        m.box(u,a+.266,4.686,.69,.355,.169,'gun')
        m.box(u,a+.316,4.573,.521,.271,.119,'lamp')
    for name in BAYS:dock(m,name,a)
    canopy(m,a)
    belt(m,a)
    liquid(m,a)
