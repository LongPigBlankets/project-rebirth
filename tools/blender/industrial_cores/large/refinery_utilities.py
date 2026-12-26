"""Petroleum plant support buildings, induced-draft air coolers and furnace trains."""
from firing import *
from polymer_finish import union

def rear_lights(m,v,left,right,b,h,k,windows):
    # Mirror only this panel, including the reveal. The saved-scene test
    # casts through side 2 from +Y instead of the default -Y orientation.
    marks={name:(len(part.vertices),len(part.faces)) for name,part in m.parts.items()}
    first=len(m.window_bays)
    open_wall(m,0,v,left,right,b,h,k,windows)
    for name,part in m.parts.items():
        i,j=marks.get(name,(0,0))
        part.vertices[i:]=[(x,2*v-y,z) for x,y,z in part.vertices[i:]]
        part.faces[j:]=[f[::-1] for f in part.faces[j:]]
    for i in range(first,len(m.window_bays)):
        axis,_,*args=m.window_bays[i]
        m.window_bays[i]=(axis,2,*args)

def control_house(m):
    x=10.89; y=-53.66; w=9.51; d=8.39
    f=y-d/2; b=y+d/2
    l=x-w/2; r=x+w/2
    m.group('Control room / brick and glazed bays')
    m.box(x,y,.109,w+.18,d+.18,.502,'concrete')
    for s in SIDES:
        open_wall(m,s,x+s*w/2,f,b,.61,6.78,'brick',
                  [(y+i*2.68,z,2.108,1.526,3,2) for i in [-1,0,1] for z in [1.504,4.571]])
    for left,right in [(l,x-1.088),(x+1.088,r)]:
        open_wall(m,0,f,left,right,.61,3.61,'brick',[((left+right)/2,1.504,2.632,1.526,4,2)])
    wall(m,x,f,3.07,2.176,.54,'brick',False,False)
    lights=[(x+i*3.061,4.571,2.59,1.526,4,2) for i in [-1,0,1]]
    open_wall(m,0,f,l,r,3.61,6.78,'brick',lights)
    rear_lights(m,b,l,r,.61,6.78,'brick',lights)
    m.box(x,y,3.438,w+.242,d+.251,.197,'stone')
    for s in SIDES:
        for t in SIDES:
            m.box(x+s*(w/2-.03),y+t*(d/2-.035),.574,.298,.29,6.249,'power')
        u=x+s*.541
        m.box(u,f+.058,.61,1.081,.093,2.46,'viridian')
        m.box(u,f+.005,1.621,.834,.033,1.179,'glass')
        m.rod((x+s*.119,f-.082,1.501),(x+s*.119,f-.082,1.924),.026,'brass')
        for z in [1.51,1.922]:
            m.rod((x+s*.119,f-.082,z),(x+s*.119,f+.04,z),.024,'gun')
        m.beam((x+s*1.404,f-.075,2.839),(x+s*1.404,f-1.071,3.21),.088,.091,'iron')
        m.box(x+s*1.412,f-.142,2.106,.213,.21,.385,'gun')
        m.box(x+s*1.412,f-.211,2.149,.169,.153,.295,'lamp')
    m.box(x,f-.615,3.187,3.357,1.413,.183,'steel')
    m.box(x,f-.472,.11,2.826,.927,.502,'concrete')
    steps(m,x,f-.934,.61,2.824)
    for z in [.61,3.634]:
        for u in [x-2.73,x+2.73]:
            m.box(u,y-1.182,z,2.41,.895,.839,'gun')
            for i in [-1,0,1]:panel(m,u+i*.756,y-1.413,z+.839,.676,.413)
    m.group('Control room / service roof')
    m.box(x,y,6.748,w+.273,d+.273,.187,'stone')
    m.box(x,y,6.935,w,d,.073,'ash')
    for j in range(12):m.box(x,y+(j-5.5)*.683,7.006,w-.242,.039,.019,'gun')
    for s in SIDES:
        for u,v,dx,dy in [(x+s*w/2,y,.191,d+.168),(x,y+s*d/2,w,.189)]:
            m.box(u,v,6.928,dx,dy,.307,'brick')
            m.box(u,v,7.231,dx+.081,dy+.077,.086,'concrete')
        u=x+s*(w/2+.212)
        m.roundpipe([(u-s*.32,y+3.58,7.076),(u,y+3.58,7.076),(u,y+3.58,.278),(u,y+3.874,.17)],.068,'steel')
        for i in range(4):m.box(u-s*.093,y+3.58,.553+i*1.93,.273,.166,.07,'gun')
        # Paired air-handling housings with guarded intakes on the west side.
        u=x-2.711; v=y+s*1.391
        m.box(u,v,7.008,1.555,2.463,.177,'concrete')
        m.box(u,v,7.182,1.382,2.317,.947,'galv',.048)
        for i in range(8):m.box(u,v-1.158,7.267+i*.092,1.132,.056,.051,'gun')
        for i in SIDES:
            m.cyl(u,v+i*.535,8.114,.421,.063,'iron',32)
            for j in range(5):m.ring(u,v+i*.535,8.185,(j+1)*.078,.013,'steel','Z',28)
        m.box(u+.867,v,7.424,.412,.747,.414,'steel')
        m.box(x+1.366,v,7.007,.942,.83,.429,'gun')
        m.box(x+1.366,v,7.42,1.109,.967,.113,'galv')
        m.box(x-.256,v,7.222,2.249,.625,.352,'galv')
    for u in [x+.183,x+2.873]:vent(m,u,b-1.168,7.008,.369)
    m.box(x+2.984,f-.326,.111,1.212,.411,1.102,'steel')
    panel(m,x+2.984,f-.555,.452,.923,.598)

def service_hall(m):
    # Personnel and equipment access face the free end of the slab.
    x=9.12; y=52.91; w=11.68; d=10.27
    l=x-w/2; r=x+w/2; f=y-d/2; b=y+d/2
    h=8.12; rise=1.83
    m.group('Utility hall / clear-span workshop')
    m.box(x,y,.109,w,d,.079,'concrete')
    for s in SIDES:
        u=x+s*w/2
        wall(m,u,y,.186,d,1.19,'brick',True,False)
        open_wall(m,s,u,f,b,1.376,h,'ivory',
                  [(y+i*3.318,z,2.812,1.923,4,3) for i in [-1,0,1] for z in [1.823,5.176]])
        for j in range(4):
            v=y+(j-1.5)*3.318
            m.box(u,v,.19,.283,.186,7.933,'gun')
            m.beam((u,v,h-.162),(x,v,h+rise-.153),.159,.193,'gun')
            m.beam((u,v,h-1.842),(u-s*2.142,v,h+.483),.149,.158,'gun')
        m.box(u,y,4.277,.261,d,.202,'oxide')
        for j in range(2):
            m.box(x+s*4.06,y+2.22*j,.19,1.809,1.815,1.482,'gun',.061)
        for a,c in [(l,x-1.97),(x+1.97,r)]:
            if (a<x)!=(s<0):continue
            wall(m,(a+c)*.5,b,.181,c-a,4.029,'brick',False,False)
    lights=[(x+j*3.75,5.176,3.145,1.923,5,3) for j in [-1,0,1]]
    open_wall(m,0,f,l,r,.185,h,'ivory',lights)
    rear_lights(m,b,l,r,4.21,h,'ivory',lights)
    for i in range(30):m.box(x,b-.037,.187+i*.134,3.938,.117,.125,'steel' if i>1 else 'oxide')
    m.box(x,b+.112,4.202,4.528,.343,.26,'concrete')
    m.box(x,b+.512,4.53,4.839,1.133,.15,'oxide')
    for s in SIDES:
        m.box(x+s*2.035,b+.073,.177,.18,.216,4.039,'gun')
        m.beam((x+s*2.133,b+.162,4.024),(x+s*2.133,b+.975,4.58),.089,.087,'steel')
        u=x+s*2.33
        m.cyl(u,b+.539,.11,.12,1.224,'yellow')
        for z in [.482,.912]:m.cyl(u,b+.539,z,.123,.157,'iron')
        m.box(x+s*3.674,b+.24,3.454,.724,.482,.151,'gun')
        m.box(x+s*3.674,b+.264,3.379,.542,.226,.077,'lamp')
    m.group('Utility hall / folded zinc and flashed fans')
    angle=atan2(rise,w/2)
    for v in [b,f]:
        for j in range(72):
            dx=(j-35.5)*w/72
            m.box(x+dx,v,h-.037,w/72,.194,rise*(1-2*abs(dx)/w)+.04,'ivory')
    for s in SIDES:
        span=hypot(w/2,rise)+.241
        u=x+s*span*cos(angle)*.5
        z=h+rise-span*sin(angle)*.5
        for j in range(16):
            v=y+(j-7.5)*.665
            m.rot(u,v,z,span,.667,.122,'zincpanel' if j%4 else 'zincpanel:0.9',(0,s*angle,0))
            m.rot(u,v-.329,z+.087,span,.049,.081,'galv',(0,s*angle,0))
        e=x+s*(w/2+.221)
        m.box(e,y,h-.184,.181,d+.409,.116,'galv')
        m.roundpipe([(e,f,h-.136),(e,f-.22,h-.136),(e,f-.22,.32),(e,f-.399,.175)],.061,'steel')
        for i in range(4):m.box(e-s*.09,f-.202,1.624+i*1.844,.239,.184,.064,'gun')
        for j in [-1,0,1]:
            v=y+j*3.023
            m.rot(u,v,z+.109,2.001,1.967,.099,'galv',(0,s*angle,0))
            m.box(u,v,z-.297,1.669,1.743,.972,'steel')
            vent(m,u,v,z+.674,.717)
    m.box(x,y,h+rise+.028,.211,d+.483,.131,'galv')

def cooler(m,y,i):
    # Three tube bundles span each framed bay beneath the shrouds.
    x=9.05; z=7.64; a=x-5.76; b=x+5.76; c=y-5.76; d=y+5.76
    m.group('Cooler %d / bents and headers'%i)
    frame(m,a,b,c,d,[6.784],ends=(),back=False)
    for j in range(4):
        v=c+j*3.84+(.47 if j==1 else 0)
        m.box(x,v,6.581,11.55,.179,.224,'graphite')
        for u in [a,b]:
            if j in (1,2):
                m.box(u,v,.109,.495,.52,.337,'concrete')
                m.box(u,v,.445,.389,.393,.086,'steel')
                m.box(u,v,.53,.204,.173,6.065,'graphite')
            if j in (1,2):
                for q in SIDES:
                    m.beam((u+.059*q,v,.46 if q>0 else 6.66),
                           (u+.059*q,c+(j+1)*3.84,6.66 if q>0 else .46),.106,.111,'gun')
            m.beam((u,v,5.342),(u+(1.861 if u==a else -1.861),v,6.631),.154,.148,'gun')
    # Feed from the perimeter and a separate return header dropping to the trench.
    v=11.37+i*12.91
    m.rod((11.51,v,6.861),(11.51,v,7.112),.198,'enamel',24)
    for u in [a+.511,11.51]:
        m.rod((u,c+.131,6.99),(u,d-.131,6.99),.181,'inox',24)
        for q in [c+.279,d-.279]:union(m,(u,q,6.99),(0,1,0),.148)
    m.roundpipe([(a+.511,d-.485,6.99),(a+.511,d-.485,.135)],.146,'steel')
    union(m,(a+.511,d-.485,1.35),(0,0,1),.146)
    m.box(a+.511,d-.485,.11,.561,.539,.151,'gun')
    for j in range(3):
        v=y+(j-1)*3.84
        for t in range(9):
            q=v+(t-4)*.373
            m.rod((a+.064,q,6.931),(b-.074,q,6.931),.105,'steel',12)
        for u in [a,b]:
            m.box(u,v,6.805,.161,3.646,.607,'galv')
            for t in range(9):
                q=v+(t-4)*.373
                m.rod((u-.114,q,7.102),(u+.113,q,7.102),.061,'iron',6)
        for u in [x-3.84,x,x+3.84]:
            fan(m,u,v,z)
            for k in range(12):
                t=tau*k/12
                m.cyl(u+1.734*cos(t),v+1.734*sin(t),z+.046,.043,.069,'brass',6)
    m.group('Cooler %d / service gallery'%i)
    # Walkways run alongside the shrouds. Keep access clear of the drop at x=14.88.
    deck(m,b+.269,b+1.075,c,d,7.51,'rf')
    for j in range(4):
        v=c+.12+j*3.76+(.47 if j==1 else 0)
        m.beam((b,v,6.034),(b+1.028,v,7.406),.141,.148,'gun')
        m.box(b+.44,v,7.264,1.169,.131,.131,'gun')
    cage(m,b+.591,d+.087,.111,7.51,1)
    for j in [1.24,3.45,5.69,7.35]:
        m.box(b+.475,d+.043,j,1.103,.145,.117,'gun')

def furnace_train(m,x,y):
    m.group('Furnace %.1f %.1f'%(x,y))
    r=4.27; f=y-r; p=y+1.174
    frame(m,x-4.02,x+4.02,y-4.02,y+4.02,[3.02])
    m.box(x,y,2.837,8.849,8.849,.372,'graphite')
    m.box(x,y,3.203,8.521,8.521,7.892,'zincpanel')
    m.box(x,y,11.071,8.688,8.688,1.105,'galv',.106,.904)
    for s in SIDES:
        for j in range(7):
            q=(j-3)*1.416
            m.box(x+q,y+s*r,3.16,.151,.213,8.019,'gun')
            m.box(x+s*r,y+q,3.16,.213,.151,8.019,'gun')
        for h in [3.253,5.607,8.368,10.934]:
            m.box(x,y+s*r,h,8.671,.233,.166,'steel')
            m.box(x+s*r,y,h,.233,8.671,.166,'steel')
        for j in range(6):
            u=x+(j-2.5)*1.416
            for h in [4.527,9.649]:
                m.rod((u,y+s*4.189,h),(u,y+s*4.403,h),.389,'gun',24)
                m.rod((u,y+s*4.386,h),(u,y+s*4.447,h),.314,'steel',24)
                m.rod((u,y+s*4.442,h),(u,y+s*4.462,h),.194,'iron',24)
                m.box(u,y+s*4.471,h-.063,.238,.051,.136,'lamp')
            # Burner nozzles and branched fuel rail beneath raised box.
            v=y+s*2.38
            m.cyl(u,v,2.201,.296,.671,'steel')
            m.cyl(u,v,2.107,.352,.158,'gun')
            m.roundpipe([(u,v,2.179),(u,v,1.49),(u,y,1.49)],.126,'galv')
    m.roundpipe([(x-3.93,y,.119),(x-3.93,y,1.49),(x+3.892,y,1.49)],.176,'yellow')
    for h in [3.231,8.388]:
        deck(m,x-r-.265,x+r+.261,f-1.47,f-.155,h,'fr')
        for j in range(5):
            u=x+(j-2)*1.899
            m.beam((u,f,h-1.366),(u,f-1.324,h-.08),.143,.156,'gun')
        m.box(x-r-.377,f-.678,h-.286,.721,.189,.153,'gun')
        # Rear inspection hatches need an approach independent of the flue.
        b=y+r
        deck(m,x-r-.261,x+r+.265,b+.187,b+1.411,h,'bl')
        for j in range(5):
            u=x+(j-2)*1.899
            m.beam((u,b,h-1.386),(u,b+1.309,h-.094),.152,.151,'gun')
        m.box(x+r+.388,b+.735,h-.272,.743,.195,.162,'gun')
        for s in SIDES:
            rail(m,(x+r+.265,b+.799+s*.441,h),(x+r+.265,b+.799+s*.612,h))
    cage(m,x+r+.619,y+r+.799,.11,8.388,side=1)
    cage(m,x-r-.619,f-.735,.11,8.388)
    # Separate process crossover bank and flue. No pipe across the access decks.
    m.box(x,p,12.17,6.844,4.658,4.519,'steel')
    for s in SIDES:
        for j in range(9):m.box(x+(j-4)*.833,p+2.329*s,12.17,.093,.202,4.546,'gun')
        for j in range(6):m.box(x+s*3.422,p+(j-2.5)*.878,12.17,.187,.082,4.546,'gun')
        for z in [12.26,14.411,16.45]:
            m.box(x,p+2.337*s,z,6.986,.144,.108,'gun')
            m.box(x+s*3.422,p,z,.142,4.806,.108,'gun')
    for j in range(6):
        u=x+(j-2.5)*1.11
        m.roundpipe([(u,y-3.167,12.07),(u,y-3.167,15.293),(u,y-.851,15.293)],.194,'inox',.588)
        union(m,(u,y-3.167,12.695),(0,0,1),.194)
    m.box(x,p,16.657,6.928,4.81,3.119,'galv',.069,.48)
    for j in range(7):
        q=(j-3)*1.136
        for s in SIDES:
            m.beam((x+q,p+s*2.405,16.686),(x+q*.48,p+s*1.154,19.776),.088,.095,'steel')
    m.cyl(x,p,19.754,1.167,8.691,'ivory',48)
    for z in [21.351,25.431]:m.cyl(x,p,z,1.174,2.053,'railred',48)
    for j in range(7):m.cyl(x,p,20.166+j*1.344,1.191,.046,'steel',48)
    m.cyl(x,p,28.421,1.098,.063,'black',48)
    for j in range(48):
        t=tau*j/48
        m.rot(x+1.141*cos(t),p+1.141*sin(t),28.697,.142,.154,.484,'gun',(0,0,t))
    m.ring(x,p,28.926,1.133,.086,'gun','Z',48)
    balcony(m,x,p,20.524,1.17,1.023,.256)
    # Side-mounted ladder to the flue sampling ring.
    u=x-4.916
    cage(m,u,p,.11,20.524)
    deck(m,u-.428,x-2.018,p+.082,p+.967,20.524,'bl')
    rail(m,(u+.395,p+.082,20.524),(x-2.018,p+.082,20.524))
    m.box(u,p+.391,.11,.475,.47,.302,'concrete')
    m.box(u,p+.391,.409,.164,.179,19.996,'gun')
    for i in range(9):
        h=1.191+2.342*i
        m.box(u,p+.389,h,.68,.16,.127,'gun')
        for s in SIDES:m.box(u+.28*s,p+.18,h,.083,.492,.078,'steel')
        if h<11.11:m.box(u+.424,p+.395,h,.92,.128,.132,'gun')
        elif h<16.5:m.box(u+.834,p+.395,h,1.722,.128,.132,'gun')
    m.beam((u,p+.407,16.623),(x-2.226,p+.407,20.412),.129,.138,'steel')

def utilities(m):
    control_house(m)
    service_hall(m)
    for i,y in enumerate([13.44,26.32,39.26]):cooler(m,y,i)
    for y in [42.2,53.89]:furnace_train(m,-9.24,y)
