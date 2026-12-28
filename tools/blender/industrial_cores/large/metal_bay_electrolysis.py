from metal_bay_kit import *
from polymer_finish import union
ANGLE=(.319,-1,.784)
DETAIL=[('plating',(0,-23.55,2.33),(.39,-1,.53),28),('cathodes',(-3,-5,7),(.67,-1,.37),20)]
MOTION='Cathode gantry and plating rack hoist'
Y=-23.6
COLUMNS=[-10.14,-3.38,3.38,10.14]
ROWS=[-12.96+j*6.79 for j in range(5)]

def plating(m):
    y=Y
    m.group('Plating line / acid resistant tank')
    m.box(0,y,.11,21.46,7.63,.294,'concrete',.18)
    m.box(0,y,.404,20.18,6.556,.214,'iron',.08)
    for s in SIDES:
        m.box(0,y+s*3.14,.618,20,.32,2.58,'linerBlue')
        m.box(s*9.84,y,.618,.32,5.96,2.58,'linerBlue')
        m.box(0,y+s*3.14,3.198,20.12,.443,.157,'galv')
        m.box(s*9.85,y,3.198,.421,6.12,.157,'galv')
        for z in [.82,2.62]:
            m.box(0,y+s*3.34,z,20.1,.12,.154,'steel')
            m.box(s*10.04,y,z,.13,6.59,.158,'steel')
        for j in range(17):m.box((j-8)*1.22,y+s*3.36,.61,.126,.229,2.59,'steel')
        for j in range(-2,3):m.box(s*10.1,y+j*1.21,.616,.251,.14,2.576,'steel')
        # Twin anode rails insulated from the steel frame.
        for j in range(-7,8):
            u=j*1.237
            m.box(u,y+s*2.94,3.36,.27,.512,.216,'ivory')
            m.box(u,y+s*2.62,2.762,.798,.127,.62,'cathode')
            m.box(u,y+s*2.819,3.34,.135,.44,.289,'contact')
        m.box(0,y+s*2.959,3.576,19.81,.163,.143,'copper')
        m.roundpipe([(9.86,y+s*2.959,3.652),(11.31,y+s*2.959,3.652),(11.31,y+s*2.959,.2)],.112,'oxidebar')
    m.group('Plating bath / solution')
    m.box(0,y,.612,19.377,5.976,2.386,'bath')
    m.group('Plating lift / twin geared winches')
    for s in SIDES:
        stand(m,s*7.33,y+3.97,.469,7.32)
        m.beam((s*7.33,y+3.97,4.81),(s*7.33,y+.81,7.22),.288,.214,'mill')
        m.box(s*7.33,y+1.92,7.21,.55,4.94,.457,'gantry')
        m.box(s*7.33,y+1.92,7.62,.64,5.07,.112,'gantrylip')
    m.box(0,y,7.36,15.7,.668,.781,'gantry')
    for z in [7.32,8.14]:m.box(0,y,z,15.72,.863,.105,'gantrylip')
    m.rod((-6.6,y,8.59),(6.6,y,8.59),.126,'gun',24)
    drive(m,0,y,8.78,'china',2.19,.51)
    m.box(0,y,8.24,2.21,.81,.21,'gun')
    for s in SIDES:
        u=5.94*s
        m.rod((u-.56,y,8.67),(u+.56,y,8.67),.519,'steel',24)
        for v in SIDES:
            m.box(u+.511*v,y,8.25,.121,1.06,.913,'gun')
            m.cyl(u,y+v*.503,5.835,.036,2.821,'iron')
            m.beam((u,y+v*.497,5.84),(u,y,5.61),.103,.098,'gun')
    m.group('Plating lift / suspended ring rack')
    m.box(0,y,5.33,14.291,.31,.387,'gun')
    m.box(0,y-.18,5.37,14.27,.068,.183,'contact')
    for i in range(-4,5):
        u=i*1.524
        z=3.42 if abs(i)%2 else 3.83
        m.box(u,y,z+.579,.102,.128,5.37-z-.579,'oxidebar')
        m.box(u,y,5.22,.221,.455,.564,'brass',.051)
        m.ring(u,y,z,.583,.148,'contact' if i<1 else 'inox','Y',32)
        for j in range(8):
            a=j*pi/4
            m.rod((u+.521*cos(a),y-.116,z+.521*sin(a)),(u+.521*cos(a),y-.164,z+.521*sin(a)),.053,'gun',8)
    # Recirculation pumps and service platforms leave a clear sightline to the bath.
    m.group("Plating service pumps")
    for s in SIDES:
        pump(m,14.37*s,y-1.4,'blue',.95)
        m.roundpipe([(s*14.37,y-1.4,1.3),(s*14.37,y,1.3),(s*10,y,1.3)],.179,'inox')
        union(m,(s*12.67,y,1.3),(1,0,0),.179)
        m.box(s*12.29,y-1.69,.11,.83,.65,1.72,'gun')
        panel(m,s*12.29,y-2.02,.781,.768,.969)
    m.group('Plating line / access')
    deck(m,-10.71,10.71,y-4.72,y-3.419,2.23,'f')
    for i in range(-5,6):
        m.box(i*2.06,y-4.09,.11,.181,.83,2.01,'mill')
    for s in SIDES:
        for i in range(11):
            x=s*(10.84+i*.306);h=2.23-(i+1)*.184
            m.box(x,y-4.075,h-.071,.31,1.22,.071,'steel')
            m.box(x+s*.125,y-4.075,h-.072,.066,1.22,.073,'gantry')
        for t in SIDES:
            v=y-4.07+t*.57
            m.beam((s*10.71,v,2.092),(s*14.12,v,.064),.104,.142,'gun')
            rail(m,(s*10.71,v,2.22),(s*14.12,v,.19))

def build(m,advanced=False):
    plating(m)
    for x in COLUMNS:
        m.group('Copper cell bank %g'%x)
        for index,y in enumerate(ROWS):
            vat(m,x,y)
            for j in range(17):
                v=y+(j-8)*.362
                if j<16:
                    m.box(x,v+.181,2.417,2.79,.068,.336,'leadplate')
                    m.box(x,v+.181,2.749,3.015,.101,.101,'steel')
                if x==COLUMNS[1] and index==1 and 3<=j<=13:continue
                m.box(x,v,2.421,2.644,.088,.542,m.vary('cathode'))
                m.box(x,v,2.963,3.288,.122,.122,m.vary('copper'))
                for s in SIDES:m.box(x+s*1.215,v,3.083,.127,.127,.033,'contact')
            if index<4:
                for s in SIDES:m.box(x+s*1.543,y+3.392,2.867,.159,.535,.107,'cathode')
        for s in SIDES:
            u=x+s*1.543
            m.roundpipe([(u,17.53,2.917),(u,19.36,2.917),(u,19.36,5.334),(u,22.17,5.334)],.147,'copper')
            for j in range(4):m.cyl(u,19.36,3.47+j*.217,.224,.121,'ivory')
        if not advanced:rectifier(m,x,24.84)
    for u in [-6.76,0,6.76]:
        m.group('Electrode access %g'%u)
        deck(m,u-.901,u+.901,-16.26,17.01,2.22,'lr')
        for y in ROWS:
            for x in [u-.65,u+.65]:stand(m,x,y,.266,2.091)
        cage(m,u,-16.37,.11,2.22)
        cage(m,u,17.11,.11,2.22,1)
    gantry(m,ROWS[1],COLUMNS[1],8.54,True,tracks_only=advanced)
    power(m,advanced)

def finish():
    bs=material('bath').node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.182
    bs.inputs['Metallic'].default_value=.267

def check(sc):
    tank=sc.objects['Plating bath / solution']
    surface=max(v.co.z for v in tank.data.vertices)
    rack=sc.objects['Plating lift / suspended ring rack']
    depth=surface-min(v.co.z for v in rack.data.vertices)
    assert tank.location.y+tank.bound_box[0][1]<-26 and .27<depth<.35
    return dict(immersion_m=depth,bath_surface_m=surface,rows=4,cells=20)

DETAIL.append(('busbars',(9,17,4),(.58,-1,.63),19))

def power(m,advanced=False):
    # Protected copper returns and separate collection lines along the outer banks.
    for s in SIDES:
        x=s*12.57
        m.group('Current return and insulators %d'%s)
        for z in (1.96,2.26):
            v=19.14 if z<2 else 18.57
            m.box(x,.64,z,.32,34.35,.142,'copper')
            m.roundpipe([(x,17.78,z+.07),(x,v,z+.07),(x,v,4.66+z*.8),
                         (x,22.33,4.66+z*.8)],.109,'contact',.34)
        for i in range(11):
            y=-16.13+3.337*i
            m.box(x,y,.11,.64,.68,.33,'concrete',.048)
            m.cyl(x,y,.44,.141,1.36,'gun',12)
            for j in range(5):
                m.cyl(x,y,.98+.169*j,.245,.11,'ceramicWhite',16,.185)
            m.box(x,y,1.8,.51,.418,.16,'gun')
            for q in SIDES:
                m.box(x+.206*q,y,1.96,.085,.19,.541,'brassTap')
            m.box(x,y,2.43,.51,.193,.089,'ceramicWhite')
        m.group('Acid mist collection %d'%s)
        m.roundpipe([(x,-16.1,3.72),(x,17.86,3.72),(x,17.86,1.2),
                     (s*16.8,17.86,1.2),(s*16.8,17.56,4.29)],.238,'leach',.53)
        for y in ROWS:
            for v in [y-1.42,y+1.42]:
                m.roundpipe([(x,v,3.72),(s*11.83,v,3.72),(s*11.83,v,2.68)],.122,'galv',.19)
                m.box(s*11.88,v,2.64,.37,2.76,.171,'linerBlue')
            union(m,(x,y,3.72),(0,1,0),.238)
            m.box(s*12.96,y,.11,.18,.19,3.6,'gun')
            m.box(s*12.73,y,3.34,.62,.171,.15,'gun')
        vessel(m,s*16.8,17.56,.11,1.26,6.79,'leach','galv')
        m.roundpipe([(s*16.8,17.56,6.72),(s*16.8,17.56,7.91),(s*16.8,14.28,7.91),(s*16.8,14.28,1.18)],.293,'steel',.63)
        pump(m,s*16.8,14.28,'china',.83)
        m.group('Incoming control and cell isolation %d'%s)
        for u in [s*3.38,s*10.14]:
            m.box(u,19.94,.11,1.79,1.13,.17,'concrete')
            m.box(u,19.94,.28,1.69,.98,2.62,'mill',.064)
            panel(m,u,19.43,1.11,1.42,1.43)
            for i in range(4):
                m.box(u,19.434,.49+i*.099,.96,.066,.042,'gun')
            for b in SIDES:
                m.roundpipe([(u+b*.49,19.94,2.84),(u+b*.49,19.94,3.65),(u+b*1.54,19.94,3.65),(u+b*1.54,19.36,3.65)],.066,'rubber')
        u=s*12.91
        m.group('Plating DC cabinet %d'%s)
        m.box(u,-18.86,.11,2.09,1.39,.29,'concrete')
        m.box(u,-18.86,.4,1.91,1.22,2.27,'mill',.06)
        panel(m,u,-19.49,.89,1.54,1.43)
        for dx in [-.43,.43]:
            a=u+dx
            h=2.03 if dx<0 else 2.33
            m.roundpipe([(a,-18.86,2.66),(a,-18.86,3.19),(x,-17.97+dx*.34,3.19),(x,-17.97+dx*.34,h),(x,-16.48,h)],.079,'oxidebar',.18)
            for i in range(3):m.cyl(a,-18.86,2.66+.107*i,.149,.081,'ceramicWhite',16)
        # Flexible cathode shunts at the ends of the moving rack.
        m.roundpipe([(u,-19.33,2.41),(u,-20.31,3.96),(s*9.27,-20.31,4.69),
                     (s*8.34,Y,4.28),(s*7.11,Y,5.5)],.088,'rubber',.69)
        m.box(s*7.16,Y,5.33,.32,.44,.39,'contact')
        m.group('Rinse return %d'%s)
        m.roundpipe([(14.37*s,Y-1.4,1.36),(15.94*s,Y-1.4,1.36),(15.94*s,Y-1.4,3.86),
                     (8.67*s,Y-1.4,3.86),(8.67*s,Y-1.4,3.21)],.124,'inox',.31)
        for a in [s*15.94,s*12.34]:
            union(m,(a-s*.91,Y-1.4,3.86),(1,0,0),.124)
        m.box(10.43*s,Y-1.4,.404,.141,.223,3.34,'steel')
    m.group('Plating bath / surface')
    for i in [-3,-1,1,3]:
        for r in [.56,.74,.95]:
            for j in range(18):
                a=tau*j/18
                m.oval(i*1.524+r*cos(a),Y+.47*r*sin(a),2.994,.054,.037,.018,'froth',6)
    for s in SIDES:
        for j in range(-7,8):
            x=j*1.237
            m.box(x,Y+s*2.954,3.717,.211,.25,.045,'brassTap')
            m.cyl(x,Y+s*2.954,3.762,.055,.064,'steel',6)
    if advanced:return
    m.group('Cathode bridge / power festoons')
    v=ROWS[1]-2.87
    m.box(4.86,v,12.62,17.62,.15,.17,'gun')
    for u in [-3.6,0,4.2,8.6,13.37]:
        m.box(u,v,12.72,.12,.12,.38,'steel')
    for i in range(11):
        u=-3.38+1.51*i
        m.box(u,v,12.39,.25,.23,.24,'mill')
        for dy in [-.052,.052]:
            m.tube([(u+1.51*j/12,v+dy,12.49-1.69*sin(pi*j/12)) for j in range(13)],.041,'rubber',8)
    m.box(13.23,v,12.34,.41,.22,.31,'ochre')
