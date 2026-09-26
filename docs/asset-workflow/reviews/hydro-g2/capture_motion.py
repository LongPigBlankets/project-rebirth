"""Run after the isolated asset-preview. Uses the actual PowerFactory runtime driver."""
from pathlib import Path
import sys,subprocess
W=Path.cwd();D=W.parent/'review/hydro-g2';F=D/'phases';F.mkdir(exist_ok=True)
P=W/'.asset-image/hydro-g2/preview-05/project';sys.path.insert(0,str(W/'tools'));from asset_job import host_job
s=(W/'tests/water_wheel_render_test.gd').read_text().replace('const OUT="/private/tmp/rebirth-water-wheel/"','const OUT='+repr(str(F)+'/').replace("'",'"'))
s=s.replace('range(12)','range(96)').replace('.9+frame*.04','frame*TAU/96.0').replace('Vector2i(1920,1080)','Vector2i(1280,720)')
s=s.replace('app.distance=15; app.yaw=-.65; app.tilt=.42','app.distance=11; app.yaw=-.65; app.tilt=.46')
s=s.replace('wheel.world_position()+Vector3(-1.5,.6,0)','wheel.world_position()+Vector3(-.1,.7,0)')
a=s.index('\tvar model=app.view.building_nodes');z=s.index('\t# Twelve frames',a)
s=s[:a]+'''\tvar node=app.view.building_nodes[wheel.id]
\tfor child in node.get_children():
\t\tif child is Node3D and not child is StaticBody3D: child.hide()
\tvar model=preload("res://scripts/power_factory.gd").create_from("hydro_turbine","res://assets/buildings/power/hydro_turbine.glb")
\tpreload("res://scripts/power_factory.gd").configure(model,"power")
\tnode.add_child(model)
'''+s[z:]
s=s.replace('WATER_WHEEL_RENDER_TEST','HYDRO_G2_RENDER_TEST')
s=s.replace('\tRenderingServer.force_draw(false)', '\tfor label in app.view.find_children("*","Label3D",true,false): label.hide()\n\tfor meter in app.view.find_children("RecipeProgressBar","",true,false): meter.hide()\n\tRenderingServer.force_draw(false)')
s=s.replace('\tprint("HYDRO_G2_RENDER_TEST:', '''\tapp.distance=8; app.yaw=-.65; app.tilt=.40;app.camera_target=wheel.world_position()+Vector3(-1.65,1.1,.0); app._update_camera()
\tfor frame in range(48):
\t\tmodel.sync_power(frame*TAU/96.0,true)
\t\tawait capture("gear-frame-%d"%frame)
\tprint("HYDRO_G2_RENDER_TEST:''')
script=P/'tests/hydro_g2_capture.gd';script.write_text(s);(D/'hydro_g2_capture.gd').write_text(s)
with host_job('Hydro G2 running game phases'),(D/'phase-capture.log').open('w') as f:
 subprocess.run(['/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot','--path',str(P),'--script','res://tests/hydro_g2_capture.gd'],stdout=f,stderr=subprocess.STDOUT,timeout=160,check=True)
assert '0 failures' in (D/'phase-capture.log').read_text() and 'SCRIPT ERROR' not in (D/'phase-capture.log').read_text()
print('96 overview and 48 gear-detail phase captures passed')
