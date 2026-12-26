"""Cut tidal mouths into the regional field and survey the submerged bars."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, map_coordinates
from scipy.spatial import cKDTree

import geography as geo
from trails import smooth


def signed_distance(land):
    # Half a pixel to the interface on either side. Smooth the 5 m pixel steps.
    inside = distance_transform_edt(land)
    outside = distance_transform_edt(~land)
    return gaussian_filter(5*(inside-outside+np.where(land, -.5, .5)), 1.2)


def sand_spit(x, z, cut, shelf, beach):
    # Build the spit inside the flared channel. The seaward beach is exposed
    # to swell, while the narrow channel behind the hook is sheltered.
    path = np.array(geo.DELTA_SPIT)
    points = CubicSpline(np.arange(len(path)),path)(np.linspace(0,len(path)-1,100))
    near = ((x>path[:,0].min()-90) & (x<path[:,0].max()+90) &
            (z>path[:,1].min()-90) & (z<path[:,1].max()+90))
    distance, i = cKDTree(points[:,:2]).query(np.column_stack((x[near],z[near])))
    margin = points[i,2]-distance
    cut[near] = np.maximum(cut[near], margin)
    beach[near] = np.maximum(beach[near], smooth(-62,-14,margin))
    # A low, submerged continuation curls back towards the channel.
    apron = smooth(-39,0,margin)
    shelf[near] = np.maximum(shelf[near],.85*apron)


def estuaries(folder, water, current, shore, mouths):
    # One 5 m coastal strip, including room for sediment north of the map.
    z, x = np.mgrid[-10400:-7999:5, -5000:5001:5]
    survey = np.s_[80::2, ::2]
    bank = water[:201]
    flow = current[:201]
    # Keep the pre-flare survey for seeding inland boulders. Changing the
    # number of cells at a mouth must not re-roll the upstream gravel bars.
    np.rint(128+bank).clip(0,255).astype('u1').tofile(folder/'river_banks.bin')
    coast = z-np.interp(x, x[0, ::2], shore)
    inland = signed_distance(coast > 0)
    coords = ((z+10000)/10, (x+5000)/10)
    bed = map_coordinates(bank, coords, order=1, mode='nearest')
    cut = bed.copy()
    shelf = np.zeros(x.shape)
    plume = np.zeros(x.shape)
    beach = np.zeros(x.shape)
    for origin, direction, width in mouths:
        # Work along the last bend, irrespective of the angle of the beach.
        # Scale the two wings independently. An elliptical fillet opens out
        # quickly near the sea and dies away gradually towards the river.
        scale = width/50.
        i, j = np.rint((origin+[5000,10000])/10).astype(int)
        # Work on a 1 km patch aligned to the 10 m river samples.
        x0, z0 = max(0, i-52), max(-40, j-52)
        win = np.s_[80+2*z0:80+2*(j+53), 2*x0:2*(i+53)]
        dx, dz = x[win]-origin[0], z[win]-origin[1]
        s = (dx*direction[0]+dz*direction[1])/scale
        t = (dz*direction[0]-dx*direction[1])/scale
        phase = origin[0]*.027
        side = np.tanh(t/31)
        run = np.hypot(s,t)
        envelope = smooth(435, 295, run)
        wing = 181+side*(44*np.sin(phase)+29*np.cos(.035*s+phase)+12*np.sin(.057*s))
        distance = np.maximum(0, inland[win])/scale
        flare = wing*(1-np.sqrt(np.clip(distance/420,0,1)))**1.65
        flare *= envelope*smooth(-125,-40,inland[win]/scale)
        cut[win] = np.minimum(cut[win], bed[win]-scale*flare)

        # The submerged channel meanders between staggered shoals. A second,
        # narrower runnel separates each crescent from the shelving margin.
        bend = 22*np.sin(s/64+phase)+.29*np.maximum(s,0)*np.sin(phase)
        cross = t-bend
        bankward = smooth(22,97,abs(cross))
        bars = np.zeros_like(s)
        for sign in (-1,1):
            bias = sign*np.cos(phase)
            u = (s+64+bias*68)/(113+24*bias)
            arc = sign*cross-(71+sign*19*np.sin(phase)+56*u*u+14*np.sin(4*u+phase))
            ridge = np.exp(-(arc/(10+5*np.cos(3*u+phase)))**2-u**4)
            ridge *= .87+.13*np.cos(6*u-phase)
            tail = np.exp(-((arc-44-11*u)/8)**2-((u-.36)/.55)**4)
            bars = np.maximum(bars, np.maximum(ridge,.6*tail))
        flats = (.54+.10*np.sin(t/17+s/37)+.08*np.sin(s/23))*bankward
        fill = (flats+(1.-flats)*bars)*smooth(-325,-153,s)*smooth(173,60,s)
        fill *= envelope*smooth(265,175,abs(t))*smooth(-94,-8,inland[win]/scale)
        shelf[win] = np.maximum(shelf[win], fill)
        # Extend the outgoing current beyond the survey, spreading and
        # deflecting with distance offshore. Leave clear water over the bars.
        fan = np.exp(-(cross/(51+.32*np.maximum(s+64,0)))**2)
        # Filaments bend with the jet, one reaching further out to sea.
        eddy = np.sin(cross/19+s/61+phase)+.38*np.sin(cross/7-s/37)
        fan *= 1-.25*smooth(0,150,s)*eddy
        fan *= smooth(-195,-20,s)*smooth(312-46*eddy,61,s)*smooth(405,305,run)
        plume[win] = np.maximum(plume[win], fan)
        beach[win] = np.maximum(beach[win], envelope*smooth(235,42,distance))
        # Only the new shallow margins lack measured flow.
        weight = smooth(1,33,bed[win])*smooth(25,0,cut[win])*envelope
        local = flow[max(0,z0):j+53, x0:i+53]
        local += weight[max(0,-2*z0)::2,::2,None]*(direction*.42-local)

    # Smooth the lips over 16 m so that a small coastal notch does not get
    # copied into the entire bank. Keep the surveyed bed outside the cut.
    cut += (gaussian_filter(cut,3.2)-cut)*smooth(0,17,bed-cut)
    sand_spit(x, z, cut, shelf, beach)
    # Restore metre distances across steep curves.
    slope = np.hypot(*np.gradient(cut,5))
    cut /= 1+np.maximum(0., slope-1)*smooth(0,14,bed-cut)
    # Do not cut a separate pool where the flare clips another small bay.
    candidate = np.minimum(bank, cut[survey])
    land = coast[survey]>0
    bodies, _ = label(land & (candidate<0), np.ones((3,3)))
    connected = np.isin(bodies, np.unique(bodies[land & (bank<0)]))
    # Leave a low beach in disconnected pockets. Restoring the old bank
    # distance here would create a spike right on the new waterline.
    candidate[(bodies>0) & ~connected] = 1.
    added = land & (candidate<-.5) & (bank>1)
    for origin, _, width in mouths:
        distance = np.hypot(x[survey]-origin[0], z[survey]-origin[1])
        assert np.count_nonzero(added & (distance<6*width))>10, origin
    bank[:] = candidate
    final = map_coordinates(np.rint(bank), coords, order=1, mode='nearest')
    edge = signed_distance((coast>0) & (final>0))
    # R bed fill, G plume, B distance inland in metres (+128), A beach blend.
    field = np.stack((255*shelf,255*plume,np.where(beach>0,128+edge,128),255*beach),-1)
    # The plume must disappear before the texture edge, even at the
    # northernmost outlet where it drifts beyond the map boundary.
    assert not field[[0,-1],:,:2].any()
    np.rint(field).clip(0,255).astype('u1').tofile(folder/'estuary.bin')
