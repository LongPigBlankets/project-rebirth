from polymer_hall import *

def train(m,x,y,z):
    m.group('Loop assembly %g %g'%(x,y))
    # Bent crown with continuous circular sections and regular lagging joints.
    r=1.26;pitch=3.36
    crown=[]
    for i in range(41):
        a=i*pi/40
        crown.append([(x+(pitch+r*cos(t))*cos(a),y+r*sin(t),z+(pitch+r*cos(t))*sin(a)) for t in [j*tau/40 for j in range(40)]])
        if i%5==0:
            p=Vector((x+pitch*cos(a),y,z+pitch*sin(a)))
            v=Vector((-sin(a),0,cos(a)))*.031
            m.rod(p-v,p+v,r+.029,'galv',40)
    m.m.solid(crown,'lagging')
    levels=list(range(6,z,7))
    frame(m,x-5.34,x+5.34,y-2.07,y+2.07,levels,back=True)
    # Paired lower columns straddle the two return elbows. The transfer
    # beams carry the upper posts, leaving the centre clear for the pump.
    m.group('Pump portal %g %g'%(x,y))
    for s in SIDES:
        u=x+s*1.692
        for t in SIDES:
            v=y+t*1.17
            m.box(u,v,.11,.362,.612,.322,'concrete')
            m.box(u,v,.432,.334,.52,.076,'steel')
            m.box(u,v,.508,.207,.238,2.84,'graphite')
            for j in SIDES:m.cyl(u,v+j*.196,.504,.041,.068,'stainless',6)
            m.beam((u,v,2.58),(u,y+.484*t,3.384),.137,.158,'gun')
        m.box(u,y,3.34,.319,2.705,.348,'gun')
        m.box(u,y,3.663,.38,2.774,.051,'steel')
        m.box(x+s*1.822,y,3.712,.207,.238,levels[-1]-3.712,'graphite')
    m.box(x,y,3.69,3.888,.253,.251,'gun')
    m.group('Gallery %g %g'%(x,y))
    for h in levels:
        deck(m,x-5.64,x+5.64,y-3.66,y-1.92,h,'lrb')
        for left,right in [(-5.64,-.471),(.471,5.64)]:
            rail(m,(x+left,y-3.66,h),(x+right,y-3.66,h))
            m.box(x+(right+left)/2,y-3.66,h,right-left,.061,.114,'yellow')
        for t in SIDES:
            m.beam((x+t*1.822,y-2.07,h-.138),(x+t*1.822,y-3.607,h-.138),.162,.18,'gun')
        for s in SIDES:
            u=x+s*1.822
            m.box(u,y,h-.39,.395,.345,.391,'gun')
            m.box(u,y,h-.191,.155,4.14,.184,'graphite')
            if h>6:
                m.beam((u,y+.117*s,h-7.09),(x-s*1.822,y+.117*s,h-.167),.195,.192,'graphite')
        m.box(x,y,h-.184,3.67,.211,.178,'gun')
        for u in [x-5.34,x+5.34]:
            m.beam((u,y-2.07,h-1.94),(u,y-3.53,h-.14),.226,.194,'gun')
    m.group('Circulation %g %g'%(x,y))
    for side in SIDES:
        u=x+side*pitch
        m.cyl(u,y,3.27,r,z-3.27,'lagging',40)
        for h in range(4,z,2):m.cyl(u,y,h,r+.014,.032,'galv',40)
        for h in levels:
            collar(m,u,y,h+.31,r+.086,'viridian',.34)
            for t in SIDES:
                for q in SIDES:
                    a=u+.311*q
                    m.box(a,y+t*1.678,h-.145,.197,.847,.202,'gun')
                    m.box(a,y+t*1.3,h+.047,.163,.197,.36,'steel')
                    m.box(a,y+t*1.43,h+.046,.19,.402,.062,'steel')
                    m.cyl(a,y+t*1.551,h+.105,.035,.099,'brass',6)
            m.ring(u,y+1.579,h+.2,.177,.027,'steel','Z',24)
        m.roundpipe([(u,y,3.63),(u,y,1.71),(x,y,1.71)],.747,'steel',1.33)
        collar(m,u,y,3.53,r+.06,'steel',.37)
        m.box(u,y,.11,2.96,2.32,.722,'concrete')
        for j in SIDES:
            m.box(u,y+j*1.023,.83,1.118,.398,2.56,'graphite')
            m.box(u,y+j*1.023,3.207,1.25,.476,.13,'steel')
        m.roundpipe([(u,y,1.71),(u,y+1.579,1.71),(u,y+1.579,z-.84),(u,y,z-.84)],.162,'viridian')
    m.cyl(x,y,.47,.989,2.63,'azure',32)
    m.box(x,y,.11,2.24,2.76,.48,'concrete')
    m.rod((x,y,1.71),(x,y+2.34,1.71),.55,'gun',32)
    for j in range(3):collar(m,x,y,2.427+j*.239,1.014,'motorblue',.107)
    m.group('Gallery %g %g'%(x,y))
    cage(m,x,y-3.79,.11,levels[-1])
    for h in levels:
        for s in SIDES:m.box(x+.28*s,y-3.695,h-.18,.074,.323,.126,'gun')

def build(m,*,upgrade=None):
    ranks=upgrade.RANKS if upgrade else [(-48,6.9),(-36,11.9),(-21,17.9),(-8,23.9)]
    for row,(v,h) in enumerate(ranks):
        for u in [-11.35,0,11.35]:
            tank(m,u,v,h,bridged=bool(upgrade),last=row==len(ranks)-1)
            m.group('Tank draw-offs %d'%row)
            for s in SIDES:draw_off(m,u,v,s,row==0)
    services(m)
    station_finish(m)
    before_loops=set(m.parts)
    for s in SIDES:
        for y,z in [(5,31 if s<0 else 35),(18,42 if s<0 else 47)]:
            if upgrade:z+=4 if y==5 else 7
            train(m,s*7.56,y,z)
            if upgrade:upgrade.jackets(m,s*7.56,y,z)
        x=s*14.89
        m.group('Flash vessel '+str(s))
        flash_separator(m,x,s)
    m.group('Loop services')
    rack(m,0,1.275,22.6,8.41,8)
    rack(m,25.9,-13.55,13.55,6.27,6,True)
    for s in SIDES:
        # Branch from the inboard perimeter line and rise to the outer leg.
        x=s*15.97
        m.roundpipe([(s*17.226,2.11,4.146),(x,2.11,4.146),(x,2.11,8.93),(x,5,8.93),(s*11.97,5,8.93)],.15,'stainless',.47)
        union(m,(x,2.11,5.16),(0,0,1))
        m.box(x,3.79,.11,.388,.412,.257,'concrete')
        m.box(x,3.79,.367,.161,.161,8.422,'graphite')
        for v in [5,18]:
            m.rod((s*1.337,v,8.458),(s*3.17,v,8.458),.123,'stainless',20)
            union(m,(s*2.74,v,8.458),(1,0,0),.123)
    if upgrade:
        upgrade.finishing(m,before_loops)
        return
    packaging_hall(m)
    cooling(m,11.25,34.62,3,2)
    for v in [45.38,53.24]:
        silo(m,11.21,v,3.12,14.1,'inox','steel')
    m.front=(.268,-1,.473)
    m.detail=((.51,-1,.321),(1,9.27,18),51)


def flash_separator(m,x,s):
    y=10.15
    frame(m,x-1.59,x+1.59,y-1.64,y+1.64,[6,12,18],back=False)
    m.cyl(x,y,13.637,.26,4.57,'stainless',36,1.36)
    m.cyl(x,y,18.2,1.36,6.31,'stainless',44)
    m.oval(x,y,24.51,1.36,1.36,.837,'shell',36)
    for h in [18.31,24.39]:collar(m,x,y,h,1.39,'enamel',.219,24)
    for j in range(1,5):m.cyl(x,y,18.53+1.22*j,1.374,.033,'galv',44)
    for q in SIDES:
        m.box(x+q*1.491,y,17.975,.324,.88,.253,'steel')
        m.box(x,y+q*1.507,17.975,.88,.336,.253,'steel')
        for t in SIDES:
            m.cyl(x+t*.265,y+q*1.532,18.2,.053,.117,'brass',6)
            m.cyl(x+q*1.532,y+t*.265,18.2,.053,.117,'brass',6)
    deck(m,x-1.497,x+1.497,8.13,9.55,12,'lr')
    for q in SIDES:
        u=x+q*1.368
        m.beam((x+q*1.59,8.51,10.56),(u,9.467,11.926),.148,.124,'gun')
        m.beam((x+q*1.59,8.51,10.56),(u,8.17,11.926),.148,.124,'gun')
        for v in [8.13,9.55]:rail(m,(x+q*.464,v,12),(x+q*1.494,v,12))
    cage(m,x,8.008,.11,12)
    for h in [2.37,5.9,8.49,11.86]:
        m.box(x,8.51,h,3.21,.11,.122,'steel')
        for t in SIDES:m.box(x+t*.299,8.262,h,.09,.566,.082,'gun')
    union(m,(x,y,25.561),(0,0,1),.262,10)
    m.roundpipe([(x,y,24.73),(x,y,26.53),(s*11.68,y,26.53),(s*11.68,y,24.86),(s*11.68,5,24.86)],.262,'steel',.716)
    union(m,(s*13.47,y,26.53),(1,0,0),.262,10)
    # Stay outside the second set of loop galleries until past the ladder.
    m.roundpipe([(x,y,13.84),(x,y,6.316),(x,21.94,6.316),(s*12.84,21.94,6.316),(s*12.84,24.945,6.316)],.158,'viridian',.57)
    m.rod((s*12.581,24.945,6.316),(s*13.087,24.945,6.316),.191,'enamel',24)
    for v in [11.79,16.99,21.364]:
        m.box(x,v,.114,.452,.458,.302,'concrete')
        m.box(x,v,.411,.152,.194,5.734,'graphite')
        m.box(x,v,6.094,.423,.24,.073,'steel')
        m.ring(x,v,6.316,.177,.028,'steel','Y')
    for h in [12.56,13.49]:union(m,(x,y,h),(0,0,1),.168)
    wheel(m,x,y,13.016,.216)
    m.roundpipe([(x,y,13.75),(x,y-.66,13.75),(x,y-.66,14.062)],.046,'brass')
    dial(m,x,y-.66,14.12,.145)
