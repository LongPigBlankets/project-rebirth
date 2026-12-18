"""One plant, patch or vine at the local soil datum. Repeated by the garden renderer."""
from math import sin, cos, tau
from civic_mesh import export

GREEN = ['567A29','88A634','3D682D','9EAF48','487C3F']
BERRY = ['C22B17','F35A25','DB341D','FF9938']


def bulb(m,x,y,z,r,h,c):
    n=7 if m.near else 5
    profile=[(-.84,.43),(-.35,.93),(.27,1),(.82,.53)] if m.near else [(-.8,.51),(.09,1),(.83,.51)]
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
    for j in range(14 if m.near else 7):
        f=j/(14 if m.near else 7)
        leaf(m,x,y,z,2.4*j,r*(1-.68*f),r*(.42-.22*f),r*(.25+f),palette[j%len(palette)])


def plant(m,kind):
    if m.far:
        # One folded canopy, retaining the distinctive height at map zoom.
        tall=kind in ('Tomato','Apple')
        if tall: m.box(0,0,0,.06,.06,.65,'756142')
        rosette(m,0,0,.53 if tall else 0,.49 if kind=='Apple' else .21,GREEN)
        return
    if kind=='Greens':
        rosette(m,0,0,0,.217,['519144','7DAB51','B7CA65','478149','689B52'])
        bulb(m,0,0,.177,.093,.096,'A8C85B')
    elif kind in ('Carrots','Onions'):
        carrot=kind=='Carrots'
        for x,y in [(-.088,-.079),(.09,-.057),(.01,.097)]:
            bulb(m,x,y,.046,.044 if carrot else .054,.053,'F88822' if carrot else 'D9AF69')
            for i in range(7 if m.near else 4):
                h=m.rng.uniform(.15,.31)
                a=i*2.4
                leaf(m,x,y,.068,a,.09,.018 if carrot else .012,h,GREEN[i%4] if carrot else '76A165')
                if carrot and m.near:
                    for s in [-1,1]:
                        leaf(m,x+cos(a)*.06,y+sin(a)*.06,.068+h*.68,a+s,.074,.019,.044,'94B435')
    elif kind=='Tomato':
        m.rod((0,0,0),(0,0,1.03),.014,'988259')
        m.rod((.036,0,.001),(.012,0,.949),.011,'5F832B')
        for i in range(11 if m.near else 6):
            a=i*2.4
            z=.16+i*(.067 if m.near else .125)
            leaf(m,0,0,z,a,.206,.06,.123,GREEN[i%5])
            x,y=.126*cos(a),.126*sin(a)
            if m.near:
                for s in [-1,1]: leaf(m,x,y,z+.079,a+s,.094,.031,.01,GREEN[(i+2)%5])
            if i%3!=1:
                bulb(m,x,y,z+.029,.041,.041,BERRY[i%4])
                if m.near: bulb(m,x+.055,y,z-.01,.033,.032,'DC4018')
    elif kind=='Apple':
        m.post((0,0,.002),(.018,0,.82),.046,'755337',tip=.024,sides=7)
        for i in range(7):
            a=i*2.4
            z=.58+.082*i
            r=.29-i*.027
            x,y=r*cos(a),r*sin(a)
            m.rod((0,0,z-.22),(x,y,z),.015,'765539')
            bulb(m,x,y,z+.075,.185,.146,GREEN[i%3])
            if m.near:
                for j in range(12):
                    d=j*2.4
                    leaf(m,x+.105*cos(d),y+.105*sin(d),z+.026+j*.011,d,.151,.064,.057,GREEN[j%5])
            for j in range(3 if m.near else 1):
                d=a+j-1
                bulb(m,x+.179*cos(d),y+.179*sin(d),z+.023,.05,.05,['DA4124','EFA832','B6321A'][j])
    else:
        # Low spreading strawberry runners, potato greens and purple sweet potato vines.
        palette={'Strawberries':['3D792F','6F9F36','639029'], 'Potato':['638331','8CAB4B','54823A'],
                 'SweetPotato':['677530','733553','699442','8D565F']}[kind]
        rosette(m,0,0,.016,.2,palette)
        for i in range(6 if m.near else 3):
            a=i*2.4
            x,y=.136*cos(a),.136*sin(a)
            leaf(m,x,y,.068,a+.47,.108,.067,.047,palette[i%3])
            if kind=='Strawberries':
                bulb(m,x,y,.13,.027,.039,'EE3524')
            elif kind=='Potato':
                if i%2==0: bulb(m,x,y,.031,.065,.036,'CBA268')
                if m.near:
                    m.rod((0,0,.015),(x,y,.208),.005,'779739')
                    for j in range(4):
                        leaf(m,x,y,.208,j*1.57,.043,.028,.02,'E9D6F4')
            elif i%2==1:
                bulb(m,x,y,.03,.051,.034,'AA5147')


def library(project,out):
    names=['Greens','Onions','Carrots','Tomato','Potato','SweetPotato','Strawberries','Apple']
    export(project,out,'garden_crops','Garden','Greens',lambda m:plant(m,'Greens'),(.65,.65,1.38),
           parts=[(k,None,lambda m,k=k:plant(m,k)) for k in names[1:]], lamps=False)
