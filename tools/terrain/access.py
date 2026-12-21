"""Check the local approaches to shelves on the final, quantized 2 m walking grid."""
import numpy as np
from scipy.ndimage import label

import geography as geo


def walk_grid(packed, shelf):
    cx, cz, rx, rz, _ = shelf
    # These windows are inland, outside the settlement's custom navigation.
    x = np.arange(max(-2500, cx//2-int(rx*.62)), min(2500, cx//2+int(rx*.62)))*2+1
    z = np.arange(cz//2-int(rz*.62), cz//2+int(rz*.62))*2+1
    col, u = np.divmod(x+5000, 10)
    row, v = np.divmod(z[:, None]+10000, 10)
    samples = packed[1:]

    def field(channel):
        def get(i, j):
            value = samples[row+i,col+j,channel].astype(np.int32)
            if channel == 0:
                value += samples[row+i,col+j,1].astype(np.int32)*256
            return value
        return ((10-u)*get(0,0)+u*get(0,1))*(10-v) + ((10-u)*get(1,0)+u*get(1,1))*v

    # Weights sum to 100. Height is now in 0.1 mm, bank and rock flags
    # match WorldExtent.usable. There is no need for diagonal edges since
    # both cardinal alternatives must be legal to take a diagonal.
    h, bank, rock = field(0), field(2), field(3)
    dry = (rock <= 12850) & (bank >= 12900)
    graph = np.zeros((2*len(z)-1,2*len(x)-1), bool)
    graph[::2,::2] = dry
    graph[::2,1::2] = dry[:,:-1] & dry[:,1:] & (np.abs(np.diff(h,axis=1))<=5000)
    graph[1::2,::2] = dry[:-1] & dry[1:] & (np.abs(np.diff(h,axis=0))<=5000)
    component = label(graph)[0][::2,::2]
    summit = component[np.searchsorted(z,cz),np.searchsorted(x,cx)]
    assert summit, shelf
    return x, z, h, bank, dry, component == summit


def approaches(packed, shelf):
    cx, cz, rx, rz, top = shelf
    x, z, h, _, dry, connected = walk_grid(packed, shelf)
    r = np.hypot((x-cx)/rx, (z[:,None]-cz)/rz)
    flank = dry & (r>=.35) & (r<1.)
    low = connected & (r>=.9) & (r<=1.1)
    relief = (h[np.searchsorted(z,cz),np.searchsorted(x,cx)]-h)*.0001
    foothill = low & (relief>=5)
    i, j = np.unravel_index(np.argmax(np.where(low,relief,-np.inf)),h.shape)
    return dict(centre=[cx,cz], summit_m=top, connected_slope_pct=round(100*connected[flank].mean(),1),
                lower_approach_m2=int(foothill.sum())*4, rise_m=round(float(relief[i,j]),2),
                start=[int(x[j]//2),int(z[i]//2)])


def survey(packed):
    return [approaches(packed, shelf) for shelf in geo.PLATEAUS]


if __name__ == '__main__':
    import json
    import sys
    data = np.fromfile(sys.argv[1], dtype=np.uint8).reshape(-1,1001,4)
    print(json.dumps(survey(data),indent=2))
