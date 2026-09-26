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

- Coal Mining → Clay Digging → Oven.
- Digging and Mining → Basic Glass melting.
- Basic scrap smelting → Basic Furnace → Crucible.
- Motorised Cart branches directly from settlement knowledge.

The four branches share a settlement root. Existing `unlock all` bypasses all
prerequisites. Kiln milestones display worked hours instead of raw seconds.

## Building selection and priority

Buildings have their own inspector, separate from the settler roster/meters.
The priority button cycles **1 (highest) through 5 (lowest)**, default **3**.
Production is evaluated in that order when competing for shared stock; ties use
stable building IDs. Idle cooking chooses higher-priority viable ovens first.
This does not steal manually assigned workers or replace the existing needs/haul
priorities. Disabled or input-starved buildings cannot consume inputs or train.

## Practical skills

Only actual productive minutes are counted, not elapsed calendar days, travel,
waiting, sleeping or health-adjusted output. Beginner learning thresholds are:

| Work context | Hours to level 1 |
| --- | ---: |
| Alone | 480 |
| With a same-level active colleague | 360 |
| With a higher-level active colleague | 180 |

Colleagues must be doing productive work in the same skill domain within 10m.
The fastest applicable context wins. Each mode keeps separate actual hours;
fractional completion is `solo/480 + peer/360 + mentor/180`, so moving between
contexts never loses or creates progress. All rates are resolved before awarding
levels to avoid order-dependent mentoring. The inspector shows credited hours
against the current context's target and explains these conversions.

Practical learning caps at level 1. Level 1 adds **10% relevant work speed** on
top of health/condition; an otherwise baseline 8h worker-cycle takes 8/1.1 =
7.273h (rounded to the existing minute work tick). It does not speed up walking.
Cooking, glassmaking, metallurgy, mechanical work, woodcutting, fishing, hunting,
gathering, digging and mining have separate domains. Recipes declare domain and
minimum level through existing labour data. Basic recipes accept level 0 so
beginners can learn. Tool repair requires Mechanical 1; advanced hematite recipes
require Metallurgy 1; inspecting the engine remains Ada-only.

Existing Exploration cache discovery, Survival ruin access and Metallurgy recipe
permissions remain. Weaponry remains a specialist flag with combat uses pending.
Old furnace-only learning hours migrate into solo Metallurgy credit.

## Night lighting

Night uses a cool directional moonlight, brighter sky/fill and modest exposure
compensation. Moonlight does not cast shadows, avoiding a second directional
shadow pass. Changes blend across the dawn hour (05:00–06:00) and the dusk hour
(18:00–19:00), with a little red at dawn and more at dusk. At speeds
above 2x the established stable-noon rendering is unchanged. Paused loads restore
lighting for the saved hour.

Tests: `settlement_systems_test.gd`, `settlement_systems_render_test.gd`, updated
frontier/cooking fixtures, and existing needs, schema, priority and simulation tests.
