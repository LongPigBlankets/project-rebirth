"""Insulated process heaters, replaceable filter packs and accessible lined stacks."""
from firing import *
from polymer_finish import union


def stack(m,x,y):
    m.group('Chimney %g'%y)
    collar(m,x,y,23.91,2.42,'graphite',.38,32)
    m.cyl(x,y,24,2.21,5,'steel',64,1.8)
    for j in range(16):
        a=tau*j/16
        m.beam((x+2.36*cos(a),y+2.36*sin(a),24.08),
               (x+1.81*cos(a),y+1.81*sin(a),29),.11,.148,'gun')
    # Insulated barrel with separate courses and aviation bands.
    top=60.
    lip=top-.857
    course=(lip-29)/8
    for j in range(8):
        z=29+j*course
        k='railred' if j in (3,5,7) else 'frost' if j>1 else 'anodised'
        m.cyl(x,y,z,1.8,course,k,64)
        m.cyl(x,y,z,1.847,.084,'steel',64)
        m.cyl(x,y,z+course/2,1.815,.041,k if j>1 else 'galv',64)
    m.cyl(x,y,lip-.007,1.67,.037,'black',64)
    for i in range(64):
        a=tau*(i+.5)/64
        m.rot(x+1.707*cos(a),y+1.707*sin(a),lip+.386,.197,.171,.79,'graphite',(0,0,a))
    m.ring(x,y,top-.113,1.717,.113,'gun','Z',64)
    for z in (29.38,42,55.2):
        balcony(m,x,y,z,1.8,1.106,skip=.17,rear=True)
        for s in SIDES:
            m.rod((x+1.651*s,y,z+1.25),(x+2.19*s,y,z+1.25),.253,'steel',24)
            m.rod((x+2.19*s,y,z+1.25),(x+2.27*s,y,z+1.25),.297,'gun',24)
            m.box(x+s*2.287,y,z+1.114,.064,.29,.279,'bluecoat')
    cage(m,x,y+2.98,23.95,55.2,1)
    for j in range(13):
        h=25.011+j*2.41
        for s in SIDES:
            m.box(x+s*.329,y+2.351,h,.081,1.313,.088,'gun')
    for s in SIDES:
        m.cyl(x+s*2.83,y,55.18,.072,1.37,'gun')
        m.cyl(x+s*2.83,y,56.55,.147,.31,'red')


def firebox(m,x,y):
    m.group('Furnace %g'%y)
    frame(m,x-4.61,x+4.61,y-3.77,y+3.77,[3.43],ends=(0,1),back=False)
    m.box(x,y,3.14,9.83,8.17,.43,'graphite')
    m.box(x,y,3.51,9.42,7.91,10.68,'relay',.115)
    for s in SIDES:
        v=y+s*3.973
        for j in range(6):
            u=x+(j-2.5)*1.542
            # Two elevations of separate burner registers with warm sight glasses.
            for h in (5.13,10.31):
                m.box(u,v,h-1.379,1.446,.128,4.951,'bluecoat',.048)
                for d,r,k in [(.08,.559,'gun'),(.19,.478,'silver'),(.32,.336,'graphite'),(.34,.217,'ember')]:
                    m.rod((u,v,h),(u,v+s*d,h),r,k,28)
                m.box(u,v+s*.353,h-.061,.321,.035,.122,'lamp')
                for i in range(4):
                    m.box(u,v+s*.11,h+1.666+i*.24,1.128,.156,.109,'graphite')
                m.roundpipe([(u,v+s*.28,h-.27),(u,v+s*.28,h-.764),(u,v+s*.15,h-.764)],.073,'stainless',.11)
            m.cyl(u,y+s*2.03,2.28,.401,.968,'steel')
            collar(m,u,y+s*2.03,2.5,.49,'gun')
            m.roundpipe([(u,y+s*2.03,2.39),(u,y+s*2.03,1.612),(u,y,1.612)],.167,'inox',.374)
        for h in (3.61,8.79,14.05):
            m.box(x,v,h-.19,9.81,.34,.263,'graphite')
            m.box(x+s*4.781,y,h-.19,.33,8.19,.263,'graphite')
        for j in range(7):
            m.box(x+(j-3)*1.542,v,3.48,.13,.28,10.73,'steel')
            u=x+s*4.738
            m.box(u,y+(j-3)*1.302,3.48,.232,.155,10.73,'anodised')
        for j in range(6):
            a=y+(j-2.5)*1.301
            for b in range(4):
                m.box(u,a,3.75+b*2.58,.146,1.184,2.417,'steel',.028)
        # Air intakes, lined duct and manifold wrapping the side of the heater.
        m.box(x+s*4.58,y,.11,2.13,2.83,.42,'concrete')
        m.box(x+s*4.58,y,.53,1.824,2.17,1.91,'bluecoat',.117)
        m.rod((x+s*5.37,y,1.53),(x+s*5.81,y,1.53),.868,'gun',40)
        for i in range(9):
            m.box(x+s*5.817,y,1.48+(i-4)*.176,.096,2*sqrt(.86**2-((i-4)*.176)**2),.083,'galv')
        m.box(x+s*4.58,y,2.42,1.24,1.72,1.13,'iron')
        for j in (-1,1):
            u=x+s*5.104
            a=y+j*2.21
            m.roundpipe([(x+s*4.49,a,4.32),(u,a,4.32),(u,a,12.82),(x+s*4.49,a,12.82)],.208,'inox',.378)
            for z in (5.346,11.89):union(m,(u,a,z),(0,0,1),.208,10)
        for h in (3.61,8.79,14.05):
            a,b=sorted([v+s*.269,v+s*1.57])
            deck(m,x-4.87,x+4.87,a,b,h,'f' if s<0 else 'b')
            for j in range(6):
                u=x+(j-2.5)*1.83
                m.beam((u,v,h-1.31),(u,v+s*1.46,h-.117),.116,.158,'gun')
            rail(m,(x+s*4.87,a,h),(x+s*4.87,b,h))
        cage(m,x-5.19*s,y+s*4.72,.118,14.05,s)
    m.roundpipe([(x-3.97,y,.117),(x-3.97,y,1.612),(x+4.02,y,1.612)],.23,'ochre',.5)
    # Paired lines tied to the central service corridor.
    for j,s in enumerate(SIDES):
        v=y+s*1.25
        t=.45+(j-3.5)*.382
        h=9.01-.112+(.158 if j==0 else .108)
        m.roundpipe([(x+4.54,v,11.35),(t,v,11.35),(t,v,h)],.223,'stainless',.557)
        union(m,(x+5.76,v,11.35),(1,0,0),.223,12)


def fired_train(m,x,y):
    firebox(m,x,y)
    m.group('Flue filters %g'%y)
    m.box(x,y,14.13,9.48,8.02,1.42,'steel',.096,.87)
    m.box(x,y,15.53,8.37,6.97,5.63,'graphite')
    for s in SIDES:
        for j in range(8):
            u=x+(j-3.5)*1.021
            m.roundpipe([(u,y+s*3.33,16.18),(u,y+s*4.29,16.18),
                         (u,y+s*4.29,20.37),(u,y+s*3.33,20.37)],.281,'stainless',.434)
            union(m,(u,y+s*4.29,17.19),(0,0,1),.281)
        for z in (15.56,18.28,21.08):
            m.box(x,y+s*3.56,z,8.64,.23,.187,'relay')
            m.box(x+s*4.21,y,z,.297,7.31,.187,'relay')
        for j in range(4):
            u=x+s*4.256
            v=y+(j-1.5)*1.694
            for z in (15.81,18.55):
                m.box(u,v,z,.41,1.58,2.421,'bluecoat',.067)
                for i in range(8):
                    m.box(u+s*.215,v,z+.46+i*.213,.103,1.296,.128,'silver')
                m.box(u+s*.213,v,z+.136,.114,.668,.201,'yellow')
        deck(m,x+s*5.093-.607,x+s*5.093+.607,y-3.72,y+3.72,15.69,'fb'+('r' if s>0 else 'l'))
        for j in (-3,0,3):
            m.beam((x+s*4.46,y+j,14.17),(x+s*5.63,y+j,15.56),.145,.178,'gun')
        cage(m,x+s*5.125,y-s*3.79,14.05,15.69,-s)
    m.box(x,y,21.18,8.52,7.27,2.73,'anodised',.086,.664)
    for s in SIDES:
        for j in range(-4,5):
            m.beam((x+j*1.028,y+s*3.644,21.2),(x+j*.683,y+s*2.42,23.9),.094,.106,'gun')
    m.box(x,y,23.83,5.87,5.49,.145,'graphite')
    deck(m,x-1.24,x+1.24,y+2.23,y+3.23,23.95,'lr')
    cage(m,x,y+4.843,14.05,23.95,1)
    deck(m,x-.56,x+.56,y+3.23,y+4.794,23.95,'lr')
    for s in SIDES:
        m.beam((x+s*.479,y+3.49,21.11),(x+s*.479,y+4.78,23.84),.111,.139,'gun')
        for h in (15.98,18.59,20.62):
            m.box(x+s*.329,y+4.17,h,.084,1.394,.089,'gun')
    stack(m,x,y)
