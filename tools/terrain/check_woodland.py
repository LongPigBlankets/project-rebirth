"""Check baked forest density per hectare, including clearings and bare crags."""
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

import geography as geo
from forest import climate, FIR, PINE, TREE_LIMIT


def check(folder):
    field = np.fromfile(folder/'world.bin', 'u1').reshape(-1, 1001, 4)[1:]
    ground = (field[..., 0]+256.*field[..., 1])*.01-16
    relief = np.fromfile(folder/'relief.bin', 'u1').reshape(-1, 2001, 2)[::2, ::2, 0]
    height = ground+.5*(relief.astype(float)-128)
    distance, hill, _, coast = climate(field, ground)
    bank = field[..., 2].astype(float)-128
    x = np.arange(-5000, 5001, 10)
    z = np.arange(-10000, 12601, 10)[:, None]
    land = (bank > 8) & (coast > 38) & ((abs(x-geo.CENTRE[0]) > 509) | (abs(z-geo.CENTRE[1]) > 509))
    trees = np.fromfile(folder/'woodland.bin', '<f4').reshape(-1, 4)
    points = trees[:, [0, 2]]
    assert np.isfinite(trees).all() and trees[:, 1].max() < TREE_LIMIT
    assert not np.any((abs(points[:, 0]-geo.CENTRE[0]) <= 509) & (abs(points[:, 1]-geo.CENTRE[1]) <= 509))
    assert not cKDTree(points).query_pairs(3.89), 'Crowded tree trunks'
    assert set(trees[trees[:, 1] >= 100, 3].astype(int)) == {FIR, PINE}
    # Use the same area and elevation mask to bin tree sites and dry land.
    counts = np.zeros_like(ground)
    tx, tz = np.rint((points+[5000, 10000])/10).astype(int).T
    np.add.at(counts, (tz, tx), 1)

    def per_hectare(name, selection):
        value = 100*counts[land & selection].mean()
        print(f'{name:24s} {value:6.2f} trees/ha')
        return value

    bands = [(120, 200), (80, 120), (40, 80), (20, 40)]
    values = [per_hectare(f'Foothills {a}–{b} m', (distance < 350) & (height >= a) & (height < b))
              for a, b in bands]
    assert np.all(np.diff(values) > 0), 'Density should increase downhill'
    far = per_hectare('Distant 20–40 m', (distance > 850) & (height >= 20) & (height < 40))
    assert far < values[-1]
    inland = coast > 1750
    open_land = per_hectare('Open inland', inland & (distance > 850) & (bank > 115) & (hill < .25))
    rivers = per_hectare('Inland riverbanks', inland & (distance > 600) & (bank < 80))
    hills = per_hectare('Inland hills', inland & (distance > 720) & (bank > 115) & (hill > .55))
    north = per_hectare('North coast', coast < 1000)
    assert north < open_land < min(rivers, hills)


if __name__ == '__main__':
    check(Path(sys.argv[1]))
