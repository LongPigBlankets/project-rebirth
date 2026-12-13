"""One continuous binding cord with a reef knot, in local pipe coordinates.

Crossing layout adapted from CountingPine's public-domain Square_knot.svg:
https://commons.wikimedia.org/wiki/File:Square_knot.svg
The two return bights alternate in depth at the six diagram crossings.
"""
import math

def smooth(points,steps=12):
    out=[]
    for j in range(len(points)-1):
        a,b,c,d=points[max(0,j-1)],points[j],points[j+1],points[min(len(points)-1,j+2)]
        for k in range(steps):
            t=k/steps
            out.append(tuple(.5*(2*b[i]+(-a[i]+c[i])*t+(2*a[i]-5*b[i]+4*c[i]-d[i])*t*t+(-a[i]+3*b[i]-3*c[i]+d[i])*t*t*t) for i in range(3)))
    return out+[points[-1]]

def reef_binding(x,h,radius,lod='near'):
    steps={'near':32,'medium':20,'far':12}[lod];scale=.00010;depth=.0055
    def bezier(points):
        return [tuple(sum(math.comb(3,j)*(1-t)**(3-j)*t**j*points[j][axis] for j in range(4)) for axis in range(2)) for t in [i/steps for i in range(steps+1)]]
    # Red: left standing part -> right bight -> left free end. Blue is its
    # mirror. The central diagonals pass blue-over-red; both side crossings
    # pass red-over-blue. Depth switches occur between crossings.
    red2=[(96,224),(224,224)]
    red2+=bezier([(224,224),(272,224),(288,304),(352,304)])[1:]
    red2+=bezier([(352,304),(384,304),(416,272),(416,240)])[1:]
    red2+=[(416,96)]
    red2+=bezier([(416,96),(416,64),(384,32),(352,32)])[1:]
    red2+=bezier([(352,32),(288,32),(272,112),(224,112)])[1:]
    red2+=[(96,112)]
    # Resample long straight segments, too, so cross-section transport remains
    # stable and every LOD retains the six crossings.
    def make(mirror):
        pts=[]
        for a,b in zip(red2,red2[1:]):
            count=max(1,math.ceil(math.dist(a,b)/8))
            for i in range(count):pts.append(tuple(a[k]+(b[k]-a[k])*i/count for k in range(2)))
        pts.append(red2[-1]);out=[]
        for u,v in pts:
            t=.5*(1+math.cos(math.pi*(u-296)/115)) if abs(u-296)<115 else 0
            z=.1165+depth*(1-2*t)
            if mirror:u=592-u;z=.233-z
            out.append((x+(v-168)*.00009,h+(u-296)*scale,z))
        return out
    red,blue=make(False),make(True)
    # Two snug turns with a small front gap leaves room for the knot itself.
    turn=[];count={'near':280,'medium':168,'far':112}[lod]
    for i in range(count+1):
        t=math.pi/2+.28+(math.tau*2-.56)*i/count;a=x-.008+.024*i/count
        r=radius(a,t)+.0085;turn.append((a,h+r*math.cos(t),r*math.sin(t)))
    # Align the loaded legs with the circumferential pull. Short, straight
    # approaches replace the old sideways hooks; only the free ends droop.
    def line(a,b,n=12):return [tuple(a[k]+(b[k]-a[k])*i/n for k in range(3)) for i in range(n+1)]
    left=line(red[0],turn[0])
    right=line(turn[-1],blue[0])
    tail_left=smooth([red[-1],(x-.007,h-.031,.1215),(x-.011,h-.047,.1225),(x-.013,h-.060,.1225)],12)
    tail_right=smooth([blue[-1],(x-.012,h+.030,.1215),(x-.025,h+.031,.1225),(x-.031,h+.021,.1225)],12)
    parts=[list(reversed(tail_left)),list(reversed(red)),left,turn,right,blue,tail_right]
    full=parts[0][:]
    for p in parts[1:]:
        assert math.dist(full[-1],p[0])<1e-10
        full.extend(p[1:])
    return full,{'red':red,'blue':blue,'reference':'Square_knot.svg'}
