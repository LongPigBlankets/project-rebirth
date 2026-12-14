"""Bungalow masonry and lapped tile roof. Coordinates in metres, Z up."""
from random import Random

BRICKS=('B57050','CB7854','AD5D42','C07752','B46B4E','925C44','B46A45')
TILES=('A65F42','A46A4B','985D42','9F6749','B4714C','A45B40','8E5B46')
TIMBER='wood_936B47'
MORTAR='6F6051'


def hearth(m):
    rng=Random(318)
    # A recessed firebox with separate jambs, a projecting lintel and a soot bed.
    m.box(.716,.07,.24,1.34,.21,1.17,'211B19')
    m.box(.716,-.26,.24,1.57,.84,.099,'concrete_B5A58E')
    for x in (.145,1.288):
        m.box(x,-.094,.32,.285,.61,1.08,'brick_98422B',.018)
    m.box(.716,-.17,1.21,1.4,.45,.18,'brick_773D28')
    if m.near:
        for j in range(7):
            for x in (.145,1.288):
                m.box(x,-.412,.34+j*.127,.28,.046,.115,'brick_'+rng.choice(BRICKS),.008)
        for j in range(9):
            m.box(.103+j*.154,-.416,1.206,.143,.05,.172,'brick_'+rng.choice(BRICKS))
        for i in range(4):
            m.post((.36,-.18+i*.052,.37),(.97,-.27+i*.07,.405),.056,'312A22',sides=5)
    m.box(.716,-.034,1.38,1.56,.84,.15,TIMBER,.026)
    # Lay running bond on all four faces over a recessed, opaque core.
    m.box(.716,.064,1.52,1.269,.614,4.14,MORTAR if not m.far else 'brick_AD6845')
    count=31 if m.near else 16
    if not m.far:
        for j in range(count):
            z=1.52+j*4.14/count
            h=4.14/count-.013
            for side in [-1,1]:
                for axis,n in enumerate((4,2)):
                    width=(1.28,.63)[axis]
                    stagger=.5 if (j+axis)%2 else 0
                    for k in range(n+int(stagger)):
                        a=max(0,k-stagger)*width/n
                        b=min(n,k+1-stagger)*width/n
                        c=(a+b-width)/2
                        w=b-a-.015
                        v=side*((.315,.64)[axis]+rng.uniform(.002,.009))
                        color='brick_'+rng.choice(BRICKS)
                        if m.near:
                            if axis:
                                m.box(.716+v,.064+c,z,.035,w,h,color)
                            else:
                                m.box(.716+c,.064+v,z,w,.035,h,color)
                        else:
                            def p(t,d):
                                return (.716+v,.064+c+t,z+d) if axis else (.716+c+t,.064+v,z+d)
                            face=[p(-w/2,0),p(w/2,0),p(w/2,h),p(-w/2,h)]
                            m.poly(face if (side==1)==bool(axis) else face[::-1],color)
    m.box(.716,.064,5.57,1.37,.72,.105,'brick_88583E',.018)
    m.box(.716,.064,5.66,1.44,.79,.116,'concrete_DDCCB8',.035)
    for x in (.39,1.04):
        for lo,hi,r,c in [(5.77,6.19,.17,'clay_C68056'),(6.15,6.21,.199,'clay_B87350'),(6.21,6.215,.145,'281F19')]:
            m.post((x,.06,lo),(x,.06,hi),r,c,sides=10 if m.near else 6)


def roof(m):
    """Lay tiles from eave to ridge, exposing lips and broken battens."""
    rng=Random(672)
    def pitch(y): return 5.12-.59*abs(y-.17)
    def gable(x): return 4.16-.754*abs(x+3.17)

    def course(left,right,eave,top,profile,swap=False,torn=False):
        # Coordinates run along the eave, then up the pitch. Stagger the joints.
        def point(u,v,lift=0):
            return (v,u,profile(v)+lift) if swap else (u,v,profile(v)+lift)
        direction=1 if top>eave else -1
        rows=2 if m.far else round(abs(top-eave)/.29)
        step=(top-eave)/rows
        for j in range(rows):
            a=eave+j*step
            b=a+step
            end=right
            if torn and not m.far:
                end-=rng.choice([.16,.31,.61,.89,.57,.46,1.15])
            if swap:
                end=min(right,.17-(5.12-profile(b))/.59)
            def quad(u,v,d,h):
                face=[point(u,a,d),point(v,a,d),point(v,b,h),point(u,b,h)]
                return face if (direction==1)!=swap else face[::-1]
            if m.near:
                # Dark roofing felt shows between tiles and stops before the torn edge.
                support=end-(.29 if torn else .02)
                m.solid([quad(left,support,-.127,-.127),quad(left,support,-.029,-.029)],'443428')
                w=.258
                for i in range(int((end-left)/w)+2):
                    u=left+(i-.5*(j%2))*w
                    l=max(left,u)+.008
                    r=min(end,u+w)-.007
                    if r-l<.059: continue
                    if not swap and a<.17 and gable((l+r)/2)>profile((a+b)/2)+.087: continue
                    if torn and end-r<.45 and rng.random()<.36: continue
                    if torn and end-r<1.04 and rng.random()<.11: continue
                    shift=rng.uniform(-.022,.014)
                    lip=.056+rng.uniform(-.009,.018)
                    tile=[point(l,a+direction*shift,lip),point(r,a+direction*shift,lip+.005),
                          point(r,b,.005),point(l,b,.005)]
                    if (direction==1)==swap: tile.reverse()
                    m.poly(tile,'clay_'+rng.choice(TILES))
                    low=[(x,y,z-.059) for x,y,z in tile]
                    for k in (0,1,3) if (direction==1)!=swap else (2,1,3):
                        nxt=(k+1)%4
                        m.poly([low[k],low[nxt],tile[nxt],tile[k]],'clay_583827')
            else:
                m.solid([quad(left,end,-.114,-.114),quad(left,end,.062,.015)],
                        '5C4132','clay_'+rng.choice(TILES))

    course(-4.83,.22,-3.46,.17,pitch,torn=True)
    course(-4.83,.22,3.79,.17,pitch,torn=True)
    course(.22,4.82,3.79,2.36,pitch)
    # Small intersecting gable above the front window.
    m.poly([(-4.68,-3.23,2.99),(-1.66,-3.23,2.99),(-3.17,-3.23,4.13)],'plaster_FFFFFF')
    for side in (-1,1):
        x=-3.17+side*1.53
        course(-3.57,-1.4,x,-3.17,gable,swap=True)
        m.post((x,-3.56,2.96),(-3.17,-3.56,4.15),.09,TIMBER,sides=4)
    for a,b in [((-4.78,.17,5.2),(.08,.17,5.2)),((-3.17,-3.58,4.23),(-3.17,-1.48,4.23))]:
        n=round((abs(b[0]-a[0])+abs(b[1]-a[1]))/.39) if m.near else 1
        for j in range(n):
            def at(t):return tuple(u+(v-u)*t/n for u,v in zip(a,b))
            m.post(at(j),at(j+.96 if m.near else 1),.119,'clay_B5714E',tip=.103,sides=8 if m.near else 5)
    # Return fascia and timbers left exposed by the collapsed front pitch.
    m.post((-4.81,-3.45,2.94),(-.17,-3.45,2.94),.088,TIMBER,sides=4)
    if m.far: return
    for y in [-3.13,-2.67,-2.11,-1.58,-1.05,-.46,.19,.89,1.54,2.05]:
        m.post((-.9,y,pitch(y)-.151),(.3+rng.uniform(.09,.83),y,pitch(y)-.158),
               .067,TIMBER,sides=4)
    for x in [-.66,-.13]:
        m.post((x,-3.29,2.84),(x,.17,4.92),.113,TIMBER,sides=4)
    for x in [1.57,2.68,3.78,4.53]:
        m.post((x,3.55,2.91),(x,1.64+rng.random(),3.86),.112,TIMBER,sides=4)
    m.post((4.54,3.49,2.98),(4.54,.39,4.73),.102,TIMBER,sides=4)
    m.post((4.54,.39,4.73),(4.54,-.66,3.98),.082,TIMBER,sides=4)
    m.post((4.51,.53,1.91),(4.54,.39,4.73),.13,TIMBER,sides=4)
    m.post((4.51,.53,2.79),(4.54,2.24,3.65),.094,TIMBER,sides=4)
    m.post((4.51,.53,2.79),(3.29,.32,4.79),.081,TIMBER,sides=4)
    m.post((1.22,.17,4.91),(4.61,.39,4.73),.092,TIMBER,sides=4)
