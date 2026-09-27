# Deep pine meadow and earth river banks

Approved palette option 3 is now the default: ground RGB multipliers
`(0.43, 0.64, 0.56)` and grass `(0.47, 0.66, 0.57)`, applied consistently across
near/far material blending. Mipmaps and the existing geometry LODs remain intact.
The preview's lighter haze is also retained: density `0.0004`, daytime brightness
`0.4`; sunlight, exposure and ambient lighting are otherwise unchanged.

Trees keep the original three green hues. The darker half of the six cached mesh
variants has a 10% darker base, while existing per-leaf light/dark variation is
preserved. No autumn palette is enabled and tree geometry is unchanged.

## River changes

- Narrow earth banks replace the wide pale gravel margins. Grass approaches
  wetness `0.29` rather than `0.13`; exposed soil transitions over `0.28–0.49`.
- The existing terrain mesh descends over wetness `0.43–0.76`, rather than
  `0.40–0.95`. Dry walking-height land stays flat, while the underwater bank drops
  more steeply. The water plane stays at −0.12m and the maximum bed depth stays
  unchanged. No raised collider or navigation barrier is introduced.
- Darker wet soil, subtle sediment layers and fewer, darker small pebbles replace
  the beach strip. Earth slopes are not automatically shaded as grey hill rock.
- Shallow-bed colour is darker and narrower, with less continuous shoreline foam
  and fewer bright caustics. Existing boulder/driftwood wakes and eddies remain.
- The pond retains its gentler shore profile. River changes also continue into
  the landscape apron without changing the river's path or width mask.

This reuses existing meshes, batches and texture samples. There are no additional
lights, shadow maps, per-frame CPU fluid simulation or gameplay-state changes.
Grass instance count increases slightly as it grows closer to the river; small
river-pebble density decreases. Drinking, bridge access and worker navigation are
covered by their existing regression tests.

Later pass: pools and riffles, uneven waterlines, point bars, cut banks, a pebble
riverbed and waterline stones. See [river water look](river-water-look.md).

The previous shoreline is preserved under [the future sea-shore concept](concepts/sea-shores/README.md),
with its original screenshot, source snapshots and material/profile parameters.
