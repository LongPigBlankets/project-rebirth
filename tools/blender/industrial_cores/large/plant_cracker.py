"""Shared feed, return and steam services for the four cracking furnaces."""
from firing import *
from polymer_finish import finish, union, station_finish, wheel
from cracker_heaters import heaters
from cracker_compression import compression
from cracker_treatment import treatment


def build(m):
    compression(m)
    compressor_returns(m)
    heaters(m)
    treatment(m)
    station_finish(m)
    m.group('Compression cross headers')
    for v in [-30.92,-28.77]:
        rack(m,v,-14.84,14.84,7.03,4,True)
    # Carry the compressor outputs between the two banks over the inner lines.
    for i,x in enumerate((-9.26,1.69,9.26)):
        m.roundpipe([(x,-31.493,7.076),(x,-31.493,8.73),(x,-28.197,8.73),
                     (x,-28.197,7.078)],.154,'stainless',.438)
        union(m,(x,-30,8.73),(0,1,0),.154)
    m.group('Interstage spine')
    rack(m,-.29,-21.9,53.16,10.03,6)
    for i,v in enumerate([10.43,26.92,42.26,56.83]):
        cross_service(m,i,v)
    for s in SIDES:
        furnace_feeds(m,s)
    m.front=(.427,-1,.771)
    m.detail=((.47,-1,.406),(.21,-11.63,11.57),43.6)


def cross_service(m,i,y):
    m.group('Separation header %d'%i)
    z=6.55+1.03*(i%2)
    rack(m,y,-14.89,14.89,z,6,True)
    for s in SIDES:
        # Bridge over the remaining parallel lines before dropping to each header.
        for j in range(2):
            x=-.29+s*(.955-.382*j)
            u=s*(2.71+j*.77)
            v=y+s*(.955-.382*j)
            top=11.09+.69*j+(1.38 if i==3 else 0)
            h=10.03+([-.004,.046] if s==1 else [.046,-.004])[j]
            end=z+([-.004,.046] if s==1 else [.046,-.004])[j]
            if i==3:
                # The last cross rack lies beyond the end of the spine.
                m.roundpipe([(x,51.34-j*.77,h),(x,51.34-j*.77,top),(u,51.34-j*.77,top),
                             (u,v,top),(u,v,end)],.111,'stainless',.307)
            else:
                m.roundpipe([(x,v,h),(x,v,top),(u,v,top),(u,v,end)],.111,'stainless',.307)
            union(m,(u,v,9.24),(0,0,1),.111)
            m.ring(u,v,8.73,.117,.024,'yellow','Z',16)
        for j in range(6):
            v=y+(j-2.5)*.382
            r=(.158,.108,.137,.16)[j%4]
            u=(7.32+.49*j)*s
            union(m,(u,v,z-.112+r),(1,0,0),r,6)


def furnace_feeds(m,s):
    m.group('Side distribution %d'%s)
    for i in range(4):
        u=s*(15.28+.412*i)
        h=7.06+i*.579
        v0=-28.197-.382*i
        v1=9.475+.382*i
        a=s*(12.91-.71*i)
        b=s*(13.62-.64*i)
        # Move progressively higher and farther out to clear neighbouring bends.
        path=[(a,v0,h),(u,v0,h),(u,v1,h),(b,v1,h)]
        if i:
            path.insert(0,(a,v0,7.03+(.025,-.004,.046)[i-1]))
        path.append((b,v1,6.55+(.046,-.004,.025,.048)[i]))
        m.roundpipe(path,.139,('stainless','steel','inox','lagging')[i],.325)
        for y in (-26.31,-15.54,1.87,7.01):
            union(m,(u,y+.433*i,h),(0,1,0),.139)
        for y in (-17.,0.):
            v=y-4.61+i*.78
            m.rod((u,v,h),(s*14.82,v,h),.139,'stainless',20)
            union(m,(s*15.084,v,h),(1,0,0),.139)
    for y in (-27.13,-21.97,-17.77,-12.66,-7.15,-1.77,3.57,8.48):
        x=s*16.91
        m.box(x,y,.109,.622,.63,.358,'concrete')
        m.box(x,y,.464,.47,.483,.105,'gun')
        m.box(x,y,.563,.184,.193,8.34,'graphite')
        for q in SIDES:
            m.box(x,y+q*.091,.57,.232,.039,8.326,'steel')
        m.beam((x,y,5.29),(s*15.37,y,6.68),.147,.132,'graphite')
        for i in range(4):
            h=7.06+i*.579
            u=s*(15.28+.412*i)
            m.box((x+u)/2,y,h-.296,abs(x-u)+.31,.167,.157,'gun')
            m.ring(u,y,h,.156,.022,'steel','Y',20)



def compressor_returns(m):
    """Paired recycle lines alongside the drums, with a clear aisle underneath."""
    for s in SIDES:
        m.group('Recycle and isolation %d'%s)
        x=s*5.06
        for y in [-43.13,-38.32,-33.38]:
            for q in SIDES:
                u=x+.786*q
                m.box(u,y,.109,.534,.501,.33,'concrete',.034)
                m.box(u,y,.439,.376,.351,.089,'gun')
                m.box(u,y,.528,.174,.172,5.36,'graphite')
                m.beam((u,y,5.14),(x+.18*q,y,5.81),.122,.128,'steel')
            m.box(x,y,5.789,1.86,.221,.202,'gun')
        for j in range(2):
            u=x+s*(j-.5)*.632
            v=-31.493+.382*j
            h=8.229+.667*j
            m.roundpipe([(u,-44.64,4.856),(u,-44.64,6.158),(u,-32.696,6.158),
                         (u,-32.696,h),(u,v,h),(u,v,7.076-.05*j)],.167,'inox' if j==0 else 'steel',.369)
            for y in [-43.13,-38.32,-33.38]:
                m.ring(u,y,6.158,.182,.037,'gun','Y',20)
                union(m,(u,y+.358,6.158),(0,1,0),.167)
            union(m,(u,-44.64,5.464),(0,0,1),.167)
            # Bypass valve at the compressor header and visible impulse line.
            wheel(m,u,-44.64,5.449,.201)
            m.roundpipe([(u,-42.02,6.158),(u,-42.02,6.558),(u,-34.66,6.558),
                         (u,-34.66,6.158)],.041,'brass',.115)
        for y in [-43.7,-32.95]:
            m.box(x,y,.108,2.73,.079,.012,'yellow')
