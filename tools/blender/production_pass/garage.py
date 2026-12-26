from works import *
from garage_shell import walls,roofline
from fields import lean

def pickup(m,x,y,z):
    # Keep the game's original coordinates, paint, loaded wheel offsets and split meshes.
    old=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'assets/vehicles/pickups/pickup_regular.glb'))
    objs=[o for o in bpy.data.objects if o not in old]
    parts=[]
    for ob in objs:
        if ob.type!='MESH' or not ob.name.endswith('_near'):continue
        mat=bpy.data.materials.new('Pickup • '+ob.name)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes;bs=nodes.get('Principled BSDF')
        if ob.data.color_attributes:
            attr=nodes.new('ShaderNodeVertexColor');attr.layer_name=ob.data.color_attributes[0].name
            mat.node_tree.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.334;bs.inputs['Metallic'].default_value=.291
        # Daylight showroom tint on the display vehicle only.
        if ob.name.startswith('Body_surface07'):mat=material('glass')
        if ob.name.startswith('Body_surface02'):
            tint=nodes.new('ShaderNodeVectorMath');tint.operation='MULTIPLY'
            tint.inputs[1].default_value=(.39,.89,1.39)
            mat.node_tree.links.new(attr.outputs['Color'],tint.inputs[0])
            mat.node_tree.links.new(tint.outputs[0],bs.inputs['Base Color'])
        ob.data.materials.clear();ob.data.materials.append(mat)
        world=ob.matrix_world.copy()
        ob.parent=None;ob.matrix_world=Matrix.Translation((x,y,z))@world
        ob['assembly']='Pickup on hoist'
        parts.append(ob)
    for ob in objs:
        if ob not in parts:bpy.data.objects.remove(ob,do_unlink=True)
    assert len(parts)==17
    m.extra=parts

def chassis(m,x,y,z,bare):
    B=m.box;R=m.rod;k='silver' if bare else 'iron'
    m.group('Body in white' if bare else 'Service chassis')
    for a in [-1,1]:
        X=x+a*.893
        for h in [0,.119]:B(x+a*.641,y,z+h,.134,4.439,.089,'gun')
        B(X,y+.17,z+.08,.124,2.645,.165,k)
        for i in [-1,1]:
            Y=y+i*1.435
            R((x-.979,Y,z),(x+.979,Y,z),.079,'gun')
            for j in range(19):
                angle=j*pi/18
                m.rot(X,Y+.532*cos(angle),z+.532*sin(angle),.184,.111,.076,k,(angle-pi/2,0,0))
            if not bare:
                wheel(m,X,Y,z,.339,'gun','X')
                m.ring(X,Y,z,.403,.099,'rubber','X')
                B(X-a*.294,Y,.106,.471,.479,.132,'power')
                B(X-a*.294,Y,.212,.347,.337,.529,'red',.026,.32)
        m.beam((X,y-.914,z+.387),(x+a*.706,y-.387,z+1.368),.104,.113,k)
        m.beam((X,y+1.38,z+.473),(x+a*.703,y+.992,z+1.368),.108,.116,k)
        m.beam((X,y+.324,z+.156),(x+a*.712,y+.344,z+1.357),.106,.105,k)
        for i in [-1,1]:B(x+a*.714,y+i*1.396,z+.562,.169,1.457,.128,k)
        B(X,y+.161,z+.578,.109,2.119,.097,k)
        B(X,y-.04,z+.156,.071,1.923,.112,k)
    B(x,y+.289,z+1.348,1.47,1.574,.064,k,.134,.945)
    for j in [-1,1]:
        B(x,y+2.11*j,z+.031,1.867,.107,.146,k)
        B(x,y+1.946*j,z+.547,1.668,.117,.15,k)
    if not bare:
        B(x,y-1.96,z+.063,.861,.114,.847,'steel',.048)
        for i in range(15):B(x-.36+.051*i,y-2.03,z+.147,.021,.029,.664,'iron')
        for a in [-1,1]:
            R((x+a*.614,y-1.778,z+.667),(x+a*.614,y-1.991,z+.667),.159,'gun')
            R((x+a*.614,y-1.992,z+.667),(x+a*.614,y-2.036,z+.667),.136,'paper')
    else:
        B(x,y+.14,z-.04,1.741,2.806,.103,'steel')
        for i in [-1,1]:B(x,y+1.934*i,z+.207,1.624,.139,.342,k)

def build(m):
    g=m.g;B=m.box;R=m.rod;C=m.cyl
    pad(m)
    m.views=[('workshop',(.087,-1,.164),()),('windows',(1,-.474,.211),()),('roof',(.61,-.734,1.185),())]
    f,H=walls(m)
    roofline(m)
    if g==3:
        m.group('Transfer bogie')
        for a in [-1,1]:
            for j in (-1,1):B(1.37+.877*a,-3.127+j*.628,.574,.125,1.119,.281,'silver')
    if g==1:
        for x in [-4.225,7.561]:
            B(x,f-.186,.116,.97,.287,.893,'concrete')
            R((x,f,4.77),(x,f-.622,4.77),.052,'iron')
            m.lamp(x,f-.61,4.564,94)
    elif g==3:
        for x in [-2.237,4.673]:louvre(m,x,3.712,6.71,2.115,2.756,1.041)
        for x in [-3.941,7.277]:
            C(x,f-.264,4.617,.133,.976,'gun')
            for j in range(3):C(x,f-.264,4.712+.258*j,.163,.147,'teal')
    m.group('Roof electrical supply')
    B(5.467,.44,6.956 if g!=3 else 6.687,2.566,1.491,1.069,'gun')
    for i in range(12):B(4.387+i*.194,.407,7.052 if g!=3 else 6.851,.072,1.638,.828,'galv')
    for i in range(3):
        x=4.684+i*.665
        C(x,.367,7.731,.079,.742,'silver')
        for j in range(5):C(x,.367,8.013+j*.081,.149,.054,'power')
        m.roundpipe([(x,.367,8.436),(x,1.756,8.436),(x,1.756,6.589)],.053,'iron')
    if g==1:
        # Ground-mounted transformer clear of the three glazed roof pitches.
        supply=m.parts['Roof electrical supply']
        supply.vertices=[(u,v+3.479,max(.111,h-6.766)) for u,v,h in supply.vertices]
        B(5.477,3.941,.107,2.829,1.732,.108,'concrete')
    elif g==2:
        supply=m.parts['Roof electrical supply']
        supply.vertices=[(u,v-.517,h+.299) for u,v,h in supply.vertices]
        for xx in (4.422,6.48):
            B(xx,-.075,7.107-.147*(xx-4.422),.152,1.698,.234+.147*(xx-4.422),'steel')
    m.group('Receiving dock')
    B(-6.598,.284,.118,3.945,8.167,.876,'concrete')
    lean(m,-6.523,.301,4.042,8.241,3.907)
    for i in range(2):
        for j in range(2):
            for n in range(2):crate(m,-7.288+1.392*i,-2.541+j*1.37,.999+n*1.153,1.319,1.264,1.142)
    for i in range(17):m.rot(-8.349+i*.211,-3.812,.86,.148,.044,.264,'iron' if i%2 else 'yellow',(0,.417,0))
    m.group('Machine lane')
    X=1.37
    markings(m,X,-2.047,5.596,8.895)
    for a in [-1,1]:
        B(1.676+5.514*a,.134,4.055,.681,10.922,.184,'gun')
        for y in [-4.56,-.29,4.826]:
            B(1.676+5.54*a,y,.117,.284,.269,5.061,'gun')
            m.beam((1.676+5.54*a,y,3.135),(1.676+5.212*a,y,4.061),.133,.149,'gun')
    panel(m,7.322,-5.224,1.04,.771,1.23)
    for j in range(3):C(7.114+j*.191,-5.233,.105,.031,1.01,'gun')
    for j in range(30):B(-1.723+j*.219,-6.272,.114,.116,.262,.034,'gun')
    if g!=3:
        hoist(m,1.676,-4.156,4.637,11.241,X if g==1 else X+2.78,'power' if g==1 else 'yellow',1.236 if g==1 else 1.234)
        cabinet(m,5.122,-1.184,.11,1.341,'blue' if g==1 else 'red')
        for a in [-1,1]:
            for j in range(4):
                m.ring(1.592+a*4.147,-4.577,.239+j*.233,.338,.117,'rubber')
        if g==1:
            chassis(m,X,-3.543,.737,False)
            bench(m,-2.021,-2.872,.111,2.48,2.833)
            motor(m,-2.112,-3.288,1.069,1.23,'green')
            R((-3.311,-2.246,1.434),(-.839,-2.246,1.434),.113,'steel')
            for x in [-3.092,-1.114]:wheel(m,x,-2.246,1.434,.329,'gun','X')
            m.tube([(7.32,-5.237,.108),(6.008,-5.581,.128),(5.446,-6.201,.132),(4.622,-6.407,.147),(4.036,-5.869,.136),(4.512,-4.91,.147),(3.811,-4.429,.136),(2.429,-4.123,.476)],.046,'black')
        else:
            for a in [-1,1]:
                x=X+2.164*a
                B(x,-2.95,.124,.516,.66,4.142,'yellow')
                B(x,-2.95,.108,.821,.952,.186,'gun')
                B(x,-3.302,.59,.164,.123,3.513,'gun')
                B(x,-3.336,1.469,.273,.088,.429,'silver')
                panel(m,x,-3.364,2.109,.343,.681)
            m.group('Lift arms',(X,-2.95,1.47))
            for a in [-1,1]:
                for b in [-1,1]:
                    m.beam((X+2.082*a,-2.92,1.341),(X+.677*a,-2.92+b*.767,1.341),.214,.153,'yellow')
                    C(X+.677*a,-2.92+b*.767,1.319,.142,.221,'rubber')
            pickup(m,X,-3.107,1.211)
    else:
        B(X,-2.844,.177,2.898,6.174,.241,'gun')
        for a in [-1,1]:B(X+a*1.339,-2.844,.421,.172,6.071,.092,'yellow')
        for i in range(7):B(X,-5.524+i*.731,.429,2.221,.628,.173,'steel',.04)
        chassis(m,X,-3.017,.756,True)
        for a in [-1,1]:arm(m,X-a*3.536,-3.309,.114,a,1.019,'food','Robot '+str(a))
        m.group('Electronics room')
        for i in range(6):rack(m,-1.077+i*1.176,.796,.119,3.285)
        B(1.82,-.025,.133,7.727,.048,4.291,'clear')
        for i in range(6):B(-2.063+i*1.552,-.059,.126,.124,.147,4.36,'steel')
        B(1.82,-.056,4.241,7.826,.142,.171,'cool')
        B(1.82,.604,4.367,7.915,2.028,.161,'cream')
        panel(m,6.859,f-.25,2.667,.81,.872)
    m.group('Wall lighting')
    for a in [-1,1]:
        x=X+a*3.094
        C(x,-3.621,3.355,.034,3.326,'gun')
        m.lamp(x,-3.621,3.157,293,'lamp' if g==1 else 'cool')
        for j in range(3):
            B(X+5.586*a,-2.776+j*3.431,3.743,.064,2.381,.107,'cool')
        if g!=3:
            x=X+a*2.069
            cabinet(m,x,1.661,.111,1.53,'red' if g==2 else 'green')
            for j in range(3):
                B(x,1.748,1.986+j*.657,2.918,1.137,.106,'gun')
                for i in range(3):crate(m,x+(i-1)*.922,1.715,2.093+j*.657,.838,.92,.494)
            feet(m,x,1.748,.11,2.86,1.11,3.327)
            C(x,.977,3.76,.031,2.918,'gun')
            m.lamp(x,.977,3.516,306,'cool')
        else:
            u=X-a*.943
            m.rod((u,-3.484,2.173),(u+.169*a,-3.637,1.972),.045,'copper')
            m.rod((u,-3.484,2.173),(u+.169*a,-3.337,1.972),.045,'copper')
    service_detail(m)

def service_detail(m):
    g=m.g;B=m.box;C=m.cyl;R=m.rod
    m.group('Service lane hardware')
    for a in (-1,1):
        x=1.668+4.762*a
        B(x,-5.168,.115,.213,.179,.63,'gun')
        for j in range(4):B(x,-5.276,.185+.154*j,.195,.037,.071,'yellow')
        for i in range(3):B(x-a*.25,-6.54+.371*i,.108,.076,.262,.016,'yellow')
        B(1.668+a*5.523,-3.816,.138,.166,.313,3.949,'steel')
        for z in (.243,3.904):
            B(1.668+a*5.523,-3.816,z,.329,.451,.145,'gun')
    for j in range(11):
        B(-1.608+j*.601,-6.532,.111,.379,.076,.019,'yellow')
    for X in (-8.436,-4.783):
        for z in (.424,.843,1.277):
            B(X,-3.742,z,.207,.264,.084,'yellow')
    for X in (-7.29,-5.899):
        for z in (1.287,2.458):
            for sign in (-1,1):B(X+sign*.381,-3.229,z-.277,.054,.04,1.121,'old' if g==1 else 'gun')
            B(X,-3.245,z+.232,.328,.018,.194,'paper')
            for j in range(3):B(X,-3.256,z+.271+j*.057,.251,.012,.021,'iron')
    m.group('Tool boards and stock')
    if g<3:
        for x in (-2.739,5.793):
            for z in (.239,.472,.705,.938):
                for q in range(26):
                    t=tau*q/26
                    m.rot(x+.446*cos(t),-4.577+.446*sin(t),z,.043,.075,.143,'iron',(.32,0,t))
        for x in (-1.991,5.146):
            y=-.457
            B(x,y,1.531,1.63,.128,1.467,'gun')
            for j in range(7):
                X=x-.616+j*.204
                B(X,y-.086,1.858+.047*(j%3),.05,.04,.591,'silver')
                m.ring(X,y-.101,2.432+.047*(j%3),.074,.021,'silver','Y',12)
                B(X,y-.11,1.836+.047*(j%3),.076,.058,.264,'red' if j%2 else 'wood')
            for v in (-.727,.727):B(x+v,y,.117,.086,.11,2.944,'iron')
        for i in range(10):
            B(-3.04+i*.971,-4.17,4.376,.067,.381,.491,'iron')
        R((-3.435,-4.203,4.991),(6.868,-4.203,4.991),.042,'steel')
        for j in range(8):
            x=-3.433+j*.493
            m.tube([(x+t*.493,-4.221,4.998-.217*sin(pi*t)) for t in (0,.2,.4,.6,.8,1)],.026,'black',6)
        for i in range(2):
            for j in range(4):
                X=-2.776+i*1.608+j*.203
                C(X,-1.16,.119,.095,.414,'power' if g==1 else 'red',12)
                C(X,-1.16,.515,.073,.078,'gun',12)
    if g==1:
        m.group('Engine trolley and repair stands')
        for X in (-3.123,-.94):
            for y in (-4.097,-1.65):
                wheel(m,X,y,.279,.148,'iron','X')
                B(X,y,.351,.144,.19,.176,'steel')
        for i in range(4):
            U=-2.615+i*.346
            C(U,-3.347,1.721,.153,.374,'gun')
            C(U,-3.347,2.062,.122,.08,'silver')
            m.roundpipe([(U,-3.341,2.144),(U,-3.789,2.144),(U,-3.789,1.516)],.041,'copper')
        R((-2.748,-3.789,1.507),(-1.332,-3.789,1.507),.075,'iron')
        for a in (-1,1):
            x=1.37+a*.749
            for i in range(6):
                B(x,-4.796+i*.47,.963,.087,.158,.413,'gun')
            for i in range(3):
                R((x,-4.764+i*1.333,.739),(x,-4.55+i*1.333,1.163),.036,'silver')
            for y in (-4.923,-2.108):
                R((x,y,.744),(x+a*.319,y,.744),.156,'steel')
            B(x,-5.223,1.299,.112,.163,.13,'brass')
        for j in range(4):
            B(1.37,-3.469+j*.383,.87,1.644,.099,.094,'steel')
        B(1.37,-4.783,.859,1.404,1.081,.129,'gun')
        for j in range(4):C(.954+.271*j,-4.908,.932,.111,.51,'steel')
        m.roundpipe([(.741,-4.791,1.413),(.741,-4.172,1.413),(1.945,-4.172,1.413),(1.945,-4.819,1.413)],.056,'iron')
    elif g==2:
        m.group('Hydraulic lines and locks')
        for a in (-1,1):
            X=1.37+2.164*a
            for j in range(15):B(X+.151*a,-3.294,.704+j*.23,.059,.03,.097,'steel')
            C(X-.242*a,-3.119,.311,.079,1.941,'silver')
            m.roundpipe([(X,-3.329,1.581),(X+.412*a,-3.329,1.581),(X+.412*a,-3.329,.312),(X+.412*a,-2.901,.312),(X,-2.901,.312)],.039,'black')
            B(X,-2.979,4.259,.581,.711,.109,'gun')
            C(X,-2.979,4.363,.088,.139,'yellow')
            for z in (.389,.531,3.701,3.86):B(X,-3.298,z,.472,.074,.083,'iron')
        m.group('Service drums')
        for y in (-4.352,-3.432):
            barrel(m,-1.907,y,.11,.384,.964,'power')
            C(-1.769,y,1.061,.074,.039,'gun')
    else:
        m.group('Isolated bus and battery sled')
        for j in range(11):
            x=.293+j*.211
            for y in (-5.623,-5.304):
                B(x,y,.602,.182,.277,.069,'steel')
                B(x,y,.668,.127,.228,.028,'blue')
        for a in (-1,1):
            x=1.37+a*3.536
            for j in range(8):
                t=tau*j/8;C(x+.519*cos(t),-3.309+.519*sin(t),.309,.047,.097,'gun',8)
            m.roundpipe([(x,-3.885,.637),(x,-4.273,.637),(x,-4.273,1.554),(x,-3.85,2.219),(x-a*.699,-3.734,3.702),(x-a*1.639,-3.772,3.527),(x-a*2.342,-3.625,2.419)],.046,'iron')
            for y in (-4.388,-3.536,-2.683):
                B(x+a*1.021,y,.113,.108,.695,.013,'yellow')
            B(x+a*.875,-1.696,.111,.687,.896,1.124,'steel')
            panel(m,x+a*.875,-2.132,1.23,.614,.672)
        for j in range(6):
            x=-1.077+j*1.176
            B(x,-.067,3.686,1.082,.058,.292,'gun')
            for i in range(6):B(x-.439+i*.172,-.101,3.743,.102,.024,.163,'steel' if i!=2 else 'teal')
        for X in (-2.237,4.673):
            B(X,3.712,6.809,2.372,3.072,.181,'gun')
            for j in range(2):
                y=3.132+j*1.121
                C(X,y,7.812,.513,.138,'gun',32)
                for q in range(5):m.ring(X,y,7.959,.121+.086*q,.016,'galv')
                for q in range(3):
                    a=q*pi/3
                    R((X+.512*cos(a),y+.512*sin(a),7.972),(X-.512*cos(a),y-.512*sin(a),7.972),.016,'steel')
        for y in (4.784,5.067):
            m.roundpipe([(-2.216,y,7.187),(.238,y,7.187),(.238,y,6.72)],.075,'steel')
