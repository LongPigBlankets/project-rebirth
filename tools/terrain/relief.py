"""Sculpt the closed ranges at five metre spacing, independently of simulation data."""
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter, zoom


def ramp(a, b, value):
    t = np.clip((value-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def sculpt(packed):
    # Match bilinear sampling of the 10 m map, including both end points.
    field = packed[1:].astype('f')
    height = zoom((field[..., 0]+256*field[..., 1])*.01-16, (4521/2261, 2001/1001), order=1)
    # Keep a whole texel of unchanged ground wherever the mask meets a
    # path or water. The texture filter must never raise a playable point.
    safe = (field[..., 3]>128.5) & (field[..., 2]>134)
    safe = zoom(minimum_filter(safe, 3), (4521/2261, 2001/1001), order=0)
    rock = zoom(field[..., 3], (4521/2261, 2001/1001), order=1)
    z,x = np.nonzero(safe & (rock>131) & (height>30))
    h = height[z,x]
    mass = ramp(131,155,rock[z,x])*ramp(30,76,h)
    rng = np.random.default_rng(24062026)

    def noise(period, u, v):
        grid = rng.uniform(-1,1,(int(22600/period)+32,int(10000/period)+32)).astype('f')
        return map_coordinates(grid, (v/period+16, u/period+16), order=3, mode='reflect')

    # Compress the noise coordinates in the direction of the slope. Long
    # spurs run downhill from a crest, then branch into smaller rock ribs.
    dz,dx = np.gradient(gaussian_filter(height, 6), 5)
    reach = np.clip(h-102,-80,106)*.68/np.maximum(.6,dx[z,x]**2+dz[z,x]**2)
    u,v = x.astype('f')*5, z.astype('f')*5
    warp = noise(86,u,v)
    a = u-reach*dx[z,x]+11*warp
    b = v-reach*dz[z,x]+8*noise(64,u,v)
    spur = noise(65,a,b)
    rib = noise(27,a,b)
    split = noise(16,u,v)
    summit = ramp(130,240,h)
    relief = (27*spur + 13*rib - 22*ramp(.37,.80,-spur-.4*rib)
              + 11*(.44-np.abs(split)) + 6*warp
              + summit*(30*(.43-np.abs(rib+.24*split)) + 9*split))
    # Offset successive beds along tilted bedding planes. Shallow benches
    # alternate with near-vertical lips and retreat where a gully cuts in.
    level = h+relief
    strata = noise(170,u,v)
    phase = (level+33*strata+.12*u-.08*v+11*warp+5*split)/74
    frac = phase-np.floor(phase)
    ledge = 74*(ramp(.28,.58,frac)-frac)
    ledge *= (.34+.66*ramp(-.74,.42,warp+.44*strata))*(1.-.88*summit)
    change = np.clip((relief+.76*ledge)*mass, -np.minimum(h-23,64), 63.5)
    out = np.zeros((*height.shape,2),np.uint8)
    out[...,0] = 128
    out[z,x,0] = np.rint(change*2+128)
    height[z,x] += .5*(out[z,x,0].astype('f')-128)
    # Concave cuts see less sky. The two scales catch narrow joints and
    # sheltered bowls without baking in the direction of the moving sun.
    pocket = gaussian_filter(height, 2)-height
    basin = gaussian_filter(height, 6)-height
    out[...,1] = np.rint(255*(.56*ramp(.3,8,pocket)+.44*ramp(2,21,basin)))
    assert np.all(out[...,0][~safe]==128)
    return out,height


def spurs(packed, relief, height):
    """Pick steep faces once. Store one Godot MultiMesh buffer per 320 m sector."""
    rng = np.random.default_rng(73853)
    z,x = np.mgrid[-10000:12600:20, -5000:5000:20].reshape(2,-1)
    x = x+rng.uniform(0,20,len(x))
    z = z+rng.uniform(0,20,len(z))

    def sample(data,x,z,scale=5):
        return map_coordinates(data, ((z+10000)/scale,(x+5000)/scale), order=1,
                               mode='nearest',output='f')

    field = packed[1:]
    h = sample(height,x,z)
    valid = (h>34) & (h<223) & (sample(field[:,:,2],x,z,10)>164)
    x,z,h = x[valid],z[valid],h[valid]
    high = sample(field[:,:,3],x,z,10)>132
    run = np.where(high,10,6)
    dx = sample(height,x-run,z)-sample(height,x+run,z)
    dz = sample(height,x,z-run)-sample(height,x,z+run)
    length = np.maximum(.001,np.hypot(dx,dz))
    dx,dz = dx/length,dz/length
    rise = sample(height,x-dx*run,z-dz*run)-h
    drop = h-sample(height,x+dx*run,z+dz*run)
    steep = (np.minimum(rise,drop)>.32*run) & (length>np.where(high,1.48,1.02)*run)
    # Avoid lines of pillars across the snowfields. Retain more on low bluffs.
    keep = steep & (rng.random(len(x))>high*(.14+.58*ramp(112,220,h)))
    x,z,h,dx,dz,high,span = [a[keep] for a in (x,z,h,dx,dz,high,rise+drop)]
    n = len(x)
    w = np.where(high,rng.uniform(19,43,n),rng.uniform(13,25,n))
    size = np.clip(span*rng.uniform(.93,1.65,n),9,w*1.45)
    depth = np.minimum(.76*w,np.where(high,20,12))
    yaw = np.arctan2(dx,dz)+rng.uniform(-.32,.32,n)
    s,c = np.sin(yaw),np.cos(yaw)
    # Three horizontal rows of Basis(UP,yaw) * scale with translation in W.
    poses = np.zeros((n,3,4),dtype='<f4')
    poses[:,0,0],poses[:,0,2],poses[:,0,3] = c*w,s*depth,x
    poses[:,1,1],poses[:,1,3] = size,h
    poses[:,2,0],poses[:,2,2],poses[:,2,3] = -s*w,c*depth,z

    # Contact shade in the hollow behind and immediately below each group.
    # Accumulate the strongest footprint so overlapping slabs keep detail.
    shade = relief[...,1]
    for j in range(-4,5):
        for i in range(-4,5):
            col = np.rint((x+5000)*.2).astype(int)+i
            row = np.rint((z+10000)*.2).astype(int)+j
            u,v = col*5-5000-x,row*5-10000-z
            radius = ((c*u-s*v)/(.70*w))**2+(((s*u+c*v)/depth-.17)/.78)**2
            mark = (183*(1-ramp(.09,1,radius))).astype('u1')
            np.maximum.at(shade,(row.clip(0,4520),col.clip(0,2000)),mark)

    keys,ids,count = np.unique(np.floor(np.stack([x,z],axis=1)/320).astype('<i4'),
                                axis=0, return_inverse=True, return_counts=True)
    assert np.isfinite(poses).all()
    return np.column_stack((keys,count)).astype('<i4'),poses[np.argsort(ids.ravel(),kind='stable')]


def bake_relief(packed,folder):
    relief,height = sculpt(packed)
    sectors,buffers = spurs(packed,relief,height)
    sectors.tofile(folder/'sectors.bin')
    buffers.tofile(folder/'spurs.bin')
    relief.tofile(folder/'relief.bin')


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    packed = np.fromfile(folder/'world.bin', 'u1').reshape(2262,1001,4)
    bake_relief(packed,folder)
