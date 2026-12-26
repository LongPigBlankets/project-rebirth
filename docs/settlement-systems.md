# Saves, research, priorities and skills

## Saving and loading

Esc / the top-right menu offers **Save game** and **Load game**. Named slots are
stored in `user://saves`; the existing F5/F9 quicksave remains at
`user://settlement.json` and is also listed in the browser. Saving a new slot
does not overwrite another. Overwriting a selected slot requires confirmation.
The previous valid file is retained as `.bak`, visible and loadable in the browser.
Files are written and validated as temporary siblings before atomic replacement.
A damaged/missing save leaves the running settlement untouched. The menu pauses
the simulation; Back returns to the menu. Loading warns about unsaved changes.

Saves include the existing map heights, deposits, goods, production, needs,
research, cart/frontier state plus building priorities and all skill practice.
Moving settlers' destinations are restored and paths recalculated against the
loaded terrain. Camera/graphics settings are not settlement data.

## Research

T / Research opens one navy-and-brass connected-card tree, borrowing Carbon and
Capital's overview, card-and-connector, zoom/pan and search approach without its
category tabs or currencies. Select a card for prerequisites and rewards.
Fit tree restores the overview; search dims nonmatching cards, preserving context.
Existing milestones still unlock automatically. Explicit dependencies are:

- Coal Mining → Clay Digging → Kitchens.
- Digging and Mining → Basic Glass melting.
- Basic scrap smelting → Basic Furnace.
- Motorised Cart branches directly from settlement knowledge.

The four branches share a settlement root. Existing `unlock all` bypasses all
prerequisites. Kiln milestones display worked hours instead of raw seconds.

## Building selection and priority

Buildings have their own inspector, separate from the settler roster/meters.
Priority runs from **1 (highest) to 10 (lowest)**, default **5** (owner, 2026-12-25).
Production is evaluated in that order when competing for shared stock; ties use
stable building IDs. Idle cooking chooses higher-priority viable ovens first.
Idle haulers and drivers fetch the piles beside higher-priority buildings first,
then the nearest. This does not steal manually assigned workers or replace needs. Disabled or input-starved buildings cannot consume inputs or train.

## Practical skills

Only productive minutes earn practice. The hours below are additional hours
for each promotion. Productivity applies to work in the corresponding domain.
Health, tool, crew and workplace effects still apply independently.

| Target | Productivity after promotion | Solo hours | Peer hours | Mentor one level ahead | Solo with manuals | Mentor with manuals |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 | 110% | 160 | 120 | 60 | 96 | 36 |
| L2 | 120% | 320 | 240 | 120 | 192 | 72 |
| L3 | 130% | 480 | 360 | 180 | 288 | 108 |
| L4 | 160% | 800 | 600 | 300 | 480 | 180 |
| L5 | 200% | 1,200 | 900 | 450 | 720 | 270 |

A colleague must practise the same skill within 10 m or at the same workplace.
An equal-ranked peer gives 4/3 of solo credit. A mentor one level ahead gives
8/3, two ahead gives 3× and three or more ahead gives 3.5×. Only the fastest
rate applies. An L5 settler can still mentor others. Midnight awards at most
one rank per subject and carries excess credit forward. The inspector converts
the current progress into hours at the last work rate and current coverage.

Logistics affects vehicle travel. Ordinary walking stays at its existing pace.
Special rules for combat damage, patient healing, regional command, diplomacy
and ruin access remain separate. [Survival, Leadership and Negotiation](design/expedition-skills.md)
have no manuals. Survival and Leadership require a higher-ranked travelling
companion on the same expedition. Negotiation advances immediately on
successful expeditions and peaceful resolutions, with 1, 1, 2, 4 and 8 new
successes needed for L1–L5.

### Workshop manuals

Survey a ruin with a Survival specialist to recover its cache. Where a ruin
has sections, the first successful survey reveals the entire cache. Finding
a site from a watchtower alone gives no books. Each subject uses eight
different sites selected by the map seed, with 15 volumes distributed across
those sites. For example, search garages, industrial depots and factories for
Mechanics. The workshop lists promising locations and missing volume numbers.

Each target level has an independent set. Chemistry L3 requires volumes 1–3
of the L3 edition. A complete set reduces the time for that promotion by 40%
while practising within 20 m of the workshop centre. The bonus combines with
mentoring and applies once even where coverage overlaps. Moving out of range
preserves earned credit. Incomplete sets confer no benefit.

The first operational workshop takes unfiled books. Move a subject's whole
collection using **Host this subject here** at another workshop. New volumes
join that subject automatically. Producing 100 Communications Equipment units
across G3 (Rugged laptop) and G4 (Long-distance terminal) permanently shares
the library. Each operational workshop then covers its own 20 m radius.
Salvage, inventory transfers and lower grades do not advance this counter.
Saves retain host assignments, volume progress and production credit.

## Night lighting

Night uses a cool directional moonlight, brighter sky/fill and modest exposure
compensation. Moonlight does not cast shadows, avoiding a second directional
shadow pass. Changes blend across the dawn hour (05:00–06:00) and the dusk hour
(18:00–19:00), with a little red at dawn and more at dusk. At speeds
above 2x the established stable-noon rendering is unchanged. Paused loads restore
lighting for the saved hour.

Tests: `settlement_systems_test.gd`, `settlement_systems_render_test.gd`, updated
frontier/cooking fixtures, and existing needs, schema, priority and simulation tests.
