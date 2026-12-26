"""Five paired dosing stations and agitated kettles per chemical train."""
from equipment import *

palette.update(kettleBlue='21528E',kettleTeal='127779',washGreen='166044',
               potSilver='C5C1BB',gearBlue='204372')
metals.update(('kettleBlue','kettleTeal','washGreen','potSilver','gearBlue'))

def finish():
    for key,mat in matcache.items():
        if key not in ('kettleBlue','kettleTeal','washGreen','potSilver','gearBlue'):continue
        ns=mat.node_tree.nodes
        link=mat.node_tree.links.new
        bs=ns.get('Principled BSDF')
        brushed=key=='potSilver'
        bs.inputs['Metallic'].default_value=.81 if brushed else .27
        bs.inputs['Roughness'].default_value=.246 if brushed else .315
        if brushed:bs.inputs['Anisotropic'].default_value=.34
        else:bs.inputs['Coat Weight'].default_value=.23
        st=ns.new('ShaderNodeVectorMath')
        st.operation='MULTIPLY'
        st.location=(-902,134)
        st.inputs[1].default_value=(.42,.42,8) if brushed else (1.6,1.6,.36)
        link(ns.get('Texture Coordinate').outputs['Object'],st.inputs[0])
        for node in ns:
            if node.type=='TEX_NOISE':link(st.outputs[0],node.inputs[0])
            if node.type=='BUMP':node.inputs['Strength'].default_value=.075
            if node.type=='VALTORGB':
                for stop,f in zip(node.color_ramp.elements,(.76,1.16)):
                    stop.color=(*(f*c for c in mat.diffuse_color[:3]),1)

def flange(m,p,axis,r,n=6):
    p=Vector(p)
    d=Vector(axis)
    u=d.orthogonal().normalized()
    v=d.cross(u)
    m.rod(p-d*.022,p+d*.022,r*.946,'black',20)
    for s in SIDES:m.rod(p+d*.019*s,p+d*.078*s,r,'steel',24)
    for j in range(n):
        t=tau*j/n
        a=p+r*.855*(u*cos(t)+v*sin(t))
        m.rod(a-d*.117,a+d*.117,min(.045,.092*r),'bright',6)

Z=(0,0,1)
Y=(0,1,0)
X=(1,0,0)

def cover(m,x,y,z,r,glass=False):
    m.rod((x,y+.34,z),(x,y,z),r*.76,'gun',32)
    flange(m,(x,y,z),Y,r,10)
    m.rod((x,y-.077,z),(x,y-.129,z),r*.684,'glass' if glass else 'potSilver',32)
    if not glass:
        for s in SIDES:
            u=x+s*.36*r
            m.tube([(u,y-.12,z-.111),(u,y-.21,z-.111),(u,y-.21,z+.111),(u,y-.12,z+.111)],.023,'gun',8)

def wash(m,x):
    y=-35.81
    m.group('Vent extraction and wash column %+.3f'%x)
    m.cyl(x,y,.1,1.658,.38,'concrete',48)
    m.cyl(x,y,.48,1.39,12.95,'washGreen',56)
    m.cyl(x,y,13.43,1.39,.86,'washGreen',56,.43)
    for z in [.61,3.85,7.27,10.76,13.41]:
        collar(m,x,y,z,1.439,'washGreen',.135,20)
    for z in [1.78,7.84,12.67]:cover(m,x,y-1.56,z,.402)
    # Continuous ladder in the common cut-out. Side landings face the inspection doors.
    for z in [6.53,11.49]:
        balcony(m,x,y,z,1.39,.86,.305)
        for s in SIDES:
            m.box(x-1.799,y+s*.537,z-.106,.842,.456,.098,'gun')
            m.beam((x-1.27,y+s*.56,z-.78),(x-2.11,y+s*.56,z-.092),.091,.084,'steel')
            rail(m,(x-2.158,y+s*.702,z),(x-2.158,y+s*.33,z))
        m.ring(x,y,z-.05,1.396,.063,'yellow','Z',40)
    cage(m,x-1.865,y,.12,11.49)
    for z in [1,3.79,6.34,8.81,11.32]:
        m.box(x-1.68,y,z,.692,.116,.118,'gun')
        m.box(x-1.868,y,z,.082,.657,.109,'steel')
    # Wash return from the sump to both packed stages, outside the balcony rims.
    u=x+2.54
    m.box(u,y,.102,.846,1.176,.272,'concrete',.05)
    m.cyl(u,y,.374,.332,.676,'gearBlue')
    m.cyl(u,y,.999,.377,.118,'gun')
    m.rod((x+1.31,y,.76),(u,y,.76),.161,'potSilver')
    flange(m,(x+1.84,y,.76),X,.251)
    m.roundpipe([(u,y,1.071),(u,y,12.87),(x+1.347,y,12.87)],.133,'potSilver')
    m.rod((u,y,7.95),(x+1.33,y,7.95),.119,'potSilver')
    for h in [1.565,7.95,12.87]:
        flange(m,(u if h<2 else x+1.732,y,h),Z if h<2 else X,.219)
    for z in [3.85,6.39,10.76,11.36]:
        m.box(x+1.969,y,z,1.269,.111,.091,'gun')
    flange(m,(x,y,14.482),Z,.536,12)

def agitator(m,x,y,k):
    m.cyl(x,y,7.87,.56,.39,k,32)
    flange(m,(x,y,8.215),Z,.738,12)
    # Open lantern exposes the coupling between the shaft and reduction gear.
    m.cyl(x,y,8.281,.134,.795,'bright')
    m.cyl(x,y,8.49,.245,.286,'ochre')
    for i in range(4):
        q=(i+.5)*pi/2
        m.rot(x+.49*cos(q),y+.49*sin(q),8.645,.16,.21,.741,'gearBlue',(0,0,q))
    m.cyl(x,y,8.968,.676,.426,'gearBlue',32)
    m.cyl(x,y,9.355,.588,1.541,'gearBlue',32)
    for t in range(18):
        q=t*pi/9
        m.rot(x+.616*cos(q),y+.616*sin(q),10.133,.146,.068,1.383,'kettleBlue',(0,0,q))
    m.box(x,y-.658,9.66,.587,.294,.548,'gearBlue',.051)
    m.cyl(x,y,10.84,.699,.28,'gearBlue',32,.621)
    m.cyl(x,y,11.118,.479,.034,'graphite',32)
    for j in range(7):
        d=(j-3)*.116
        m.box(x+d,y,11.15, .046,2*sqrt(.463**2-d**2),.035,'gearBlue')

def kettle(m,u,v,a,k,vent_height=16.72):
    vessel(m,u,v,.105,2.192,8.135,k,'steel',1.712,False)
    for i in range(4):
        t=(i+.5)*pi/2
        x=u+1.441*cos(t);y=v+1.441*sin(t)
        m.box(x,y,.105,.573,.573,.283,'concrete',.048)
        m.box(x,y,.388,.467,.467,.095,'gun')
        m.box(x,y,.478,.242,.242,1.866,'graphite')
        m.box(x,y,2.212,.43,.423,.38,k,.034)
        for s in SIDES:m.cyl(x+.177*s,y-.167,.478,.043,.072,'silver',6)
    for i in range(28):
        q=tau*i/28
        m.cyl(u+2.234*cos(q),v+2.234*sin(q),6.744,.052,.307,'steel',6)
    agitator(m,u,v,k)
    x=u+.883;y=v-1.02
    m.cyl(x,y,7.55,.404,.519,'steel')
    flange(m,(x,y,8.053),Z,.549,10)
    m.cyl(x,y,8.128,.421,.074,'potSilver',32)
    m.tube([(x-.177,y,8.197),(x-.177,y,8.32),(x+.177,y,8.32),(x+.177,y,8.197)],.034,'gun')
    cover(m,u,v-2.364,5.61,.518,True)
    # Sight column faces the operator on the side walk.
    m.roundpipe([(u+2.063,v-.263,5.713),(u+2.215,v-.263,5.713),
                 (u+2.215,v-.263,6.418),(u+2.063,v-.263,6.418)],.048,'potSilver')
    m.cyl(u+2.215,v-.263,5.808,.078,.495,'glass',16)
    for z in [5.794,6.293]:m.cyl(u+2.215,v-.263,z,.095,.078,'brass',16)
    m.roundpipe([(u-.78,v-1.92,6.264),(u-.78,v-2.344,6.264),(u-.78,v-2.344,7.35)],.044,'potSilver')
    dial(m,u-.78,v-2.344,7.41,.17)
    # Drain to the common filter line, with an isolation valve near floor level.
    m.roundpipe([(u,v,1.949),(u,v,1.25),(u-2.49,v,1.25)],.158,'potSilver')
    flange(m,(u-.578,v,1.25),X,.258)
    m.rod((u-.92,v,1.25),(u-1.292,v,1.25),.228,'gun',20)
    m.rod((u-1.12,v,1.25),(u-1.12,v-.421,1.25),.058,'brass')
    valve(m,u-1.12,v-.421,1.25,.194,'railred')
    # Each jacket has its own supply and return to the service trenches.
    for s,z in [(-1,6.42),(1,2.98)]:
        x=u+1.762;y=v+s*1.976
        m.roundpipe([(u+1.23,v+s*1.589,z),(x,y,z),(x,y,.115)],.108,'potSilver')
        m.box(x,y,.102,.41,.413,.092,'gun')
        for h in [1.26,z-.48]:flange(m,(x,y,h),Z,.179)
        m.rod((x,y,1.583),(x,y-.305,1.583),.045,'brass')
        valve(m,x,y-.305,1.583,.131,'railred')
    # Rise in a separate slot beside the feed pipe, then turn into the vapour main.
    b=v+2.68
    m.cyl(u+1.26,v+.456,7.627,.23,.474,'steel')
    m.roundpipe([(u+1.26,v+.456,7.954),(u+1.26,v+.456,8.637),(u+1.26,b,8.637),
                 (a+.549,b,8.637),(a+.549,b,vent_height),(a,b,vent_height)],.144,'potSilver')
    flange(m,(u+1.26,v+.456,8.122),Z,.277)
    for h in [9.45,14.42]:
        if h<vent_height:flange(m,(a+.549,b,h),Z,.232)

def dosing(m,a,u,v,s):
    p=v+s*1.21
    x=u-1.19;y=v+s*.56
    m.cyl(a,p,10.76,.126,1.925,'potSilver',32,.755)
    m.cyl(a,p,12.685,.755,1.625,'potSilver',36)
    m.oval(a,p,14.31,.755,.755,.423,'potSilver',32)
    collar(m,a,p,14.289,.781,'steel',.097,10)
    collar(m,a,p,12.702,.806,'steel',.132,10)
    m.cyl(a,p,14.61,.139,1.014,'steel')
    flange(m,(a,p,14.958),Z,.238)
    m.cyl(a,p,15.191,.183,.202,'gearBlue')
    m.rod((a,p,15.279),(a-.359,p,15.279),.041,'brass')
    m.rod((a-.339,p,15.279),(a-.447,p,15.279),.087,'railred',10)
    for t in SIDES:
        m.box(a+t*.765,p,12.573,.335,.309,.095,'gun')
        m.box(a+t*.884,p,12.439,.109,.274,.143,'steel')
        m.cyl(a+t*.872,p,12.663,.048,.059,'brass',6)
    m.cyl(x,y,7.618,.222,.695,'steel')
    flange(m,(x,y,8.282),Z,.297)
    m.roundpipe([(a,p,10.89),(a,p,9.72),(x,p,9.72),(x,y,9.72),(x,y,8.215)],.108,'potSilver')
    flange(m,(a,p,10.676),Z,.209)
    m.cyl(a,p,10.208,.171,.278,'gun')
    m.rod((a,p,10.347),(a-.375,p,10.347),.058,'brass')
    m.box(a-.436,p,10.223,.221,.243,.244,'gearBlue',.024)

def galleries(m,a,u):
    # Narrow crosspieces fit between the hoppers, clear of their conical outlets.
    frame(m,a-1.42,a+1.35,-31.67,-1.81,[5.22,12.26],ends=(),back=False)
    deck(m,a-2.01,a-.822,-32.24,-.57,12.48,'l')
    deck(m,a+.822,a+1.45,-32.24,-.57,12.48,'r')
    rail(m,(a-2.01,-32.24,12.48),(a+1.45,-32.24,12.48))
    for t in SIDES:
        m.box(a+t*.871,-16.405,12.159,.126,31.67,.184,'steel')
        m.box(a+(-2 if t<0 else 1.44),-16.405,12.207,.106,31.67,.175,'yellow')
    for lo,hi in [(-32.24,-30.442),(-1.735,-.57)]:
        deck(m,a-.822,a+.822,lo,hi,12.48,'')
    # Service deck along the jacket side. Guard both sides of the long approach.
    l=u+2.265;r=u+3.325
    deck(m,l,r,-32.14,-1.88,4.51,'lrb')
    for t in [l+.09,r-.09]:
        m.box(t,-17.01,4.19,.153,30.26,.189,'graphite')
    for j in range(6):
        y=-31.47+5.85*j
        m.box(u+2.795,y,.104,.601,.472,.331,'concrete',.049)
        m.box(u+2.795,y,.435,.211,.22,3.764,'graphite')
        m.box(u+2.795,y,4.022,1.072,.212,.172,'steel')
        for t in [l+.09,r-.09]:
            m.beam((u+2.795,y,3.483),(t,y,4.067),.125,.11,'gun')

def train(m,x,color):
    a=x-2.43;u=x+1.92
    k='kettleTeal' if color=='peacock' else 'kettleBlue'
    wash(m,a)
    m.group('Agitation line %.1f'%x)
    galleries(m,a,u)
    m.roundpipe([(a,-35.81,14.12),(a,-35.81,16.72),(a,2.284,16.72),(a,2.284,8.03)],.378,'potSilver',.989)
    for j in range(18):
        p=-34.25+j*2.056
        m.rod((a,p-.038,16.72),(a,p+.038,16.72),.402,'steel',24)
    # Blind ends just beyond the last branches, with a shoe on each transverse bent.
    # Offset the liquid line around the vertical vapour drop at Y 2.284.
    m.roundpipe([(a,-30.42,15.612),(a,.384,15.612),(a-.981,.384,15.612),
                 (a-.981,3.431,15.612),(a,3.431,15.612),(a,3.431,8.01)],.214,'potSilver')
    flange(m,(a,-30.358,15.612),Y,.332,8)
    for j in range(5):
        v=-28.41+j*5.85
        m.group('Batch line %+.1f / %d'%(x,j+1))
        kettle(m,u,v,a,k)
        for s in SIDES:
            b=a+s*1.39
            m.box(b,v,.11,.521,.537,.396,'concrete')
            m.box(b,v,.499,.361,.363,.094,'steel')
            m.box(b,v,.582,.21,.21,11.586,'graphite')
            m.beam((b,v,10.74),(a,v,12.128),.141,.171,'gun')
            m.box(a+s*.379,v,12.461,.116,.136,3.613,'gun')
            m.beam((a+s*.379,v,14.65),(a,v,15.307),.081,.082,'steel')
            dosing(m,a,u,v,s)
        m.box(a,v,15.286,.88,.168,.119,'gun')
        m.box(a,v,16.074,.937,.186,.274,'gun')
        m.box(a-.28,v,12.116,3.519,.186,.213,'gun')
        m.box(a,v,12.309,1.644,.784,.16,'gun')
        # The riser passes through a separate cutout to the right of the bridge.
        m.box(a-.239,v+2.68,12.309,1.166,.785,.16,'gun')
        if j<4:
            m.box(a,v+3.484,12.309,1.644,.823,.16,'gun')
        else:
            m.box(a,v+3.173,12.309,1.644,.205,.16,'gun')
        if j in (0,3):
            m.beam((a-1.39,v,5.16),(a-1.39,v+5.85,12.121),.147,.163,'gun')
            m.beam((a-1.39,v,.531),(a-1.39,v+5.85,5.16),.147,.163,'gun')
        # Return pipe support, inside the gap between kettle and dosing frame.
        m.box(u-2.49,v+.853,.105,.43,.41,.26,'concrete')
        m.box(u-2.49,v+.853,.365,.139,.19,.72,'steel')
    m.group('Supply returns %.1f'%x)
    m.roundpipe([(u-2.49,-3.89,1.25),(u-2.49,-39.49,1.25),(u-2.49,-39.49,5.83)],.181,'gun')
    for y in [-32.69,-37.879]:
        m.box(u-2.49,y,.103,.482,.48,.266,'concrete')
        m.box(u-2.49,y,.369,.154,.197,.704,'steel')
    flange(m,(u-2.49,-39.49,3.97),Z,.277)
