# Reviewed assets installed — 5 October 2026

PR packaging (11 October): this asset-only branch excludes the river simulator and Forward+ changes. The 5 October logs below are historical evidence from the combined working tree. G2/G3 hydro are visual prototypes here; current isolated-branch checks are recorded in `pr-validation.json`.

Owner authorization: install everything available so far, then test assembling chains on the map. Enclosures are concepts only.

**97 exact-source-hash building GLBs installed**, representing **88 catalogue models plus 9 column variants/sections**. **41 pipe GLBs** installed as a reusable visual library (includes demonstration assemblies). Original reviewed sources remain intact. Pre-install catalogue backups are under `.asset-image/installations/2026-10-approved-backup`.

[Map review](../../review-pages/installed-chains/index.html) · [Wall and roof concepts](../../review-pages/enclosure-concepts/index.html)

Reviewed GLBs are stored in Git LFS. Run `git lfs pull` after checkout before importing in Godot. The bundled HTML and images can be served locally from `docs/asset-workflow/review-pages/`.

## Integration changes

- All four factories respect the catalogue asset path, including existing model kinds. Prevented duplicate legacy/new workshop models in WorldView.
- Preserved existing recipe, worker and production data. New modules use the existing explicit prototype policy. Modern and Advanced workshops inherit existing workshop crafts rather than invent new conversions.
- Copied the current central workshop attachment contracts, including the floor below the mount plane, named chimney extensions and grade-specific door collars. Earlier scoped briefs had stale envelopes.
- Kept connector areas intact, including individual spacing/height and routed semantics. Validated all physical endpoint markers against the runtime catalogue in all four orientations.
- Installed pipe pieces are accessible through `PipeVisual.create(piece, good, lod)`; the content/cloth shader and underground representation remain reusable.
- Preserved Cooling G2's declared RackSpray group, shader and stopped-state behaviour during promotion.
- Removed independent LOD hysteresis dead zones from workshop and retort factories. Real map captures exposed missing static machinery near the boundary; 24 cold-start GPU probes now pass.
- Externalised matching texture pixels without changing model geometry. Building GLB payload decreased from 1,055,441,124 to 588,666,948 bytes. Those figures exclude external texture files and are not a VRAM reduction claim.

## Verification

`verification.json` records **8,733 passing assertions** across schema/catalogue, asset contracts, loading and placement, room/column assembly, steel production, retorts, pipe visuals, water gameplay, ladder metadata, cooling spray, GPU LOD and real-map capture checks. Full output is in `checks/`. The specification validator reports **0 errors and 71 warnings**; warnings include pre-existing missing tall-element metadata and report-mode style checks. Ladder metadata checks do not establish silhouette legibility because this installation pass did not regenerate strategy masks.

Map fixtures use the actual main scene and terrain, with a cleared and levelled test patch. They do not open or overwrite a player save. Nine captures include:

1. Existing steelworks — all physical connections meet; production regression outputs haulable steel.
2. Advanced thermal assembly — burner, chamber, carbon feeder, injection lance, casting and cooling endpoints meet.
3. Casting → rolling → machining — exact endpoints and transport classes.
4. Alloy retort → condenser — exact 0.45m gas connection.
5. Six-room workshop — all rooms simultaneously mounted, front and reverse views.
6. G1–G3 process columns — 2/3/4 slots; all nine generic sections mounted in the contract test.
7. Separator/filter/contactor layout — banks explicitly remain unconnected pending routing.
8. Pipe branch, riser, 5m clear span and 5m support examples on the map.

The 39 attachment/host combinations and all four port rotations pass. Workshop rooms were mounted by the existing assembly API for this fixture; they are not claimed to have a player construction/research UI.

## Remaining boundaries

- **Unavailable historical exports:** gas storage G1–G3 and particulate filter G1–G4. No matching GLBs were found in the available project trees, including hidden staging folders. Restore the reviewed exports or rebuild/re-review before including them. They were not silently substituted.
- Most new processing grades have no recipes. Correct placement and connector geometry do not imply functional conversion or transport.
- Workshop room construction/research controls and persistent installed-room state are still separate gameplay work. The parts themselves are installed and their mounting API is tested.
- Column shells expose physical sockets but deliberately no fabricated process ports. Assigning an actual chemical function to each shell is separate from mounting generic visible sections. Standalone modules are not silently shrunk to fit.
- Pipe routing/construction, contents simulation, material compatibility and connected storage are not supplied by installing the pipe visual kit. Adjacent connector banks do not automatically link. Hydro dam supply tests are independent and still pass.
- Filtration G4 replaces the G3 cake output and changes the filtrate connector to a bank. Catalogue metadata records the migration requirement; it is not an implemented automatic connected-upgrade UI.
- Runtime consolidation remains necessary for dense maps. Against the same camera/map without buildings, the six-room workshop added **865–1,086 draw calls**, the chemical trio **632**, the column trio **440**. Map and asset pass counts are in `map-test.json`; no FPS or gameplay performance threshold is claimed.

## Reproduce

From the repository root, use the configured `godot` shim. Re-running the installers requires the original local review staging sources named in `selection.json`; those source exports are not duplicated in Git. The installed GLBs and their external textures are included and can be imported/tested directly:

```sh
python3 tools/install_reviewed_assets.py             # verify/prepare exact selection
python3 tools/install_reviewed_assets.py --execute   # install selected reviewed buildings
python3 tools/install_pipe_visuals.py               # verify recorded pipe source hashes
python3 tools/install_pipe_visuals.py --execute

godot --headless --editor --path . --import
godot --headless --path . --script tests/generated_modules_test.gd
godot --headless --path . --script tests/installed_assemblies_test.gd
AGENT_GODOT_WINDOW=1 godot --path . --rendering-method gl_compatibility --windowed --resolution 1600x1000 --script tests/installed_chains_capture.gd
AGENT_GODOT_WINDOW=1 godot --path . --rendering-method gl_compatibility --windowed --resolution 256x256 --script tests/installed_lod_render_test.gd
```

`selection.json` identifies review sources and input hashes; `installed.json` records installation destinations, output hashes and prepared catalogue entries. `pipe_assets.json` carries pipe source/output provenance. Enclosure prompts, dimensions and output hashes are under `docs/asset-workflow/concepts/modular-enclosures/`.
