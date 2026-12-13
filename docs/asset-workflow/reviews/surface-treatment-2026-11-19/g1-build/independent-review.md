# Surface Treatment G1 independent engineering review

**Ready for owner review, v9.** Engineering line references below refer to v8. The earlier hand-chain outrigger collision is resolved. The reviewed asset depicts a stationary working pose.

| Finding | Status and evidence |
|---|---|
| Trolley outrigger struck front longitudinal bracing during west pickup | Fixed. In `surface_treatment_builder.py` lines 244–254 the four transverse knees remain at the end portals, while the longitudinal knees and stringers occupy only the rear line at z = −1.99 m. The hand-chain arm crosses the front line at y = 4.05 m. The v8 front render shows the open travel path. |
| West pickup beyond the trolley run | Fixed. The cradle lies at x = −4.02 m. At pickup the outer wheel edge is at −4.248 m, leaving 47 mm to the inner face of the west stop at −4.295 m. The end crosshead begins farther west at −4.365 m. See lines 249, 266–275 and 419–421. |
| Folded covers obscured the hood intake | Fixed. The slot starts at y = 2.438 m, above the lid caps at 2.382 m. The front render shows the slot behind the clear basket path. |
| Valve header and gauge continuity | The earlier claim that the header stopped short was incorrect. The expanded acid port is at x = −1.40 m. Its header reaches −2.86 m and supplies all three tees. The gauge now has a visible branch. See lines 346–362. |
| Basket fit and circuit separation | The 648 mm outside basket fits the 910 mm tub bore with about 131 mm radial clearance. The paddle is parked at the rim. The rinse feed discharges above the open break tank. The brick hearth flue and acid exhaust have separate routes. |

I inspected the v8 Blender front render and checked the final builder, candidate port coordinates and the preceding front, reverse, top and mechanism views. These clearance checks use the authored geometry. A complete moving production cycle was outside the review.

I inspected the v9 front and reverse Blender renders. The wet oak vats and lids now read darker than the gantry, and the timber grain follows the long ridge beam. The buff paving keeps the dark transfer bars, drains and basket legible. I compared v8 and v9 metrics and verified matching triangle counts, group counts, bounds, pivots and port positions across all three LODs. The extra material surface fits the existing budget. The clearance findings remain closed.
