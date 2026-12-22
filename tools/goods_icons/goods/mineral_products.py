"""Unmarked production inputs using the same materials as their catalysts."""


def build_vanadium():
    e = MarketGoods('vanadium', 0)
    supply_paint(e, 'rim light', 'ffebbe')
    info = e.done(specimen_vanadium(e), range(2, 7))
    info['stipple'].update(dot_radius_fraction=.0023, strength=.29, spacing_fraction=.011)
    return info


def build_alumina():
    e = MarketGoods('alumina', 26, 34)
    supply_paint(e, 'ceramic', '596e83', 'd5c9be', 'fff0da')
    # Close-packed square layers. Each upper pellet rests between four below.
    pitch = .39
    label = 1
    for layer, side in enumerate((3, 2, 1)):
        z = pitch * (.5 + layer / 2**.5)
        for row in range(side):
            for col in range(side):
                x = (col - (side - 1) / 2) * pitch
                y = (row - (side - 1) / 2) * pitch
                pellet = e.oval((x, y, z), (pitch * .5,) * 3, 'ceramic', label, name='alumina pellet')
                e.hosts.append(pellet.name)
                label += 1
    info = e.done('Fourteen ivory alumina pellets in a square pyramid', range(1, label))
    info['stipple'].update(dot_radius_fraction=.0023, strength=.29, spacing_fraction=.011)
    return info
