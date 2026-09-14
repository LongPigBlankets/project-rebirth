# Reversible lighting looks

Open **Esc → Settings → Graphics → Lighting Look**, select a preset, and press
**Apply**. Selecting **Original (baseline)** restores the existing lighting and
grass/ground saturation. **Back/Esc** discards an unapplied selection.

The default remains Original. Existing `graphics.cfg` files without a look keep
the original appearance. The choice is stored in `[lighting] look` in the graphics
preferences, not in settlement saves. Applying while paused updates the look at
the frozen sun position. Existing shadow switches remain independent.

| Preset | Colour curve | Sun multiplier | Daytime fill multiplier | Daytime exposure multiplier | Grass/ground saturation |
| --- | --- | ---: | ---: | ---: | ---: |
| Original | ACES | 1.00 | 1.00 | 1.00 | 1.00 |
| AgX only | AgX | 1.00 | 1.00 | 1.00 | 1.00 |
| Balanced daylight | AgX | 0.86 | 1.12 | 1.10 | 0.82 |
| Soft, muted daylight | AgX | 0.72 | 1.22 | 1.16 | 0.68 |

Daytime fill/exposure multipliers ease back to 1 at night. The chosen colour curve
still applies at night. Sunrise, sunset, moon energy, paused lighting and fixed
noon at faster simulation speeds are otherwise unchanged.

Grass and ground use a luminance-preserving saturation uniform, including distant
ground LODs and grass backlighting. No images, normals, roughness maps, tree colours,
building assets, culling or mipmap settings are modified. No extra lights, shadow
passes, global illumination or baked occlusion were added in this comparison pass.
Shadow *contrast* changes, not the shape/filtering of shadow edges.

Implementation: `scripts/lighting_looks.gd`, `scripts/lighting_controller.gd`,
`scripts/shadow_settings.gd`, `scripts/game_menu.gd`, and the two terrain/grass
shaders. Presets always recompute from the baseline rather than accumulating
multipliers, so repeated switching is reversible.

## Reproduce the comparison

```sh
'/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot' \
  --path '/Users/crisu/Project Rebirth' --windowed --resolution 1920x1080 \
  --script res://tests/lighting_looks_test.gd --quit-after 350
```

This creates a disposable scene with both the tent and warehouse at 09:00, using
the same camera, paused grass animation, geometry and shadow settings for every
look. Foreground resource visuals and people are hidden equally in all previews
to keep both buildings visible. No player save or active graphics config is
modified. Test preferences and screenshots are written beneath
`/private/tmp/rebirth-lighting-looks`.

Verification: 60 look/capture checks and 44 existing graphics-menu checks pass.
The comparison scene reports 639 visible draw calls for each preset; this is not
an FPS/GPU-time benchmark. The same shaders gain a small saturation calculation,
without new texture reads or added scene render passes.
