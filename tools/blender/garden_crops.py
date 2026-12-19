"""One plant, patch or vine at the local soil datum. Repeated by the garden renderer."""
from math import sin, cos, tau
from civic_mesh import export

GREEN = ['477039','80A143','325E32','93A945','427A41']
BERRY = ['C22B17','F35A25','DB341D','FF9938']


# Near meshes share rings and leaf sections, so the export can interpolate
# normals along the blade and around the fruit without rounding timber stakes.
def finish_crop(m,mesh,uv):
    if not m.near: return
    for face in mesh.polygons:
        face.use_smooth=True
    for loop in mesh.loops:
        uv.data[loop.index].uv=m.blades.get(loop.vertex_index,(0,0))


def offset(p,a,r,h=0):
    return p[0]+r*cos(a),p[1]+r*sin(a),p[2]+h


def stem(m,p,q,r,c='64813A'):
    m.post(p,q,r,c,tip=r*.69,sides=3)


def round_crop(m,p,r,h,c,shape='round'):
    x,y,z=p
    # Rings taper down to the berry tip and broaden above its equator.
    if shape=='berry':
        profile=[(-.99,.16),(-.55,.65),(.14,1),(.61,.91),(.87,.42)]
    else:
        profile=[(-.97,.25),(-.60,.81),(0,1),(.63,.79),(.95,.28)]
    n=9 if r>.035 else 7
    m.solid([[(x+cos(i*tau/n)*k*r,y+sin(i*tau/n)*k*r,z+v*h)
              for i in range(n)] for v,k in profile],c)


# Width along the blade. Broad brassica leaves cup upwards, sweet potato
# leaves have two basal lobes and strawberry leaflets widen towards the tip.
PROFILES={
    'oval':(.09,.71,.96,1,.83,.52,.035),
    'heart':(.16,.83,1,.995,.85,.63,.36,.16,.022),
    'round':(.09,.46,.74,.93,1,.91,.68,.14),
    'ruffled':(.12,.38,.66,.85,.97,1,.96,.77,.53,.10),
    'onion':(.74,1,.96,.84,.71,.45,.06)
}


def blade(m,p,a,length,width,lift,c,shape='oval',arch=.025,cup=.2):
    profile=PROFILES[shape]
    skew=m.rng.uniform(-.24,.24)
    twist=m.rng.uniform(-.36,.36)
    u,v=cos(a),sin(a)
    for i,f in enumerate(profile):
        t=i/(len(profile)-1)
        idx=len(m.vertices)
        for side in (-1,0,1):
            across=width*side*f
            forward=length*t
            if shape=='heart':
                forward-=abs(side)*length*(.22,.26,.18,.09,.04,0,0,0,0)[i]
            elif shape in ('round','oval'):
                forward+=abs(side)*length*.046*sin(t*tau)
            if shape=='ruffled':
                forward+=length*.26*sin(t*tau*.5)
                across*=m.rng.uniform(.91,1.1)
            drift=across+skew*length*t*t
            h=lift*t+arch*4*t*(1-t)+abs(across)*cup+across*twist*(2*t-1)
            if shape=='ruffled': h+=abs(across)*m.rng.uniform(-.14,.14)
            m.blades[len(m.vertices)]=(side*.5+.5,t+.1)
            m.vertices.append((p[0]+u*forward-v*drift,p[1]+v*forward+u*drift,p[2]+h))
        if i:
            for k in (idx,idx+1): m.face((k-3,k,k+1,k-2),c)


def blossom(m,p):
    x,y,z=p
    for j in range(5):
        a=tau*j/5
        m.poly([p,offset(p,a-.6,.016,.007),offset(p,a-.23,.026,.009),
                offset(p,a+.23,.026,.009),offset(p,a+.6,.016,.007)],'F9EAF1')
    m.poly([offset(p,tau*i/6,.007,.006) for i in range(6)],'F6BC39')


def greens(m):
    # Overlapping layers close around the heart, leaving scalloped outer leaves.
    for j in range(18):
        f=j/17
        c=m.rng.choice(['497439','567D42','426E44','6B9249'] if j<7 else
                       ['7EA44E','639343','94AD4B'] if j<13 else ['BDD66A','9BC45C'])
        blade(m,(0,0,.022+f*.107),j*2.4,.225-.194*f,.093-.052*f,
              .055+.124*sin(f*2.57),c,'ruffled',.062-f*.065,.42)


def roots(m,carrots):
    for j,(x,y) in enumerate([(-.092,-.076),(.083,-.063),(.013,.095)]):
        r=.041 if carrots else .053
        round_crop(m,(x,y,.044),r,.038 if carrots else .042,'DD7B21' if carrots else 'CC9A53')
        p=(x,y,.071)
        for i in range(5 if carrots else 7):
            a=i*2.4+j*1.7
            h=m.rng.uniform(.165,.32)
            d=m.rng.uniform(.055,.14)
            if carrots:
                tip=offset(p,a,d,h)
                stem(m,p,tip,.004,'91A335')
                for k in range(4):
                    f=.37+.18*k
                    q=offset(p,a,d*f,h*f)
                    for s in [-1,1]:
                        # Paired feathery pinnae with curled, forked ends.
                        b=a+s*(.88+.27*k)
                        l=.081-.013*k
                        m.poly([q,offset(q,b-.27,l*.63,.03),offset(q,b,l,.043),
                                offset(q,b+.27,l*.63,.029)],m.rng.choice(['93AC35','69952B','7A9E36']))
            else:
                blade(m,p,a,d,h*.043,h*(.51 if i<2 else 1),m.rng.choice(['568451','477751','71954C']),
                      'onion',.092 if i<2 else .04,-.2)


def tomato(m):
    m.rod((0,0,0),(0,0,1.03),.012,'987444')
    m.post((.028,0,.002),(.014,0,1.),.012,'698136',tip=.005,sides=5)
    for i in range(11):
        a=i*2.4
        p=(.024,0,.14+i*.076)
        q=offset(p,a,.151,.088)
        stem(m,p,q,.006)
        for j in [-1,1]:
            blade(m,offset(p,a,.087,.05),a+j*1.13,.112,.041,-.025,m.rng.choice(GREEN),'oval',.048)
        blade(m,q,a,.108,.043,-.038,m.rng.choice(GREEN),'oval',.034)
        if i%2: continue
        for side in [-1,1]:
            b=a+side*.31
            tip=offset(p,b,.143,.061)
            stem(m,offset(p,a,.087,.05),tip,.003)
            r=m.rng.uniform(.03,.044)
            round_crop(m,offset(tip,b,0,-r*.92),r,r,BERRY[(i//2+(side+1)//2)%4])
            for k in range(3):
                t=b+2.094*k
                m.poly([offset(tip,t-1,.009),offset(tip,t,.023,-.008),offset(tip,t+1,.009)],'537737')


def apple(m):
    m.post((0,0,.002),(.018,0,1.09),.042,'755337',tip=.009,sides=8)
    for i in range(9):
        a=i*2.4
        z=.61+.067*i
        r=.30-i*.028
        p=offset((0,0,z),a,r)
        m.post((.012,0,z-.24),p,.018,'765539',tip=.007,sides=5)
        for j in range(5):
            b=a+j*2.4
            tip=offset(p,b,.108,m.rng.uniform(.026,.125))
            stem(m,p,tip,.006,'655333')
            for k in [-1,0,1]:
                q=tip if k==0 else offset(p,b,.061,(tip[2]-z)*.56)
                blade(m,q,b+k*1.1,.119,.046,m.rng.uniform(-.05,.054),m.rng.choice(GREEN),'oval',.046)
            if j in [0,2]:
                stem(m,tip,offset(tip,b,0,-.04),.003,'684C2B')
                round_crop(m,offset(tip,b,0,-.077),.048,.046,m.rng.choice(['CC4124','D6972B','AD291B']))


def ground_cover(m,kind):
    berries=kind=='Strawberries'
    potato=kind=='Potato'
    palette=['376F33','689537','538432'] if berries else (
        ['72933F','8CA843','557B34'] if potato else ['657932','64354E','547837','834658'])
    p=(0,0,.025 if berries else .064)
    for i in range(8):
        a=i*2.4
        r=m.rng.uniform(.084,.147) if i<6 else .037
        h=m.rng.uniform(.073,.127) if i<6 else .155
        q=offset(p,a,r,h)
        stem(m,p,q,.005)
        if berries:
            for k in [-1,0,1]:
                blade(m,q,a+k*1.24,.089,.044,-.017,m.rng.choice(palette),'round',.027)
            if i<5:
                end=offset(q,a+.78,.042,-.033)
                stem(m,q,end,.003)
                round_crop(m,offset(end,a,0,-.03),.027,.038,m.rng.choice(BERRY[:3]),'berry')
            if i==6: blossom(m,q)
        elif potato:
            for k in [-1,0,1]:
                blade(m,q,a+k*1.23,.105,.044,-.019,m.rng.choice(palette),'oval',.031)
            if i in [1,4,7]:
                head=offset(q,a,.012,.068)
                stem(m,q,head,.004)
                blossom(m,head)
        else:
            for k in [-1,1]:
                blade(m,q,a+k*.86,.127,.073,-.048,m.rng.choice(palette),'heart',.035,.25)
        if not berries and i in (0,3):
            round_crop(m,offset(p,a,r,-.028),.056,.035,'B79255' if potato else '963F40')


def near_plant(m,kind):
    m.blades={}
    if kind=='Greens': greens(m)
    elif kind in ('Carrots','Onions'): roots(m,kind=='Carrots')
    elif kind=='Tomato': tomato(m)
    elif kind=='Apple': apple(m)
    else: ground_cover(m,kind)


def bulb(m,x,y,z,r,h,c):
    n=5
    profile=[(-.8,.51),(.09,1),(.83,.51)]
    m.solid([[(x+cos(i*tau/n)*k*r,y+sin(i*tau/n)*k*r,z+v*h)
              for i in range(n)] for v,k in profile],c)


def leaf(m,x,y,z,a,length,width,lift,c):
    # Raised midrib, folded shoulders, tapered tip.
    def pt(u,v,w):
        return (x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z+w)
    mid=pt(length*.53,0,lift*.72+width*.29)
    tip=pt(length,0,lift)
    for side in [-1,1]:
        wing=pt(length*.53,width*side,lift*.65)
        pts=[(x,y,z),mid,tip,wing]
        m.poly(pts if side==1 else pts[::-1],c)


def rosette(m,x,y,z,r,palette):
    for j in range(7):
        f=j/7
        leaf(m,x,y,z,2.4*j,r*(1-.68*f),r*(.42-.22*f),r*(.25+f),palette[j%len(palette)])


def plant(m,kind):
    if m.near: return near_plant(m,kind)
    if m.far:
        # One folded canopy, retaining the distinctive height at map zoom.
        tall=kind in ('Tomato','Apple')
        if tall: m.box(0,0,0,.06,.06,.65,'756142')
        root=kind in ('Potato','SweetPotato','Carrots','Onions')
        rosette(m,0,0,.53 if tall else .063 if root else 0,.49 if kind=='Apple' else .21,GREEN)
        return
    if kind=='Greens':
        rosette(m,0,0,0,.217,['519144','7DAB51','B7CA65','478149','689B52'])
        bulb(m,0,0,.177,.093,.096,'A8C85B')
    elif kind in ('Carrots','Onions'):
        carrot=kind=='Carrots'
        for x,y in [(-.088,-.079),(.09,-.057),(.01,.097)]:
            bulb(m,x,y,.046,.044 if carrot else .054,.053,'F88822' if carrot else 'D9AF69')
            for i in range(4):
                h=m.rng.uniform(.15,.31)
                a=i*2.4
                leaf(m,x,y,.068,a,.09,.018 if carrot else .012,h,GREEN[i%4] if carrot else '76A165')
    elif kind=='Tomato':
        m.rod((0,0,0),(0,0,1.03),.014,'988259')
        m.rod((.036,0,.001),(.012,0,.949),.011,'5F832B')
        for i in range(6):
            a=i*2.4
            z=.16+i*.125
            leaf(m,0,0,z,a,.206,.06,.123,GREEN[i%5])
            x,y=.126*cos(a),.126*sin(a)
            if i%3!=1:
                bulb(m,x,y,z+.029,.041,.041,BERRY[i%4])
    elif kind=='Apple':
        m.post((0,0,.002),(.018,0,.82),.046,'755337',tip=.024,sides=7)
        for i in range(7):
            a=i*2.4
            z=.58+.082*i
            r=.29-i*.027
            x,y=r*cos(a),r*sin(a)
            m.rod((0,0,z-.22),(x,y,z),.015,'765539')
            bulb(m,x,y,z+.075,.185,.146,GREEN[i%3])
            bulb(m,x+.179*cos(a-1),y+.179*sin(a-1),z+.023,.05,.05,'DA4124')
    else:
        # Low spreading strawberry runners, potato greens and purple sweet potato vines.
        palette={'Strawberries':['3D792F','6F9F36','639029'], 'Potato':['638331','8CAB4B','54823A'],
                 'SweetPotato':['677530','733553','699442','8D565F']}[kind]
        rosette(m,0,0,.016 if kind=='Strawberries' else .061,.2,palette)
        for i in range(3):
            a=i*2.4
            x,y=.136*cos(a),.136*sin(a)
            leaf(m,x,y,.068,a+.47,.108,.067,.047,palette[i%3])
            if kind=='Strawberries':
                bulb(m,x,y,.13,.027,.039,'EE3524')
            elif kind=='Potato':
                if i%2==0: bulb(m,x,y,.031,.065,.036,'CBA268')
            elif i%2==1:
                bulb(m,x,y,.03,.051,.034,'AA5147')


def library(project,out):
    names=['Greens','Onions','Carrots','Tomato','Potato','SweetPotato','Strawberries','Apple']
    export(project,out,'garden_crops','Garden','Greens',lambda m:plant(m,'Greens'),(.65,.65,1.38),
           parts=[(k,None,lambda m,k=k:plant(m,k)) for k in names[1:]], lamps=False,mesh_finish=finish_crop)
