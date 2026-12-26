"""Lathe outfeed. Two side discharge skids share the manufacturing port roller bed."""
from fabrication import line, transfer
from manufacturing_machines import *

CENTRES=(-4.38,8.35)
Y=3.68
SCALE=.59
LIFT=1.38
AXIS=.11+LIFT+(3.42-.11)*SCALE
SHIFT=.36
END=1.31
SLOPE=.211
LAND=2.324
FPS=24
FRAMES=204
SHOW=108

def outfeed(m):
    transfer(m,-10.128,False)
    m.group('Powered roller bed')
    for side in SIDES:
        m.box(2.95,1.384*side,1.14,25.93,.147,.372,'gantry')
        for j in range(26):
            u=-9.66+j
            m.rod((u,1.44*side,1.318),(u,1.495*side,1.318),.059,'steel',6)
    for x in (-9.31,2.3,14.331):
        m.box(x,-1.64,.11,.788,.687,.553,'ironcast')
        m.box(x,-1.52,.663,.614,.441,.617,'drawblue')
        drive(m,x,-1.94,.908,'enamelDark',.96,.264)
    for i,x in enumerate(CENTRES):
        line(m,x,Y,SCALE,pi,'lathe',i,lift=LIFT,unload=True)
        m.group('Raised beds')
        m.box(x,Y,.11,11.34,2.35,LIFT,'ironcast',.083)
        for j in range(5):
            u=x+(j-2)*2.224
            m.box(u,Y-1.192,.284,2.106,.062,.936,'enamelDark',.07)
            for k in range(4):m.box(u,Y-1.226,.407+.158*k,1.789,.042,.062,'gun')
        # Rear service deck on the control side, reached by a fixed stair.
        deck(m,x-5.71,x+5.71,Y+1.134,Y+3.119,1.49,'lr')
        rail(m,(x-4.482,Y+3.119,1.49),(x+5.71,Y+3.119,1.49),k='gantry')
        for dx in (-5.5,-2,2,5.5):
            m.box(x+dx,Y+2.947,.11,.171,.171,1.246,'gun')
        m.box(x-5.125,Y+1.937,.11,1.15,1.69,1.38,'steel')
        for j in range(8):
            m.box(x-5.125,Y+3.251+j*.263,.11,1.152,.268,(8-j)*.163,'steel')
        skid(m,x-SHIFT,i)

def skid(m,x,i):
    # Two rails at different elevations support the unequal journal diameters.
    m.group('Discharge guides')
    for u,r in ((x-2.01,.47*SCALE),(x+1.382,.855*SCALE)):
        def height(v):return AXIS+(v-Y)*SLOPE-r*hypot(1,SLOPE)
        for side in SIDES:
            v=Y if side==1 else END
            m.box(u,v,height(v)-.152,.564,.137,.135,'gantry')
        angle=atan2(SLOPE,1)
        for dz,w,h,k in ((-.132,.468,.19,'gantry'),(-.035,.336,.07,'machined')):
            m.rot(u,(Y+END)/2,height((Y+END)/2)+dz,w,(Y-END)*hypot(1,SLOPE),h,k,(angle,0,0))
        m.box(u,2.05,.11,.292,.326,height(2.05)-.275,'drawblue')
        m.box(u,2.05,.11,.556,.536,.155,'steel')
        m.beam((u,2.05,1.631),(u,END+.101,height(END)-.188),.159,.165,'steel')
        # Colour-coded bearing housings and sliding stop pins.
        v=1.656
        for side in SIDES:
            m.box(u+side*.274,v,height(v)-.487,.118,.277,.468,'gun')
        m.cyl(u,v,height(v)-.943,.146,.789,'enamelDark',20)
        m.cyl(u,v,height(v)-.24,.182,.133,'steel',20)
        m.group('Stop pins %d'%i)
        m.cyl(u,v,height(v)-.451,.103,.811,'inox',16)
        m.cyl(u,v,height(v)+.223,.119,.143,'gantry',16)
        m.group('Discharge guides')
    for s in SIDES:
        a=x+3.23*s
        m.beam((a,END,2.896),(a,2.81,3.318),.097,.424,'gantry')
        m.box(a,2.101,.11,.155,.212,3.013,'gun')
        m.box(a,2.101,.11,.376,.376,.13,'steel')
    m.group('Carrier %d'%i,(x,0,1.52))
    m.box(x,0,1.52,6.324,1.311,.129,'drawblue',.065)
    for s in SIDES:m.box(x,s*.62,1.56,6.218,.087,.119,'gantry')
    for u,r in ((x-2.01,.47*SCALE),(x+1.382,.855*SCALE)):
        h=LAND-r*hypot(1,.5)
        m.box(u,0,1.649,.723,1.188,h-1.649,'ironcast')
        for s in SIDES:
            m.rot(u,s*.258,h+.08,.731,.59,.103,'gantry',(s*atan2(.5,1),0,0))

def pose(ob,field,value,f):
    setattr(ob,field,value)
    ob.keyframe_insert(data_path=field,frame=f)

def motion(sc):
    sc.render.fps=FPS
    sc.frame_start=1
    sc.frame_end=FRAMES
    for i,x in enumerate(CENTRES):
        prefix='Shop %02d / '%i
        shaft=sc.objects[prefix+'Finished shaft']
        chuck=sc.objects[prefix+'Lathe / spindle and turning %d'%i]
        tail=sc.objects[prefix+'Lathe / sliding tailstock %d'%i]
        pins=sc.objects['Stop pins %d'%i]
        carrier=sc.objects['Carrier %d'%i]
        tool=sc.objects[prefix+'Lathe / tool carriage %d'%i]
        home=tool.location.copy()
        def ease(t):
            t=min(1,max(t,0))
            return t*t*(3-2*t)
        # Downstream tray leaves first. Hold the next shaft clear until its path is free.
        for f in range(1,FRAMES+1):
            t=f-(39 if i==0 else 0)
            advance=SHIFT*ease((t-21)/8)
            turn=tau*min(1,(f-1)/(12 if i else 51))
            pose(chuck,'rotation_euler',(turn,0,0),f)
            pose(tool,'location',home+Vector((0,.81*ease((t-12)/8),0)),f)
            pose(tail,'location',(-.753*ease((t-13)/8),0,0),f)
            pose(pins,'location',(0,0,-.518*ease((t-57)/5)),f)
            # The stop holds the work until the cradle is in position.
            roll=1.525*min(1,max(0,(t-29)/27))**2
            roll+=(Y-END-1.525)*min(1,max(0,(t-61)/21))**2
            fall=min(1,max(0,(t-82)/7))
            v=Y-roll-END*fall
            h=AXIS-SLOPE*roll
            z=h-(h-LAND)*fall**2
            # Accelerate smoothly and deliver the loaded carrier into the core.
            # Queue at one carrier pitch. Neither tray passes through the other.
            stop=20.65 if i else 13.406
            travel=(stop-x+SHIFT)*ease((t-92)/(73 if i==0 else 67))
            pose(shaft,'location',(x-advance+travel,v,z),f)
            pose(shaft,'rotation_euler',(turn+(Y-v)/.412,0,0),f)
            pose(carrier,'location',(x-SHIFT+travel,0,1.52),f)
    for f in range(1,FRAMES+1):
        sc.frame_set(f)
        a,b=(sc.objects['Carrier %d'%i].location.x for i in (0,1))
        assert b-a>6.324 and b+3.162<23.84
        for i in (0,1):
            carrier=sc.objects['Carrier %d'%i]
            shaft=sc.objects['Shop %02d / Finished shaft'%i]
            if f>=(128 if i==0 else 89):
                assert (shaft.location-carrier.location-Vector((0,0,LAND-1.52))).length<.0001
    sc.frame_set(SHOW)
