# Halls: walls and roofs

A hall is a building's shell drawn by the player: walls on the tile edges round a
rectangle of tiles, a door in each side, and a roof over it. It shelters the
buildings inside; nothing stands across its walls. This is the first cut of the
design in `asset-roadmap/08-ports-and-enclosures.md` §8.4.

## Building one

**Build (B) → Structures → Steel hall** (unlocked with Steelmaking). Press on one
corner tile and drag to the opposite one; release to build. While dragging, low
translucent walls show the outline (green when it can stand, red when not), gold
strips mark the doors and coloured bands mark where ports would pass through. The
bottom bar shows its size, doors and cost, or why it cannot stand. Right-click or
Esc cancels.

A hall is paid for at once from storage and carried loads, and stands at once
(there is no construction phase). The steel hall costs 1 brick and 0.5 iron per
2 m of wall and 0.25 iron per roofed tile, rounded up: the 9 × 15 steel mill hall
costs 48 brick and 58 iron. Taking it down (its inspector's **Take down**) refunds
it in full; the refund is not counted as production, so it cannot feed research.

A hall cannot stand:

- smaller than 3 or larger than 24 tiles a side;
- outside the map, in the western annex, over the communal stockpile, the dig
  sites, or the concrete bridge;
- within one tile of another hall;
- over water or bog, on ground that varies by more than 1.5 m, or over trees and
  stones (clear them first);
- across a building: each building must lie wholly inside or wholly outside;
- over a bridge or water wheel, or over anything taller than the roof clears
  (eaves 5.6 m, so 5.2 m at most: the exhaust chimneys and tall chambers stay
  outside);
- where a building near the wall would lose its work stands: staff keep at least
  two stands on their own side (one, for a one-worker building), and no entrance
  may face the wall;
- where no door fits.

New buildings follow the same rules: one may not be placed across a hall's wall,
under its roof if it is too tall, in a doorway (inside or out), or with its
entrance or all its workers' stands beyond a wall.

## Doors, walls and openings

The game chooses the doors: one in each side, at the tile nearest the side's
middle where the tiles either side of the wall are clear, and never where a port
passes through. Settlers cross the walls only at doors; a diagonal step past a
wall's end is refused too, so nobody squeezes through a corner.

A building's work stands on the far side of a wall from it are not its own: an
operator outside cannot work a machine inside (the hand-cranked ventilation
outside the steel mill keeps its crank operators outside).

Where a building's port meets a wall, the wall opens for the duct, pipe, chute
or conveyor, at the port's height, framed in the port class's colour (the style
tokens' port colours). Ports still connect as they always have, tile to tile;
the wall changes nothing about the industrial network.

## How it looks

`scripts/enclosure_builder.gd` builds each hall from its rectangle, doors and
openings, over the ground as it lies; `shaders/enclosure.gdshader` draws it in
one material, with the clouds' shadows and rain like the land:

- a 1.2 m brick plinth (running bond) with a steel flashing over it, box-profile
  steel cladding above (a plain grey plate: brick below the waist, plate above),
  and a pale liner inside;
- exposed steel I-section columns every three tiles and posts at the corners,
  painted in the Metallurgy industry colour, on concrete pads;
- a 12° roof of dark box-profile sheet with its ridge along the longer side,
  overhanging eaves and gables, fascia, barge boards and ridge capping, gutters and
  downpipes, and a raised ridge vent with louvred sides over the middle bays
  (halls three bays long or more);
- doorways 3.4 m high with steel frames, the shutter rolled up in its box above,
  and the jambs striped in safety yellow to waist height;
- a concrete works floor with saw-cut joints and soot stains.

The eaves and the plinth course stand level above the highest ground under the
hall; the walls run down to the ground wherever it is lower.

## Seeing inside

A roof hides the work inside, so a hall is **cut away** (its roof hidden, its
walls cut down to the plinth, the cut drawn as a dark section) while the player
works in it:

- while the hall is selected, or a building or a settler inside it is;
- while placing a building or drawing a hall (every hall);
- while **Show roofs** is unticked in the view menu (the eye at the left end of the
  bottom bar), which **H** toggles too.

The view menu's other box, **Show trees**, hides every tree, with the shade it casts
and its picking, to see the ground and the halls beneath; felling and regrowth go on
underneath. Both boxes start ticked.

Clicking a closed hall selects the hall (its inspector lists what it shelters,
its size, doors, openings and cost). Once it is open, what stands inside can be
clicked; the plinth still picks the hall.

## Posters

A poster is a 2 × 2-tile board (4 m square) for a hall's roof or one of its
walls. It names what the hall makes: each building's main product (its current
recipe's first output), less what the buildings inside use up, up to three to a
board. The steel mill's posters read STEEL, since its heat, carbon, molten and hot
cast steel are all used inside.

**Build (B) → Structures → Poster**, then point at a hall: a board shows where
it would hang, green or red (the bottom bar gives the reason), and a click hangs
it there. While you're aiming, the halls stay closed. Posters are free; the
hall's inspector lists them, each with **Remove poster**, and offers **Hang a
poster**.

- On a wall, the board stands on brackets 0.45 m off the cladding, clear of the
  columns, from 1.15 to 5.15 m above the hall's highest ground. It needs two
  tiles of wall clear of doors, of the openings ports pass through, and of
  buildings standing against the wall outside (the steel mill's chimneys and
  ventilation).
- On the roof, it lies on a slope, its lower edge 0.3 m in from the wall line.
  The slope must be long enough (a hall at least five tiles across the ridge)
  and the poster clear of the ridge vent.
- Posters never overlap. Their words follow the hall: they change as buildings
  come, go or change recipe. Cut away, a wall poster goes with its wall, and a
  roof poster with the roof.

## The steel mill

The terminal cheat `steel mill` (F12) builds the documented steelworks
(`graded-tools-and-steelworks.md`: heat source, process chamber, carbon feeder,
casting mould and cooling) inside a 9 × 15 steel hall, with the ventilation and
the exhaust chimneys outside its east wall: the air duct enters through the
east wall at 1.05 m and the cooled steel leaves through the south wall at 0.8 m.
It needs Steelmaking (`unlock all` grants it), is free, and builds at the
documented site (chamber at tile 40, 30) when that is clear, otherwise on the
nearest clear, dry, level ground within 40 tiles. The mill still needs workers.

## Data and code

- `data/catalog/enclosures.json`: hall kinds (name, description, research, cost
  per wall edge and per tile, eaves, plinth and door heights, bay, pitch, side
  limits, ground variation).
- `scripts/enclosures.gd`: rules, doors, openings, wall edges, stands, cost;
  posters' rules and slots (`poster_error`, `poster_slots`), the roof in plan
  (`roof_plan`), and what a hall makes (`products`, `poster_text`).
- `WorldState.enclosures` (saved): `{id, kind, name, rect [x, y, w, h], doors
  [[x, y, dx, dy], ...], paid, posters [{face: wall|roof, side [dx, dy], at},
  ...]}` (a wall poster's side is the wall's way out and `at` its first tile along
  the wall; a roof poster's side is the way its slope faces and `at` its first
  tile along the ridge); `build_enclosure`, `remove_enclosure`,
  `enclosure_error`, `place_poster`, `remove_poster`, `poster_error`; commands
  `build_enclosure`, `remove_enclosure`, `place_poster` and `remove_poster`; the
  snapshot carries `enclosures` and `enclosure_revision`.
- Walls in navigation: `terrain_graph.gd` (`_filter_neighbor`) and
  `terrain_navigation.gd` (`set_walls`, `crosses_wall`); every step is checked
  by `WorldState.terrain_edge_allowed`.
- `scripts/building_height.gd`: building heights, shared by picking and the
  roof's clearance.
- View: `enclosure_view.gd` (in `world_view.gd`; posters' lettering is raised
  `TextMesh` lettering), `enclosure_builder.gd` (the hall's `frame`, posters'
  boards, `poster_transform` and `poster_hit`, the slot a ray from the camera
  meets), the drag and poster tools, inspector and roof toggle in `main.gd`, the
  Structures section in `build_menu.json` and `build_catalog.gd`.

Tests: `enclosure_test.gd` (rules, doors, openings, navigation, stands, cost and
refund, commands, snapshot, save and load, the cheat, meshes and view, posters),
`enclosure_ui_test.gd` (headless, in the game: the menu, dragging a hall, the
cutaway, H, picking by the roof, hanging and removing a poster, taking the hall
down) and `build_menu_render_test.gd` (the Structures section). Captures:
`GRASS_LOOK_STEEL_MILL=1` with the `mill-*` views in `grass_look_capture.gd`;
`GRASS_LOOK_POSTERS=1` hangs the mill's posters, and `GRASS_LOOK_ROOFS=hidden`
cuts the halls away.

## Not yet

One kit (the steel hall) and rectangles only; no construction phase; no light
inside (by night the hall is dark; through a door the inside is lit as if open);
nothing sheltered from rain, cold or snow yet, and no pollution inside; no
roof cutouts for tall elements (tall buildings stay outside instead); the
port peer markers are not yet drawn on the wall openings.
