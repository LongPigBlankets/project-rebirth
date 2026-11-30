"""Focused support and clearance checks on editable transformer geometry.

Uses conservative world AABBs for separated parts, not a blanket collision
claim. Intentional sockets, pipe unions and mounted panels are excluded.
Run with background Blender --python this_file -- BUILD_DIRECTORY.
"""
import itertools,json,sys
from pathlib import Path
import bpy

folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
checks=[]
def expect(ok,label):
    checks.append({'label':label,'passed':bool(ok)})
def bounds(ob):
    points=[ob.matrix_world@v.co for v in ob.data.vertices]
    points=[(v.x,v.z,-v.y) for v in points] # game XYZ
    return ([min(p[i] for p in points) for i in range(3)],
            [max(p[i] for p in points) for i in range(3)])
def separated(a,b,margin=0):
    lo,hi=bounds(a);bl,bh=bounds(b)
    return any(hi[i]+margin<=bl[i] or bh[i]+margin<=lo[i] for i in range(3))
def contact(a,b):
    lo,hi=bounds(a);bl,bh=bounds(b)
    return all(hi[i]+.001>=bl[i] and bh[i]+.001>=lo[i] for i in range(3))

for grade in (1,2):
    bpy.ops.wm.open_mainfile(filepath=str(folder/f'transformer_g{grade}.blend'))
    for lod in ('near','medium','far'):
        col=bpy.data.collections[f'transformer_g{grade}_{lod}_editable']
        objects=list(col.objects)
        def select(prefix):return [o for o in objects if o.name.startswith(prefix)]
        tag=f'G{grade} {lod}'
        tank=select('Oil_filled_tank')[0]
        for rail in select('Steel_base_rail'):
            expect(contact(tank,rail),tag+' tank seated on rail')
        panels=select('Pressed_cooling_panel')
        bearers=select('Radiator_lower_bearer')
        for panel in panels:
            expect(any(contact(panel,b) for b in bearers),tag+' cooling panel supported')
            expect(separated(panel,tank,.05),tag+' radiator clear of tank')
        for bearer in bearers:
            expect(any(contact(bearer,leg) for leg in select('Radiator_support_leg')),tag+' bearer seated on leg')
        sheds=select('Input_porcelain_sheds')+select('Output_porcelain_sheds')
        expect(len(sheds)==6,tag+' six porcelain terminal stacks')
        for a,b in itertools.combinations(sheds,2):
            expect(separated(a,b,.10),tag+' distinct bushing stacks')
        for shed in sheds:
            for other in [tank]+select('Oil_conservator')+panels:
                expect(separated(shed,other,.05),tag+' bushing clear of tank and cooling equipment')
        # Cabinet faces south. Its door approach must remain clear for 0.8m.
        for ob in objects:
            if ob.get('assembly') in ('Foundation','Controls'):continue
            lo,hi=bounds(ob)
            intersects=hi[0]>-1.72 and lo[0]<-.28 and hi[1]>.31 and lo[1]<2.4 and hi[2]>3.15 and lo[2]<3.95
            expect(not intersects,tag+' clear cabinet approach: '+ob.name)
        if grade==2:
            blades=select('Fan_blade');guards=select('Fan_guard_ring')+select('Fan_guard_spoke')
            expect(len(select('Fan_motor'))==6,tag+' six supported fan assemblies')
            for blade in blades:
                expect(all(separated(blade,g,.03) for g in guards),tag+' blades behind guard plane')

result={'checks':len(checks),'failures':[c for c in checks if not c['passed']],
        'scope':'Conservative AABB clearance and load-support contacts for selected assemblies; not electrical safety or swept-motion validation.'}
(folder/'geometry-checks.json').write_text(json.dumps(result,indent=2)+'\n')
print('TRANSFORMER_GEOMETRY',json.dumps(result))
assert not result['failures']
