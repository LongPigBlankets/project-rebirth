"""Metal Refinery • integrated 40 × 120 m concept."""
from metals_cells import cells
from metals_hall import hall_bays
from metals_bridges import bridges
from metals_thermal import thermal
from metals_dust import recovery
from polymer_finish import finish, station_finish


def build(m):
    cells(m)
    bridges(m)
    hall_bays(m)
    thermal(m)
    recovery(m)
    station_finish(m)
    m.front=(.393,-1,.488)
    m.detail=((.48,-1,.334),(-2.348,-43.27,7.62),35.39)
