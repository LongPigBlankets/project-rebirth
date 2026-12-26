"""Polymer Works G2. TL6 loop plant with a glazed finishing hall."""
import plant_polymer as core
import polymer_g2_hall as shop
from polymer_dock import *

# Keep the second tank rank clear of the side stations at Y=-30.
RANKS=((-48,11.9),(-36,17.9),(-21,23.9))

palette.update(pearlCase='E0E8E8',polishedLid='BFC7D0',jade='00866D',ceramcoat='E2E5DC',lagging='F5EDDD',motorblue='087781',
               patina='288074',enamel='084F42',ivory='E4E7DD',viridian='0D6955')
metals.update(('ceramcoat','jade','polishedLid'))


def jackets(m,x,y,z):
    m.group('Jacket circuits %g %g'%(x,y))
    for side in SIDES:
        u=x+3.36*side
        for lo in range(6,z-5,7):
            m.cyl(u,y,lo+.82,1.318,4.564,'stainless',48)
            for j in range(11):
                m.cyl(u,y,lo+.855+.436*j,1.355,.088,'steel',48)
            for t in (lo+.826,lo+5.304):
                collar(m,u,y,t,1.381,'enamel',.116,16)
                m.rod((u+side*1.23,y,t),(u+side*1.77,y,t),.104,'steel')
            m.cyl(u+side*1.768,y,lo+.823,.127,4.534,'bright')
        for i in range(2):
            a=x+side*(5.859+.47*i)
            v=y-.394+.78*i
            h=z-1.815-i*1.22
            m.roundpipe([(u,v,4.49+i*.75),(a,v,4.49+i*.75),(a,v,h),(u,v,h)],.164,'inox',.409)
            for k in range(6,int(h),7):
                m.box(x+side*5.847,v,k-.179,1.599,.161,.16,'gun')
                union(m,(a,v,k+.354),(0,0,1),.164)
            m.box(a,v,.108,.432,.499,.328,'concrete')
            m.cyl(a,v,.435,.122,3.899+i*.75,'gun')


def stepped_access(m,x,y,z,end,top):
    # Land on the west quadrant, opposite each tank's maintenance ladder.
    u=x-4.61
    a,b=y+3.325,end-3.325
    n=round((top-z)/.191)
    step=(b-a)/n
    rise=(top-z)/n
    for h,v,d in ((z,a,-1),(top,b,1)):
        deck(m,u-.559,u+.559,min(v,v+1.256*d),max(v,v+1.256*d),h,'l')
        m.beam((u,v,h-.123),(u+.496,v+.905*d,h-1.553),.157,.158,'gun')
    for j in range(n):
        m.box(u,a+(j+.5)*step,z+(j+1)*rise-.081,1.097,step+.047,.081,'galv')
        m.box(u,a+j*step,z+(j+1)*rise-.046,1.097,.054,.05,'yellow')
    for s in SIDES:
        left=(u+s*.52,a,z)
        right=(u+s*.52,b,top)
        m.beam(left,right,.112,.218,'enamel')
        rail(m,left,right)
        m.beam((left[0],a,z+1.043),(right[0],b,top+1.043),.075,.082,'yellow')


def tank_bank(m):
    for i,(v,h) in enumerate(RANKS):
        m.group('Meter bank %d'%i)
        if i:
            for x in (0,11.35):stepped_access(m,x,prev_v,prev_h+.666,v,h+.666)
        prev_v,prev_h=v,h
        for x in (-11.35,0,11.35):
            m.cyl(x,v,h-.818,5.151,.183,'jade',64)
            m.cyl(x,v,h-.632,5.151,.042,'silver',64)
            # Motorised isolation at the existing draw-offs, plus accessible controls.
            for t in SIDES:
                a=x+t*2.31
                b=v-5.316
                m.box(a,b,2.918,.386,.43,.332,'enamel',.04)
                m.cyl(a,b,3.223,.128,.281,'silver')
                m.box(a,b,3.473,.632,.528,.429,'yellow',.067)
                m.cyl(a,b,3.899,.165,.112,'gun')
                m.box(a,b-.267,3.528,.384,.032,.193,'graphite')
                m.box(a,b-.29,3.571,.299,.021,.114,'cool')
            # Branch off the top fill to a metering head over the spare lid nozzle.
            b=x+5.12*.614*cos(1.)
            w=v+5.12*.614*sin(1.)
            m.roundpipe([(x,w,h+2.74),(b,w,h+2.74),(b,w,h+1.429)],.125,'steel',.32)
            m.cyl(b,w,h+1.764,.245,.442,'jade')
            m.box(b+.268,w,h+1.813,.273,.323,.291,'gun',.028)
            m.box(b+.408,w,h+1.888,.039,.257,.154,'cool')
            union(m,(x+.677,w,h+2.74),(1,0,0),.133)
        for side in SIDES:
            u=5.675*side
            deck(m,u-.548,u+.548,v-.532,v+.532,h+.666,'fb')
            for s in SIDES:
                m.box(u,v+s*.435,h+.378,1.267,.149,.162,'enamel')
                for t in SIDES:
                    m.beam((u+t*.594,v+s*.432,h-.431),(u,v+s*.432,h+.442),.099,.113,'steel')


def pellets(m,x,y):
    # Conical pellet bins stand behind the glass wall sightline.
    m.group('Pellet bin %g'%x)
    r=2.011
    frame(m,x-1.744,x+1.744,y-1.738,y+1.738,[5.91],back=True)
    for t in SIDES:
        m.box(x+t*1.333,y,5.85,.206,3.655,.343,'gun')
    m.cyl(x,y,2.38,.256,4.096,'stainless',48,r)
    m.cyl(x,y,6.467,r,9.07,'shell',64)
    m.oval(x,y,15.523,r,r,.347,'stainless',48)
    for z in (6.41,15.491):collar(m,x,y,z,r+.048,'jade',.281,20)
    for i in range(1,6):m.cyl(x,y,6.495+1.501*i,r+.031,.05,'galv',52)
    for i in range(14):
        a=tau*i/14
        m.cyl(x+1.934*cos(a),y+1.934*sin(a),15.518,.043,1.23,'yellow')
    for z in (16.104,16.704):m.ring(x,y,z,1.934,.041,'yellow','Z',48)
    v=54.27 if x<10 else 53.63
    m.roundpipe([(x,y,15.64),(x,y,17.656),(x,v,17.656),(x,v,16.824),
                 (-2.68,v,16.824),(-2.68,v,12.91)],.163,'silver',.351)
    union(m,(x,y,16.156),(0,0,1),.171)
    u=55.03 if x<10 else 54.435
    m.roundpipe([(x,y,2.502),(x,y,1.417),(x,u,1.417),(x,u,.415),
                 (4.891,u,.415),(4.891,u,.13)],.142,'steel',.34)
    for a in ([7.1] if x<10 else [7.97,11.88]):
        m.box(a,u,.109,.338,.257,.176,'concrete')
    union(m,(x,y,2.242),(0,0,1),.221)
    m.box(x,y,1.871,.816,.659,.281,'enamel')


def finishing(m,before_loops):
    recovery(m)
    # Translate the complete train, including its return headers and separator
    # pipework. The continuous outer rack accepts the branch at its new position.
    for key,part in m.parts.items():
        if key not in before_loops:
            part.vertices[:]=[(x,y-shop.EXTENSION,z) for x,y,z in part.vertices]
    tank_bank(m)
    shop.packaging_hall(m,upgrade=shop)
    for x in (8.67,13.536):pellets(m,x,56.945)
    # Light ceramic jackets retain the rolled seams and replace uncoated G1 steel.
    for name,part in m.parts.items():
        if name.startswith('Tank ') and name.split()[1][0] in '+-':
            part.finishes[:]=[key.replace('shell','ceramcoat') for key in part.finishes]


def build(m):
    core.build(m,upgrade=sys.modules[__name__])
    m.front=(1.39,-1,.799)


def finish():
    core.finish()
    lid=matcache['polishedLid']
    shader=lid.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Metallic'].default_value=.96
    shader.inputs['Roughness'].default_value=.215
    shader.inputs['Anisotropic'].default_value=.23
    for node in lid.node_tree.nodes:
        if node.type=='BUMP':node.inputs['Strength'].default_value=.012
        if node.type=='VALTORGB':
            for stop,k in zip(node.color_ramp.elements,(.92,1.05)):
                stop.color=(*(v*k for v in lid.diffuse_color[:3]),1)
    glass=matcache['clear']
    for node in glass.node_tree.nodes:
        if node.type=='MIX_SHADER':node.inputs[0].default_value=.048
        if node.type=='BSDF_TRANSPARENT':node.inputs[0].default_value=(.947,.988,1,1)
        if node.type=='BSDF_PRINCIPLED':node.inputs['Roughness'].default_value=.144


def cameras(sc,draft):
    import polymer_views
    shop.lighting(sc)
    sc.cycles.transparent_max_bounces=10
    sc.render.resolution_x,sc.render.resolution_y=(1250,796) if draft else (2290,1452)
    views={
        'front':((1.39,-1,.783),(0,0,15.46),138),
        'strategy':((1.28,-1,1.45),(0,0,11),169),
        'lines':((1,-.141,.328),(3,43.275,8.57),32.86),
        'dock':((-.227,1,.266),(-4.8,56.78,4.265),27.9),
        'loading':((-.798,1,.514),(-6.28,61.2,4.867),33.4),
        'hall':((.83,1,.426),(-.28,39.15,10.42),64.2),
        'reactors':((1,-.47,.324),(2,11.3-shop.EXTENSION,32.5),83),
        'tanks':((.61,-1,.934),(0,-34,18.15),68.6),
        'plan':((0,0,1),(0,0,0),130)}
    polymer_views.VIEWS.update(views)
    polymer_views.mount(sc,views)
    for key,(d,p,w) in views.items():
        ob=sc.objects[key]
        v=Vector(d).normalized()
        ob.location=Vector(p)+v*241
        ob.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        ob.data.ortho_scale=w
        if key=='plan':ob.rotation_euler=(0,0,pi/2)
    sc['review']='docs/asset-workflow/reviews/industrial-cores/large/grade-two/polymer-brief.md'
    return os.environ.get('POLYMER_VIEWS','lines front hall' if draft else 'front tanks hall lines dock reactors strategy plan loading').split()


def recovery(m):
    # Secondary cyclone beside the second loop, with its own pressure return.
    x=14.942
    y=21.58
    m.group('Secondary cyclone')
    frame(m,x-1.487,x+1.487,y-1.52,y+1.52,[11.3,18.3],back=False)
    m.cyl(x,y,13.272,.236,5.17,'stainless',36,1.32)
    m.cyl(x,y,18.438,1.32,5.69,'stainless',44)
    m.oval(x,y,24.119,1.32,1.32,.753,'stainless',36)
    for z in [18.56,23.94]:
        collar(m,x,y,z,1.372,'gun',.186,20)
    for s in SIDES:
        m.box(x+s*1.338,y,18.071,.433,3.122,.229,'enamel')
    m.roundpipe([(x,y,24.413),(x,y,27.72),(11.33,y,27.72),(11.33,18,27.72)],.242,'inox',.667)
    union(m,(x,y,25.238),(0,0,1),.255)
    m.roundpipe([(x,y,13.46),(x,y,8.76),(x-.862,y+.79,8.76),(x-.862,25.32,8.76),(12.038,25.32,8.76),
                 (12.038,25.32,6.283)],.148,'silver',.464)
    union(m,(x,y,12.533),(0,0,1),.156)
    wheel(m,x,y,11.98,.224)
    deck(m,x-1.522,x+1.522,y+1.063,y+2.283,11.3,'lr')
    for s in SIDES:
        rail(m,(x+s*.536,y+2.28,11.30),(x+s*1.52,y+2.28,11.3))
        m.beam((x+s*1.47,y+1.52,10.35),(x+s*1.47,y+2.267,11.19),.113,.126,'gun')
    cage(m,x,y+2.37,.11,11.3,side=1)
    for h in (2.5,5.6,8.69,11.14):
        m.box(x,y+1.52,h,3.109,.112,.124,'gun')
        for s in SIDES:m.box(x+s*.28,y+1.951,h,.102,.911,.122,'gun')
    # Support the cross-pipes where the two towers flank the central rack.
    for row in (5,18):
        for i in range(3):
            v=row+(i-1)*.53
            h=14.04+i*1.03
            m.roundpipe([(-3.72,v,h),(-2.059,v,h),(-2.059,v,16.23+i*.568),
                         (2.059,v,16.23+i*.568),(2.059,v,h),(3.72,v,h)],.163,'silver',.341)
