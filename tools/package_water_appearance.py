#!/usr/bin/env python3
"""Package renderer captures and explicit, current-source validation for water art."""
from pathlib import Path
import hashlib
import html
import json
import re
import shutil

root=Path(__file__).resolve().parents[1]
out=root.parent/'review/water-system/appearance'
docs=root/'docs/water-system'
metrics=json.loads((out/'metrics.json').read_text())
assert len(metrics)==8
logs=['water-surface-motion-test','water-visual-test','rebirth-water-tests','water-quality-test','game-water-test','water-gameplay-test']
checks={}
for name in logs:
    log=Path('/tmp',name+'.log').read_text()
    match=re.search(r'(\d+) checks, 0 failures',log)
    assert match and 'SCRIPT ERROR' not in log,name
    checks[name]=int(match[1])
    shutil.copy2(Path('/tmp',name+'.log'),out/(name+'.log'))
for name in ['water-visual-capture','water-game-capture','water-dam-capture','water-visual-motion']:
    log=Path('/tmp',name+'.log').read_text()
    assert 'SCRIPT ERROR' not in log and 'Shader compilation failed' not in log,name
    assert ('CAPTURED' in log) if name!='water-visual-motion' else ('MOTION 5' in log)
    shutil.copy2(Path('/tmp',name+'.log'),out/(name+'.log'))
shutil.copy2(docs/'APPEARANCE.md',out/'APPEARANCE.md')
for name in ['11-game-wheel','14-dam-g2','15-dam-kaplan']:
    shutil.copy2(out.parent/(name+'.png'),out/(name+'.png'))
titles=['Clear river · irregular banks and depth','Calm reservoir · retained water','Rain-fed lake · subtle wind ripples','Imaginary outlet · polluted water','Imaginary outlet · wastewater','Imaginary outlet · red mud','Boulders and fallen branch jam','Measured currents around obstacles']
cards=[]
for m,title in zip(metrics,titles):
    assert abs(m['water_error'])<1e-6 and abs(m['pollutant_error'])<1e-6
    cards.append(f'''<article><h2>{title}</h2><a href="{m['name']}.png"><img loading="lazy" src="{m['name']}.png" alt="{title}"></a><p>{m['elapsed']:.0f} s simulated · {m['water_triangles']:,} water triangles · mesh {m['mesh_ms']:.1f} ms · step {m['step_ms']:.1f} ms<br>Water error {m['water_error']:.2e} m³ · pollutant error {m['pollutant_error']:.2e} kg</p></article>''')
for name,title in [('11-game-wheel','In game · operating wheel'),('14-dam-g2','In game · G2 at the dam'),('15-dam-kaplan','In game · upgraded Kaplan')]:
    cards.append(f'<article><h2>{title}</h2><a href="{name}.png"><img loading="lazy" src="{name}.png" alt="{title}"></a><p>Shared renderer, with dam faces and building foundations preserved.</p></article>')
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Water appearance review</title><style>
:root{color-scheme:dark}body{margin:0;background:#12242b;color:#e0eeeb;font:16px/1.55 system-ui}main{max-width:1550px;padding:30px;margin:auto}header{max-width:1100px}h1{font-size:36px}h2{font-size:20px}a{color:#8bddd0}p{color:#bfd1cf}section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}article{background:#1b323a;padding:18px;border-radius:12px}img,video{width:100%;display:block;border-radius:7px}.motion{margin:28px 0}.controls{display:flex;gap:12px;flex-wrap:wrap;margin:12px 0}button,select{font:inherit;padding:8px 15px;background:#284c56;color:#edfffa;border:1px solid #6b9b9a;border-radius:6px}.note{border-left:3px solid #8bddd0;padding-left:16px}code{color:#e8d59c}@media(max-width:850px){section{grid-template-columns:1fr}main{padding:18px}}</style><main><header>
<h1>Water · moving rivers and persistent wakes</h1><p>Actual Godot renders. Irregular wet banks, visible shallows, sky and local-scene reflections, moving wave geometry and downstream foam, quieter basins, and froth around physical obstacles.</p>
<p class="note">The imaginary outlet is a controlled demonstration: 150 L/s, with three separate pollutant-tracer loads and colour presets. Pollution travels with the simulated water. Natural sediment remains subtle. The branch obstacle represents lodged woody debris, not a freely floating branch.</p>
<p>''' + f'<b>{sum(checks.values()):,} targeted checks passed.</b>' + ''' <a href="APPEARANCE.md">Implementation and limits</a> · <a href="validation.json">Checks, timings and source hashes</a> · <a href="../">Earlier water-system review</a></p>
<p>For interactive simulation and camera controls, run <code>./tools/water-lab --appearance</code>. The videos below are six-second recorded samples at 24 fps (the previous-version comparison is 12 fps), played at simulated speed; they are not an FPS benchmark. Reflections use one regional probe and approximate the surroundings, rather than exact planar mirrors.</p></header>
<article class="motion"><h2>Moving river · revised surface</h2><div class="controls"><button data-video="river-motion.mp4">River and obstacles</button><button data-video="lake-motion.mp4">Calm lake</button><button data-video="red-mud-motion.mp4">Red-mud outlet</button><button data-video="river-before.mp4">Previous surface</button><button id="loop">Loop: on</button></div><video id="motion" controls autoplay loop muted playsinline preload="auto" poster="07-obstacles-close.png" src="river-motion.mp4"></video></article>
<section>''' + ''.join(cards) + '''</section></main><script>const video=document.getElementById('motion');document.querySelectorAll('[data-video]').forEach(button=>button.onclick=()=>{video.src=button.dataset.video;video.removeAttribute('poster');video.play()});document.getElementById('loop').onclick=function(){video.loop=!video.loop;this.textContent='Loop: '+(video.loop?'on':'off')};</script></html>'''
(out/'index.html').write_text(page)
source_paths=list((root/'scripts/water').glob('*.gd'))+list((root/'tests/water').glob('*.gd'))+[root/p for p in ['scripts/lighting_controller.gd','scripts/terrain_layer.gd','shaders/surface_water.gdshader','shaders/water_lab_ground.gdshader','scenes/water_visual_lab.tscn','tools/water-lab','docs/water-system/APPEARANCE.md']]+[Path(__file__)]
receipt={'status':'implemented and visually reviewed; bounded appearance/obstacle/outlet study plus shared game renderer','checks':checks,'total_checks':sum(checks.values()),'captures':metrics,'capture_warnings':['The dam capture reports two small GL texture leaks on engine shutdown, also seen before this appearance pass; no script or shader compile errors.'],'engine':'Godot 4.6.2 / Compatibility / Apple M5 Pro','builder':'primary assistant','child_agents':0,'token_usage':None,'reflection':'one periodically captured regional probe, sky environment; no SSR or exact planar reflection','pollution':'one conserved tracer per separate comparison run; no species chemistry or red-mud rheology','sources':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths},'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.suffix in ['.png','.mp4']}}
for path in [out/'validation.json',docs/'appearance-validation.json']:path.write_text(json.dumps(receipt,indent=2)+'\n')
index=out.parent/'index.html'
if index.exists():
    text=index.read_text()
    if 'appearance/?v=' not in text:text=text.replace('<h1>Water / terrain lab</h1>','<h1>Water / terrain lab</h1><p><a href="appearance/?v=1"><b>New: water appearance, obstacles and pollution comparison →</b></a></p>')
    index.write_text(text)
print(out/'index.html')
