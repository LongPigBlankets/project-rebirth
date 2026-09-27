# Heat goods and module connections

Four distinct energy goods, measured in MWh. Temperature band and inventory quality grade are separate concepts.

| Good | Temperature contract | Indicator |
| --- | --- | --- |
| Low Heat | Below 100°C | Gold flame, 1 |
| Medium Heat | 100°C to below 800°C | Orange flame, 2 |
| High Heat | 800°C through 1800°C | Red flame, 3 |
| Ultra High Heat | Above 1800°C | Pale flame, 4 |

The overlapping 800°C boundary is assigned to High Heat. Exactly 1800°C remains High Heat, matching “above 1800” for Ultra High Heat.

A process requests one heat good and its quantity. No automatic substitution between bands, even with excess lower-temperature heat. Cascading inside a process is implicit. Duplicate or multiple heat inputs, zero demand and optional heat inputs are rejected. Existing `steel_g1` consumes 2 MWh High Heat; `steel_g2` consumes 3 MWh. Coal/charcoal heat-source recipes each produce 1 MWh High Heat, preserving existing fuel balance and duration.

Heat cannot enter ordinary pipes, underground pipes, conveyors, chutes, carts, settlers or ground piles. Direct transfer requires adjacent, opposite-facing heat ports at matching heights. Input pools read connected module buffers, never remote communal stock. The pool helper works with dedicated heat inlets on other modules as well as the existing steel chamber.

`heat_pipe` is a reserved transfer method with `buildable: false`; there is no player heat-pipe module or routed heat-network simulation in this pass. The four goods, indicators, recipe checks and direct-transfer rules are implemented now. The live steel chain uses High Heat. Low/Medium/Ultra production recipes and assignments to future processing modules still need process-specific design. Burner G1–G4 remain prototype assets with no operating recipes; changing their colour does not activate production.

Legacy generic `heat` in local buffers, batch reservations, ownership maps and goods-history events migrates to `high_heat`. Building IDs stored under a batch's `heat` field remain IDs. Save/load tests complete a legacy reserved batch without double consumption.

The burner ladder has a shared power/heating burgundy identity, independent of the industry using its output. Heat-good icon colours do not repaint its casing.

## Engineering note

Choose the heat band for the actual process, not simply the product name. Aluminium electrolysis operates around 960°C, according to the [Australian Aluminium Council](https://aluminium.org.au/wp-content/uploads/2021/10/220719-PATHWAY-FACT-SHEET-04-ALUMINIUM.pdf); it therefore belongs in High Heat if modelled as an external heat demand, with electrical energy accounted separately. Graphitization can require temperatures approaching 3000°C, as described by [Carbolite Gero](https://www.carbolite.com/files/37231/graphitisation-at-up-to-3000-c-what-is-it-good-for.pdf), making Ultra High Heat appropriate for that process. No blanket aluminium-to-Ultra recipe assignment was added.

## Validation

- Heat contract: 134 checks, including boundaries, quantities, exclusive recipe inputs, transport restrictions, connected buffers, migration and icons.
- Utility production/save-load: 542 checks, including completing a saved legacy heat reservation.
- Steel chain: 30 checks.
- Staffing: 108 checks.
- Data schema: 1,313 checks.

All above pass. The utility/staffing fixtures were updated to explicitly create completed buildings; utility fixtures now supply cooling water. Broader pre-existing production-UI/accounting tests still have outdated construction/placement fixtures; they are not claimed as passing here.
