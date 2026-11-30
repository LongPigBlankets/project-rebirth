# Overground pylon appearance review

[Open the HTML review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/pylons/index.html>).

G1 timber, G2 100kV, G3 400kV, G4 800kV. These are straight-line supports; cable spans, routing and installation remain separate. G1 nominal voltage is unspecified. No gameplay capacity or technology levels were invented.

## G3 revision

The former fork pinched to two narrow points on a 1.6m-wide mast head. The revised head is 3.1m wide, with a 0.9m-wide root for each fork, four load-bearing chords per arm, triangulation on all four faces, knee braces into the upper mast and paired bolted reinforcing plates. The middle conductor window stays clear. Overall envelope, foundations and wire anchors remain unchanged. G1/G2/G4 GLB hashes remain identical to build-v1.

![G3 revised](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/pylons/build-v2/renders/pylon_g3-iso.png>)

## Ladder

| Grade | Nominal kV | Near triangles | Isometric |
|---|---:|---:|---|
| G1 | Unspecified | 10,293 | ![G1](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/pylons/build-v2/renders/pylon_g1-iso.png>) |
| G2 | 100 | 15,757 | ![G2](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/pylons/build-v2/renders/pylon_g2-iso.png>) |
| G3 | 400 | 35,969 | ![G3](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/pylons/build-v2/renders/pylon_g3-iso.png>) |
| G4 | 800 | 96,133 | ![G4](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/pylons/build-v2/renders/pylon_g4-iso.png>) |

## Verification

623 Godot checks passed: import, all LODs, material/UV presence, bounds, rotated wire markers and surface/triangle budgets. 37,995 straight-conductor versus structural-member checks passed. These checks do not simulate structural loads, conductor sag, wind swing or electrical flashover clearances. Visual review used Blender front/isometric/reverse captures and Godot near/medium/far captures.

Sources and engineering references are in [the scoped contract](scoped-contract.json). Geometry sources, textures, artifact hashes and tool versions are recorded in manifest.json and validation.json. Primary agent only; no child agents or image API calls. Exact token usage is unavailable rather than estimated.
