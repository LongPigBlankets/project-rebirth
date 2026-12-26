"""Motor works envelope. Coordinates are in metres with the service lane facing south."""
from industry import *
from envelope import open_wall, flat_seams, roof_materials, mill_skin

def walls(m):
    g=m.g;B=m.box;R=m.rod
    x=1.668;f=-4.97;b=5.784;h=6.65
    k=('','brick','blue','zincpanel')[g]
    m.group('Workshop walls')
    wall(m,x,b,.105,12.59,h-.105,k,trim=False)
    for a in (-1,1):
        X=x+a*6.21
        bays=[(y,4.489,2.687,1.548,5,3 if g==1 else 2) for y in (-3.14,.31,3.76)]
        if a>0:
            # Lower level is open to the east receiving aisle at the rear.
            open_wall(m,a,X,f,b,4.298,h,k,bays)
            open_wall(m,a,X,f,1.834,.105,4.298,k,[(yy,1.449,2.171,1.667,4,3) for yy in (-3.14,.31)] if g==1 else [])
            wall(m,X,5.614,.105,.34,4.193,k,True,trim=False)
            for Y in (1.868,5.362):
                B(X,Y,.116,.285,.162,4.225,'gun')
                B(X,Y,.11,.341,.235,.494,'concrete')
            B(X,3.617,4.058,.383,3.757,.241,'gun')
            for j in range(5):
                B(X,3.617,3.541+j*.112,.097,3.408,.108,'galv')
            B(X,3.617,3.506,.156,3.468,.054,'iron')
            for y in (1.755,5.518):
                m.cyl(X+.316,y,.113,.087,.862,'yellow')
                m.cyl(X+.316,y,.795,.089,.099,'iron')
        else:
            open_wall(m,a,X,f,b,.105,h,k,bays)
        B(X,-1.59 if a>0 else .403,.104,.296,6.774 if a>0 else 10.785,.517,'concrete')
        for y in (f,-1.406,2.059,b):
            lo=4.267 if a>0 and 2<y<3 else .107
            B(X+a*.083,y,lo,.238,.207,h-lo,'steel' if g!=1 else 'brick')
            if g==1:
                for j in range(int((h-lo)/.14)):
                    B(X+a*.199,y,lo+.14*j,.096,.301,.13,m.vary('brick'))
            else:
                B(X+a*.177,y,lo,.041,.071,h-lo,'gun' if g==2 else 'silver')
        for z in (4.232,6.306):B(X,.407,z,.315,10.801,.108,'rock' if g==1 else 'gun' if g==2 else 'blue')
        if g==1:
            for y in (-3.14,.31,3.76):
                for j in range(16):
                    dy=(j-7.5)*.18
                    m.rot(X+a*.134,y+dy,6.145+.134*(1-(dy/1.44)**2),.177,.169,.246,m.vary('brick'),(-.147*dy,0,0))
            if a>0:
                for y in (-3.14,.31):
                    for j in range(14):
                        dy=(j-6.5)*.17
                        m.rot(X+.133,y+dy,3.231+.115*(1-(dy/1.21)**2),.177,.163,.224,m.vary('brick'),(-.155*dy,0,0))
        if g==3:
            for j in range(6):B(X+a*.128,-4.416+j*1.11,.617,.041,.022,3.428,'steel')
        # Front columns, roll-up tracks, shutter hood and ceiling girder.
        X=x+a*5.596
        wall(m,X,f,.107,1.404,5.432,k,trim=False)
        B(X,f,.111,1.428,.323,.516,'rock' if g==1 else 'concrete')
        B(x+a*4.906,f,.11,.194,.419,5.624,'iron')
        B(x+a*4.822,f-.172,.11,.068,.15,5.512,'steel')
        B(x+a*6.232,f,.11,.257,.384,h-.109,'brick' if g==1 else 'steel')
        B(x+a*4.87,f,.105,.287,.474,.384,'concrete')
        for z in (.895,2.082,3.269,4.456):
            R((x+a*4.905,f-.189,z),(x+a*4.905,f-.246,z),.043,'galv',8)
        for y in (-4.612,.355,5.269):
            B(x+a*6.095,y,6.42,.188,.263,.231,'gun')
    wall(m,x,f,5.535,12.575,1.115,k,trim=False)
    B(x,f,5.393,9.867,.384,.219,'gun')
    for j in range(3):B(x,f+.05,5.089+.103*j,9.596,.08,.097,'steel')
    B(x,f+.046,5.034,9.61,.118,.071,'iron')
    if g==3:
        B(x,f-.158,5.561,12.612,.079,.266,'blue')
        B(4.56,f-.14,6.009,2.267,.094,.363,'gun')
        for i in range(11):B(3.611+i*.189,f-.193,6.043,.028,.036,.294,'steel')
    for y in (-4.59,-.141,4.83):
        B(x,y,6.305,12.332,.127,.179,'gun')
        for a in (-1,1):
            m.beam((x+a*6.002,y,5.914),(x+a*5.46,y,6.425),.097,.104,'steel')
    for n in material('clear').node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.019 if g==1 else .058
    return f,5.034

def roofline(m):
    B=m.box;R=m.rod;g=m.g;x=1.668;y=.407;w=13.19;d=11.294
    if g==1:
        monitor_roof(m,x,y,6.655,w,d,3,1.788)
        for j in range(3):
            left=x-w/2+j*w/3
            for y0 in (-3.561,1.251,4.72):
                xx=left+2.123
                R((xx,y0,5.743),(xx,y0,7.798),.032,'gun')
                B(xx,y0,5.703,.351,1.104,.098,'steel')
                B(xx,y0,5.628,.279,.993,.085,'lamp')
                m.lamp(xx,y0,5.596,212)
            ridge=left+w*.69/3
            for s in (-1,1):
                end=left if s<0 else left+w/3
                for yy in (-5.235,6.049):
                    m.beam((end,yy,6.652),(ridge,yy,8.481),.155,.154,'galv')
                    m.beam((end,yy,6.678),(ridge,yy,6.678),.149,.155,'steel')
                if s<0:
                    for q in range(23):
                        yy=-5.13+.496*q
                        m.beam((end,yy,6.741),(ridge,yy,8.525),.046,.068,'galv')
                    for q in (.31,.666):
                        X=end+(ridge-end)*q
                        B(X,.407,6.694+1.788*q,.078,11.153,.068,'iron')
            for yy in (-4.753,.471,5.59):
                m.beam((left,yy,6.648),(ridge,yy,8.384),.105,.081,'iron')
                m.beam((ridge,yy,8.384),(left+w/3,yy,6.641),.105,.081,'iron')
                B(ridge,yy,6.424,.098,.095,1.943,'iron')
        return
    if g==2:
        m.group('Pitched sheet roof')
        pitch=atan2(.984,w/2);length=hypot(w/2,.984)
        for side in (-1,1):
            def piece(t,v,b,l,d,h,k,offset=0):
                if b>.11 and k in ("clear","gun","galv","steel"):
                    b*=.64;h*=.64
                m.rot(x+side*(t*cos(pitch)+b*sin(pitch)),y+v,7.634-t*sin(pitch)+b*cos(pitch),l,d,h,k,(0,side*(pitch+offset),0))
            mill_skin(m,piece,length,d,False)
            for end in (-1,1):
                for j in range(36):
                    u=(j+.5)/36
                    B(x+side*u*6.251,y+end*5.379,6.638,.17,.161,.986-.931*u,'blue')
            X=x+side*w/2
            R((X,-5.212,6.586),(X,6.036,6.586),.094,'galv')
            m.roundpipe([(X,5.603,6.586),(X,5.603,.561),(X,5.883,.238)],.074,'steel')
        R((x,-5.213,7.728),(x,6.02,7.728),.142,'steel')
        return
    m.group('Parapet and membrane')
    roof_materials(False,cool=True)
    B(x,y,6.591,13.029,11.048,.185,'gun')
    for i in range(4):
        for j in range(4):
            B(x+(i-1.5)*3.21,y+(j-1.5)*2.705,6.776,3.199,2.694,.034,('544F4C','565350','585553')[(i+2*j)%3])
    for a in (-1,1):
        B(x+6.41*a,y,6.722,.206,11.094,.441,'cream')
        B(x,y+5.412*a,6.722,12.888,.206,.441,'cream')
        B(x+6.41*a,y,7.011,.259,11.122,.248,'blue')
        B(x,y+5.412*a,7.011,12.888,.262,.248,'blue')
        for j in range(9):B(x+6.41*a,-4.673+j*1.217,7.242,.274,.036,.027,'steel')
        for j in range(11):B(-4.49+j*1.237,y+5.412*a,7.242,.034,.269,.027,'steel')
        m.roundpipe([(x+6.081*a,5.564,6.861),(x+6.081*a,6.064,6.861),(x+6.081*a,6.064,.43),(x+6.081*a,6.313,.266)],.081,'steel')
