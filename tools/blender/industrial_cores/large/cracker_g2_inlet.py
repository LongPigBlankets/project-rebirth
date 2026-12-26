"""Paired open compressor houses and two-stage gas purification."""
from firing import *
from polymer_finish import union, wheel
from cracker_compression import compressor


def cooler(m,x):
    m.group('Air cooler bridge %g'%x)
    y=-52.13
    a,b=x-7.68,x+7.68
    f,d=y-5.76,y+5.76
    for u in (a,b):
        for v in (f,y,d):
            m.box(u,v,.106,.644,.646,.516,'concrete',.031)
            m.box(u,v,.619,.57,.55,.106,'gun')
            m.box(u,v,.723,.307,.367,8.86,'relay')
            for s in SIDES:
                m.box(u+s*.159,v,.722,.063,.441,8.88,'steel')
                if f<=v+2*s<=d:m.beam((u,v,6.18),(u,v+s*2.56,9.13),.211,.226,'steel')
            m.beam((u,v,5.97),(u+(2.484 if u==a else -2.484),v,8.29),.198,.219,'gun')
        m.box(u,y,8.993,.288,11.88,.602,'gun')
    for v in (f,y,d):
        for h in (7.91,9.233):m.box(x,v,h,15.657,.236,.204,'gun')
        for j in range(10):
            u=a+j*1.536
            m.beam((u,v,8.027 if j%2 else 9.361),(u+1.536,v,9.361 if j%2 else 8.027),.117,.137,'steel')
    for j in range(5):m.box(a+j*3.84,y,9.278,.201,11.612,.372,'relay')
    for j in range(18):
        v=y+(j-8.5)*.622
        m.rod((a+.31,v,9.645),(b-.31,v,9.645),.114,'steel')
    for u in (a+.31,b-.31):
        m.rod((u,f+.191,9.645),(u,d-.191,9.645),.191,'inox',20)
    m.lamp(x,y-3.24,9.219,373,'cool')
    for j in range(4):
        for i in range(3):fan(m,a+1.92+j*3.84,f+1.92+i*3.84,10.38)
    m.group('Air cooler bridge %g'%x)
    deck(m,a-.111,b+.111,f-.948,f-.01,10.454,'lr')
    lx=a+.659
    rail(m,(lx+.431,f-.948,10.454),(b+.108,f-.948,10.454))
    rail(m,(a-.107,f-.948,10.454),(lx-.431,f-.948,10.454))
    for u in (a-.108,b+.108):
        rail(m,(u,f,10.454),(u,d,10.454))
        m.box(u,y,9.56,.158,11.608,.886,'steel')
    for j in range(6):
        u=a+j*3.071
        m.beam((u,f,9.15),(u,f-.931,10.355),.142,.132,'steel')
    m.box(x,d,9.561,15.73,.189,.859,'steel')
    rail(m,(a,d,10.454),(b,d,10.454))
    cage(m,lx,f-1.04,.113,10.454)
    for i in range(5):m.box(lx-.361,f-.531,1.14+i*2.092,1.1,1.074,.093,'gun')


def train(m,x):
    cooler(m,x)
    compressor(m,x,-55.22)
    m.group('Interstage drum %g'%x)
    # The compressor's discharge turns into the forward end of the cooler.
    m.roundpipe([(x-3.87,-57.94,1.26),(x-5.888,-57.94,1.26),(x-5.888,-56.52,1.26),
                 (x-5.888,-56.52,6.83),(x+4.561,-56.52,6.83),
                 (x+4.561,-56.52,8.983),(x+7.37,-56.52,8.983),(x+7.37,-56.52,9.645)],.343,'stainless',.758)
    for u in (x-4.427,x+3.23):
        union(m,(u,-56.52,6.83),(1,0,0),.343,12)
        m.box(u,-56.52,7.194,.182,.148,.798,'gun')
        m.ring(u,-56.52,6.83,.425,.052,'gun','X',24)
        m.beam((u,-56.52,7.877),(u,-57.89,7.983),.14,.111,'gun')
    drum(m,x,-49.28,2.728,1.554,11.774,'shell','X',False)
    for s in SIDES:
        u=x+s*3.93
        m.box(u,-49.28,.11,.991,2.944,.473,'concrete',.04)
        m.box(u,-49.28,.58,.749,2.46,.949,'gun',.052)
        m.ring(u,-49.28,2.728,1.595,.083,'steel','X',48)
        m.rod((x+6.68*s,-49.28,2.728),(x+7.098*s,-49.28,2.728),.483,'steel',32)
        union(m,(x+6.965*s,-49.28,2.728),(1,0,0),.409,12)
    m.roundpipe([(x-1.821,-52.93,4.856),(x-1.821,-49.28,4.856),
                 (x-1.821,-49.28,4.041)],.241,'inox',.516)
    m.roundpipe([(x-7.37,-48.449,9.645),(x-7.37,-48.449,6.616),(x-3.04,-48.449,6.616),
                 (x-3.04,-49.28,6.616),(x-3.04,-49.28,4.029)],.226,'steel',.467)
    for u in (x-3.04,x-1.821):collar(m,u,-49.28,4.421,.321,'gun')
    # Three-phase cabinets and local isolation near the exposed motor.
    for j in range(3):
        u=x+4.19+j*.773
        m.box(u,-55.612,.11,.755,1.09,.343,'concrete')
        m.box(u,-55.612,.448,.746,.917,2.413,'shell',.029)
        m.box(u,-56.093,1.936,.441,.063,.353,'iron')
        m.box(u,-56.136,2.051,.342,.034,.156,'teal')
        m.box(u+.226,-56.095,1.346,.044,.128,.297,'gun')
        for i in range(5):m.box(u,-56.091,.689+i*.091,.52,.065,.037,'steel')
    for j in range(2):
        u=x-(1 if x>0 else -1)*(1.187+j*1.156)
        m.roundpipe([(u,-49.28,4.064),(u,-49.28,5.929+j*.801),
                     (u,-39.31,5.929+j*.801),(u,-39.31,4.17)],.235,'stainless',.65)
        union(m,(u,-46.02,5.929+j*.801),(0,1,0),.235,10)


def filters(m):
    x,y=12.34,-38.81
    m.group('Gas filter rack')
    a,b=9.55,15.35
    c,d=y-5.28,y+5.28
    frame(m,a,b,c,d,[4.97,9.49],ends=(0,),back=False)
    for z in (.47,4.97):
        m.box((a+b)/2,y,z-.248,b-a+.29,10.92,.249,'gun')
        for u in (a,b):
            m.box(u,y,z-.32,.254,10.879,.357,'bluecoat')
        for v in (c,d):
            m.box(x,v,z-.326,6.164,.239,.373,'steel')
            for u in (a,b):
                m.beam((u,v,z+2.913),(u+(1.32 if u==a else -1.32),v,z+4.247),.163,.184,'steel')
        for j in (-1,0,1):
            v=y+j*3.314
            m.group('Coalescer %g %g'%(z,j))
            vessel(m,x,v,z,1.261,3.774,'stainless','bluecoat',.56,False)
            m.box(13.576,v,z+1.532,.363,.85,.825,'relay',.047)
            m.box(13.773,v,z+1.706,.047,.647,.46,'teal')
            m.rod((13.549,v,z+2.661),(13.824,v,z+2.661),.136,'gun')
            m.rod((13.814,v,z+2.661),(13.868,v,z+2.661),.179,'ivory',24)
            m.roundpipe([(x,v,z+3.66),(x,v,z+4.087),(10.006,v,z+4.087)],.139,'stainless',.235)
            m.rod((10.752,v,z+1.32),(11.451,v,z+1.32),.183,'inox',24)
            union(m,(10.945,v,z+1.32),(1,0,0),.182)
        m.group('Gas filter rack')
        m.rod((10.006,c,z+4.087),(10.006,d,z+4.087),.19,'steel',20)
        m.rod((10.752,c,z+1.32),(10.752,d,z+1.32),.193,'gun',20)
    for u,h in ((10.006,4.557),(10.752,1.79)):
        m.cyl(u,y+1.52,h,.19,4.5,'steel')
    for v in (c,d):
        rail(m,(a,v,4.97),(b,v,4.97))
    rail(m,(b,c,4.97),(b,d-.999,4.97))
    cage(m,b+.123,d-.474,.126,4.97,1)
    m.box(15.496,d-.481,4.763,.586,.857,.201,'steel')
    for z in (3.843,8.346):
        for v in (c+.491,d-.491):m.lamp(14.34,v,z+.347,114,'cool')
    m.roundpipe([(10.006,d,9.057),(10.006,-31.493,9.057),(10.006,-31.493,7.076)],.19,'steel',.398)
    m.roundpipe([(10.752,c,1.79),(10.752,-45.067,1.79),(10.752,-45.067,3.367),
                 (13.46,-45.067,3.367),(13.46,-49.28,3.367)],.19,'inox',.396)


def inlet(m):
    for x in (-8.18,8.18):train(m,x)
    filters(m)
    # The long compressor-return pipes terminate on a pair of receiver nozzles.
    for x in (-8.18,8.18):
        u=x-(1 if x>0 else -1)*1.765
        m.group('Buffer drum %g'%x)
        drum(m,u,-39.31,2.747,1.498,7.371,'inox','Y',False)
        for v in (-41.78,-36.84):
            m.box(u,v,.11,2.96,.911,.446,'concrete')
            m.box(u,v,.554,2.36,.456,1.362,'graphite')
        m.roundpipe([(u,-37.323,4.09),(u,-37.323,8.68),(u,-31.493,8.68),
                     (u,-31.493,7.076)],.212,'inox',.597)
        collar(m,u,-37.323,5.084,.317,'gun')
    m.group('Dryer beds')
    for j in (-1,0,1):
        v=-38.81+j*3.519
        vessel(m,-13.138,v,.11,1.463,11.436,'shell','bluecoat',.56,True)
        m.roundpipe([(-13.138,v,11.43),(-13.138,v,12.287),(-10.014,v,12.287)],.22,'inox',.408)
        m.rod((-12.093,v,2.187),(-10.014,v,2.187),.193,'steel',20)
        union(m,(-11.116,v,2.187),(1,0,0),.193)
    for z in (12.287,2.187):
        m.roundpipe([(-10.014,-42.329,z),(-10.014,-31.493,z),(-10.014,-31.493,7.076)],.225,'stainless',.611)
    for v in (-42.329,-35.291):
        m.box(-10.014,v,.108,.464,.472,.358,'concrete')
        m.box(-10.014,v,.464,.175,.186,1.499,'gun')
        m.box(-10.014,v,2.405,.175,.186,9.668,'gun')
        for h in (3.927,7.021,10.119):m.box(-10.963,v,h,1.891,.198,.137,'steel')
