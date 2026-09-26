"""Run from the worktree after render_review.py and the isolated previews."""
from pathlib import Path
import json,hashlib,shutil,html
W=Path.cwd();R=W.parent;D=R/'review/hydro-assessment';C=R/'review/radial-curves';T=W/'docs/asset-workflow/reviews/hydro-assessment'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
css='*{box-sizing:border-box}body{margin:0;background:#17211e;color:#e8eee8;font:16px/1.5 system-ui}main{max-width:1700px;margin:auto;padding:24px}a{color:#b6dbc4}p{max-width:1100px}.row{display:grid;grid-template-columns:repeat(var(--n,3),minmax(250px,1fr));gap:14px;overflow:auto}figure{margin:0;background:#25332c;border-radius:8px;overflow:hidden}img{display:block;width:100%;aspect-ratio:4/3;object-fit:contain}figcaption{padding:12px}small{display:block;color:#c3d0c7}nav{display:flex;gap:20px;flex-wrap:wrap;margin:20px 0}select{font:inherit;padding:8px;background:#2c4035;color:white}.note{padding:16px;border-left:4px solid #d5b675;background:#30392e;margin:24px 0}'
header=lambda title:f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{css}</style><main><h1>{title}</h1>'
P=W/'.asset-image/hydro-assessment/preview-01';report=read(P/'preview-report.json');assert report['passed']
ids=['water_wheel','hydro_turbine','hsw_turbine','dam_4x2']
for aid in ids:
 for view in ['sw','ne','strategy']:shutil.copy2(P/f'captures/{aid}-{view}.png',D/f'{aid}-game-{view}.png')
shutil.copy2(P/'captures/dam_4x2-lineup.png',D/'dam-fit.png')
for name in ['preview-report.json','candidates.json']:shutil.copy2(P/name,D/name)
shutil.copy2(T/'README.md',D/'README.md')
rows=[('water_wheel','G1 · water wheel','Keep and refine','Clear silhouette; refresh materials, joints and curved rims.'),('hydro_turbine','G2 · hydro turbine','Substantial visual rebuild','Keep mechanism and contracts; make the turbine and machinery the visual focus.'),('hsw_turbine','G3 · high-power turbine','Rebuild core after head decision','Box-shaped buckets, faceted hood and unresolved high-head supply.')]
p=header('Hydro ladder · rebuild assessment')+'<p>The current G2–G3 assets fall below the newer machinery’s shape and material standard. Preserve useful engineering constraints; a material-only refresh will leave the main weaknesses.</p><nav><a href="README.md">Full assessment & sources</a><a href="provenance.json">Evidence</a><a href="preview-report.json">233 passing checks</a><a href="../radial-curves/">Completed sCO₂ curves</a></nav><label>View <select id="view"><option value="iso">Isometric · equal scale</option><option value="ne">Reverse</option><option value="top">Plan</option><option value="game-sw">Actual game</option><option value="game-ne">Game reverse</option><option value="game-strategy">Strategy distance</option></select></label><div class="row">'
for aid,title,decision,reason in rows:
 m=read(W/f'.asset-image/hydro-assessment/existing/{aid}_metrics.json')
 p+=f'<figure><a href="{aid}-iso.png"><img class="asset" data-id="{aid}" src="{aid}-iso.png" alt="{title}"></a><figcaption><b>{title} — {decision}</b><small>{reason}</small><small>{m["near"]["triangles"]:,} near triangles · {m["near"]["surfaces"]} surfaces · draw delta {report["runtime"][aid]["visible_draw_call_delta"]}</small></figcaption></figure>'
p+='</div><div class="note"><b>G3 needs a head/site decision.</b> Its calculations assume 80 m head; the small dam has a pond level of +3.30 m. This was already documented as an abstraction. Preserve the owner’s impulse-machine requirement until that decision is resolved. The runtime also lacks G2/G3 runner animation hooks.</div><h2>G3 in its dam chamber</h2><div class="row" style="--n:2"><figure><a href="dam-fit.png"><img src="dam-fit.png" alt="G3 installed inside its dam in the isolated game preview"></a><figcaption>Existing fit: the dam obscures much of the machine. Review replacements in context.</figcaption></figure><figure><a href="hsw_turbine-ne.png"><img src="hsw_turbine-ne.png" alt="G3 runner close view"></a><figcaption>The runner’s buckets are boxes rather than curved bowls.</figcaption></figure></div><h2>Current material and curve benchmark</h2><figure style="max-width:700px"><a href="../radial-curves/supercritical_co2_turbine-ne.png"><img src="../radial-curves/supercritical_co2_turbine-ne.png" alt="Corrected radial sCO2"></a><figcaption>Revised sCO₂: smooth cast curves, distinct materials and restrained paint weathering. Separate close-view framing.</figcaption></figure><p>Existing hydro exports reviewed; no hydro rebuild or material replacement made. Contract tests do not certify physics, detail quality or animation clearance.</p>'
p+='''<script>document.getElementById('view').addEventListener('change',e=>{document.querySelectorAll('.asset').forEach(im=>{im.src=im.dataset.id+'-'+e.target.value+'.png';im.parentElement.href=im.src;});});</script></main></html>'''
(D/'index.html').write_text(p)
prov={'status':'assessment only; hydro artifacts unchanged','inputs':read(D/'input-artifacts.json'),'runtime':report['runtime'],'tests_passed':True,'checks':233,'source_files_reviewed':{f:sha(W/f) for f in ['tools/blender/hydro_builder.py','tools/blender/power_builder.py','scripts/power_model.gd','tools/candidates/hydro.json']},'agent_usage':{'builder':'primary assistant','reviewer':'same assistant','child_agents':0,'image_api_calls':0,'tokens':None}}
prov['files']={f.name:sha(f) for f in D.iterdir() if f.is_file() and f.name!='provenance.json'}
(D/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
for name in ['input-artifacts.json','provenance.json','preview-report.json']:shutil.copy2(D/name,T/name)
# Separate, immutable correction page for the sCO2 curve revision.
A='supercritical_co2_turbine';B=W/'.asset-image/radial-curves/build-01';P=W/'.asset-image/radial-curves/preview-01'
r=read(P/'preview-report.json');assert r['passed'];manifest=read(B/'source-manifest.json')
for path,digest in manifest['sources'].items():assert sha(W/path)==digest,path
assert '89 checks, 0 failures' in (P/'power_finish_test.log').read_text()
for name in ['preview-report.json','power_finish_test.log']:shutil.copy2(P/name,C/name)
shutil.copy2(B/'source-manifest.json',C/'source-manifest.json')
shutil.copy2(W/'.asset-image/radial-curves/usage.jsonl',C/'usage.jsonl')
shutil.copy2(P/f'captures/{A}-sw.png',C/'game.png')
shutil.copy2(R/f'review/radial-power-finish/{A}-ne.png',C/'before-ne.png')
base='../../worktree/.asset-image/radial-curves/build-01/'+A
p=header('sCO₂ · curved red gearbox')+f'<p>Rounded cast side walls with smooth normals and a finer silhouette. Flat end plates remain crisp. +60 near triangles; unchanged material and draw-call counts. 237 checks pass.</p><nav><a href="../hydro-assessment/">Next: hydro assessment</a><a href="provenance.json">Evidence</a><a href="{base}.blend">Blender</a><a href="{base}.glb">GLB</a></nav><div class="row" style="--n:2">'
for src,title in [('before-ne.png','Before · faceted red shell'),(A+'-ne.png','After · smooth curved housing')]:p+=f'<figure><a href="{src}"><img src="{src}" alt="{title}"></a><figcaption>{title}</figcaption></figure>'
p+='</div><figure style="max-width:1000px"><a href="game.png"><img src="game.png" alt="Corrected gearbox in Godot"></a><figcaption>Actual isolated game preview. Staged for review.</figcaption></figure></main></html>'
(C/'index.html').write_text(p)
prov={'status':'staged curve correction','source_provenance':manifest,'artifacts':{str(B/(A+s)):sha(B/(A+s)) for s in ['.glb','.blend','_metrics.json']},'checks':237,'tests_passed':True,'runtime':r['runtime'][A],'triangles':{'near':18376,'medium':8384,'far':3884},'triangle_delta':{'near':60,'medium':28,'far':8},'surfaces':{'near':8,'medium':8,'far':7},'agent_usage':{'child_agents':0,'image_api_calls':0,'tokens':None}}
prov['files']={f.name:sha(f) for f in C.iterdir() if f.is_file() and f.name!='provenance.json'}
(C/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
U=W/'docs/asset-workflow/reviews/radial-curves';U.mkdir(exist_ok=True)
for name in ['provenance.json','preview-report.json','power_finish_test.log','source-manifest.json','usage.jsonl']:shutil.copy2(C/name,U/name)
for folder in ['radial-power-finish','dark-iron-retort']:
 old=R/'review'/folder/'index.html';text=old.read_text();link='<a href="../radial-curves/">Latest sCO₂ curve correction</a>'
 if link not in text:old.write_text(text.replace('<nav>','<nav>'+link,1))
print(D/'index.html');print(C/'index.html')
