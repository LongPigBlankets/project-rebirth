"""Cut switchbacks and branching footpaths from the existing approaches to mountain benches."""
from pathlib import Path
import sys
import json

import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

# Destination first. Both ends are 2 m cell centres in world metres. The
# fraction refers to the rise from the approach to the local crest.
# Survey points are (uphill, across) in metres from the approach. Each
# itinerary uses a different set of spurs, hollows and sheltered turnouts.
# name, goal, entry, fraction, pickup, terrace m², survey points
CLIMBS = [
    ("Northwest overlook", (-3751,-4995), (-3569,-4889), .50, True, 500, [
        (23,3),(42,29),(51,74),(83,78),(70,37),(70,-1),(82,-53),
        (113,-57),(99,-15),(107,23),(135,73),(154,69),(155,42),
        (134,-7),(132,-48),(156,-82),(179,-71),(163,-34),
        (171,5),(172,43),(193,51),(207,33)]),
    ("Valley lookout", (2223,-4515), (2211,-4389), .50, False, 350, [
        (18,-12),(29,-42),(50,-75),(62,-69),(44,-22),(45,3),
        (61,27),(57,47),(74,97),(99,102),(93,63),(77,36),
        (61,-11),(70,-29),(88,-20),(85,10),(99,63),
        (123,42),(99,0),(99,-44),(113,-84),(137,-67),(123,-32)]),
    ("Western spur", (-1053,-2063), (-1189,-2169), .75, False, 400, [
        (24,-2),(59,26),(79,71),(103,56),(93,24),(86,4),
        (106,-63),(135,-71),(123,-22),(115,1),(130,24),
        (128,73),(158,76),(149,24),(133,-8),(142,-36),
        (167,-52),(175,-28)]),
    ("Eastern shoulder", (2211,1157), (2091,1111), .50, False, 300, [
        (18,8),(28,38),(47,83),(69,83),(68,52),(53,21),(33,-17),
        (40,-52),(52,-86),(78,-86),(62,-52),(55,-21),
        (71,0),(72,35),(94,53),(108,28),(94,17),(91,1),
        (74,-30),(98,-72),(121,-62),(110,-30)]),
    ("Southeast pass", (3465,7715), (3331,7771), .50, True, 450, [
        (22,4),(43,-21),(45,-55),(66,-79),(80,-62),(65,-28),
        (70,13),(53,66),(74,78),(96,44),(91,16),(108,-12),
        (107,-56),(131,-69),(143,-42),(132,-21)]),
    ("Southern heights", (-4233,9603), (-4209,9491), .75, False, 350, [
        (21,-7),(19,-44),(29,-68),(44,-65),(43,-20),(26,24),
        (21,64),(45,70),(44,32),(57,5),(47,-12),(53,-41),
        (76,-47),(82,-9),(60,29),(75,51),(63,74),(78,106),
        (98,92),(88,43),(90,6),(86,-23),(98,-61),(124,-43)]),
]
# Foot spurs. Distances to the junction follow the parent track. A junction
# at the end of the route starts from the pickup apron itself. The remaining
# waypoints are local metres in the parent 320 m terrain patch.
FORKS = {
    0: ("Pine ledge",367,103.,350,[(162,67),(188,58),(181,34),(145,32),(115,51)]),
    1: ("West balcony",83,59.,300,[(63,181),(38,167),(35,144),(55,137)]),
    2: ("Juniper bench",418,54.,350,[(130,266),(112,241),(83,249),(79,273),(109,279)]),
    4: ("Upper lookout",None,121.,400,[(255,135),(284,150),(278,180),(249,193),(244,218),(269,239)]),
}

SPAN = 320
SIDE = 2*SPAN+1
SEED = 24062026


def smooth(a,b,t):
    x = np.clip((t-a)/(b-a),0,1)
    return x*x*(3-2*x)


def sample(data,points,step):
    return map_coordinates(data, ((points[...,1]+10000)/step,(points[...,0]+5000)/step),
                           order=1, mode='nearest',output=float)


def centreline(start,finish,stops,wide,ground,foot,top):
    """Relax each traverse towards its contour on the uncut relief."""
    up = (finish-start)/np.linalg.norm(finish-start)
    across = np.array([-up[1],up[0]])
    knots = np.array([start,*(start+u*up+v*across for u,v in stops),finish])
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(knots,axis=0),axis=1))]
    t = np.linspace(0,s[-1],int(s[-1]*6)+1)
    path = np.column_stack([np.interp(t,s,coord) for coord in knots.T])
    path = gaussian_filter1d(path,(7.2 if wide else 4.7)*6,axis=0,mode='nearest')
    path += np.linspace(start-path[0],finish-path[-1],len(t))
    pin = smooth(6,36,t)*smooth(16,46,t[-1]-t)
    # Project the desired height onto the local slope. Smooth the shifts
    # over a vehicle length so rock noise cannot introduce little kinks.
    for _ in range(2):
        arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        wanted = foot+(top-foot)*np.minimum(1.,arc/(arc[-1]-16))
        grad = np.stack([(ground(path+d)-ground(path-d))/12 for d in 6*np.eye(2)],axis=1)
        diff = (wanted-ground(path))/(.10+np.sum(grad**2,axis=1))
        shift = grad*diff[:,None]
        shift *= (10/np.hypot(10,np.linalg.norm(shift,axis=1)))[:,None]
        path += pin[:,None]*gaussian_filter1d(shift,6*(19 if wide else 12),axis=0)*(.48 if wide else .65)
    arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    # Fair tight bends at constant distance along the adjusted track.
    for _ in range(3):
        at = np.linspace(0,arc[-1],len(t))
        path = np.column_stack([np.interp(at,arc,coord) for coord in path.T])
        path = gaussian_filter1d(path,(6.8 if wide else 2.8)/(at[1]-at[0]),axis=0,mode='nearest')
        path += np.linspace(start-path[0],finish-path[-1],len(t))
        arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    return path,arc


def landing(finish,path,rng,wide,area_m2):
    """A concave, seeded boundary scaled to the requested area in square metres."""
    theta = np.arange(256)*np.pi/128
    side = np.arctan2(*(path[-100]-finish)[::-1])+rng.uniform(1.4,2.7)
    # Keep the notch off the final approach on the broad pickup tracks.
    if wide and path[-60,0]<finish[0]: side -= .65
    a = theta-side
    notch = rng.uniform(.43,.51)*np.exp(-6*(1-np.cos(a)))
    r = (1-notch+rng.uniform(.09,.21)*np.sin(2*a)+.072*np.cos(3*a+rng.uniform(-1.2,1.2))
         +.052*np.sin(4*a+rng.random()*6))
    area = .5*np.sin(np.pi/128)*np.dot(r,np.roll(r,1))
    r *= np.sqrt(area_m2/area)
    edge = finish+r[:,None]*np.column_stack([np.cos(theta),np.sin(theta)])
    def signed(points):
        delta = points-finish
        angle = np.arctan2(delta[...,1],delta[...,0])
        return np.linalg.norm(delta,axis=-1)-np.interp(angle,theta,r,period=2*np.pi)
    return edge,signed


def check_route(rows,entry,goal):
    """Every advertised centre must connect even without diagonal moves."""
    heights = {(int(x),int(z)):cm for x,z,cm,*_ in rows}
    start = tuple(np.floor_divide(entry,2))
    queue,visited = [start],{start}
    for x,z in queue:
        for nxt in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if nxt in visited or nxt not in heights: continue
            if abs(heights[nxt]-heights[x,z])<=50:
                visited.add(nxt)
                queue.append(nxt)
    assert tuple(np.floor_divide(goal,2)) in visited and len(visited)==len(rows),entry


def roadside(origin,natural,data,delta,base,rng):
    """Cluster firs on sheltered banks and stones along exposed cuts."""
    weight = data[...,3]/255.
    ground = natural*(1-weight)+(data[...,0]+256.*data[...,1])*.01*weight
    slope = np.hypot(*np.gradient(gaussian_filter(ground,1.4),.5))
    # Only plant on the new banks. The normal woodland generator owns the
    # untouched hillside. Each candidate lies on a half-metre mesh vertex.
    candidates = np.argwhere((weight>.045)&(delta>1.2)&(delta<10.)&(slope<.9))
    occupied = np.full_like(ground,np.inf)
    props = []
    for trees in [True,False]:
        seeds = candidates[slope[tuple(candidates.T)]<(.61 if trees else .9)]
        for centre in seeds[rng.choice(len(seeds),min(len(seeds),55 if trees else 86),replace=False)]:
            offsets = rng.normal(0,8. if trees else 5.,(rng.integers(5,12),2))
            offsets[0] = 0
            scale = rng.uniform(.63,1.02) if trees else rng.uniform(1.2,2.85)
            for n,(j,i) in enumerate(centre+np.rint(offsets).astype(int)):
                if not (0<=j<SIDE and 0<=i<SIDE) or weight[j,i]<=.025: continue
                size = scale
                if n>0: size *= rng.uniform(.52,.94) if trees else rng.uniform(.14,.77)
                if slope[j,i]>(.65 if trees else 1.18): continue
                if delta[j,i] < (.67+3.7*size if trees else .65+size): continue
                radius = size*(2.45 if trees else .85)
                if occupied[j,i]<radius: continue
                # Reserve enough space around each anchor for the next group.
                region = np.s_[max(0,j-14):j+15,max(0,i-14):i+15]
                dz,dx = np.ogrid[region]
                distance = np.hypot(dz-j,dx-i)*.5-radius
                occupied[region] = np.minimum(occupied[region],distance)
                x,z = origin+np.array([i,j])*.5
                props.append([x,ground[j,i],z,size if trees else -size])
    # Retain the same 8 m hillside and treeline limits as OuterScenery.
    # Filter after scattering so rock positions stay independent of tree cover.
    props = np.array(props)
    anchors = props[:,[0,2]]
    grade = np.hypot(*[(sample(base,anchors+d,10)-sample(base,anchors-d,10))/8
                       for d in 4*np.eye(2)])
    keep = (props[:,3]<0) | ((grade<=.65)&(props[:,1]<128.))
    return np.round(props[keep],3).tolist()


def branch(number,origin,path,arc,elevation,p):
    name,distance,level,area,points = FORKS[number]
    at = -1 if distance is None else np.searchsorted(arc,distance)
    knots = np.vstack([path[at],origin+points])
    lengths = np.r_[0,np.cumsum(np.linalg.norm(np.diff(knots,axis=0),axis=1))]
    t = np.linspace(0,lengths[-1],int(lengths[-1]*6)+1)
    route = np.column_stack([np.interp(t,lengths,v) for v in knots.T])
    route = gaussian_filter1d(route,5*6,axis=0,mode='nearest')
    route += np.linspace(knots[0]-route[0],knots[-1]-route[-1],len(t))
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(route,axis=0),axis=1))]
    run = np.clip(s-(17 if distance is None else 4),0,s[-1]-18-(17 if distance is None else 4))
    heights = elevation[at]+(level-elevation[at])*run/run[-1]
    assert abs(level-elevation[at])/run[-1]<.18, name
    tree = cKDTree(route)
    dist,idx = tree.query(p)
    end = knots[-1]
    loop,signed = landing(end,route,np.random.default_rng(SEED+30+number),False,area)
    rim = signed(p)
    wall = []
    for a,b in zip(loop[::2],np.roll(loop[::2],-1,axis=0)):
        if tree.query((a+b)*.5)[0]>2.52:
            wall.append([*a,*b,level+.40,level+.40,level-4.5,level-4.5])
    info = dict(name=name,goal=np.rint(end).astype(int).tolist(),area=area,
                junction=np.round(path[at],2).tolist(),from_pad=distance is None,
                base=round(elevation[at],2),level=level,metres=round(s[-1]))
    return info,tree,dist,heights[idx],rim,wall


def bake_trails(folder):
    packed = np.fromfile(folder/'world.bin','u1').reshape(2262,1001,4)[1:]
    base = (packed[...,0].astype(float)+256.*packed[...,1])*.01-16
    relief = np.fromfile(folder/'relief.bin','u1').reshape(4521,2001,2)[...,0]
    def ground(p):
        return sample(base,p,10)+.5*(sample(relief,p,5)-128)
    tiles, surfaces, sites = [], [], []
    for number,(name,goal,entry,frac,wide,area_m2,stops) in enumerate(CLIMBS):
        rng = np.random.default_rng(SEED+number)
        start,finish = np.array(entry),np.array(goal)
        ray = (finish-start)/np.linalg.norm(finish-start)
        profile = ground(start+np.arange(301)[:,None]*ray)
        foot,peak = profile[0],profile.max()
        top = round(foot+frac*(peak-foot),2)
        path,arc = centreline(start,finish,stops,wide,ground,foot,top)
        edge,signed = landing(finish,path,rng,wide,area_m2)
        # Reduce the climb through the inside of each hairpin. Leave the
        # last few metres exactly level with the whole landing.
        margin = 4.85 if wide else 2.08
        direction = np.unwrap(np.arctan2(*np.gradient(path,axis=0).T[::-1]))
        curve = abs(np.gradient(direction,arc))
        assert 1/curve.max()>margin+.16, name
        weight = (1-.62*smooth(.035,.18,curve))*smooth(18,23,arc[-1]-arc)
        # Bias the grade toward the underlying slope, keeping the rise
        # exact, the steepest sections under 18%, and the last 18 m flat.
        # In this coordinate one unit is a metre of effective climbing
        # distance, reduced at bends and zero across the terrace.
        climb = np.r_[0,np.cumsum(.5*(weight[1:]+weight[:-1])*np.diff(arc))]
        minimum,maximum = .025,.16 if wide else .174
        natural = gaussian_filter1d(ground(path),8/np.mean(np.diff(arc)))
        # Bound the profile from both ends. Two passes produce the highest
        # and lowest grade-limited fits on either side of the natural relief.
        def envelope(h,lower,upper,op):
            forward = lower*climb+op.accumulate(h-lower*climb)
            return upper*climb+op.accumulate((forward-upper*climb)[::-1])[::-1]
        low = envelope(natural,maximum,minimum,np.minimum)
        high = envelope(natural,minimum,maximum,np.maximum)
        left = np.maximum(foot+minimum*climb,top-maximum*(climb[-1]-climb))
        right = np.minimum(foot+maximum*climb,top-minimum*(climb[-1]-climb))
        elevation = np.clip(.5*(low+high),left,right)
        tree = cKDTree(path)
        centre = (np.rint((start+finish)/4)*2).astype(int)
        origin = centre-SPAN//2
        z,x = np.mgrid[0:SIDE,0:SIDE]
        p = origin+np.stack([x,z],axis=-1)*.5
        d,idx = tree.query(p)
        pad = signed(p)
        delta = np.minimum(d-margin,pad)
        # Between a terrace and a lower run fade the fill by distance to
        # both edges. Nearest-centreline alone leaves a vertical seam.
        bank = np.maximum(0,d-margin)
        fill = smooth(0,1,bank/(bank+np.maximum(0,pad)+1e-6))*smooth(11,3,pad)
        target = np.where(pad<=0,top,elevation[idx]+(top-elevation[idx])*fill)
        verge = np.minimum(d-(2.87 if wide else 1.36),pad)
        road_edge = d-margin
        side_pad = np.zeros(pad.shape,bool)
        side_route = np.zeros(pad.shape,bool)
        fork = {}
        if number in FORKS:
            fork,spur,dist,profile,rim,extra = branch(number,origin,path,arc,elevation,p)
            side_pad = rim<-.24
            side_route = (dist<1.67)|side_pad
            other = np.minimum(rim,dist-2.08)
            # The original road owns the junction all the way to its edge.
            blend = smooth(-.4,1.,delta-other)*smooth(-.4,.7,delta)
            target += (np.where(rim<=0,fork['level'],profile)-target)*blend
            delta = np.minimum(delta,other)
            verge = np.minimum(verge,np.minimum(rim,dist-1.36))
            road_edge = np.minimum(road_edge,dist-2.08)
        walk_height = target.copy()
        # Benches cut back into rock. A short steeper fill below the
        # outside edge supports the masonry. Feather into unedited rock.
        natural = ground(p)
        # Fade out the nearest-run discontinuity between neighbouring turns.
        target += smooth(.55,4.6,delta)*(gaussian_filter(target,4)-target)
        # Expose the retaining face below the lip. Leave a flush driveway.
        rim_dist = np.minimum(pad,rim) if fork else pad
        target -= 1.8*smooth(-.24,.56,rim_dist)*smooth(5.,1.5,rim_dist)*smooth(.05,.58,road_edge)
        shoulder = np.clip(5+.47*abs(target-natural),6,19)
        # Small pockets of stable soil along the cut support groves. A
        # broad noise field avoids lining the track with equally spaced trees.
        pockets = gaussian_filter(rng.normal(size=d.shape),16)*56
        shelf = smooth(-.2,1.4,pockets)*3.6*smooth(1.5,6.,pad)
        influence = smooth(shoulder+shelf,.18+shelf,delta)*smooth(-6,-2.2,np.sum((p-start)*ray,axis=-1))
        # Break up loose gravel along the margins.
        edge_noise = gaussian_filter(rng.normal(size=d.shape),3)*2
        mask = smooth(.68,-.54,verge+edge_noise)
        mask *= 1-.35*smooth(-1.1,.1,verge)
        mask *= smooth(-1.8,5.,np.sum((p-start)*ray,axis=-1))
        if wide:
            mask *= 1-.38*np.exp(-((d-.88)/.23)**2)*smooth(.2,1.4,pad)
        data = np.zeros((SIDE,SIDE,4),'u1')
        data[...,:2] = np.rint(target*100).astype('<u2').view('u1').reshape(SIDE,SIDE,2)
        data[...,2] = np.rint(255*mask)
        data[...,3] = np.rint(255*influence)
        # Preserve target height for linear filtering at the cut boundary.
        data[delta>24] = 0
        assert not (data[[0,-1],:,3].any() or data[:,[0,-1],3].any()),name
        surfaces.append(data)
        props = roadside(origin,natural,data,delta,base,rng)
        # Tile centres have room for a traveller inside each visible edge.
        on_pad = pad<-.24
        stem = (d<(2.16 if wide else 1.67)) | on_pad
        route = stem | side_route
        cells = (x%4==2) & (z%4==2) & route
        points = p[cells]
        assert sample(packed[...,2],points,10).min()>148
        heights = np.rint(walk_height[cells]*100)
        # Only the entrance interrupts the wall. Its buried foundation follows
        # the bank even where a hollow drops away just beyond the edge.
        walls = []
        wall = edge[::2]
        for i,a in enumerate(wall):
            b = wall[(i+1)%len(wall)]
            if np.dot((a+b)*.5-finish,path[-60]-finish)>0 and tree.query((a+b)*.5)[0] < margin+.4:
                continue
            walls.append([*a,*b,top+.4,top+.4,top-4.5,top-4.5])
        for sign in [-1,1]:
            facing = np.stack([-np.sin(direction),np.cos(direction)],axis=-1)*sign
            lip = path+facing*(margin+.16)
            low = ground(lip+facing*3)
            strength = smooth(.04,.14,curve)*.4+smooth(.6,4,elevation-low)*.6
            line = np.where((arc>17)&(arc<arc[-1]-22)&(strength>.45),1.,0.)
            ids = np.searchsorted(arc,np.arange(0,arc[-1],1.7))
            for i,j in zip(ids,ids[1:]):
                if not line[i] or not line[j]: continue
                walls.append([*lip[i],*lip[j],elevation[i]+.21,elevation[j]+.21,elevation[i]-3,elevation[j]-3])
        if fork:
            # Remove curbs and coping only at the fork, leaving the rest
            # of the pickup terrace and its access permissions intact.
            walls = [w for w in walls if spur.query((np.array(w[:2])+w[2:4])*.5)[0]>2.55]
            walls.extend(extra)
        # Reserve the full turning circle of the body, including a 20 cm
        # wall half-width. Foot travellers can reach the edges of the pad.
        modes = 2*((arc[idx[cells]]<7)&stem[cells])+4*(on_pad|side_pad)[cells]
        modes += 32*(side_route&~stem)[cells]
        if wide:
            segments = np.array(walls)
            samples = np.concatenate([segments[:,:2]*(1-s)+segments[:,2:4]*s
                                      for s in np.linspace(0,1,11)])
            clearance = cKDTree(samples).query(points)[0]
            modes += (clearance>np.hypot(2.7,1.225)+.30) & ((d[cells]<1.84) | on_pad[cells])
        tiles.append(np.column_stack([np.floor(points/2),heights,modes,np.full(len(points),number)]))
        check_route(tiles[-1],entry,goal)
        if wide: check_route(tiles[-1][(modes&1)!=0],entry,goal)
        assert (top>foot and top<peak and np.gradient(elevation,arc).max()<.18), name
        u,v = (edge-finish).T
        assert abs(.5*np.sum(u*np.roll(v,-1)-v*np.roll(u,-1))-area_m2)<1e-4
        sites.append(dict(name=name, start=list(entry), goal=list(goal), origin=origin.tolist(),
                          pickup=wide, fork=fork, area=area_m2, level=top, base=round(foot,2), peak=round(peak,2),
                          metres=round(arc[-1]), props=props, walls=np.round(walls,3).tolist()))
        print(name, 'rise',round(top-foot,1),'length',round(arc[-1]),'max grade',round(np.gradient(elevation,arc).max(),3),
              'tiles',len(points),'pad',on_pad[cells].sum(),'retaining segments',len(walls),'firs',sum(r[3]>0 for r in props),'props',len(props))
    np.vstack(tiles).astype('<i4').tofile(folder/'trail_tiles.bin')
    np.stack(surfaces).tofile(folder/'trail_map.bin')
    (folder/'trails.json').write_text(json.dumps(sites))


if __name__ == '__main__':
    bake_trails(Path(sys.argv[1]))
