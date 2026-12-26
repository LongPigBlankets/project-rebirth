# Underground fields

Choose an Oil and Gas Wellhead or water pump to see surveyed fields on the map. The footprint centre must fall inside the ring. Terrain, surface resources and access still matter. New wells and pumps away from fresh water default to their local order. Near fresh water, select Pump natural brine.

See the [extraction audit](extraction-audit.md) for the orders that still lack local checks.

Each successful batch draws once, including gas recipes with multiple products. All machines at a field share its reserve. Replacing a building or changing a recipe preserves depletion. G1 heavy crude also needs heat. Seawater concentration requires a pump within three tiles of the sea. Rivers and ponds cannot supply it. Inland brine wells do not produce fresh water.

| Field | Eligible orders | Centre tile (x, y) | Radius | Batches | Eligible equipment |
|---|---|---|---:|---:|---|
| North Sour | Crude Oil G2 · Gather | -150, -58 | 22 m | 1200 | Oil and Gas Wellhead G1, Oil and Gas Wellhead G2 |
| Valley Sour | Crude Oil G2 · Gather | 50, 65 | 18 m | 800 | Oil and Gas Wellhead G1, Oil and Gas Wellhead G2 |
| West Sweet | Crude Oil G3 · Gather | -120, -30 | 20 m | 900 | Oil and Gas Wellhead G1, Oil and Gas Wellhead G2 |
| East Sweet | Crude Oil G3 · Gather | 85, 102 | 18 m | 600 | Oil and Gas Wellhead G1, Oil and Gas Wellhead G2 |
| Light Pocket | Crude Oil G4 · Gather | -150, 2 | 16 m | 300 | Oil and Gas Wellhead G1, Oil and Gas Wellhead G2 |
| West Gas | Methane · Extract methane and ethane | -120, 30 | 22 m | 1200 | Oil and Gas Wellhead G2 |
| Valley Gas | Methane · Extract methane and ethane | 66, 37 | 18 m | 800 | Oil and Gas Wellhead G2 |
| Helium Basin | Methane · Extract gases with helium recovery | -165, 30 | 20 m | 600 | Oil and Gas Wellhead G2 |
| River Brine | Brine · Pump natural brine | 23, 30 | 10 m | 1000 | Water pump, Water Pump G2 · Groundwater header tower, Water Pump G3 · Atmospheric collection tower |
| Pond Brine | Brine · Pump natural brine | 74, 57 | 10 m | 1000 | Water pump, Water Pump G2 · Groundwater header tower, Water Pump G3 · Atmospheric collection tower |
| Heavy Basin | Crude Oil G1 · Gather | 15, -86 | 24 m | 1800 | Oil and Gas Wellhead G1, Oil and Gas Wellhead G2 |
| Western Foothills | Brine · Pump natural brine | -1053, -2019 | 16 m | 1200 | Water pump, Water Pump G2 · Groundwater header tower, Water Pump G3 · Atmospheric collection tower |
| Eastern Foothills | Brine · Pump natural brine | 3788, -2278 | 16 m | 1200 | Water pump, Water Pump G2 · Groundwater header tower, Water Pump G3 · Atmospheric collection tower |
