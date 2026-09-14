# Settlement inventory

Click either resource line in the top bar to open Resources. Each catalogue good
(including zero stock and all raw/cooked variations) has a parent row and
expandable grade children. Search filters goods; Expand/Collapse grades affects
all rows. Only goods have icons. Escape or Close dismisses the panel.

The left settlement and build panels each have a Close button. The top-left
settler summary reopens the roster, and Build reopens construction.

## Counts and flows

Quantity is **owned inventory**, including stock/supplies, loose piles, carried
goods, personal tools/bottles, furnace buffers and cart cargo/deployed carts.
Hover parent rows for the location breakdown. Unextracted deposits and hidden
cache contents do not count. Physical storage water mirrors communal stock and
is counted only once. Hematite has its own rust-red ore model and top-bar notice
for quantities outside storage; mining still drops ore at the digsite entrance.

Production and consumption cover the trailing 86,400 simulation seconds, not
the current calendar day. Gathering and completed recipes count at the time
they happen; meals, storage-water use, bottle conversion/emptying, construction
and fuel loaded into engines count as use. A returned empty bottle is an output.
Refilling converts a bottle plus water to bottled water. Picking up equipment,
hauling, crucible transfers, initial stock and cache loot are not production.
River drinking uses the natural source, not inventoried water, so it has no
inventory flow. Net is production minus consumption; it is not inventory change
from loot, debugging or other external grants.

Current stock, hauling and recipes support **G1 only**. Grade children come from
the catalogue (and recorded grade activity), with independent flow totals; this
UI does not silently enable higher-grade production or invent G2/G3 inventory.

## Implementation

`goods_accounting.gd` is simulation-only. Sparse timestamped events coalesce
simultaneous changes per good/grade, and expire as simulation time advances.
The history is saved; older or null histories start at zero without fabricating
past production. Existing saves cannot reconstruct their earlier 24 hours.

Snapshots publish a small, recursively read-only summary. They deliberately do
not clone the rolling event history. The resource panel updates existing tree
items every normal HUD refresh, preserving scrolling and expansion. Icons are
cached 32px vector silhouettes; no extra 3D viewports or per-frame icon renders.

Tests: `goods_accounting_test.gd`, `resources_panel_render_test.gd`, and the
updated general `render_test.gd`; all are wired into `Test-Rebirth.ps1`.
