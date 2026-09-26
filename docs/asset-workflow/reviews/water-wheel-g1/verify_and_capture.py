"""Run from worktree after asset-preview; serialised sweep and full-turn game frames."""
from pathlib import Path
import sys,subprocess
W=Path.cwd();D=W.parent/'review/water-wheel-g1';D.mkdir(exist_ok=True);F=D/'phases';F.mkdir(exist_ok=True)
P=W/'.asset-image/water-wheel-g1/preview-05';sys.path.insert(0,str(W/'tools'));from asset_job import host_job
with host_job('Water wheel final sweep'),(D/'sweep.log').open('w') as f:
 subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tests/blender_waterwheel_geometry.py'),'--','--glb',str(W/'.asset-image/water-wheel-g1/build-05/water_wheel.glb')],stdout=f,stderr=subprocess.STDOUT,check=True)
# Keep the established river/froth test setup; vary only output and sampled phases.
s=(W/'tests/water_wheel_render_test.gd').read_text().replace('const OUT="/private/tmp/rebirth-water-wheel/"','const OUT='+repr(str(F)+'/').replace("'",'"'))
s=s.replace('range(12)','range(96)').replace('.9+frame*.04','.9+frame*TAU/96.0').replace('Twelve frames a fifth of a paddle pitch apart (enough for a looping preview)','Ninety-six full-turn samples, four frames per paddle pitch')
s=s.replace('\tRenderingServer.force_draw(false)', '\tfor label in app.view.find_children("*","Label3D",true,false): label.hide()\n\tfor meter in app.view.find_children("RecipeProgressBar","",true,false): meter.hide()\n\tRenderingServer.force_draw(false)')
s=s.replace('Vector2i(1920,1080)','Vector2i(1280,720)')
script=P/'project/tests/water_wheel_rebuild_capture.gd';script.write_text(s)
(D/'water_wheel_rebuild_capture.gd').write_text(s)
with host_job('Water wheel full-turn game captures'),(D/'phase-capture.log').open('w') as f:
 subprocess.run(['/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot','--path',str(P/'project'),'--script','res://tests/water_wheel_rebuild_capture.gd'],stdout=f,stderr=subprocess.STDOUT,timeout=120,check=True)
assert '0 failures' in (D/'phase-capture.log').read_text() and 'SCRIPT ERROR' not in (D/'phase-capture.log').read_text()
print('Final sweep and 96 river phase captures passed')
