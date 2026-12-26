"""Polymer-specific fabrication details, no material or geometry changes to other cores."""
from equipment import *

palette.update(shell='B5B8BA', lagging='E7DCC4', motorblue='25537C', enamel='184C3C',
               patina='427468', foot='626361', gasket='1E2529', stainless='BDC5C7')
metals.update(['shell','lagging','motorblue','enamel','patina','stainless'])

def finish():
    # Physical scale brushing in object space. Each shell course has its own tint.
    for key,mat in matcache.items():
        part=key.split(':')[0]
        if part not in ('shell','lagging','motorblue','enamel','patina','stainless'):continue
        ns=mat.node_tree.nodes
        link=mat.node_tree.links.new
        bs=ns.get('Principled BSDF')
        shiny=part in ('shell','stainless')
        bs.inputs['Metallic'].default_value=.82 if shiny else .37
        bs.inputs['Roughness'].default_value=.249 if shiny else .394
        if shiny:bs.inputs['Anisotropic'].default_value=.27
        for node in list(ns):
            if node.type=='TEX_NOISE':
                st=ns.new('ShaderNodeVectorMath')
                st.operation='MULTIPLY'
                st.location=(-910,node.location.y)
                st.inputs[1].default_value=(.34,.34,9.5) if shiny else (1.52,1.52,.4)
                link(ns.get('Texture Coordinate').outputs['Object'],st.inputs[0])
                link(st.outputs[0],node.inputs[0])
            if node.type=='VALTORGB':
                for stop,k in zip(node.color_ramp.elements,(.78,1.16) if shiny else (.68,1.17)):
                    stop.color=(*(c*k for c in mat.diffuse_color[:3]),1)
            if node.type=='BUMP':node.inputs['Strength'].default_value=.073 if shiny else .13

def union(m,p,axis,r=.15,bolts=6):
    """Two raised flange faces with gasket and visible through studs."""
    p=Vector(p)
    n=Vector(axis).normalized()
    u=n.orthogonal().normalized()
    v=n.cross(u)
    for s in SIDES:
        m.rod(p+n*.017*s,p+n*.096*s,r*1.62,'steel',24)
        m.rod(p+n*.092*s,p+n*.175*s,r*1.185,'stainless',24)
    m.rod(p-n*.018,p+n*.018,r*1.55,'gasket',24)
    for i in range(bolts):
        a=i*tau/bolts
        q=p+(u*cos(a)+v*sin(a))*r*1.386
        m.rod(q-n*.131,q+n*.131,r*.142,'brass',6)

def wheel(m,x,y,z,r=.178):
    m.rod((x,y,z),(x,y-.379,z),.049,'brass')
    m.rod((x,y-.14,z),(x,y-.27,z),.085,'gun',16)
    valve(m,x,y-.38,z,r,'red')

def anchors(m,x,y,r):
    for j in range(16):
        a=tau*j/16
        def shoe(dist,z,w,d,h,k):
            m.rot(x+dist*cos(a),y+dist*sin(a),z,w,d,h,k,(0,0,a))
        shoe(r+.087,.708,.258,.355,.108,'gun')
        for s in SIDES:
            t=a+s*.023
            m.cyl(x+(r+.159)*cos(t),y+(r+.159)*sin(t),.748,.047,.091,'stainless',6)
        shoe(r+.054,1.03,.191,.087,.577,'enamel')

def access(m,x,y,r,h,bridged=False,last=False):
    """Short radial landing and segmented caged climbs with intermediate rest decks."""
    az=atan2(-.8,.6)
    level=h+.666
    inner=r-.744
    outer=r+.122
    def pos(a,d,z):return (x+d*cos(a),y+d*sin(a),z)
    def tangent(a,d,b,z):return (x+d*cos(a)-b*sin(a),y+d*sin(a)+b*cos(a),z)
    count=72
    for j in range(count):
        a=az+tau*(j+.5)/count
        # Ribbed radial planks, supported outside the dome and clear of the top penetration.
        m.rot(*pos(a,(inner+outer)/2,level-.052),outer-inner,.996*tau*(outer+inner)/2/count,.094,'gun',(0,0,a))
        m.rot(*pos(a,(inner+outer)/2,level+.004),outer-inner,.033,.026,'galv',(0,0,a))
        if j%3==0:
            m.beam(pos(a,r-.046,h-.118),pos(a,r+.039,level-.076),.11,.12,'gun')
            m.beam(pos(a,r-.041,h-.096),pos(a,inner+.08,level-.09),.085,.094,'steel')
        if j in [0,count-1]:continue
        # Leave a one-metre opening at each end of a TL6 crosswalk.
        if bridged and ((x<1 and abs(a)<.103) or (x>-1 and abs(a-pi)<.103)):continue
        if bridged and x>-1:
            if not last and abs(a-(pi-.49))<.159:continue
            if y>-47 and abs(a-(pi+.49))<.159:continue
        for dz in [.075,.513,1.061]:
            m.rod(pos(a-pi/count,outer,level+dz),pos(a+pi/count,outer,level+dz),.066 if bridged else .054 if dz<.1 else .033,'yellow',8)
        if j%3==1 or j==count-2:m.cyl(*pos(a,outer,level-.065),.044,1.15,'yellow',10)
    # Crown path, with two low risers. Hatch centre and elbow are left clear.
    for j in range(15):
        dist=inner-.119-j*.244
        z=level+min(3,1+j//4)*.161
        m.rot(*pos(az,dist,z-.082),.247,.893,.148,'steel',(0,0,az))
        if j%3==0:
            m.rot(*pos(az,dist,z-.18),.168,.828,.281,'gun',(0,0,az))
    # On taller vessels offset flights so the upper climb starts on the landing.
    flights=ceil(level/7.75)
    for i in range(flights):
        a=az+.225*((flights-1-i)%2)
        d=r+.417
        lo=.121+(level-.121)*i/flights
        hi=.121+(level-.121)*(i+1)/flights
        rise=hi-lo
        if i:
            # One full-width bay between the two tangential ladder lines.
            direction=1 if a==az else -1
            mid=a+direction*.1125
            m.rot(*tangent(mid,r+.507,-direction*.398,lo-.061),1.01,1.20,.112,'gun',(0,0,mid))
            for s in [0,-direction]:
                m.beam(pos(mid+s*.123,r-.037,lo-1.01),pos(mid+s*.123,r+.92,lo-.081),.102,.092,'steel')
            rail(m,tangent(mid,r+.994,-direction*.99,lo),tangent(mid,r+.994,direction*.207,lo))
            rail(m,tangent(mid,r+.994,-direction*.99,lo),tangent(mid,r,-direction*.99,lo))
        else:
            for b in [-.302,.302]:
                m.rot(*tangent(a,d,b,.168),.302,.207,.123,'gun',(0,0,a))
        for b in [-.316,.316]:
            m.rod(tangent(a,d,b,lo),tangent(a,d,b,hi+1.073),.052,'enamel',10)
            for j in range(ceil(rise/2.4)):
                z=lo+.478+2.4*j
                if z<hi:m.beam(tangent(a,d,b,z),tangent(a,r-.12,b,z),.079,.095,'gun')
        steps_n=ceil(rise/.291)
        for j in range(steps_n):
            z=lo+(j+1)*rise/steps_n
            m.rod(tangent(a,d,-.317,z),tangent(a,d,.317,z),.029,'stainless',8)
        for j in range(int((rise-1.5)/.848)):
            z=lo+2.064+.848*j
            pts=[tangent(a,d+.49*sin(t*pi/12),.398*cos(t*pi/12),z) for t in range(13)]
            m.tube(pts,.026,'enamel',8)
        for t in [.253,.5,.747]:
            m.rod(tangent(a,d+.49*sin(t*pi),.398*cos(t*pi),lo+2),tangent(a,d+.49*sin(t*pi),.398*cos(t*pi),hi+.12),.019,'gun',8)
    m.rot(*pos(az,r+.246,level-.057),.47,.832,.103,'gun',(0,0,az))
    for s in SIDES:
        for dz in [.51,1.061]:
            m.rod(pos(az+s*tau/count,outer,level+dz),tangent(az,r+.417,s*.316,level+dz),.032,'yellow')

def tank(m,x,y,h,bridged=False,last=False):
    r=5.12
    m.group('Tank %+.2f %+.1f'%(x,y))
    m.cyl(x,y,.11,r+.242,.54,'concrete',64)
    courses=ceil((h-.65)/2.13)
    pitch=(h-.65)/courses
    for i in range(courses):
        z=.65+i*pitch
        m.cyl(x,y,z,r,pitch,m.rand.choice(('shell:0.96','shell','shell:1.04')),64)
        if i:m.cyl(x,y,z-.019,r+.012,.039,'galv',64)
        for j in range(10):
            a=tau*(j+.5*(i%2))/10
            m.cyl(x+(r-.014)*cos(a),y+(r-.014)*sin(a),z,.018,pitch,'steel',6)
    for z in [1.172,h-.339]:collar(m,x,y,z,r+.041,'enamel',.658,32)
    anchors(m,x,y,r)
    # Continuous dome surface and welded meridians.
    m.oval(x,y,h,r,r,r*.213,'polishedLid' if bridged else 'shell',96 if bridged else 64)
    for j in range(16):
        a=j*tau/16
        pts=[]
        for i in range(9):
            t=min(i*pi/16,1.452)
            pts.append((x+r*cos(a)*cos(t),y+r*sin(a)*cos(t),h+.213*r*sin(t)+.011))
        m.tube(pts,.024,'galv',8)
    m.cyl(x,y,h+.93,.599,.427,'steel',36)
    union(m,(x,y,h+1.362),(0,0,1),.42,14)
    for j,t in enumerate([1,2.7,4.025]):
        u=x+r*.614*cos(t)
        v=y+r*.614*sin(t)
        m.cyl(u,v,h+.749,.329,.543,'stainless',32)
        union(m,(u,v,h+1.282),(0,0,1),.261,8)
        m.cyl(u,v,h+1.445,.302,.043,'gun',32)
    # Shell access cover, sight gauge and operators' level tape.
    m.rod((x,y-r+.092,2.44),(x,y-r-.211,2.44),.636,'gun',40)
    union(m,(x,y-r-.196,2.44),(0,1,0),.482,16)
    m.rod((x,y-r-.33,2.44),(x,y-r-.403,2.44),.539,'stainless',40)
    for u in [-.315,.315]:
        m.roundpipe([(x+u,y-r-.364,2.311),(x+u,y-r-.531,2.311),(x+u,y-r-.531,2.616),(x+u,y-r-.364,2.616)],.032,'gun')
    m.roundpipe([(x,y-r+.063,3.37),(x,y-r-.294,3.37),(x,y-r-.294,3.79)],.041,'steel')
    dial(m,x,y-r-.294,3.844,.17)
    m.box(x-1.21,y-r+.104,1.51,.177,.138,h-2.46,'enamel')
    for j in range(int((h-2.59)*4)):
        m.box(x-1.21,y-r+.031,1.659+.25*j,.136 if j%4==0 else .072,.024,.036,'ivory')
    m.group('Tank access %+.2f %+.1f'%(x,y))
    access(m,x,y,r,h,bridged,last)
    m.group('Top fill %+.2f %+.1f'%(x,y))
    v=y+r+.523
    m.roundpipe([(x,y,h+1.382),(x,y,h+2.74),(x,v,h+2.74),(x,v,.135)],.197,'stainless',.69)
    for dy in [1.49,4.093]:union(m,(x,y+dy,h+2.74),(0,1,0),.197)
    m.box(x,v,.108,.584,.628,.189,'gun')
    for j in range(2,int(h)+1,3):
        m.box(x,v-.28,j,.207,.728,.113,'gun')
        union(m,(x,v,j+.291),(0,0,1),.197)
    wheel(m,x,v,1.42,.162)


def services(m):
    """The low header supplies the six skids. The high header delivers to the perimeter."""
    m.group('Feed / suction and delivery headers')
    suction=-53.89
    charge=-55.09
    low=1.47
    high=4.146
    # Cap the suction line just beyond the outside vessel connections.
    m.rod((-15.28,suction,low),(15.28,suction,low),.227,'enamel',28)
    m.rod((-17.226,charge,high),(17.226,charge,high),.159,'stainless',28)
    for side in SIDES:
        union(m,(15.151*side,suction,low),(1,0,0),.227)
        union(m,(16.19*side,charge,high),(1,0,0),.159)
        # Two-piece tees on the innermost perimeter services.
        m.rod((17.226*side,charge-.251,high),(17.226*side,charge+.251,high),.189,'enamel',24)
    for u in [-15.121,-10.69,-5.62,-.42,4.78,9.86,15.041]:
        for y,z,r in [(suction,low,.227),(charge,high,.159)]:
            m.box(u,y,.107,.373,.456,.25,'concrete')
            m.box(u,y,.356,.125,.168,z-r-.356,'graphite')
            m.box(u,y,z-r-.082,.306,.434,.099,'steel')
            m.ring(u,y,z,r+.024,.034,'gun','X',20)
    for i in range(6):
        x=-12.88+i*5.136
        y=-56.91
        u=x-1.199
        m.group('Transfer skid %02d'%(i+1))
        plinth(m,x,y,4.309,1.908)
        drive(m,x+.661,y,1.261,'motorblue',2.259,.632)
        for s in SIDES:
            m.box(x+.661,y+.362*s,.483,1.89,.216,.371,'motorblue')
            for t in SIDES:m.cyl(x+.662+.961*t,y+.362*s,.494,.066,.149,'silver',6)
        m.rod((u-.424,y,1.267),(u+.403,y,1.267),.687,'enamel',36)
        m.rod((u+.316,y,1.267),(u+.861,y,1.267),.311,'ochre',24)
        m.box(u,y,.483,.681,.967,.394,'gun')
        m.ring(u-.343,y,1.267,.667,.058,'steel','X',28)
        # Supply rises a little toward the header to avoid a hump at the pump.
        a=x-1.943
        m.roundpipe([(u-.201,y,1.267),(a,y,1.267),(a,y+.75,1.267),(a,suction,low)],.142,'stainless',.358)
        for v in [y+.79,y+1.639,suction-.41]:union(m,(a,v,1.267+.203*(v-y-.75)/(suction-y-.75)),(0,1,.089),.142)
        m.rod((a,y+1.206,1.298),(a,y+1.206,1.746),.053,'brass')
        valve(m,a,y+1.206,1.761,.182,'red','Z')
        m.roundpipe([(u,y,1.873),(u,y,high),(u,charge,high)],.124,'stainless',.417)
        for z in [2.12,2.743,3.384]:union(m,(u,y,z),(0,0,1),.124)
        m.cyl(u,y,2.253,.199,.353,'gun',24,.143)
        wheel(m,u,y,3.042,.202)
        m.roundpipe([(u+.152,y,1.692),(u+.56,y,1.692),(u+.56,y,2.219)],.041,'brass')
        dial(m,u+.56,y,2.267,.132)
        m.box(x+.863,y-.704,.489,.743,.12,.219,'ivory')
        for j in range(4):m.box(x+.74,y-.768,.531+.038*j,.377,.011,.014,'gun')
    for s in SIDES:rail(m,(s*1.11,-58.46,.103),(s*15.31,-58.46,.103))

def draw_off(m,x,y,s,front):
    u=x+2.053*s
    v=y-5.316
    b=x+2.31*s
    m.roundpipe([(u,y-4.267,2.92),(u,v,2.92),(b,v,2.92),(b,v,1.47 if front else .12)],.132,'stainless',.294)
    union(m,(u,y-4.953,2.92),(0,1,0),.132)
    for h in [1.888,2.481]:union(m,(b,v,h),(0,0,1),.132)
    wheel(m,b,v,2.193)
    if front:
        m.rod((b,v+.058,1.47),(b,-53.89,1.47),.144,'stainless',20)
        m.cyl(b,v,1.376,.142,.231,'stainless')
    else:
        m.box(b,v,.109,.505,.451,.131,'steel')
        m.cyl(b,v,.237,.171,.156,'gun')

def station_finish(m):
    for s in SIDES:
        for y in [-30,30]:
            m.group('Manifold hardware %s %s'%(s,y))
            for j in range(5):
                if m.name in ('metals','metals_g2') and s==1 and y==-30 and j==2:continue
                v=y+(j-2)*1.057
                u=18*s+(j-2)*.382
                for k in range(8):
                    a=tau*k/8
                    m.rod((s*19.753,v+.252*cos(a),1.52+.252*sin(a)),
                          (s*19.887,v+.252*cos(a),1.52+.252*sin(a)),.032,'brass',6)
                # Seat studs on the perimeter lip, inside the outer coupling limit.
                for k in range(8):
                    a=tau*k/8
                    m.rod((s*19.938,v+.307*cos(a),1.52+.307*sin(a)),
                          (s*19.989,v+.307*cos(a),1.52+.307*sin(a)),.024,'stainless',6)
                for k in range(4):
                    a=k*pi*.5
                    m.rod((u+s*.32,v,2.4),(u+s*.32,v+.173*cos(a),2.4+.173*sin(a)),.022,'railred')
                m.rod((u+s*.266,v,2.4),(u+s*.359,v,2.4),.051,'gun',10)
                m.cyl(u,v,2.24,.19,.325,'enamel',20)
                union(m,(u,v,3.565),(0,0,1),.157)
                m.ring(s*19.467,v,1.52,.173,.025,'steel','X',22)
                m.box(s*19.47,v,.443,.227,.386,.124,'gun')
                for q in SIDES:m.cyl(s*19.47,v+.138*q,.562,.036,.068,'brass',6)
                m.box(s*19.62,v,4.398,.086,.666,.324,'ivory')
                m.box(s*19.677,v,4.497,.025,.463,.116,('enamel','china','ochre','silver','railred')[j])
            m.box(s*19.532,y,4.733,.099,5.71,.134,'gun')
            for j in range(5):m.box(s*19.596,y+(j-2)*1.057,4.632,.066,.095,.171,'gun')
            for dy in [-2.81,2.81]:
                for dx in [-1.64,1.64]:
                    x=s*18+dx
                    m.box(x,y+dy,.431,.344,.309,.092,'steel')
                    m.beam((x,y+dy,3.852),(x-.703*dx/1.64,y+dy,4.867),.103,.097,'gun')
