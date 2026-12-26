"""Production hall finishes. All local coordinates in metres."""
from works import *
from envelope import open_wall, roof_materials, mill_skin
from water import sheet, flat

def details(m,work,side,extra=()):
    m.views=[('roof',(.42,-1,1.37),()),('windows',(1,-.51,.276),()),('workshop',(.093,-1,.206),()),*extra]
    m.detail_views={'windows':side,'workshop':work}

def fan(m,x,y,z,r):
    m.cyl(x,y,z,r,.046,'black',36)
    for j in range(9):
        a=j*tau/9
        m.rot(x+.53*r*cos(a),y+.53*r*sin(a),z+.071,.76*r,.24*r,.029,'steel',(.29,0,a+.32))
    m.cyl(x,y,z+.045,.184*r,.093,'galv')
    for j in range(2,9):m.ring(x,y,z+.146,r*j/8,.012,'iron')
    for j in range(4):
        a=j*pi/4
        m.rod((x-r*cos(a),y-r*sin(a),z+.16),(x+r*cos(a),y+r*sin(a),z+.16),.013,'gun')

def pitched_skin(m,x,y,z,w,d,rise,tiles,lights=False):
    roof_materials(tiles)
    m.group('Roof courses')
    s=atan2(rise,d/2)
    for a in (-1,1):
        def piece(t,u,v,l,b,h,k,tilt=0):
            m.rot(x+u,y+a*(t*cos(s)+v*sin(s)),z+rise-t*sin(s)+v*cos(s),
                  b,l,h,k,(-a*(s-tilt),0,0))
        mill_skin(m,piece,hypot(d/2,rise),w,tiles,lights and a==-1)
    drain(m,x,y-d/2-.022,z-.043,w)
    drain(m,x,y+d/2+.022,z-.043,w)

def gutters(m,x,y,z,d):
    m.box(x,y,z-.095,.19,d,.055,'gun')
    for a in (-1,1):m.box(x+a*.083,y,z-.066,.031,d,.147,'galv')
    for i in range(8):m.box(x,y+d*(i-3.5)/8,z-.129,.29,.049,.06,'gun')
    m.roundpipe([(x,y+d*.46,z-.056),(x,y+d*.46,.428),(x,y+d*.46+.189,.18)],.077,'steel')
    for h in (.45,2.15,z-.5):m.cyl(x,y+d*.46,h,.094,.064,'gun')

def service_roof(m):
    B=m.box
    if m.g==3:
        roof_materials(False,True)
        # The upper floor slab now spans the service depot and garages.
        return
    old=m.g==1
    x=-.154 if old else -1.616
    z=5.288 if old else 5.212
    w=3.89 if old else 9.506
    h=1.366 if old else 1.028
    for i in (range(-1,2) if old else [0]):
        ridge=x+w*i
        for a in [-1,1]:
            m.group('Seamed steel')
            if old and a==1:
                m.group('Northlights')
                glass=material('clear:1.04')
                bsdf=glass.node_tree.nodes.get('Principled BSDF')
                bsdf.inputs['Emission Color'].default_value=(.28,.76,1,1)
                bsdf.inputs['Emission Strength'].default_value=5.183
                angle=atan2(h,w/2)
                L=hypot(h,w/2)
                for j in range(14):
                    y=.27+(j-6.5)*.593
                    m.rot(ridge+w/4,y,z+h*.5,L,.588,.022,'clear:1.04',(0,angle,0))
                    for edge in (-1,1):
                        m.rot(ridge+w/4,y+edge*.2965,z+h*.5+.02,L,.047,.097,'steel',(0,angle,0))
                for s in (0,.5,1):B(ridge+w/2*s,.27,z+h*(1-s),.088,8.344,.082,'gun')
            else:sheet(m,ridge,.27,w/2,8.312,z+h,2*h/w,a)
            m.group('End walls')
            for y in (-3.641,4.151):
                if old:
                    for j in range(10):
                        l=w*.5*(1-(j+.45)/10)
                        wall(m,ridge+a*l/2,y,z+j*h/10,l,h/10,'brick')
                else:
                    for j in range(28):
                        u=(j+.5)/28
                        B(ridge+a*u*w*.5,y,z-.062,w/56-.004,.177,h*(1-u)+.105,m.vary('blue'))
                m.beam((ridge,y-.138,z+h),(ridge+a*w/2,y-.138,z),.13,.17,'steel')
            if a==1 or i==(-1 if old else 0):gutters(m,ridge+a*w/2,.27,z,8.29)
    if old:
        sheet(m,5.681,.27,.655,8.312,z,.097,1)
        vent(m,5.992,2.897,z-.093,.286)
    else:
        for y in (-1.137,2.123):
            vent(m,-1.616,y,z+h-.11,.377)
    drain(m,0 if old else x,-3.811,z-.085,12.621 if old else w)
