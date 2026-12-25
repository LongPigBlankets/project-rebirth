"""Reopen authored cores, verify docks, render the catalogue neighbours without saving them in the source."""
import sys,json,math
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'production_pass'))
from verify import check_windows,ROOT

# West rear, west front, east rear, east front. Optional third field turns the pad 180 degrees.
layouts={
    'polymer':[('mixer_g1','mix_out'),('granulator_g1','slurry_in',180),('process_column_g1','fraction_out',180),('condenser_g2','gas_in')],
    'metals':[('electrolyser_g2','liquor_out'),('liquid_filter_g2','filtrate_out'),('settling_tank_g1','feed_in'),('mixer_g1','feed_in')],
    'cracker':[('flow_heater_g1','hot_out'),('process_column_g1','gas_in',180),('heat_exchanger_g1','gas_in'),('condenser_g3','gas_in')],
    'chemical':[('gas_reactor_g1','product_out'),('mixer_g1','mix_out'),('contactor_g2','gas_in'),('settling_tank_g1','feed_in')],
    'refinery':[('process_column_g2','fraction_out'),('heat_exchanger_g1','gas_out'),('settling_tank_g1','feed_in'),('condenser_g3','gas_in')]
}
catalog=ROOT/'data/catalog'
buildings={b['id']:b for b in json.loads((catalog/'buildings.json').read_text())}
for row in json.loads((catalog/'process_ports.json').read_text()):
    for host in row['hosts']:
        if host in buildings and not buildings[host].get('ports'):buildings[host]['ports']=row['ports']

def check(key):
    out=ROOT/'art_source/industrial_cores'/key
    bpy.ops.wm.open_mainfile(filepath=str(out/(key+'.blend')))
    scene=bpy.context.scene
    assert list(scene['footprint_m'])==[14,32]
    bpy.context.view_layer.update()
    check_windows(scene,1)
    ports=json.loads(scene['site'])
    reports=[]
    for i,config in enumerate(layouts[key]):
        host,port=config[:2]
        angle=config[2] if len(config)>2 else 0
        side=-1 if i<2 else 1
        row=-1 if i%2 else 1
        b=buildings[host]
        w,d=b['footprint']
        assert max(w,d)<=8
        spec=next(p for p in b['ports'] if p['id']==port)
        orient=-1 if angle==180 else 1
        assert spec['direction']==('east' if side*orient<0 else 'west')
        x,y=spec['offset']
        assert x==(w-1 if spec['direction']=='east' else 0)
        pad=(side*(7+w),row*8+d%2,0)
        assert abs(pad[0])+w<=25 and abs(pad[1]-row*8)+d<=8
        pos=Vector((side*7,pad[1]+orient*(d-2*y-1),spec['height']))
        label=next(k for k,p in ports.items() if (pos-Vector(p)).length<.001)
        marker=scene.objects['Port_'+label]
        assert (marker.location-pos).length<.001
        flange=scene.objects['Header • '+label]
        ring=[v.co for v in flange.data.vertices if abs(v.co.x-pos.x)<.0001]
        assert len(ring)>=12 and (sum(ring,Vector())/len(ring)-pos).length<.001
        path=ROOT/b['asset'].removeprefix('res://')
        before=set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
        objects=set(scene.objects)-before
        transform=Matrix.Translation(pad)@Matrix.Rotation(math.radians(angle),4,'Z')
        for obj in objects:
            if not obj.parent:obj.matrix_world=transform@obj.matrix_world
            if obj.name.split('.')[0].endswith(('_far','_medium')):obj.hide_render=True
        bpy.context.view_layer.update()
        anchors=[o for o in objects if o.name.split('.')[0]=='Port_'+port]
        if anchors:
            assert len(anchors)==1
            actual=anchors[0].matrix_world.translation
            assert (actual-pos).length<.002,(host,port,actual,pos)
        else:assert host.startswith('process_column'),(host,port)
        reports.append(dict(host=host,port=port,side=label,origin_m=pad,yaw=angle,centre=ports[label],glb_marker=bool(anchors)))
    (out/'layout.json').write_text(json.dumps(reports,indent=2)+'\n')
    print('Checked',key,'four docks and',sum(r['glb_marker'] for r in reports),'GLB markers',flush=True)
    camera=scene.objects['strategy'];scene.camera=camera
    direction=Vector((.46,-1,1.006)).normalized()
    camera.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    camera.location=Vector((0,0,4.4))+direction*103
    camera.data.ortho_scale=57.6
    scene.cycles.samples=6
    scene.render.resolution_x=1440;scene.render.resolution_y=1240
    scene.render.filepath=str(out/'equipped.png')
    bpy.ops.render.render(write_still=True)

for k in sys.argv[sys.argv.index('--')+1:]:check(k)
