#!/usr/bin/env python3
"""Package actual Godot captures and simulation test evidence for local review."""
import hashlib
import html
import json
import re
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
out = root.parent / 'review/water-system'
docs = root / 'docs/water-system'
metrics = json.loads((out / 'metrics.json').read_text())
tests = json.loads(Path('/tmp/rebirth-water-tests.json').read_text())
assert tests['failures'] == 0, 'Do not package failed simulation tests'
titles = ['Downhill test river', 'River dammed', 'Bank breached: diverted flow', 'Two downhill branches', 'Left arm blocked', 'Initial lake', 'Ten minutes of rainfall', 'Lake bank breached', 'Current shear at the split', 'Turbine outlet mixing · subtle natural sediment']
cards = []
for m, title in zip(metrics, titles):
    cards.append(f'''<article><h2>{html.escape(title)}</h2><a href="{m['name']}.png"><img src="{m['name']}.png" alt="{html.escape(title)}"></a><p>{m['elapsed_s']:.0f} simulated seconds · {m['volume_m3']:.2f} m³ stored · balance error {m['balance_m3']:.2e} m³<br>Step {m['step_ms']:.2f} ms · mesh {m['mesh_ms']:.2f} ms · {m['water_triangles']:,} water triangles</p></article>''')
game_cards = []
for name, title in [('11-game-wheel', 'In-game operating wheel · subtle natural sediment'), ('12-game-river', 'Dynamic river in the settlement'), ('13-game-controls', 'River water controls in the game'), ('14-dam-g2', 'Direct dam outlet · operating G2'), ('15-dam-kaplan', 'Same dam · upgraded Kaplan G3'), ('16-dam-controls', 'Dam construction controls')]:
    if (out / (name+'.png')).exists():
        game_cards.append(f'<article><h2>{title}</h2><a href="{name}.png"><img src="{name}.png" alt="{title}"></a><p>Actual game scene: authoritative river state, operating machinery and settlement controls.</p></article>')
page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Water / terrain lab</title><style>body{margin:0;background:#14232c;color:#e4eeeb;font:16px/1.55 system-ui}main{max-width:1550px;margin:auto;padding:32px}h1{font-size:36px;margin-bottom:8px}h2{font-size:20px}p{color:#b4c7c6}a{color:#8bded9}code{color:#f4d594}section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}article{background:#1b303a;border-radius:12px;padding:18px}img{width:100%;display:block;border-radius:6px}header{max-width:950px;margin-bottom:30px}.summary{border-left:3px solid #80d1c0;padding-left:18px}@media(max-width:900px){section{grid-template-columns:1fr}}</style><main><header><h1>Water / terrain lab</h1><p><a href="appearance/?v=1"><b>New: water appearance, obstacles and pollution comparison →</b></a></p><p>Actual Godot simulation captures: downhill rivers, branching flow, dam backwater, rain accumulation and bank-breach diversion.</p><p class="summary">The <b>River water</b> panel now includes costed graded dams, direct-mounted G2/G3 turbines, river/groundwater pump sources and separate pollution transport. White wheel froth and spray are restored. General pipe modules come next. New games enable the corridor; older saves can opt in. The separate test map runs in Godot: <code>./tools/water-lab</code> from the worktree. Natural sediment stays invisible below 150 mg/L and produces only faint green haze above that; strong pollution colours are reserved. This page compares recorded states. Terrain drives routing; no painted flow paths.</p>'''
page += f'<p><strong>{tests["checks"]:,} core water checks passed; additional gameplay and integration receipts are linked below.</strong> <a href="GAME_COMPLETION.md">Gameplay controls and remaining work</a> · <a href="README.md">Water model</a> · <a href="validation.json">Validation and source hashes</a></p></header><section>'+''.join(game_cards+cards)+'</section></main></html>'
(out / 'index.html').write_text(page)
shutil.copy2(docs/'README.md',out/'README.md')
shutil.copy2(docs/'GAME_COMPLETION.md',out/'GAME_COMPLETION.md')
shutil.copy2('/tmp/rebirth-water-tests.log',docs/'surface-water-test.log')
shutil.copy2('/tmp/rebirth-water-capture.log',docs/'capture.log')
sources = [root/p for p in ['data/catalog/buildings.json','data/catalog/recipes.json','data/catalog/hydro_connections.json','scripts/hydro_connection_visual.gd','scripts/settler_needs.gd','scripts/water_access.gd','scripts/world_state.gd','scripts/world_snapshot.gd','scripts/world_view.gd','scripts/simulation_session.gd','scripts/terrain_layer.gd','scripts/main.gd','scripts/power_network.gd','shaders/ground.gdshader','shaders/river.gdshader']] + list((root/'scripts/water').glob('*.gd')) + list((root/'tests/water').glob('*.gd')) + [root/'scenes/water_lab.tscn',root/'shaders/surface_water.gdshader',root/'shaders/water_lab_ground.gdshader',root/'tools/water-lab',Path(__file__)]
def passed_checks(name):
    log=(Path('/tmp')/(name+'.log')).read_text()
    match=re.search(r'(\d+) checks, 0 failures',log)
    assert match, 'Missing passing test receipt: '+name
    return int(match.group(1))
validation = {'status':'bounded game river with graded dams, direct hydro, extraction and pollution','gameplay_checks':passed_checks('water-gameplay-test'),'hydro_connection_checks':passed_checks('hydro-connections-test'),'builder':'primary assistant','reviewer':'same assistant','child_agents':0,'token_usage':None,'tests':tests,'captures':metrics,'engine':'Godot 4.6.2; Compatibility; Apple M5 Pro','quality_checks':passed_checks('water-quality-test'),'game_checks':passed_checks('game-water-test'),'schema_checks':passed_checks('water-schema-test'),'power_checks':passed_checks('water-power-test'),'baseline_failures':['simulation_boundary_test: missing construction materials then nil building (also fails on unchanged HEAD)','river_water_test: drinking/stock assertions then nil pump (also fails on unchanged HEAD)'],'sources':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('*.png')}}
for dest in [out/'validation.json',docs/'validation.json']: dest.write_text(json.dumps(validation,indent=2)+'\n')
for name in ['water-gameplay-test','hydro-connections-test','water-dam-capture','water-quality-test','game-water-test','water-schema-test','water-power-test','water-game-capture','water-baseline-boundary','water-baseline-access']:
    path=Path('/tmp')/(name+'.log')
    if path.exists(): shutil.copy2(path,docs/(name+'.log'))
print(out/'index.html')
