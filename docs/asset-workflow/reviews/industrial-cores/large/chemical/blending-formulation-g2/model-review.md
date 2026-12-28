# Blending & Formulation G2 · TL6

[Selected concept A](a.png) · [Blender overview][overview] · [G2 Chemical Plant][attached] · [Working cycle](working-cycle.mp4)

Builder review, pending owner approval for installation. The scene is staged. G1 and the eleven specialist orders remain unchanged.

## Layout and comparison

The twin white drums have green stripes, steel running tyres and dark gear rings. A grated spine gives access between both lines. Each 23.14 m jacket is 5.34 m across. The three rear silos are narrower than the concept brief at 5.2 m diameter to fit the access stairs, service decks and glazed hall in the 40 × 60 m plot. The top of the installation is 33.4 m above grade.

Both [drums][drives] have individual weigh feeds, fixed hoods, dust extraction and discharge conveyors. Product goes to a shared elevator, inclined screens and the [robotic bag line][pallet]. A roller bed moves the loaded skid into a strapping station. The skid and bag supply reset visually each cycle, independently of inventory. Two banks of three agitated tanks supply [paint and detergent filling][filling] through separate headers and pumps.

The [plan][plan] shows the layout between the dry drives and the tank bund. The first fit check caught an interference between one drive and a tank. The tank bank moved east and both supply risers were rerouted. The first silo stair clipped the hall, so the tower frame and stair were moved clear. The bagger was offset from the arm swing. The glass, motor blue, painted steel, panel joints, roof packs and downpipes read at close range. At plant scale, the two diagonals, raised silo rack and glass wing carry the silhouette. Individual packages need a close view.

## Verification

- All 280 inset panes passed the through-wall ray check. The Godot preview uses the shared transparent glass shader and packed material finishes.
- All [five service pipes][coupling] meet the core at 1.52 m height and 1.057 m pitch. Direct geometry checks covered [all four slots][errors] on the G2 Chemical Plant. Maximum flange mismatch was 0.003815 mm. The cutaway camera clips the canopy and vertical risers for visibility.
- Both drums cleared fixed structures in 12 sampled poses. Pinions and bearing rollers deliberately contact the drums. Both feed and discharge paths, the five service endpoints and six mixer branches passed geometry checks.
- Godot checked the southwest mounting in a staged scene, including 240 working frames at 24 fps, 17 moving meshes, fixed ports, quarter turn, bag release, hold when idle or disabled, and the ten-second wrap. Installed G1 and general process bay tests passed.
- The full export has 521,880 triangles, 101 mesh surfaces and no embedded texture maps. It uses the shared game materials. Distant LOD cost and settlement performance remain unmeasured.

## Reproduce

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/blending_g2.py -- build attached review
BAY=art_source/industrial_cores/large/chemical/blending-formulation-g2
REBIRTH_BUILDING_STAGE="$PWD/$BAY/stage" blender -b -t 4 "$BAY/blending_formulation_g2.blend" --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --script tests/oil_bays_capture.gd -- blending-g2 check
AGENT_GODOT_WINDOW=1 godot --path . --script tests/oil_bays_capture.gd -- blending-g2
ffmpeg -v error -y -framerate 24 -i /tmp/rebirth-bf2/%03d.png -frames:v 500 -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -movflags +faststart docs/asset-workflow/reviews/industrial-cores/large/chemical/blending-formulation-g2/working-cycle.mp4
```

[overview]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Overview.png
[attached]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Attached-G2.png
[drives]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Drives.png
[pallet]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Palletiser.png
[filling]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Filling.png
[plan]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Plan.png
[coupling]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Coupling.png
[errors]: ../../../../../../../art_source/industrial_cores/large/chemical/blending-formulation-g2/Attached-G2.json
