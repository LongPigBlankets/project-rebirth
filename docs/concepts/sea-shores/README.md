# Pebble shore / future sea-shore concept

Preserved on 11 September 2026 before replacing the river's beach-like margins.
This is an art reference and source snapshot, not an enabled ocean feature.

![Broad pale gravel margin, shallow water and contact foam](reference.png)

## Reusable appearance

- Wide, pale pebbly foreshores and gradually descending submerged beds.
- Bright green-blue shallows with visible gravel and subtle caustics.
- A broken foamy waterline, wet/dry rock variation, boulder bars and driftwood.
- Shared mesh batches, distance filtering, full material mipmaps and flow maps.

The `.txt` files preserve the working terrain/grass/debris generators and ground/
water shaders used before the river-bank change. They are deliberately not loaded
by the game. Referenced material assets remain under `assets/terrain/`; supporting
mesh batching and debris shaders remain in `scripts/` and `shaders/`.

Key old parameters: gravel blend wetness **0.035–0.28**; grass stops at **0.13**;
channel descent **0.40–0.95**, depth **0.95m**, ground datum **−0.035m**, water
surface **−0.12m**. Shallow-bed colour fade **0.49–0.95**, shoreline wash
**0.50–0.69**. All wetness values are from the filtered navigation-derived mask.

Future sea shores need their own coastal shape/depth mask, wave approach/breaking,
and potentially tides. Do not reuse the river's downstream flow or gameplay water
tiles as ocean hydrology. The screenshot preserves the older lighting/palette as
well; those are independent of this shoreline concept.
