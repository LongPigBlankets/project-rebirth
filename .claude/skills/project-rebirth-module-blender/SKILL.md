---
name: project-rebirth-module-blender
description: The pipeline for designing, building and installing Project Rebirth's production modules (furnaces, mixers, machine tools, assembly, presses, stores, plants) as scripted Blender models, from free draft to moving model in the running game. Use it whenever the owner asks to draft, mock up, build, rebuild, enclose, enlarge, regrade, repaint or animate a module or a grade of one, says things like "build G3", "G4 needs another pass", "fill the space better", "show me all four in the game" or "do the next manufacturing module", or asks for module pictures or before/after pairs, even if Blender is not mentioned. Also has the fast way to run the project's tests. Not for goods icons, terrain, vehicles' driving or UI.
---

# Project Rebirth modules: draft to game

A module is one Python builder in `tools/blender/` that draws a model with shared parts, one small script that moves it, and a few catalogue lines. Everything slow or fiddly (building, photographs, clash checks, the real game, before/after pairs, tests) is one command:

```
K=.claude/skills/project-rebirth-module-blender; python3 $K/scripts/module.py -h
```

Run it from the repository's root. It starts the engines through the owner's shims, limits its own time and stops what it started. Set `MODULE_WORK` to your scratchpad so its temporary files go there.

A chemical or petrochemical plant starts from `tools/blender/plant_kit.py` (pipes, columns, drums, walkways, pumps, casings on a plot of any size, with a check that follows every pipe); `assets/plant_example.py` is a tiny one to copy.

Read before you start:
- `references/look.md`: what the owner has ruled about shape, materials, flow and grades. Most second and third passes so far came from breaking one of these, so check a draft against it before showing it.
- `references/wiring.md`: how a builder is laid out, the parts that exist already, and every file a new or changed module touches. Read it when you build.

## The steps

The owner decides from pictures. Each round of pictures is cheap; each wrong build is not. So settle the shape first and wire it up once.

1. **Brief.** One line per grade: footprint, Tech Level, the one mechanism that says what the module does, and where goods, power and waste enter and leave. Ask only for what the owner alone can decide (quantities, a missing grade). The footprint is the same for every grade.
2. **Free draft.** Copy `assets/builder_template.py`, or import the current builder when a grade is being changed, and build into `assets/buildings/draft_<name>` (textures are found by a path that counts folders, so a draft must sit exactly that deep). Draft all grades together so that the steps between them can be judged.
3. **Show it.** `photo` from the front and back, plus a close view of anything new. Look at the sheet yourself against `references/look.md`, fix what is wrong, then send it. Say in a line per grade what changed.
4. **Mockup, if the owner wants one.** Paid pictures go through `./tools/asset-image` and need a yes to that number of pictures first; a yes covers only those. Then build to the mockup shape by shape.
5. **Build into the game** after a yes. Follow the list in `references/wiring.md`: builder, moving script, ports, catalogue, click areas, test, doc.
6. **Check.**
   - `clearance KIND --script res://scripts/<x>_model.gd --was HEAD` finds moving parts that cut through others. Lines marked `NEW` are pairs that did not touch in the earlier model: explain or fix each one. A contact at every moment is usually a bearing or slide; one at a few moments is usually a clash. Pairs marked `as before` still need a look if you moved them (`--places 50` lists where).
   - `test --related <changed files>` runs the suites that name what you changed, in a minute or two.
7. **Show it in the game at once.** `play` puts real buildings with crews and stock into the running game. Send the picture **before** the full test run: the owner once waited twenty minutes for a picture that was ready.
8. **Finish.** `icons` for the build menu, `pair` for the Desktop folder, the module's doc, then the full suite in the background: `test --all --save new.json --against old.json` (about 5 minutes). It leaves out the `*_render` suites, which need a window, and `generated_modules`, which takes far longer: run that one with `test generated_modules --cap 1500` when many models or the shared finish changed. Commit when it is clean.

## Commands you will use most

```
python3 $K/scripts/module.py build portal_mill bridge_grinder --out assets/buildings/cutter
python3 $K/scripts/module.py photo --out sheet.jpg machine_tool_g3 machine_tool_g3@back assets/buildings/draft_x/g3.glb@105/16/6/7.5/3.4/-1.6 --kind machine_tool_g3
python3 $K/scripts/module.py clearance machine_tool_g4 --script res://scripts/machine_tool_model.gd --cycle 52 --was HEAD
python3 $K/scripts/module.py play --out shots --views front,back machine_tool_g2 machine_tool_g3=order_moving_parts_1_c2be39f89f2f
python3 $K/scripts/module.py icons machine_tool_g3
python3 $K/scripts/module.py pair machine_tool_g3 "Machine Tool G3"
python3 $K/scripts/module.py test --related scripts/machine_tool_model.gd assets/buildings/cutter/machine_tool_g3.glb
```

A view is `front`, `back`, `left`, `right`, `top`, or turn/tilt/width/x/y/z in metres from the plot's middle.

## Finding what floats or cuts

`blender -b --python $K/scripts/collisions.py -- BUILDER GRADE…` (for builders on `plant_kit.py`) tests every drawn part against every other: which hang in the air, and which run through each other. A pipe audit sees only pipes; this one found braces through motors, valves in fans and vats on nothing. Run it before showing a model and judge every line.

## Without endangering the computer

`python3 $K/scripts/careful.py -- COMMAND` runs one heavy job at a time at low priority. It waits while memory or the processor is short, and stops the job it started before memory runs out. The owner's Mac crashed twice in December 2026 when locked memory reached 22.5 of its 24 GB, which only a restart gives back. Use it for every Blender, Godot and test run in long or unattended work, and always when several agents share the machine. `--show` prints the figures.

## Keeping it quick

- Build, import and photograph in one shell call, and send several independent builders at once; each build takes seconds and one import serves them all.
- One photo run takes any number of shots, so ask for the front, back and close views together.
- Four tests at a time is the limit, and never two copies of the project at once: they share one save folder. Do not change catalogue files, models or scripts while tests run, or the results mean nothing.
- Pictures taken before a rebuild are stale. After any change, rebuild, then check, then photograph, in that order.

## Things that have gone wrong

- **Never run** `production_facilities.py` or `install_recipe_review.py`: they overwrite hand-made catalogue changes. Recipes change in `tools/recipe_revisions.py`; `buildings.json` by small text edits, never by writing the whole file again.
- A material with "Glass" in its name is tinted by the game. Use the kit's panes.
- Bright steel that looks right on the photo stage can turn white or black in the game. Judge it with `play`.
- **Compare the export with the game, every time** (the owner has seen finishes get lost). `finish_carried_over_test.gd` compares colour, polish, roughness, relief and glass of every kit-built module. Then look: `photo MODEL.glb@view --kind -` shows the bare export, `--kind KIND` the finish the game gives it, `play` the real thing.
- **Judge the far version too.** Players mostly see that one. Rings need as many sides as the shell they sit on, or they dip in and out of it, and stairs should become one ramp, not a few loose treads. Large models switch to simpler versions later than small ones (`allow_for_size` in `scripts/detail_levels.gd`).
- "One colour" from the owner has meant the main machine's own colour, not a new one. When something is moved away, the space it leaves is filled.
- Gears mesh only when teeth divided by radius is equal for both; `mesh`, `beside` and `spur` in `assembly_kit.py` see to that. Their speeds in the moving script must follow from the teeth.
- Pipes, rods and shafts must end in something. Follow each one with a close view.

When the owner gives a new ruling on looks, add it to `references/look.md` so that the next module starts from it.
