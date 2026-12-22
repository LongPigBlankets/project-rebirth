from industry import *

def hoist(m,x,y,z,w,reach,k='yellow',drop=2.49,heavy=False,prefix=''):
    m.group(prefix+'Overhead crane',(x,y,z))
    B=m.box;R=m.rod
    for a in (-1,1):
        B(x,y,z+.295*a,w,.447,.084,k)
        B(x+a*(w*.5-.19),y,z-.451,.414,1.115,.341,'gun')
    B(x,y,z-.27,w,.213,.564,k)
    for j in range(int(w/.869)):
        B(x-w*.5+.644+j*.869,y,z-.259,.061,.263,.537,k)
    if heavy:
        B(x,y+.596,z-.26,w,1.016,.171,'gun')
        rail(m,(x-w*.5,y+.972,z-.111),(x+w*.5,y+.972,z-.111),1.308,k)
        rail(m,(x-w*.5,y-.216,z+.315),(x+w*.5,y-.216,z+.315),1.01,k)
    m.group(prefix+'Winch',(reach,y-.469,z))
    X=reach
    B(X,y-.182,z-.437,1.881,.751,.188,'gun')
    motor(m,X+.904,y-.512,z-.302,.662,'blue' if m.t>3 else 'green')
    for a in [-1,1]:
        B(X+a*.572,y-.315,z-.337,.107,.741,.795,k)
        R((X+a*.512,y-.618,z+.09),(X+a*.617,y-.618,z+.09),.423,k,24)
    for i in range(21):
        u=X-.504+i*.048
        R((u,y-.618,z+.09),(u+.042,y-.618,z+.09),.326,'steel' if i%2 else 'gun',24)
    for a in [-1,1]:R((X+.256*a,y-.922,z+.069),(X+.143*a,y-.922,z-drop),.026,'black')
    Z=z-drop
    m.group(prefix+'Lifting hook',(X,y-.922,Z))
    B(X,y-.921,Z-.216,.518,.324,.482,k,.061,.78)
    R((X,y-1.139,Z),(X,y-.697,Z),.158,'gun')
    R((X,y-.922,Z-.202),(X,y-.922,Z-.465),.053,'iron')
    m.tube([(X+.145*sin(i*.27),y-.921,Z-.588+.145*cos(i*.27)) for i in range(18)],.053,'gun')
    for a in [-1,1]:m.rot(X+a*.126,y-1.099,Z-.138,.057,.044,.142,'iron',(0,.44,0))

def arm(m,x,y,z,a=1,s=1,k='food',name='Robot'):
    def pt(u,v,h):return x+s*a*u,y+s*v,z+s*h
    m.group(name+' base')
    m.box(x,y,z,1.329*s,1.269*s,.21*s,'steel',.087)
    m.cyl(x,y,z+.19*s,.546*s,1.189*s,'gun',16,.351*s)
    m.cyl(x,y,z+1.359*s,.507*s,.16*s,'steel')
    m.group(name+' shoulder',pt(0,0,1.51))
    m.cyl(*pt(0,0,1.499),.399*s,.398*s,k)
    joints=[(0,0,1.937),(.656,.021,3.251),(1.998,-.154,2.863),(2.342,-.187,2.299)]
    for i,j in enumerate(joints):
        u,v,h=j;r=[.34,.307,.241,.123][i]
        if i:
            m.group(name+' link '+str(i),pt(*joints[i-1]))
            m.beam(pt(*joints[i-1]),pt(*j),s*r*1.66,s*r*1.25,k)
            m.rod(pt(*joints[i-1]),pt(*j),s*r*.66,k,14,s*r*.51)
        for l,c,rad in [(.269,k,r),(.286,'gun',r*.733),(.299,'steel',r*.471)]:
            m.rod(pt(u,v-l,h),pt(u,v+l,h),s*rad,c,24)
        for n in range(6):
            t=tau*n/6
            m.rod(pt(u+.62*r*cos(t),v-.294,h+.62*r*sin(t)),pt(u+.62*r*cos(t),v-.303,h+.62*r*sin(t)),.024*s,'silver',6)
    m.group(name+' Cable')
    m.roundpipe([pt(-.28,.12,1.429),pt(-.451,.13,2),pt(.267,.121,3.69),pt(.832,.125,3.69),pt(2.187,.126,3.129),pt(2.377,.026,2.333)],.063*s,'black',.31*s)
    m.rod(pt(2.342,-.187,2.299),pt(2.53,-.188,2.018),.093*s,'silver',12,.04*s)

def cabinet(m,x,y,z,s=1,k='red'):
    B=m.box
    B(x,y,z,1.331*s,.718*s,1.19*s,k,.027)
    B(x,y,z+1.17*s,1.371*s,.765*s,.086*s,'gun')
    for i in range(5):
        B(x,y-.379*s,z+s*(.126+i*.202),1.216*s,.035,.184*s,k)
        B(x,y-.407*s,z+s*(.238+i*.202),1.091*s,.023,.046*s,'silver')

def markings(m,x,y,w,d):
    for a in [-1,1]:
        m.box(x+a*w*.5,y,.105,.098,d,.008,'yellow')
    for b in [-1,1]:m.box(x,y+b*d*.5,.105,w,.097,.008,'yellow')

def rack(m,x,y,z,h=2.453):
    B=m.box
    B(x,y,z,.897,1.08,h,'navy')
    for i in range(12):
        Z=z+.108+i*(h-.151)/12
        B(x,y-.538,Z,.786,.083,.143,'iron')
        for j in range(5):B(x-.305+j*.096,y-.59,Z+.033,.058,.017,.071,'gun')
        for j in range(3):B(x+.114+j*.086,y-.59,Z+.054,.026,.018,.029,'teal' if m.rand.random()<.47 else 'steel')

def east_facing(m):
    """Rotate the whole shop a quarter turn. Review camera follows the entrance."""
    def turn(p):return (-p[1],p[0],p[2])
    for part in m.parts.values():part.vertices=[turn(p) for p in part.vertices]
    m.pivots={k:turn(v) for k,v in m.pivots.items()}
    for ob in bpy.context.scene.objects:ob.location=turn(ob.location)

def gantry_rails(m,x,y,z,w,d,shade='gun'):
    for a in [-1,1]:
        X=x+a*w*.5
        m.box(X,y,z,.461,d,.185,shade)
        m.box(X,y,z+.174,.104,d,.146,'steel')
        for i in range(ceil(d/4)+1):
            Y=y+(d-.4)*(i/ceil(d/4)-.5)
            m.box(X,Y,.118,.22,.267,z-.11,shade)
            m.box(X,Y,.12,.478,.479,.512,'concrete')
            m.beam((X,Y,z-1.06),(X,Y+.84*(-1 if i else 1),z-.01),.116,.167,shade)
