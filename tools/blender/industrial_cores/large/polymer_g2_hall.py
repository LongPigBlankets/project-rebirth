"""TL6 finishing hall. Machines on the east elevation, dispatch to the north."""
from polymer_hall import *

FLOOR=7.42
EAST=5.84
LINE_X=2.92
EXTENSION=12
ROWS=(37.275,49.275)
HALL_BAYS=(ROWS[0]-EXTENSION,)+ROWS


def glass_wall(m,s,x,f,a,z):
    # One glazed span for conditioning followed by two for extrusion and packing.
    windows=[]
    for y in HALL_BAYS:
        if s==1:
            windows.extend([(y,.68,11.32,5.97,5,2),(y,7.82,11.32,8.56,5,2)])
        else:
            windows.extend([(y,h,10.92,3.86,7,2) for h in (1.64,10.37)])
    open_wall(m,s,x,f,a,.164,z,'ivory',windows)
    for b,h in [(.17,.31),(6.87,.647),(16.71,.45)]:
        m.box(x,(f+a)/2,b,.338,a-f,h,'enamel')
        m.box(x+s*.178,(f+a)/2,b+h*.74,.063,a-f,.064,'jade')
    for y in HALL_BAYS:
        for i in (-1,1):
            # The west station slab starts 230 mm outside the wall axis.
            projection=.142 if s>0 else .096
            m.box(x+s*projection,y+i*5.778,.165,.214,.186,z-.16,'enamel')
        for h in (.515,7.664):
            m.box(x+s*.191,y,h,.289,11.47,.079,'silver')


def roof_coolers(m,x,y,h,grade):
    # Shorter and narrower beds, retaining full-height safety rails.
    scale=.68
    pitch=3.79*scale
    half=1.5*pitch
    width=1.9*scale
    for sign in SIDES:
        mid=y+sign*8.5
        bed='Cooler bed %d'%sign
        m.group(bed)
        for i in (-1,0,1):
            v=mid+pitch*i
            m.rot(x,v,h+.084,4.114*scale,pitch+.002,.132,'galv',(0,math.atan(grade),0))
            m.box(x,v,h-.173,1.82,pitch-.23,1.158,'gun')
            for s in SIDES:
                u=x+s*1.105
                base=h-1.105*s*grade+.141
                m.box(u,v,base,.135,pitch-.023,h+.986-base,'enamel')
                for j in range(4):
                    m.box(u+s*.082,v,base+.044+.089*j,.096,pitch-.062,.044,'galv')
            # Scale the shared guard and rotor geometry about the shaft axis.
            axis=h+1.352
            guard='Fan deck • shrouds and guards'
            start=len(m.parts[guard].vertices) if guard in m.parts else 0
            fan(m,x,v,axis)
            rotor='Air cooler rotor %.2f %.2f'%(x,v)
            def shrink(a,b,c):
                return x+scale*(a-x),v+scale*(b-v),axis+scale*(c-axis)
            for key,first in ((rotor,0),(guard,start)):
                verts=m.parts[key].vertices
                verts[first:]=[shrink(*p) for p in verts[first:]]
            m.pivots[rotor]=shrink(*m.pivots[rotor])
            m.group(bed)
        for s in SIDES:
            rail(m,(x+s*width,mid-half,h+1.034),(x+s*width,mid+half,h+1.034))
            rail(m,(x-width,mid+s*half,h+1.034),(x+width,mid+s*half,h+1.034))
            m.box(x+s*width,mid,h+.881,.136,2*half,.155,'yellow')
            m.box(x,mid+s*(half-.073),h+.427,2.24,.146,.543,'enamel')


def extruder(m,x,y,index):
    m.group('Extruder %d'%index)
    z=FLOOR+2.59
    # Motor and reduction gearbox are coaxial with the segmented barrel.
    def axis(a,b,r,k):m.rod((x,y+a,z),(x,y+b,z),r,k,40)
    for v in (-4.22,-2.67,-.52,1.78,3.69):
        m.box(x,y+v,FLOOR,2.22,.674,.223,'steel')
        for s in SIDES:
            m.box(x+s*.749,y+v,FLOOR+.22,.22,.39,1.44,'enamel')
            m.beam((x+s*.748,y+v,FLOOR+.749),(x,y+v,FLOOR+1.67),.172,.164,'gun')
        m.box(x,y+v,FLOOR+1.55,2.078,.498,.26,'green')
        m.box(x,y+v,FLOOR+1.75,1.213,.49,.53,'steel')
    for s in SIDES:m.box(x+s*.87,y,FLOOR+1.36,.243,9.283,.254,'jade')
    axis(-4.84,-3.49,.714,'jade')
    for k in range(18):
        t=k*tau/18
        m.rod((x+.714*cos(t),y-4.76,z+.714*sin(t)),(x+.714*cos(t),y-3.68,z+.714*sin(t)),.056,'enamel')
    axis(-3.58,-2.63,.918,'enamel')
    axis(-2.73,3.78,.746,'silver')
    for j in range(7):
        v=-2.57+j*.857
        axis(v,v+.769,.873,'stainless' if j%2 else 'bright')
        axis(v-.064,v+.041,.934,'gun')
        axis(v+.051,v+.093,.898,'brass')
        m.box(x+.839,y+v+.421,z-.231,.12,.42,.401,'steel',.035)
        m.roundpipe([(x+.876,y+v+.39,z),(x+1.156,y+v+.39,z),
                     (x+1.156,y+v+.39,z-1.293)],.045,'copper',.119)
    m.rod((x+1.155,y-2.48,z-1.293),(x+1.155,y+3.36,z-1.293),.093,'gun')
    axis(3.392,3.7,1.016,'enamel')
    axis(3.692,4.61,.734,'jade')
    union(m,(x,y+4.579,z),(0,1,0),.612,16)
    # Gravimetric hopper, inspection band and feed pipe from the service side.
    u=y-1.738
    m.cyl(x,u,z+.726,.279,1.26,'steel')
    collar(m,x,u,z+1.53,.407,'enamel',.353)
    m.cyl(x,u,z+1.931,.295,1.858,'stainless',44,1.313)
    m.cyl(x,u,z+3.786,1.313,.644,'bright',44)
    collar(m,x,u,z+3.821,1.365,'gun',.094)
    m.cyl(x,u,z+4.423,1.367,.159,'jade',44)
    m.roundpipe([(x,u,z+4.531),(x,u,z+5.758),(-2.68,u,z+5.758),(-2.68,u,4.116)],.164,'silver',.48)
    union(m,(x,u,z+4.935),(0,0,1),.168)
    # Enclosed pellet drop through a sleeve in the mezzanine into the bagger.
    m.cyl(x,y+4.114,5.53,.298,z-5.53,'stainless',28)
    collar(m,x,y+4.114,FLOOR+.07,.439,'jade',.151)
    for s in SIDES:
        m.box(x+1.51,y+s*4.05,FLOOR,.142,.139,1.229,'gun')
        m.box(x+1.51,y+s*4.05,FLOOR+1.18,.201,.863,.686,'enamel',.066)
        m.box(x+1.618,y+s*4.05,FLOOR+1.435,.027,.709,.332,'lightglass')
        for j in range(4):
            m.rod((x+1.61,y+s*4.05+j*.136-.221,FLOOR+1.315),
                  (x+1.68,y+s*4.05+j*.136-.221,FLOOR+1.315),.039,'red' if j==0 else 'yellow')


def sack(m,x,y,z):
    m.box(x,y,z,1.17,.787,.377,'reel',.115)
    for s in SIDES:m.box(x,y+s*.371,z+.116,1.13,.112,.083,'cloth')
    m.box(x+.576,y,z+.142,.029,.558,.09,'jade')


def packer(m,x,y,index):
    m.group('Packing line %d'%index)
    v=y+3.25
    m.roundpipe([(x,y+4.114,5.81),(x,y+4.114,5.398),(x,v,5.398),(x,v,4.781)],.293,'silver',.334)
    m.cyl(x,v,3.03,.286,1.598,'stainless',32,1.027)
    m.cyl(x,v,4.628,1.027,.433,'jade',36)
    m.cyl(x,v,2.556,.236,.668,'steel')
    for s in SIDES:
        for t in SIDES:
            u=x+s*1.168
            m.box(u,v+t*1.317,.165,.216,.195,5.088,'enamel')
            m.box(u,v+t*1.317,.163,.352,.331,.923,'yellow')
        m.box(u,v,4.772,.217,2.839,.366,'yellow')
        m.box(x,v+s*1.317,4.765,2.53,.19,.349,'jade')
        m.box(x,v+s*.445,2.33,1.461,.233,.293,'yellow')
        m.rod((x-.85,v+s*.715,3.01),(x+.85,v+s*.715,3.01),.189,'galv')
    m.box(x,v,1.42,1.151,.806,.872,'reel',.118,.75)
    m.box(x,v,2.272,.719,.487,.392,'cloth',.091)
    m.box(x+1.191,v-.854,2.152,.369,.617,1.126,'gun',.053)
    m.box(x+1.387,v-.854,2.667,.044,.504,.457,'cool')
    for j in range(6):
        u=x+1.382
        m.rod((u,v-.982+.242*(j%2),2.273+.119*(j//2)),(u+.061,v-.982+.242*(j%2),2.273+.119*(j//2)),.041,'yellow' if j else 'red')
    for i in range(22):
        u=y-1.373+.266*i
        m.rod((x-.834,u,1.322),(x+.834,u,1.322),.103,'galv',16)
    for s in SIDES:
        m.box(x+s*.88,y+1.415,1.099,.121,5.94,.347,'jade')
        for j in range(3):m.box(x+s*.88,y-1.17+j*2.56,.162,.137,.157,.988,'steel')
    for i in range(3):sack(m,x,y-1.03+1.093*i,1.426)
    # Filled bags in offset layers on paired timber pallets.
    for offset in (-.672,.675):
        u=x+offset
        for t in (-1,0,1):m.box(u+t*.497,y-3.531,.164,.13,2.56,.194,'oak')
        for j in range(9):m.box(u,y-4.71+j*.296,.356,1.323,.273,.069,'board')
        for j in range(6):
            for i in (-1,0,1):sack(m,u+.039*(j%2),y-3.532+i*.851,.427+j*.378)
    # Guided overhead pick head and vacuum pads over the stacker.
    for t in SIDES:
        m.box(x+1.48*t,y-3.245,.165,.171,.17,4.84,'gun')
        m.box(x+1.48*t,y-2.324,4.816,.225,5.42,.228,'yellow')
        m.box(x,y+t*2.54-2.324,4.81,3.1,.151,.205,'gun')
    m.box(x,y-2.76,5.03,3.229,.562,.304,'jade')
    m.cyl(x,y-2.76,3.47,.144,1.67,'silver')
    m.box(x,y-2.76,3.32,1.214,.715,.221,'steel')
    for s in SIDES:m.cyl(x+s*.41,y-2.76,3.207,.146,.144,'rubber')
    sack(m,x,y-2.76,2.834)


def lines(m,r,f):
    m.group('Finishing mezzanine')
    # Leave the return stair open through the deck and guard the stairwell.
    for l,r,b,a in [(-15.635,-9.61,f+.153,55.122),(-7.35,5.705,f+.153,55.122),
                    (-9.61,-7.35,f+.153,40.403),(-9.61,-7.35,45.117,55.122)]:
        m.box((l+r)/2,(b+a)/2,FLOOR-.376,r-l,a-b,.376,'slate')
    for x in (-9.61,-7.35):rail(m,(x,40.403,FLOOR),(x,45.117,FLOOR))
    rail(m,(-9.61,40.403,FLOOR),(-7.35,40.403,FLOOR))
    for j in range(-2,5):
        y=f+EXTENSION+.395+5.8*j
        for u in (-14.84,-6.94,-.035,5.422):
            m.box(u,y,.165,.309,.309,FLOOR-.52,'graphite')
            m.box(u,y,.164,.474,.483,.63,'yellow')
            m.beam((u,y,FLOOR-1.608),(u-1.07 if u>0 else u+1.07,y,FLOOR-.574),.186,.227,'steel')
        if j==2:
            m.box(-12.62,y,FLOOR-.63,6.03,.254,.311,'enamel')
            m.box(-.822,y,FLOOR-.63,13.06,.254,.311,'enamel')
        else:m.box(-4.965,y,FLOOR-.63,21.327,.254,.311,'enamel')
    conditioning(m)
    for i,y in enumerate(ROWS):
        extruder(m,LINE_X,y,i)
        packer(m,LINE_X,y,i)
        m.group('Material transfer %d'%i)
        m.box(-2.68,y-1.738,.165,3.16,3.31,4.11,'enamel',.135)
        m.box(-2.68,y-1.738,4.25,3.21,3.412,.137,'silver')
        for j in range(2):
            u=(-10.93,-9.81,-.25,1.63)[2*i+j]
            m.roundpipe([(u,f+1.64,3.51),(u,f+1.64,2.88-j*.51),
                         (-3.56+j*1.19 if i==0 else .355+j*.512,f+1.64,2.88-j*.51),
                         (-3.56+j*1.19 if i==0 else .355+j*.512,y-1.81+j*.607,2.88-j*.51),
                         (-3.23+j*1.19 if i==0 else -1.349,y-1.81+j*.607,2.88-j*.51)],.106,'stainless',.242)
        for j in range(3):
            for s in SIDES:
                m.box(LINE_X+s*1.41,y-3.874+j*3.83,6.531,.228,3.515,.114,'cool')
                m.box(LINE_X+s*1.41,y-3.874+j*3.83,16.422,.228,3.515,.114,'cool')
        for j in range(2):
            for t in range(3):pallet(m,-11.221+j*1.33,y+t-1.25,.167)
    # Take-away belt aligned with the first roller inside the rear wall.
    m.group('Packing take-away')
    m.box(-1,50.575,.705,.989,6.788,.095,'rubber')
    for t in SIDES:
        m.box(-1+t*.551,50.575,.576,.112,6.811,.237,'jade')
        for v in (47.41,49.49,51.77,53.714):m.box(-1+t*.551,v,.164,.112,.149,.435,'gun')
    for v in [50.1,51.61,53.21]:m.box(-1,v,.806,.792,1.084,.336,'reel',.093)
    stairs(m,-8.48,42.76,FLOOR,4)
    service_side(m)


def lighting(scene):
    # Real area lights inside both storeys. No painted window textures.
    for y in HALL_BAYS:
        for z in (6.38,16.27):
            light=bpy.data.lights.new('Line lighting','AREA')
            light.shape='RECTANGLE'
            light.size=3.54
            light.size_y=9.1
            light.energy=1820 if z>10 else 1180
            if y==HALL_BAYS[0]:light.energy*=.6
            light.color=(1,.942,.851)
            o=bpy.data.objects.new('Line lighting',light)
            scene.collection.objects.link(o)
            o.location=(3.93,y,z)


def service_side(m):
    m.group('Dosing and control cabinets')
    for i in range(6):
        x=-13.694+1.363*i
        m.box(x,52.21,FLOOR,1.321,1.149,3.041,'enamel',.055)
        m.box(x,52.788,FLOOR+.21,1.222,.096,2.71,'bright')
        m.box(x,52.863,FLOOR+1.284,.815,.102,.665,'gun')
        m.box(x,52.922,FLOOR+1.354,.673,.034,.498,'lightglass')
        for j in range(5):m.box(x,52.855,FLOOR+.39+j*.108,.78,.05,.038,'steel')
        m.cyl(x+.438,52.264,FLOOR+3.021,.077,.352,'teal')
    for v in ROWS:
        for dy in (-1.96,1.96):
            x=-12.73
            y=v+dy
            m.cyl(x,y,FLOOR+.239,.268,2.043,'steel',24,1.312)
            m.cyl(x,y,FLOOR+2.28,1.312,3.166,'silver',36)
            for h in (2.31,5.4):collar(m,x,y,FLOOR+h,1.381,'jade',.189)
            for s in SIDES:
                m.box(x+s*1.235,y,FLOOR,.218,.324,2.32,'gun')
            m.roundpipe([(x,y,FLOOR+.312),(x,y,FLOOR+.154),(-10.517,y,FLOOR+.154),
                         (-10.517,y,15.27),(-2.68,y,15.27),(-2.68,v-1.738,15.27)],.125,'inox',.221)
    for i in range(2):
        m.box(-2.68,54.27-.64*i,12.37,1.093,.606,.648,'jade')
        m.roundpipe([(-2.68,54.27-.64*i,12.38),(-2.68,54.27-.64*i,11.86-i),
                     (-2.68,47.537,11.86-i)],.149,'silver',.278)


def conditioning(m):
    """Dedicated resin dryers, inlet filters and transfer blowers in the new bay."""
    m.group('Resin conditioning')
    for i,dy in enumerate((-2.46,2.46)):
        x=2.73
        y=HALL_BAYS[0]+dy
        # Stainless hopper above the blower skid, with sight glass and insulated ducts.
        m.cyl(x,y,FLOOR+1.013,.317,2.091,'stainless',36,1.435)
        m.cyl(x,y,FLOOR+3.098,1.435,3.921,'stainless',48)
        m.oval(x,y,FLOOR+7.017,1.435,1.435,.481,'bright',48)
        for h in (3.16,6.893):collar(m,x,y,FLOOR+h,1.49,'jade',.201,16)
        for j in (1,2,3):m.cyl(x,y,FLOOR+3.127+j*.947,1.448,.036,'steel',48)
        m.box(x+1.437,y,FLOOR+3.742,.122,.259,2.391,'enamel')
        m.box(x+1.506,y,FLOOR+3.845,.033,.127,2.171,'lightglass')
        for s in SIDES:
            m.box(x,y+1.371*s,FLOOR+2.882,1.95,.195,.266,'enamel')
            for t in SIDES:
                m.box(x+.891*t,y+1.371*s,FLOOR,.194,.201,3.153,'gun')
                m.box(x+.891*t,y+1.371*s,FLOOR,.331,.346,.124,'galv')
        m.roundpipe([(x,y,FLOOR+7.281),(x,y,15.714),(-1.19,y,15.714),
                     (-1.19,y,5.336),(x,y,5.336),(x,y,3.921)],.204,'inox',.431)
        m.cyl(x,y,FLOOR+.456,.212,.694,'silver')
        union(m,(x,y,FLOOR+.957),(0,0,1),.21)
        m.roundpipe([(x,y,FLOOR+.497),(-1.71-i*.5,y,FLOOR+.497),
                     (-1.71-i*.5,ROWS[i]-1.738,FLOOR+.497),(-2.68,ROWS[i]-1.738,FLOOR+.497)],.131,'silver',.226)
        m.box(x,y,.165,3.61,3.54,.29,'concrete')
        m.box(x,y,.451,3.431,3.411,.232,'enamel')
        m.box(x,y,2.72,3.171,2.67,1.651,'pearlCase',.092)
        for s in SIDES:
            for t in SIDES:
                m.box(x+s*1.46,y+t*1.139,.63,.198,.199,2.1,'graphite')
                m.box(x+s*1.46,y+t*1.139,.67,.219,.221,.48,'yellow')
            m.box(x+s*1.46,y,2.544,.198,2.584,.191,'enamel')
            for j in range(7):
                m.box(x+s*1.609,y,3.02+j*.14,.085,1.756,.066,'steel')
        drive(m,x,y,1.593,'jade',2.33,.673)
        m.box(x,y,.682,2.61,1.504,.465,'steel')
        for t in SIDES:
            m.roundpipe([(x,y+t*.51,1.592),(x,y+t*.879,1.592),(x,y+t*.879,2.83)],.109,'silver',.14)
            union(m,(x,y+t*.879,2.14),(0,0,1),.115)
        m.box(x+1.618,y+.996,3.11,.143,.486,.789,'gun')
        m.box(x+1.699,y+.996,3.437,.037,.369,.363,'cool')
        for z in (6.474,16.371):
            m.box(x,y,z,.251,3.637,.121,'cool')
        for side in SIDES:
            m.box(-10.53,y+side*.693,.165,3.427,1.141,2.48,'enamel',.073)
            m.box(-10.53,y+side*.693,2.624,3.488,1.16,.162,'galv')
            m.box(-10.53,y+side*.693,FLOOR,3.134,1.23,2.711,'pearlCase',.072)
