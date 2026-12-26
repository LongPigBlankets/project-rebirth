"""Four occupied levels and a three-bank HV yard."""
from power_services import *
from envelope import flat_seams
from refinery_utilities import rear_lights
from power_g2_trains import Z


def building(m):
    m.group('Control building / concrete frame')
    m.box(3,37,.107,18.52,12.58,.471,'concrete',.067)
    levels=[.578+4.158*i for i in range(4)]
    top=17.21
    for s in SIDES:
        u=3+9*s
        open_wall(m,s,u,31,40.68,.578,top,'porcelain',[(35.89,h+.926,8.949,2.46,10,2) for h in levels])
        m.box(u,41.846,.578,.354,2.373,17.27,'basalt')
        for j in range(11):m.box(u+.198*s,40.761+.214*j,.61,.082,.061,17.18,'steel')
        for h in levels:
            m.box(u+s*.257,41.86,h+2.268,.104,1.283,.476,'graphite')
            for k in range(4):m.box(u+s*.32,41.86,h+2.289+k*.111,.043,1.218,.049,'caststeel')
    rear_lights(m,43,-6,12,.578,top,'porcelain',[(3,h+.926,16.989,2.46,18,2) for h in levels])
    open_wall(m,0,31,-6,12,4.736,top,'porcelain',[(3,h+.926,17.176,2.46,18,2) for h in levels[1:]])
    for l,r in ((-6,2.53),(5.47,12)):
        open_wall(m,0,31,l,r,.578,4.736,'porcelain', [((l+r)*.5,1.486,r-l-.667,2.42,7 if l<0 else 6,2)])
    m.box(4,31,3.679,2.94,.271,1.057,'porcelain')
    for s in SIDES:
        u=4+.726*s
        m.box(u,31,.576,1.452,.179,3.115,'basalt')
        m.box(u,30.898,.771,1.247,.071,2.76,'lightglass')
        m.box(4+.151*s,30.8,1.641,.069,.118,.623,'silver')
        m.box(u,30.831,2.987,1.351,.055,.083,'steel')
        m.box(4+1.629*s,30.853,2.686,.138,.164,.518,'lamp')
    m.box(4,30.236,3.715,4.27,2.143,.171,'steel',.058)
    for i in range(3):m.box(4,30.67-i*.432,.108,3.718,.722,.47-i*.154,'concrete')
    for i,h in enumerate(levels):
        m.group('Control floor %d'%(i+1))
        if i:m.box(3,37,h-.167,17.92,11.97,.211,'concrete')
        for s in SIDES:
            u=3+s*9.039
            m.box(u,35.823,h+.043,.312,9.71,.157,'steel')
            m.box(3,37+s*6.047,h+.043,18.36,.27,.157,'steel')
            for j in range(9):
                for a in (.293,3.537):
                    if i==0 and s<0 and j in (4,5):continue
                    m.box(-5+j*2,37+6.146*s,h+a,1.977,.057,.622,'porcelain')
            for j in range(5):
                for a in (.293,3.537):
                    m.box(u+.108*s,31.972+j*1.934,h+a,.064,1.914,.624,'porcelain')
        for j in range(5):
            u=-3.663+3.339*j
            m.box(u,37.186,h+.109,2.667,1.159,.767,'oxidegrey')
            m.box(u,37.186,h+.871,2.927,1.386,.079,'steel')
            for t in SIDES:
                m.box(u+.669*t,37.122,h+.95,.165,.315,.543,'gun')
                m.box(u+.669*t,37.111,h+1.19,1.213,.128,.791,'navy')
                m.box(u+.669*t,37.036,h+1.256,1.113,.035,.675,'teal')
            m.box(u,36,h+3.67,2.723,.426,.069,'cool')
        for j in range(3):m.box(10.111,39+j*.953,h+.106,1.189,.877,2.35,'graphite')
    m.group('Control building / roofing and drainage')
    m.box(3,37,top,18.51,12.53,.262,'graphite')
    flat_seams(m,3,37,17.472,18.387,12.402)
    for s in SIDES:
        for h,d,k in [(17.482,.421,'porcelain'),(17.891,.095,'caststeel')]:
            m.box(3+9.127*s,37,h,.232,12.426,d,k)
            m.box(3,37+6.1*s,h,18.306,.239,d,k)
        for v in (31.201,42.713):
            x=3+s*9.421
            m.roundpipe([(x-s*.722,v,17.542),(x,v,17.542),(x,v,.714),(x+s*.417,v,.714),(x+s*.417,v,.118)],.112,'galv')
            for k in range(6):m.box(x-s*.166,v,1.163+3*k,.471,.219,.117,'graphite')
    for u in (-2.95,2,7):
        m.box(u,38.8,17.479,3.477,4.317,.23,'gun')
        m.box(u,38.8,17.689,3.264,4.137,1.524,'galv',.093)
        for v in (37.894,39.71):
            m.cyl(u,v,19.201,.842,.084,'gun',40)
            m.cyl(u,v,19.283,.788,.067,'black',40)
            for j in range(-7,8):m.box(u+j*.104,v,19.349,.033,2*sqrt(.774**2-(j*.104)**2),.034,'silver')
        for j in range(8):m.box(u,36.702,17.986+j*.133,2.68,.096,.073,'steel')
        m.roundpipe([(u,36.943,18.318),(u,34.431,18.318),(u,34.431,17.489)],.323,'inox',.477)
        m.box(u,34.431,17.476,.898,.893,.147,'gun')
    for y in (33.42,34.19):
        m.box(1.987,y,17.863,13.471,.412,.292,'steel')
        for j in range(6):m.box(-4.213+j*2.451,y,17.486,.194,.534,.403,'gun')
        for x in (-4.61,8.601):m.box(x,y,17.479,.468,.476,.652,'galv')
