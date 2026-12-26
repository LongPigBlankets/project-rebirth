from works import *
from envelope import open_wall, glazing, flat_seams, roof_materials

def prop(m,x,y,z,name,r):
    m.group(name,(x,y,z));n=2 if m.g==1 else 3
    for j in range(n):
        a=.438+j*tau/n;u=cos(a);v=sin(a)
        m.rod((x,y,z),(x+r*u,y,z+r*v),.102,'board' if n==2 else 'gun',10,.059)
        m.rod((x+.94*r*u,y,z+.94*r*v),(x+r*u,y,z+r*v),.064,'yellow',10,.059)
    m.rod((x,y+.093,z),(x,y-.337,z),.226,'gun' if n==2 else 'silver',24,.064)

def plane(m):
    old=m.g==1;B=m.box;C=m.cyl;R=m.rod
    k='cloth' if old else 'white';X=axis(m)
    m.group('Airframe')
    # Elliptical bulkheads, nose to tail, wound about +Y.
    rings=[(-6.23,.512,.516,1.875),(-5.681,.563,.586,1.911),(-4.733,.649,.72,1.986),(-3.294,.671,.797,2.017),(-1.865,.632,.72,2.017),(.316,.42,.525,2.046),(2.738,.228,.302,2.04),(3.729,.126,.113,2.14)]
    m.m.solid([[(X+w*cos(i*tau/24),y,z-h*sin(i*tau/24)) for i in range(24)] for y,w,h,z in rings],k)
    cockpit(m,X,k)
    for a in [-1,1]:
        for dy in [.127,.861,1.544]:
            m.beam((X+a*.584,-5.073+dy,2.426),(X+a*.428,-4.826+dy,3),.058,.062,k)
        R((X+a*.581,-5.249,2.371),(X+a*.612,-3.118,2.391),.038,'navy')
        m.beam((X+a*.542,-2.968,1.884),(X+a*1.369,-3.796,.486),.077,.112,'steel')
        m.beam((X+a*.423,-4.894,1.912),(X+a*1.369,-3.796,.486),.069,.106,'steel')
        m.ring(X+a*1.369,-3.796,.49,.279,.107,'black','X')
        R((X+a*1.199,-3.796,.483),(X+a*1.537,-3.796,.483),.189,'gun')
        B(X+a*1.369,-4.141,.115,.36,.265,.167,'yellow')
        m.beam((X+a*.587,-2.673,1.939),(X+a*.138,3.527,2.135),.067,.072,'blue')
        for i in range(3):
            m.oval(X+a*(.612-.068*i),-2.289+i*.694,2.324,.036,.221,.199,'glass',14)
    B(X,2.939,2.135,4.774,1.31,.119,k,.363)
    m.rot(X,3.195,2.826,.16,1.198,1.894,k,(-.35,0,0))
    m.rot(X,3.421,3.495,.181,1.156,.221,'blue',(-.35,0,0))
    if old:
        m.beam((X,2.804,2.031),(X,2.997,.306),.161,.093,'steel')
        m.ring(X,2.984,.357,.186,.072,'rubber','X')
        R((X,-5.79,1.883),(X,-6.386,1.883),.565,'gun',24)
        for j in range(9):
            a=tau*j/9
            R((X,-6.45,1.883),(X+.515*cos(a),-6.45,1.883+.515*sin(a)),.083,'steel')
        prop(m,X,-6.602,1.883,'Wood propeller',1.31)
        W=7.56;Z=3.041
    else:
        m.oval(X,-6.184,1.877,.506,.739,.513,k)
        C(X,-5.761,.441,.067,.967,'steel')
        m.ring(X,-5.761,.367,.194,.068,'rubber','X')
        W=7.059;Z=1.83
    for a in [-1,1]:
        m.group('Wings')
        # Loft aerofoil sections to the rounded tip, with mild dihedral.
        profiles=[]
        for off,c in [(0,1.28),(.46,1.248),(.9,.925),(.975,.778),(1,.411)]:
            y=-3.294+(.14 if old else .644)*off
            profiles.append([(X+a*off*W,y+c*cos(tau*j/18),Z+(.121 if old else .393)*off+a*.144*c*sin(tau*j/18)) for j in range(18)])
        m.m.solid(profiles,k)
        m.oval(X+a*W,-3.17 if old else -2.625,Z+(.13 if old else .399),.107,.251,.066,'teal' if a==1 else 'red')
        if old:
            for j in range(1,12):
                u=j/12
                m.tube([(X+a*u*W,-3.294+.14*u+(1.307-.292*u*u)*cos(tau*i/18),Z+.121*u+.185*sin(tau*i/18)) for i in range(19)],.014,'oak',7)
            for y in [-3.947,-2.763]:R((X+.577*a,-3.328,1.51),(X+5.467*a,y,3.203),.051,'wood')
        else:
            u=X+a*2.617
            R((u,-4.875,1.946),(u,-2.546,1.946),.491,'white',28,.347)
            R((u,-4.955,1.946),(u,-4.854,1.946),.437,'gun',28)
            prop(m,u,-5.061,1.946,'Propeller '+str(a),1.373)


def axis(m):
    return 0 if m.g==1 else -1.826

def cockpit(m,x,k):
    # Faceted windscreen, centre mullion and a metal canopy surround.
    levels=[]
    for z,w,front,rear in [(2.33,.659,-5.48,-2.96),(2.46,.65,-5.42,-3.03),
                           (2.96,.523,-4.96,-3.41),(3.035,.436,-4.849,-3.58)]:
        levels.append([(x+w*a,y,z) for a,y in [(0,front),(.82,front+.11),(1,front+.41),
                        (1,rear-.21),(.71,rear),(-.71,rear),(-1,rear-.21),(-1,front+.41),(-.82,front+.11)]])
    m.m.solid(levels,'glass')
    for i in [1,2]:m.tube(levels[i]+[levels[i][0]],.028,k,8)
    for i in (0,1,2,3,6,7,8):m.rod(levels[1][i],levels[2][i],.028,k,8)
    m.box(x,-4.17,2.988,1.035,1.57,.064,k,.17)

def aircraft_detail(m):
    B=m.box;R=m.rod;X=axis(m)
    m.group('Landing gear and tie downs')
    for s in [-1,1]:
        x=X+s*1.369
        R((x,-3.796,.49),(x+s*.147,-3.796,.49),.155,'silver',20)
        R((x+s*.14,-3.796,.49),(x+s*.166,-3.796,.49),.064,'gun')
        m.beam((x,-3.796,.55),(x-s*.24,-3.8,1.54),.075,.087,'silver')
        for y in [-4.196,-3.39]:
            m.rot(x,y,.192,.414,.196,.125,'yellow',(.33 if y<-4 else -.33,0,0))
        if m.g==1:
            if s==1:continue
            for i in range(9):
                t=i*tau/9
                p=(X+.419*cos(t),-6.458,1.883+.419*sin(t))
                R(p,(p[0],-6.53,p[2]),.095,'iron',10)
            R((X,-6.364,1.883),(X,-6.53,1.883),.215,'silver',24)
        else:
            x=X+s*2.617
            for y in [-4.77,-4.54,-3.897]:
                m.ring(x,y,1.946,.469 if y<-4 else .413,.026,'steel','Y')
            for a in (-1,1):
                R((x+a*.369,-4.31,1.734),(x+a*.494,-3.88,1.664),.084,'gun')
            m.beam((X+s*.544,-5.48,2.095),(X+s*.695,-3.38,2.155),.055,.074,'blue')
            R((X+s*6.963,-3.504,2.217),(X+s*7.116,-3.456,2.218),.049,'red' if s<0 else 'teal')
    if m.g==2:
        R((X,-6.9,1.877),(X,-6.921,1.877),.113,'navy',20)
        R((X-.081,-5.761,.367),(X+.081,-5.761,.367),.131,'silver',14)

def entry(m,x,y,old):
    B=m.box
    m.group('Access door')
    k='oak' if old else 'steel'
    for s in (-1,1):B(x+s*.575,y,.107,.105,.221,2.492,k)
    B(x,y,2.497,1.246,.221,.116,k)
    B(x,y+.031,.114,1.06,.102,1.169,k)
    if old:
        for j in range(5):B(x+(j-2)*.201,y-.039,.163,.183,.048,1.072,m.vary('board'))
    glazing(m,0,x,1.367,1.047,.994,2,2,old,y)
    B(x+.394,y-.087,1.078,.191,.087,.042,'silver')
    B(x,y-.16,.106,1.35,.455,.045,'concrete')
    B(x+.918,y-.13,2.268,.26,.194,.378,'gun')
    B(x+.918,y-.238,2.322,.172,.03,.21,'lamp' if old else 'teal')

def gutter(m,x,y0,y1,z,side):
    m.group('Rainwater system')
    B=m.box
    B(x,(y0+y1)/2,z,.183,y1-y0,.046,'gun')
    for a in (-1,1):B(x+a*.092,(y0+y1)/2,z,.033,y1-y0,.136,'steel')
    for y in (y0+.21,y1-.21):
        u=x-.048*side
        m.roundpipe([(x,y,z+.01),(x,y,z-.214),(u,y,z-.344),(u,y,.338),
                     (u+side*.105,y,.213)],.063,'galv')
        for h in [.552,2.25,z-.51]:m.cyl(u,y,h,.078,.058,'iron')

def unit(m,x,y,z,w,d,h,fan=True):
    m.group('Roof plant')
    B=m.box;C=m.cyl
    louvre(m,x,y,z,w,d,h)
    for s in [-1,1]:
        B(x+s*(w/2+.009),y,z+.09,.037,d-.196,h-.146,'steel')
        B(x+s*(w/2+.029),y,z+.145,.024,d-.281,h-.258,'galv')
        B(x+s*(w/2+.054),y-.26,z+.33,.036,.058,.176,'gun')
    if not fan:return
    for a in (-1,1):
        Y=y+a*d*.228;Z=z+h+.08;r=min(d*.19,w*.37)
        C(x,Y,Z,r,.037,'black',32)
        m.ring(x,Y,Z+.064,r,.039,'steel')
        for j in range(7):
            t=j*tau/7
            m.rot(x+.42*r*cos(t),Y+.42*r*sin(t),Z+.045,.91*r,.26*r,.04,'steel',(.28,0,t))
        C(x,Y,Z+.041,.115,.067,'galv')
        for j in range(1,5):m.ring(x,Y,Z+.117,j*r*.206,.012,'gun')
        for t in [0,pi/3,-pi/3]:m.rot(x,Y,Z+.118,r*2,.018,.021,'gun',(0,0,t))

def aged_zinc():
    # Vary the coverage of oxide independently from the folded-sheet grain.
    for scale in (.83,.94,1.,1.03,1.09):
        mat=material('zincseam:'+str(scale))
        tree=mat.node_tree;nodes=tree.nodes;link=tree.links.new
        coord=next(n for n in nodes if n.type=='TEX_COORD')
        ao=next(n for n in nodes if n.type=='AMBIENT_OCCLUSION')
        vec=nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
        vec.inputs[1].default_value=(1.38,6.87,1.38)
        noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.83
        noise.inputs['Detail'].default_value=4.6;noise.inputs['Roughness'].default_value=.71
        ramp=nodes.new('ShaderNodeValToRGB')
        for e,p in zip(ramp.color_ramp.elements,(.552,.663)):e.position=p
        mix=nodes.new('ShaderNodeMixRGB')
        mix.inputs[2].default_value=(*rgb('824727'),1)
        for a,b in ((coord.outputs['Object'],vec.inputs[0]),(vec.outputs[0],noise.inputs[0]),
                    (noise.outputs[0],ramp.inputs[0]),(ramp.outputs[0],mix.inputs[0]),
                    (ao.inputs['Color'].links[0].from_socket,mix.inputs[1]),(mix.outputs[0],ao.inputs['Color'])):link(a,b)
        for i,n in enumerate((vec,noise,ramp,mix)):n.location=(-908+225*i,835)
    # Dusty wired glass softens the skylight without hiding the truss.
    glass=material('clear:1.02')
    shader=glass.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb('F1E9CD'),1)
    shader.inputs['Emission Color'].default_value=(*rgb('FFE5B9'),1)
    shader.inputs['Emission Strength'].default_value=1.32
    next(n for n in glass.node_tree.nodes if n.type=='MIX_SHADER').inputs[0].default_value=.255

def vault(m):
    aged_zinc()
    B=m.box;R=m.rod
    def pt(t,y,r=0):
        return ((9.36+r)*cos(t),y,5.48+(3.796+r)*sin(t))
    # Real holes for the two runs of rooflights. The sheets turn over
    # every corrugation crest, with laps running down to the eaves.
    start=-6.43;pitch=.216;N=68
    for i in range(36):
        a=i*pi/36;b=(i+1)*pi/36
        m.group('Galvanised barrel roof')
        for j in range(N):
            y=start+j*pitch
            if (9<=i<13 or 23<=i<27) and (9<=j<21 or 25<=j<37):
                if j%4==1:
                    m.m.solid([[pt(t,y,.018),pt(t,y+4*pitch,.018),
                                pt(t,y+4*pitch,.029),pt(t,y,.029)] for t in (a,b)],'clear:1.02')
                    for u in (y,y+4*pitch):
                        m.beam(pt(a,u,.063),pt(b,u,.063),.045,.053,'steel')
                    m.beam(pt(a,y,.063),pt(a,y+4*pitch,.063),.048,.051,'galv')
                continue
            tone='zincseam:'+str(random.Random((i//4)*131+j//6).choice([.83,.94,1.,1.03,1.09]))
            profiles=[[pt(t,y+u*pitch,h) for u,h in [(0,0),(.2,.048),(.37,.048),(.56,0),(1,0),(1,-.035),(0,-.035)]] for t in (a,b)]
            m.m.solid(profiles,tone)
        if i%4==1:
            for j in range(5):
                y=start+(j+.5)*2.932
                B(*pt(a,y,.055),.064,2.934,.042,'865340' if j==0 else 'steel')
        for j in (0,8,22,38,53,67):
            y=start+(j+.23)*pitch
            m.beam(pt(a,y,.06),pt(b,y,.06),.048,.043,'825344' if j in (0,38,67) else 'steel')
        for j in range(5):
            y=-6.321+j*3.58
            m.group('Latticed bow trusses')
            for r,d in [(-.086,.081),(-.827,.064)]:
                R(pt(a,y,r),pt(b,y,r),d,'power' if j==0 else 'iron',8)
            R(pt(a,y,-.086 if i%2 else -.827),pt(b,y,-.827 if i%2 else -.086),.048,'gun',8)
            if j==0:
                m.beam(pt(a,y-.119,-.091),pt(b,y-.119,-.091),.113,.124,'power')
                if i%2==0:
                    R(pt(a,y,-.09),pt(a,y,-.828),.043,'steel',8)
                    x,_,z=pt(a,y,-.791)
                    B(x,y-.099,z-.101,.232,.061,.222,'power',.031)
                    for dx in (-.057,.057):R((x+dx,y-.13,z),(x+dx,y-.169,z),.025,'galv',8)
    for s in (-1,1):
        x=s*9.175
        m.group('Side aprons')
        wall(m,x,.85,.28,14.47,1.34,'brick',True,False)
        B(x,.85,.107,.278,14.47,.184,'concrete')
        open_wall(m,s,x,-6.385,8.085,1.62,5.478,'zincfold',
                  [(-4.54+3.54*j,2.422,2.812,2.102,5,3) for j in range(4)])
        for j in range(5):
            y=-6.29+j*3.571
            B(x-s*.12,y,.104,.289,.239,5.482,'gun')
            wall(m,x,y,.105,.518,1.64,'brick',True,False)
            B(x,y,.104,.516,.489,.275,'concrete')
        gutter(m,9.45*s,-6.441,8.211,5.316,s)
    m.group('Rear gable')
    wall(m,0,8.078,.104,18.39,5.374,'zincfold',False,False)
    for j in range(84):
        x=-9.176+.221*j
        B(x,8.077,5.377,.222,.196,3.88*sqrt(1-(x/9.34)**2),'steel')

def service_shop(m):
    B=m.box
    m.group('Brick service shop')
    x=10.548
    wall(m,9.637,-6.038,.109,.568,3.799,'brick',False,False)
    wall(m,11.47,-6.038,.109,.582,3.799,'brick',False,False)
    wall(m,x,-6.038,2.61,1.262,1.295,'brick',False,False)
    wall(m,x,7.943,.105,2.54,3.796,'brick',False,False)
    open_wall(m,1,11.717,-6.026,7.951,.108,3.93,'brick',
              [(-3.766+i*4.476,1.384,3.684,1.794,6,3) for i in range(3)])
    entry(m,x,-6.038,True)
    m.group('Corrugated lean-to')
    m.rot(x,.904,4.348,2.806,14.384,.137,'zincfold',(0,.312,0))
    for i in range(73):
        m.rot(x,-6.24+i*.198,4.437,2.846,.059,.048,'zincpanel',(0,.312,0))
    for y in [-6.038,7.945]:
        for i in range(16):
            B(9.35+i*.157,y,3.862,.161,.167,.887-.049*i,'zincseam')
        m.rot(x,y-.128,4.286,2.83,.11,.17,'old',(0,.312,0))
    for y in (-3.78,.7,5.186):
        bench(m,x-.13,y,.11,1.41,3.5,.874,'wood')
        for j in range(3):crate(m,x-.3,y+j-1,.984,.745,.754,.43)
        m.lamp(x,y,3.57,142)
    gutter(m,11.866,-6.242,7.999,3.809,1)
    m.group('Rooftop compressor stand')
    for u in (2.85,4.86):
        for v in (4.33,6.765):B(u,v,8.58,.127,.123,.604,'gun')
    B(3.87,5.531,9.119,2.54,2.88,.107,'gun')
    unit(m,3.84,5.44,9.227,2.022,2.329,.658,False)
    for x in [2.644,5.097]:
        for y in [4.172,6.918]:B(x,y,9.226,.067,.067,.672,'power')
        for h in [9.596,9.866]:B(x,5.545,h,.068,2.82,.06,'power')
    m.roundpipe([(2.88,5.658,9.418),(2.225,5.658,9.418),(2.225,5.658,9.051)],.091)
    flue(m,-3.886,5.987,8.771,.204,.864)

def doors(m):
    old=m.g==1;B=m.box;X=axis(m)
    n=5 if old else 4
    opening=17.7 if old else 18.45
    h=5.085 if old else 6.148
    front=-6.397
    m.group('Threshold and tracks')
    for j in (-1,1):
        B(X,front+.127*j,.108,opening,.051,.019,'steel')
        B(X,front+.105*j,h+.164,opening,.093,.102,'iron')
    for s in [-1,1]:
        for j in range(n):
            x=X+s*(opening/2-.113-j*.172)
            k='zincfold' if old else 'zincpanel'
            w=opening/(2*n)
            y=front+.59
            m.group(f'Folded door {s} {j}')
            B(x,y,.164,.107,w,h,k)
            for a in (-1,1):
                B(x,y+a*(w/2-.037),.17,.155,.077,h,'gun' if old else 'navy')
                for i in range(4):
                    B(x,y+a*w/2,.37+i*(h-.54)/3,.122,.093,.178,'steel')
            for i in range(4):B(x,y,.251+i*(h-.19)/3,.119,w-.042,.064,'steel')
            if not old:
                for i in range(4):
                    m.rot(x,y-w/2-.056,.283+i*.169,.141,.02,.089,'yellow',(0,-.46,0))

def stores(m):
    B=m.box;C=m.cyl;R=m.rod;X=axis(m);old=m.g==1
    m.group('Parts stores')
    for s in (-1,1):
        x=X+s*(8.395 if old else 8.724)
        for j in range(5):
            y=-4.329+2.373*j
            for a in [-1,1]:
                B(x+a*.557,y+1.153,.105,.078,.094,4.411,'gun')
                if j==0:B(x+a*.557,y-1.145,.105,.078,.094,4.411,'gun')
            for i,z in enumerate((.287,1.274,2.345,3.412)):
                B(x,y,z,1.183,2.294,.083,'old' if old else 'steel')
                B(x-s*.596,y,z-.029,.071,2.35,.116,'gun')
                if i==2 and j%2==0:
                    for off in [-.53,.53]:
                        m.ring(x-s*.236,y+off,z+.531,.331,.126,'rubber','X',22)
                        R((x,y+off,z+.531),(x-s*.344,y+off,z+.531),.19,'steel',16)
                elif (j+i)%3==0:
                    for n in range(4):
                        C(x-s*.153,y-.836+.548*n,z+.086,.218,.628,'yellow' if n%3 else 'old')
                        C(x-s*.153,y-.836+.548*n,z+.701,.229,.058,'steel')
                elif old:
                    for off in [-.532,.532]:
                        crate(m,x,y+off,z+.087,.941,.974,m.rand.uniform(.491,.832))
                else:
                    for n in range(3):
                        B(x,y-.701+.701*n,z+.085,1.07,.646,.54,'blue' if (i+j)%2 else 'slate',.041)
                        B(x-s*.538,y-.701+.701*n,z+.376,.028,.244,.111,'liner')
    m.group('Rear service benches')
    for i in range(5):
        x=X+(i-2)*2.982
        cabinet(m,x,6.83,.11,1.154,'green' if old else 'slate')
        for z in (1.679,2.835,3.983):
            B(x,6.99,z,2.912,1.175,.099,'oak' if old else 'galv')
            if old:
                if (i==0 or i==3) and z<3:
                    for dx in (-.86,0,.86):
                        m.ring(x+dx,6.704,z+.51,.292,.123,'rubber','Y',18)
                        R((x+dx,6.663,z+.51),(x+dx,6.582,z+.51),.127,'steel')
                elif i==2 or (i==4 and z<3):
                    for n in range(7):
                        C(x-1.21+.4*n,6.758,z+.106,.156,m.rand.uniform(.31,.683),m.rand.choice(['yellow','old','gun','oak']))
                else:
                    for j in range(3):crate(m,x+(j-1)*.891,6.935,z+.105,.811,.874,m.rand.uniform(.47,.865))
            else:
                B(x,7.045,z+.105,2.72,.927,.957,'zincpanel',.036)
                for j in (-1,1):
                    B(x+j*.063,6.551,z+.491,.046,.073,.204,'black')
                    B(x+j*.621,6.553,z+.763,.15,.069,.078,'teal')
        feet(m,x,6.981,.106,2.873,1.145,4.141)
        if not old:panel(m,x,6.34,2.88,.962,.638)
    # A suspended runway takes the trolley through the centre bay.
    m.group('Chain block rail')
    Z=6.72 if old else 6.62
    B(X,.31,Z,.177,12.68,.253,'iron')
    for y in [-5.8,-2.435,1.05,4.978]:
        B(X,y,Z+.254,.103,.112,1.625 if old else .261,'gun')
    m.group('Travelling hook',(X,1.27,Z))
    B(X,1.27,Z-.27,.436,.71,.353,'yellow')
    R((X,1.27,Z-.243),(X,1.27,Z-1.26),.031,'gun')
    m.ring(X,1.27,Z-1.329,.113,.037,'iron','Y')
    if not old:
        m.group('Maintenance strips')
        for x in (X-7.546,X+7.546):
            for y in (-3.655,.12,3.972):
                for dy in (-.957,.957):C(x,y+dy,4.965,.024,2.113,'gun',8)
                B(x,y,4.91,.281,2.362,.109,'gun')
                B(x,y,4.864,.226,2.278,.082,'cool')
        for i in range(5):
            x=X+(i-2)*2.982
            B(x,6.321,2.65,2.244,.112,.06,'lamp')
    m.group('Tool trolley')
    x=5.462 if old else 3.981
    for a in (-1,1):
        for b in (-1,1):m.ring(x+a*.56,-5.722+b*.261,.209,.074,.032,'black','X',12)
    cabinet(m,x,-5.722,.305,1.039,'red' if old else 'blue')
    for j in range(3):
        C(x+.335+j*.125,-5.726,1.62,.044,.224-.045*j,'silver',12)
    R((x-.44,-5.936,1.641),(x-.072,-5.72,1.641),.038,'gun')
    for y in [-5.093,3.872]:
        for off in [-5.449,0,5.449]:
            x=X+off
            z=5.656 if old else 5.31
            m.group('Worklight suspension')
            top=5.43+3.798*sqrt(1-(off/9.36)**2) if old else 6.994
            C(x,y,z+.204,.026,top-z-.198,'gun')
            m.group('Inspection lamp' if off==0 and y<0 else 'High bay lighting',(x,y,z) if off==0 and y<0 else None)
            m.lamp(x,y,z,461 if old else 715,'lamp')
            if not old:
                m.oval(x,y,z-.049,.284,.284,.131,'lamp',16)
                B(x,y+.032,z+.215,.29,.29,.11,'steel')
            C(x,y,z+.075,.464,.178,'gun',24,.166)
            C(x,y,z+.024,.386,.061,'lamp' if old else 'cool')

def build(m):
    # Model about the aircraft first. Shift every child pivot and light
    # when centring the full land reservation on the placement origin.
    pad(m,23.85,20)
    m.group('Concrete joints')
    for i in range(9):m.box((i-4)*2.385,-8.215,.103,.024,3.566,.004,'737374')
    for j in range(2):m.box(0,-7.31-1.739*j,.103,23.814,.019,.004,'737374')
    if m.g==1:
        vault(m)
        service_shop(m)
    else:
        modern(m)
        lab(m)
        workstand(m)
    stores(m)
    doors(m)
    plane(m)
    aircraft_detail(m)
    m.place(0,10)
    m.window_bays=[(a if s else a+10,s,u+10 if s else u,z,w,h,nx,nz)
                   for a,s,u,z,w,h,nx,nz in m.window_bays]
    w,d=m.f['airstrip']
    m.group('Apron link')
    m.m.solid([[(x,y,z) for x,y in ((-14,-2),(14,-2),(11.925,0),(-11.925,0))] for z in (0,.103)],'concrete')
    m.group('Unmarked asphalt strip')
    m.box(0,-m.d/2+d/2,0,w,d,.103,'505258')
    m.views=[('workshop',(.126,-1,.181),()),('windows',(.746 if m.g==1 else .366,-1,.257),()),
             ('roof',(.476,-1,1.28),()),('strip',(.311,-1,1.55),())]

def modern(m):
    B=m.box;C=m.cyl;X=axis(m)
    roof_materials(False,True)
    m.group('Insulated wall panels')
    wall(m,X,8.035,.112,19.312,7.03,'cream',False,False)
    for s in (-1,1):
        x=X+s*9.566
        B(x,.851,.104,.329,14.657,.524,'concrete')
        wall(m,x,.851,.628,14.657,6.535,'cream',True,False)
        for j in range(5):
            y=-6.302+j*3.521
            B(x-s*.14,y,.108,.313,.233,6.998,'steel')
            B(x+s*.099,y,.623,.046,.144,6.533,'galv')
            B(x+s*.127,y,6.799,.149,.231,.097,'silver')
        B(X+s*9.406,-6.383,.107,.544,.493,6.242,'zincpanel')
        B(X+s*9.406,-6.383,.105,.575,.517,.789,'concrete')
        u=X+s*7.706
        B(u,-6.69,6.447,.516,.219,.369,'gun',.053)
        C(u,-6.862,6.51,.111,.257,'teal',16)
        for j in range(3):B(X+s*(8.61+.18*j),-6.652,6.373,.163,.262,.609,'steel')
    B(X,-6.368,6.303,19.598,.468,.938,'cream')
    for i in range(26):B(X+(i-12.5)*.752,-6.61,6.317,.018,.021,.903,'galv')
    for y in [-5.933,-2.102,1.754,5.545]:
        B(X,y,6.762,18.89,.11,.293,'gun')
        B(X,y,6.754,18.899,.289,.055,'steel')
    m.group('Seamed membrane and parapet')
    B(X,.861,7.042,19.531,14.979,.175,'slate')
    # Broad welded membrane bays and flush cover strips.
    for i in range(6):
        for j in range(4):
            x=X+(i-2.5)*3.246;y=.861+(j-1.5)*3.7335
            B(x,y,7.218,3.234,3.721,.029,m.rand.choice(('414042','4C4847','454548')))
            B(x,y-1.861,7.24,3.245,.03,.009,'5E6268')
            B(x-1.622,y,7.24,.03,3.733,.009,'5E6268')
    for s in (-1,1):
        B(X+9.72*s,.861,7.172,.194,15.097,.296,'navy')
        B(X,.861+7.481*s,7.171,19.637,.175,.298,'navy')
        for y in (-4.831,6.411):
            u=X+s*8.224
            B(u,y,7.249,.632,.619,.058,'gun')
            C(u,y,7.284,.174,.229,'galv')
            C(u,y,7.507,.226,.054,'silver')
    m.group('Service deck')
    B(2.651,5.178,7.256,7.813,4.291,.144,'gun')
    for x in [-.274,1.743]:
        unit(m,x,5.215,7.395,1.899,3.251,1.326)
    for x in [3.405,4.763,5.908]:
        unit(m,x,5.551,7.395,.991,1.796,1.035,False)
        m.roundpipe([(x,4.748,7.758),(x,4.243,7.758),(x,4.243,7.378)],.046,'copper')
    for dx in (0,.286):
        m.roundpipe([(-.36+dx,3.619,7.788),(-.36+dx,2.842-dx,7.788),
                     (3.392,2.842-dx,7.788),(3.392,4.702,7.788)],.093,'silver')
    rail(m,(6.469,3.178,7.392),(6.469,7.201,7.392),.884,'steel')
    rail(m,(6.469,7.201,7.392),(-1.14,7.201,7.392),.884,'steel')
    C(6.124,6.945,7.365,.087,2.107,'iron')
    C(6.124,6.945,9.472,.083,.153,'teal')
    C(6.124,6.945,9.625,.033,.31,'gun')
    for y in (-4.917,5.81):
        m.roundpipe([(7.928,y,7.2),(7.979,y,6.742),(8.375,y,6.427),(8.375,y,5.564)],.076,'galv')
    gutter(m,-11.692,-6.652,8.314,7.002,-1)

def lab(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Raised avionics room')
    x=9.809;front=-6.596
    # The door opens under the drone platform. Leave a stairwell
    # behind the platform with a full-height landing at the back.
    B(x,-4.041,2.612,3.975,5.06,.137,'concrete')
    B(x,5.342,2.612,3.975,5.334,.137,'concrete')
    B(x-.727,.582,2.612,2.466,4.186,.137,'concrete')
    rail(m,(10.241,-1.483,2.75),(10.241,2.663,2.75),.96,'steel')
    B(x,7.947,.106,3.868,.172,5.541,'cream')
    B(x,.681,5.578,4.09,14.891,.18,'slate')
    flat_seams(m,x,.681,5.758,4.063,14.886)
    B(x,-6.726,5.54,4.152,.164,.373,'navy')
    B(11.842,.669,5.544,.115,14.891,.365,'navy')
    for a in (-1,1):
        B(x+a*1.272,front,.105,1.295,.206,2.529,'zincpanel')
        B(x+a*1.796,front,2.597,.22,.224,2.944,'steel')
    entry(m,x,front,False)
    glazing(m,0,x,2.846,3.382,2.492,1,1,axis=front)
    open_wall(m,1,11.698,front,7.976,.105,5.568,'cream',
              [(-4.664+i*3.57,2.846,3.281,2.484,2,1) for i in range(4)])
    for j in range(5):
        y=-6.476+j*3.581
        B(11.794,y,.105,.169,.123,5.463,'steel')
        if j==4:continue
        B(11.683,y+1.541,.181,.227,1.41,1.26,'steel')
        for i in range(8):B(11.826,y+1.541,.27+i*.146,.067,1.255,.061,'gun')
    gutter(m,11.887,-6.757,8.128,5.419,1)
    # Flight control console at the back of the test cell, with a service
    # aisle and stairs leading up from the personnel entrance.
    m.group('Telemetry benches')
    for j in range(15):
        B(10.962,-1.391+j*.28,.104,1.238,.28,(2.749-.104)*(j+1)/15,'steel')
    for j in range(3):
        y=1.093+j*2.562
        bench(m,8.608,y,2.749,1.387,2.447,.975,'steel')
        for du in (-.614,.614):
            B(8.484,y+du,3.715,.082,.118,.499,'gun')
            B(8.543,y+du,3.996,.128,1.124,.797,'gun')
            B(8.621,y+du,4.043,.023,1.034,.691,'navy')
            for h in range(4):B(8.642,y+du-.107,4.119+h*.123,.018,.325+.114*h,.036,'teal')
    for u in (8.649,9.813,10.979):
        rack(m,u,-2.083,2.749,2.537)
        panel(m,u,-2.777,3.589,.973,.847)
        B(u,-2.939,4.016,.664,.051,.277,'navy')
        for j in range(3):B(u-.046,-2.971,4.057+j*.076,.312+.092*j,.019,.026,'teal')
    m.group('Drone plinth')
    y=-4.802
    B(x,y,2.749,3.176,3.012,.076,'gun',.121)
    for s in (-1,1):
        B(x+s*1.521,y,2.826,.064,2.885,.019,'yellow')
        B(x,y+s*1.397,2.826,3.055,.065,.019,'yellow')
    m.group('Survey quadcopter')
    for s in (-1,1):
        m.roundpipe([(x+s*.579,y-.613,2.338),(x+s*.409,y-.298,3.152),
                     (x+s*.431,y+.324,3.152),(x+s*.579,y+.629,2.338)],.061,'iron')
        R((x+s*.566,y-.808,2.35),(x+s*.566,y+.835,2.35),.071,'gun')
        for b in (-1,1):
            u=x+s*.925;v=y+b*.766
            R((x+s*.104,y,3.179),(u,v,3.337),.081,'iron')
            C(u,v,3.264,.123,.238,'gun')
            C(u,v,3.455,.123,.058,'yellow')
            m.group(f'Drone rotor {s} {b}',(u,v,3.569))
            m.rot(u,v,3.569,1.145,.098,.048,'gun',(0,0,s*b*.62))
            C(u,v,3.514,.066,.11,'steel')
            m.group('Survey quadcopter')
    B(x,y,3.031,1.091,1.228,.277,'white',.21)
    B(x,y,3.261,.847,.877,.132,'zincpanel',.144)
    m.oval(x,y-.472,2.933,.226,.244,.211,'gun')
    R((x,y-.626,2.934),(x,y-.736,2.934),.131,'glass',18)
    for name,part in m.parts.items():
        if name=='Survey quadcopter' or name.startswith('Drone rotor'):
            part.vertices=[(u,v,z+.569) for u,v,z in part.vertices]
            if name in m.pivots:m.pivots[name]=Vector(m.pivots[name])+Vector((0,0,.569))
    m.group('Electronics lighting')
    for y in (-4.682,.554,5.327):
        m.lamp(x,y,5.268,309,'cool')
        B(x,y,5.257,2.72,.211,.083,'cool')

def workstand(m):
    # Open-backed wheeled stand leading to the starboard nacelle.
    m.group('Engine access stand')
    B=m.box;R=m.rod;x=1.751;y=-4.232
    for s in (-1,1):
        u=x+s*.543
        for b in (-1,1):
            m.ring(u,y+b*.618,.229,.086,.039,'rubber','X',16)
            B(u,y+b*.618,.278,.068,.066,1.564,'yellow')
            m.beam((u,y+b*.618,.347),(u,y-b*.618,1.122),.042,.042,'yellow')
        B(u,y,1.812,.068,1.27,.074,'yellow')
        B(x,y+s*.618,.349,1.14,.088,.077,'yellow')
    B(x,y,1.059,1.16,1.322,.095,'gun')
    for i in range(4):B(x,y-.736-i*.232,.941-i*.224,.862,.256,.072,'yellow')
    for s in (-1,1):
        m.beam((x+s*.444,y-.696,.966),(x+s*.444,y-1.551,.125),.073,.061,'yellow')
