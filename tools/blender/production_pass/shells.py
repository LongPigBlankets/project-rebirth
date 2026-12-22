from fixtures import *

def shed(m,w,d,x,y,z,rise=0,doors=True,front=.72,windows=True,top=True,sidebay=False,pitched=False):
    # Exterior width and depth include eaves. A clear opening faces -Y.
    B=m.box
    old=m.t<=2; pre=m.t==3
    f=y-d/2+.27;b=y+d/2-.27;W=w-.6
    beam='oak' if old else 'gun'
    wallmat='wood' if old and m.key in ('fields','farm') else 'brick' if old and m.key in ('fermentation','preserves','textiles','paper','leather') else 'stone' if old else 'brick' if pre else 'cream'
    gable=old or pre or pitched
    if m.key in ("farm","fermentation","preserves"):gable=True
    high=rise or (min(w*.24,d*.36) if old else .86 if pre else .34 if m.t==4 else .025)
    m.group('Back and gables')
    wall(m,x,b,.1,W,z-.1,wallmat)
    for a in (-1,1):
        X=x+a*(W/2-.085)
        detailed=m.key in ('maintenance','farm','fermentation','preserves')
        if detailed:
            from envelope import open_wall
            mat='blue' if m.key=='maintenance' and m.g==2 else wallmat
            level=z-1.897 if m.key!='maintenance' else (2.067 if pre else 3.82)
            height=1.653 if m.key=='maintenance' and pre else 1.07
            if m.key=="maintenance" and a>0 and m.g==2:level,height=4.31,.659
            bays=[(y+i*d*.223,level,d*.32,height,5,3 if pre else 2) for i in (-1,1)]
            if m.key=='maintenance' and a<0:bays=[]
            if m.key in ('fermentation','preserves'):
                if old:
                    height=2.248 if m.key=='fermentation' else 1.942
                    bays=[(y+d*.219*i,z-height-.678,d*.254,height,4,4) for i in (-1,1)]
                elif m.key=='preserves':
                    bays=[(y+d*.221*i,2.262,2.312,1.771,4,3) for i in (-1,1)]
                if m.key=='fermentation' and a<0:
                    # The crusher is fed through the masonry at the height of the throat.
                    wall(m,X,y,.105,b-f,1.163,mat,True,False)
                    for start,end in [(f,-3.095),(-2.255,b)]:
                        wall(m,X,(start+end)/2,1.268,end-start,.879,mat,True,False)
                    open_wall(m,a,X,f,b,2.147,z,mat,bays,old)
                else:open_wall(m,a,X,f,b,.1,z,mat,bays,old)
                if old:
                    for u,base,width,h,nx,nz in bays:
                        for j in range(15):
                            t=(j-7)*.097
                            m.rot(X+.116*a,u+width*.792*sin(t),base+h+.128+.798*width*(cos(t)-1),
                                  .135,.076*width,.177,m.vary('clay'),(-t,0,0))
                for j in range(5):
                    B(X+.13*a,y,z+.136+j*.094,.109,1.163,.059,'old' if old else 'gun')
            else:open_wall(m,a,X,f,b,.1,z,mat,bays,old)
        elif a==1 and sidebay:
            wall(m,X,y+1.37,.1,d-3.28,z-.1,wallmat,True)
            wall(m,X,f+1.47,2.91,2.78,z-2.91,wallmat,True)
        elif not (a==1 and m.key=='textiles'):wall(m,X,y,.1,d-.56,z-.1,wallmat,True)
        if windows and z>2.6 and not detailed:
            for Y in [y+d*.19]+([] if a==1 and sidebay else [y-d*.22]):
                window(m,X+.159*a,Y,z-1.77,d*.26,1.12,True,'oak' if old else 'gun',max(3,int(d*.5)),2)
        if m.key=='maintenance':pass
        elif gable:
            n=ceil((d-.52)/.17)
            for j in range(n):
                off=(d-.52)*((j+.5)/n-.5)
                H=high*(1-abs(off)/(d/2))
                gap=1.236 if m.key=='textiles' and high>1.3 and abs(off)<.55 else 0
                if old and m.key in ('fermentation','preserves'):continue
                B(X,y+off,z-.04+gap,.18,(d-.52)/n-.006,H+.045-gap,m.vary('oak' if old else 'steel'))
            if old and m.key in ('fermentation','preserves'):
                for j in range(int(high/.14)):
                    width=d*(1-(j+.5)*.14/high)
                    wall(m,X,y,z+.14*j,width,.14,'brick',True)
            if high>1.3 and not detailed:
                if m.key=='textiles':
                    from envelope import glazing
                    glazing(m,a,y,z+.151,7*(d-.52)/n,.911,2,2,True,X)
                else:window(m,X+a*.134,y,z+.09,1.02,.98,True,'oak',2,2)
        else:
            n=ceil(d/.2)
            for j in range(n):
                B(X,b-(b-f)*j/n,z-.09,.174,(b-f)/n+.012,.1+high*(1-j/n),'galv')
        B(X,f,.1,.26,.28,z-.06,beam)
        B(X,b,.1,.26,.28,z-.06,beam)
        B(X,y,z-.135,.31,d-.26,.18,beam)
    openw=W*front;head=z-.57 if z<3.5 else z-.83
    m.group('Portal and fascia')
    for a in [-1,1]:
        X=x+a*(W+openw)/4
        wall(m,X,f,.1,(W-openw)/2,z-.1,wallmat)
        J=x+a*(openw/2+.05)
        B(J,f,.1,.195,.34,head,beam)
        B(J,f,.1,.26,.38,.35,'concrete')
        if old:
            m.beam((J,f-.02,head-1),(J-a*.87,f-.02,head+.06),.19,.15,'wood')
    wall(m,x,f,head,openw,z-head,wallmat)
    B(x,f,head-.08,openw+.31,.33,.21,beam)
    if m.t>=4:
        B(x,f-.156,z-.56,W+.06,.13,.35,m.accent)
        for a in (-1,1):
            if not detailed:B(x+a*(W/2+.076),y,z-.56,.17,d-.5,.35,m.accent)
        B(x,f-.14,head-.16,openw,.13,.19,'galv')
        for j in range(3):B(x,f-.215,head-.16+.058*j,openw,.02,.01,'gun')
    if m.t>=5:
        for a in [-1,1]:
            B(x+a*W/2,y,z,.21,d-.4,.36,'cream')
            B(x,f if a==-1 else b,z,W,.197,.36,'cream')
        B(x+openw*.48,f-.206,head+.19,.25,.074,.11,'teal')
    if doors and old:
        for a in (-1,1):
            X=x+a*(openw/2+.1)
            length=min(1.34,(m.d-d)*.43)
            if length<.5:continue
            wall(m,X,f-length/2,.14,length,head-.23,'wood',True)
            for j in (.29,head*.51,head-.29):
                B(X,f-length/2,j,.204,length,.101,'old')
                B(X+.108,f-length*.29,j+.018,.033,length*.52,.066,'iron')
                for i in range(3):m.rod((X+.11,f-.1-i*.2,j+.05),(X+.15,f-.1-i*.2,j+.05),.026,'black',8)
            m.beam((X+.09,f-.06,.37),(X+.09,f-length+.06,head-.31),.088,.072,'oak')
    m.group('Roof trusses')
    for j in range(1+ceil(w/3)):
        X=x+W*(j/ceil(w/3)-.5)
        B(X,y,z-.19,.123,d-.25,.16,beam)
        if gable:
            for a in (-1,1):
                m.beam((X,y+a*(d/2-.16),z-.117),(X,y,z+high-.111),.11,.14,beam)
            if m.key!='textiles' or abs(X-x)<W/2-.25:B(X,y,z-.11,.107,.107,high,beam)
    if top and detailed:
        from service_halls import pitched_skin
        pitched_skin(m,x,y,z,w,d,high,old,not old and m.key!='fermentation')
    elif top:
        roof(m,x,y,z,w,d,high,'slate' if old else 'steel',gable,old)
        drain(m,x,y-d/2-.022,z-.09,w)
    for i in (-1,1):
        X=x+i*openw*.32
        m.group('Service lighting')
        m.rod((X,f+.49,z-.05),(X,f+.49,head-.1),.026,'iron')
        m.lamp(X,f+.49,head-.31,145 if old else 222,'lamp' if m.t<=3 else 'cool')
    return f,head

def motor(m,x,y,z,s=1,k='green'):
    m.box(x,y,z,1.2*s,.72*s,.145*s,'gun',.025)
    m.rod((x-.56*s,y,z+s*.48),(x+.56*s,y,z+s*.48),.384*s,k,24)
    for j in range(11):
        t=x+s*(-.46+j*.083);m.rod((t,y,z+.48*s),(t+.031*s,y,z+.48*s),.416*s,k,20)
    for a in (-1,1):
        m.rod((x+a*.55*s,y,z+.48*s),(x+a*.61*s,y,z+.48*s),.355*s,'steel',20)
        m.rod((x+a*.60*s,y,z+.48*s),(x+a*.73*s,y,z+.48*s),.128*s,'iron',16)
    m.box(x,y,z+.85*s,.45*s,.38*s,.18*s,k,.02)
def wheel(m,x,y,z,r,k='iron',axis='Y'):
    m.ring(x,y,z,r,r*.094,k,axis)
    for i in range(8):
        a=tau*i/8
        v=(r*cos(a),0,r*sin(a)) if axis=='Y' else (0,r*cos(a),r*sin(a))
        m.rod((x,y,z),Vector((x,y,z))+Vector(v),.039*r,k)
    v=Vector((0,r*.15,0) if axis=='Y' else (r*.15,0,0));p=Vector((x,y,z))
    m.rod(p-v,p+v,.21*r,'steel',18)
def belt(m,x,y,z,X,Z,r,R):
    # Front-facing belt with unequal pulleys.
    a=atan2(Z-z,X-x);b=math.acos((r-R)/hypot(Z-z,X-x))
    for s in [-1,1]:
        u,v=cos(a+b*s),sin(a+b*s)
        m.beam((x+u*r,y,z+v*r),(X+u*R,y,Z+v*R),.044,.165,'old')
    for cx,cz,rr in [(x,z,r),(X,Z,R)]:
        wheel(m,cx,y,cz,rr,'iron')
        for t in (-.051,.051):m.ring(cx,y+t,cz,rr,.049,'oak','Y',36)
