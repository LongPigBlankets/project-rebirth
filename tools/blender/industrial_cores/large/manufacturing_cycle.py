"""Baked work cycle. All joint keys are local to pivots, with no driver dependency."""
from manufacturing_vertical import *
from math import acos
from robotics_line import arm

STEP=60
PERIOD=8*STEP
ORDER=(2,3,4,3,2,1,0,1)
FLOOR_Y=(-44,-35,-26,-17,-8,1,10)
def smooth(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def stop(t,i):
    k,u=divmod(t+16+3*STEP*i,STEP)
    current=ORDER[k%8]
    travel=smooth((u-32)/28)
    floor=current+(ORDER[(k+1)%8]-current)*travel
    touch=smooth(u/13)*smooth((32-u)/13)
    return floor,current,touch

def joints(sc,jig):
    masters=[sc.objects[n] for n in ('Arm base','Upper arm','Forearm','Wrist')]
    a,b,c=jig
    def key(o,prop,value,f):
        setattr(o,prop,value)
        o.keyframe_insert(data_path=prop,frame=f)
    def install(label,x,y,z,yaw,reach,engagement):
        nodes=[]
        for src in masters:
            ob=src.copy()
            ob.name=label+' / '+src.name
            sc.collection.objects.link(ob)
            nodes.append(ob)
        base,up,low,grip=nodes
        base.location=(x,y,z)
        base.rotation_euler.z=yaw
        for p,ob,v in ((base,up,a),(up,low,b-a),(low,grip,c-b)):
            ob.parent=p
            ob.location=v
        # Solve a two-link planar chain with vertical wrist. Fold back above
        # the gallery while the carrier moves, descend onto the fixture last.
        u,v=b-a,c-b
        for f in range(PERIOD+1):
            t=engagement(f)
            r=1.18+(reach-1.18)*smooth(t/.84)
            h=4.62+1.14*(1-smooth((t-.58)/.42))-a.z
            d=hypot(r,h)
            assert abs(u.length-v.length)<d<u.length+v.length
            theta=atan2(r,h)-acos((u.length**2+d*d-v.length**2)/(2*u.length*d))
            alpha=theta-atan2(u.x,u.z)
            beta=atan2(r-u.length*sin(theta),h-u.length*cos(theta))-atan2(v.x,v.z)-alpha
            key(up,'rotation_euler',(0,alpha,0),f+1)
            key(low,'rotation_euler',(0,beta,0),f+1)
            key(grip,'rotation_euler',(0,-alpha-beta,.52*(1-t)),f+1)
    for i,x in enumerate(LIFTS):
        car=sc.objects['Tower / carriage %d'%i]
        cable=sc.objects['Tower / suspension %d'%i]
        dock=sc.objects['Lift / platform %d'%(i+1)]
        for f in range(PERIOD+1):
            level=stop(f,i)[0]
            key(car,'location',(x,SY,1.03+level*P),f+1)
            key(cable,'scale',(1,1,TOP-1.6-(1.45+level*P)),f+1)
            phase=(f+i*120)%240
            z=1.03+16.38*smooth((phase-18)/84)*smooth((222-phase)/84)
            key(dock,'location',(*dock.location[:2],z),f+1)
        for j in range(5):
            def engage(t):
                _,level,amount=stop(t,i)
                return amount if j==level else 0.
            tx=x+(.12 if not i else .668)
            if i:install('East %d'%(j+1),16.03,SY,j*P,pi,16.03-tx,engage)
            else:install('North %d'%(j+1),tx,SY+4.57,j*P,-pi/2,4.57,engage)
    for j,y in enumerate(FLOOR_Y):
        install('Line %d'%j,5.52,y,0,pi,5.52-1.35,
                lambda f:smooth(.5+.5*cos(tau*(f/120+j/7))))
    from manufacturing_tools import tools
    tools(sc,key,PERIOD)
    for ob in masters:bpy.data.objects.remove(ob,do_unlink=True)
    sc.frame_start=1
    sc.frame_end=PERIOD
    sc.render.fps=24
    sc['cycle']='Working • two independent carriers, five handoffs, return. Hold frame 45 at idle.'
    for ob in sc.objects:
        if ob.animation_data and ob.animation_data.action:
            ob.animation_data.action.name='Working / '+ob.name
            for curve in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for point in curve.keyframe_points:point.interpolation='LINEAR'
    for i,j in enumerate(ORDER):sc.timeline_markers.new('Clamp L%d / R%d'%(j+1,ORDER[(i+3)%8]+1),frame=1+STEP*i)
    sc.frame_set(1)
