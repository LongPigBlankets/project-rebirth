"""South court. All three feed pumps take suction from the first rack header."""
from equipment import *

palette.update(presscoat='FFCA09',motorcoat='225AA1')
metals.update(('presscoat','motorcoat'))
YELLOW='presscoat'


def feed_skid(m,x,y):
    m.group('Slurry pump %g'%x)
    p=-58.41
    plinth(m,x,p,3.62,1.64)
    # Motor, guarded shaft and foot-mounted volute.
    drive(m,x+.66,p,1.14,'motorcoat',1.75,.49)
    for u in [-.92,.19,1.14]:
        for sign in SIDES:
            m.box(x+u,p+sign*.27,.49,.49,.24,.36,'navy',.025)
            m.cyl(x+u+.17,p+sign*.315,.85,.046,.06,'galv',6)
    for a,b,r,k in [(-.62,-.22,.25,YELLOW),(-1.23,-.55,.47,'navy'),
                    (-1.21,-.86,.575,'motorcoat'),(-1.25,-1.18,.54,'steel')]:
        m.rod((x+a,p,1.14),(x+b,p,1.14),r,k,24)
    for i in range(10):
        q=tau*i/10
        m.rod((x-1.28,p+.47*cos(q),1.14+.47*sin(q)),
              (x-1.24,p+.47*cos(q),1.14+.47*sin(q)),.039,'silver',6)

    # Tuck the suction beneath the left rail, outboard of the end feet.
    a=x-2.50
    m.roundpipe([(x-1.63,-40.574,5.856),(x-1.63,-40.574,1.14),
                 (x-1.63,-41.83,1.14),(a,-41.83,1.14),
                 (a,p,1.14),(x-1.23,p,1.14)],.139,'inox',.32)
    for v in [p+.54,-54,-49,-44]:
        m.box(a,v,.108,.32,.34,.24,'concrete')
        m.box(a,v,.346,.13,.14,.67,'gun')
        m.rod((a,v-.055,1.14),(a,v+.055,1.14),.17,'steel',16)
    for u in [-1.49,-1.94]:
        m.rod((x+u,p,1.14),(x+u+.107,p,1.14),.22,'steel',20)
    m.cyl(x-1.82,p,1.14,.065,.45,'brass')
    valve(m,x-1.82,p,1.59,.182,'red','Z')

    # Discharge runs into the fixed head. The lower filtrate ports join
    # a separate collector with an isolation wheel and floor return.
    m.roundpipe([(x-1.03,p,1.49),(x-1.03,p,2.61),(x,p,2.61),
                 (x,y-6.64,2.61)],.132,'inox',.312)
    collar(m,x-1.03,p,1.95,.198,'steel',.122,6)
    m.cyl(x-.55,p,2.61,.033,.34,'brass')
    dial(m,x-.55,p,3.06,.151)
    v=y-7.47
    m.roundpipe([(x-1.23,y-6.64,1.52),(x-1.23,v,1.52),
                 (x+1.23,v,1.52),(x+1.23,y-6.64,1.52)],.107,'inox',.27)
    m.cyl(x+.8,v,.11,.107,1.41,'inox')
    collar(m,x+.8,v,.84,.178,'gun',.18,6)
    m.rod((x+.8,v,.84),(x+.8,v-.29,.84),.038,'brass')
    valve(m,x+.8,v-.29,.84,.144)
    for u,h,r in [(-1.23,1.52,.19),(1.23,1.52,.19),(0,2.61,.275)]:
        for t,k in [(6.91,'gun'),(7.04,'steel')]:
            m.rod((x+u,y-t,h),(x+u,y-t+.105,h),r,k,24)
        for j in range(8):
            q=tau*j/8
            a=x+u+.834*r*cos(q)
            z=h+.834*r*sin(q)
            m.rod((a,y-7.038,z),(a,y-7.083,z),.024,'silver',6)
    # Guard the exposed suction valve at the approach to the skid.
    m.box(x-2.52,p-.59,.108,.298,.29,.087,'gun')
    m.cyl(x-2.52,p-.59,.186,.082,.968,YELLOW,16)
    m.cyl(x-2.52,p-.59,.98,.084,.097,'graphite',16)


def press(m,x):
    y=-49.47
    m.group('Filter press %g'%x)
    plinth(m,x,y,4.62,14.34)
    # Closed side girders with a replaceable running strip under each ear.
    for s in SIDES:
        u=x+s*2.074
        m.box(u,y,2.23,.321,13.62,.58,YELLOW,.029)
        for h in [2.17,2.79]:
            m.box(u,y,h,.433,13.69,.071,YELLOW)
        m.box(u,y,2.86,.298,12.4,.055,'steel')
        rail(m,(x+s*2.77,y-6.91,.108),(x+s*2.77,y+6.91,.108),k=YELLOW)
        # Slotted floor drain on the aisle side of each guard.
        m.box(x+s*3.08,y,.107,.365,14.42,.017,'iron')
        for j in range(76):
            m.box(x+s*3.08,y-7.125+j*.19,.124,.35,.054,.014,'steel')
        v=y+s*6.51
        m.box(x,v,1.19,3.66,.614,2.85,'gun',.091)
        for h in [1.19,2.15,3.58]:
            m.box(x,v+s*.332,h,4.38,.168,.267,YELLOW,.045)
        for dx in [-1.19,-.613,.613,1.19]:
            m.box(x+dx,v+s*.364,2.417,.097,.167,1.163,'steel')
        for sign in SIDES:
            a=x+sign*1.938
            m.box(a,v,.49,.72,1.03,.188,'ochre',.04)
            m.box(a,v,.674,.575,.661,3.41,YELLOW,.071)
            m.box(a,v+s*.375,.68,.144,.17,3.39,YELLOW)
            for h in [1.84,2.51,3.29]:
                m.rod((a,v+s*.43,h),(a,v+s*.54,h),.097,'gun',6)
            for dx in [-.24,.24]:
                m.cyl(a+dx,v+s*.423,.673,.052,.078,'steel',6)

    # The narrow dark gaskets contact the next plate. Recessed borders
    # leave a shadow line against the satin faces when the pack is closed.
    pitch=.248
    start=-6.203
    for j in range(42):
        v=y+start+(j+.5)*pitch
        m.box(x,v,1.24,3.43,pitch,2.715,'gun')
        m.box(x,v,1.17,3.615,.19,2.861,'galv' if j%2 else 'inox',.041)
        m.box(x,v,4.026,3.325,.089,.053,'silver',.019)
        for s in SIDES:
            m.box(x+s*1.798,v,1.32,.047,.097,2.54,'steel')
            m.box(x+s*2.009,v,2.915,.517,.143,.197,'galv',.021)
            m.box(x+s*2.25,v,2.937,.087,.145,.118,'gun')
    # Sliding follower and polished piston. The cylinder projects through
    # the rear crosshead to give the ram room to retract.
    end=y+start+42*pitch
    m.box(x,end+.19,1.17,3.665,.38,2.934,YELLOW,.072)
    for s in SIDES:
        m.box(x+s*2.023,end+.19,2.915,.51,.393,.32,YELLOW)
    for a,b,r,k in [(end+.38,y+6.14,.364,'bright'),(y+6.02,y+7.87,.478,'gun'),
                    (y+5.91,y+6.09,.528,'steel'),(y+7.77,y+7.935,.507,YELLOW)]:
        m.rod((x,a,2.61),(x,b,2.61),r,k,32)
    feed_skid(m,x,y)


def control_room(m):
    x,y=11.407,-51.313
    f,b=y-6.17,y+6.17
    l,r=x-4.22,x+4.22
    m.group('Control room / folded panels and ribbon windows')
    m.box(x,y,.102,8.61,12.51,.358,'concrete',.044)
    m.box(x,y,.457,8.47,12.37,.058,'slate')
    open_wall(m,0,f,l,r,.51,4.36,'ivory',[(x,1.53,7.67,2.22,10,3)])
    for s in SIDES:
        u=x+s*4.22
        open_wall(m,s,u,f,b,.51,4.36,'ivory',[(y,1.53,11.43,2.22,15,3)])
        for v in [b,f]:
            m.box(u,v,.51,.22,.22,3.86,'steel')
        m.box(u,y,1.42,.31,11.64,.082,'duck')
        for v in [y-1.895,y+1.895]:
            m.box(u,v,1.51,.19,.089,2.27,'graphite')
    m.box(x,f,1.42,7.85,.31,.082,'duck')
    m.box(x,f,3.88,8.16,.4,.096,'duck')
    for u in [x-1.52,x+1.52]:
        m.box(u,f,1.51,.19,.089,2.27,'graphite')
    # Rear personnel door leaves the front observation band uninterrupted.
    for a,c in [(l,x-.63),(x+.63,r)]:
        wall(m,(a+c)/2,b,.51,c-a,3.85,'ivory',trim=False)
    wall(m,x,b,2.88,1.26,1.48,'ivory',trim=False)
    m.box(x,b,.51,1.26,.153,2.37,'gun')
    m.box(x,b+.08,.52,1.12,.052,2.29,'duck')
    m.box(x,b+.114,1.81,.68,.026,.649,'glass')
    m.box(x+.39,b+.155,1.54,.181,.092,.048,'brass')
    for i in range(3):
        m.box(x,b+.235+i*.32,.107,1.49,.33,(3-i)*.136,'concrete',.018)
    for s in SIDES:
        rail(m,(x+s*.728,b+.107,.514),(x+s*.728,b+1.04,.12),k=YELLOW)
        # Observation desks, luminous screens and interior lighting strips.
        a=x+s*1.77
        m.box(a,f+1.71,.51,2.97,.91,.878,'gun')
        m.box(a,f+1.71,1.38,3.11,1.01,.089,'steel')
        for j in [-1,0,1]:
            u=a+j*.931
            m.box(u,f+1.86,1.46,.097,.124,.445,'gun')
            m.box(u,f+1.86,1.738,.864,.12,.546,'graphite',.036)
            m.box(u,f+1.794,1.79,.759,.022,.42,'lightglass')
            for k in range(4):
                m.box(u-.25+.147*k,f+1.78,1.852,.063,.01,.059*(k+1),'cool')
        for j in range(3):
            m.box(a,y-3.71+j*3.71,4.237,.15,2.46,.091,'cool')
    rail(m,(x+.64,f-.45,.11),(r,f-.45,.11),k=YELLOW)
    for u in [l+.78,l+1.666]:
        m.box(u,f-.197,.11,.766,.313,1.171,'galv',.031)
        m.box(u+.251,f-.36,.72,.043,.054,.188,'gun')
    cabin_roof(m,x,y)


def cabin_roof(m,x,y):
    m.group('Control room / rear fall, flashing and air handler')
    # Low mono-pitch sheets fall 1 in 48 to a rear box gutter.
    slope=-atan2(1,48)
    m.box(x,y,4.322,8.78,12.7,.066,'gun')
    for i in range(12):
        a=x+(i-5.5)*.73
        m.rot(a,y,4.538,.73,12.783,.102,'zincpanel',(slope,0,0))
        m.rot(a-.353,y,4.61,.043,12.783,.071,'zincseam',(slope,0,0))
    for s in SIDES:
        m.box(x+s*4.38,y,4.327,.125,12.82,.414,'ivory')
        m.box(x+s*4.38,y,4.734,.173,12.85,.055,'steel')
        m.box(x,y+s*6.376,4.331,8.796,.119,.386 if s<0 else .093,'ivory')
    m.box(x,y-6.38,4.712,8.86,.172,.064,'steel')
    g=y+6.513
    m.box(x,g,4.254,8.84,.242,.096,'galv')
    m.box(x,g+.111,4.346,8.84,.042,.124,'steel')
    for s in SIDES:
        u=x+s*4.003
        m.cyl(u,g,.107,.083,4.17,'steel')
        for h in [.4,2.1,4.02]:
            m.box(u,g-.137,h,.116,.33,.069,'gun')
            m.cyl(u,g,h,.103,.069,'gun')
    m.box(x,y,4.51,2.58,2.3,.228,'gun')
    m.box(x,y,4.718,2.73,2.43,.099,'silver')
    m.box(x,y,4.814,2.4,2.09,.842,'galv',.041)
    for j in range(7):
        m.rot(x,y-1.068,4.932+j*.103,2.166,.114,.052,'gun',(-.29,0,0))
    m.box(x,y,5.646,2.48,2.17,.118,'zincpanel',.04)
    m.cyl(x,y,5.746,.818,.136,'steel',36)
    m.cyl(x,y,5.875,.744,.017,'gun',36)
    for i in range(-7,8):
        w=sqrt(.754**2-(i*.094)**2)
        m.box(x,y+i*.094,5.895,w*2,.023,.026,'galv')


def front(m):
    for x in [-12.13,-4.59,2.95]:
        press(m,x)
    control_room(m)
