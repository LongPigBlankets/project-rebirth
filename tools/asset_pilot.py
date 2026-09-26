"""Preparation and portable isometric review gallery for the bounded modules-2 pilot."""
import argparse
import html
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

from asset_job import host_job
from asset_provenance import digest, value_hash, verify_sources, usage_summary

PROJECT = Path(__file__).resolve().parent.parent
PILOT = Path('docs/asset-workflow/batches/modules-2/pilot')


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False)+'\n')


def row_camera(specs):
    # True isometric (-1,-1,+1) in Blender, square frames; identical target/scale per row.
    height = max(s['height_max'] for s in specs)
    width = max(2*s['footprint'][0] for s in specs)
    depth = max(2*s['footprint'][1] for s in specs)
    horizontal = (width+depth)/math.sqrt(2)
    vertical = height*math.sqrt(2/3)+(width+depth)/math.sqrt(6)
    return {'projection':'orthographic', 'direction':[-1,-1,1], 'target':[0,0,height/2],
            'ortho_scale':round(max(horizontal,vertical)*1.15+1,4), 'resolution':[640,640]}


def packets(project=PROJECT):
    import component_briefs as cb
    manifest=read(project/PILOT/'pilot.json')
    briefs,broken=cb.load_briefs()
    if broken: raise ValueError(str(broken))
    ctx=cb.build_context()
    for ladder in manifest['ladders']:
        rows=[cb.packet(asset,briefs,ctx) for asset in ladder['assets']]
        # Remove repeated sibling summaries; all full sibling briefs are already in this packet.
        for row in rows: row['context'].pop('siblings',None)
        write(project/ladder['packet'],{'schema':1,'ladder':ladder['id'],
              'delivery_gate':manifest['delivery_gate'],'assets':rows})


def pin(project, blender, godot, kit):
    manifest=read(project/PILOT/'pilot.json')
    owned={l['builder'] for l in manifest['ladders']}
    files=set()
    for folder,pattern in [('tools','*.py'),('scripts','*.gd'),('tests','*.gd'),('assets','*.png'),('assets','*.jpg'),('assets','*.webp')]:
        files.update(p for p in (project/folder).rglob(pattern) if '__pycache__' not in p.parts)
    files.update(p for p in (project/'tools').glob('asset-*') if p.is_file())
    files.update(project/p for p in ['data/catalog/style_tokens.json','data/catalog/ladders.json',str(PILOT/'pilot.json'),str(PILOT/'README.md')])
    for ladder in manifest['ladders']: files.update([project/ladder['worker'],project/ladder['packet'],project/ladder['candidate_file']])
    result={'schema':1,'shared_sources':{p.relative_to(project).as_posix():digest(p) for p in sorted(files) if p.relative_to(project).as_posix() not in owned},'tools':{}}
    for name,path in [('blender',blender),('godot',godot)]:
        version=subprocess.run([str(path),'--version'],capture_output=True,text=True,check=True,timeout=30).stdout.splitlines()[0]
        result['tools'][name]={'path':str(path),'sha256':digest(path),'version':version}
    result['geometry_kit']={'path':str(kit),'sha256':digest(kit)}
    write(project/PILOT/'toolchain.json',result)


def preflight(project=PROJECT):
    manifest=read(project/PILOT/'pilot.json'); lock=read(project/PILOT/'toolchain.json'); errors=[]
    for path,expected in lock['shared_sources'].items():
        if not (project/path).is_file() or digest(project/path)!=expected: errors.append('Frozen source changed: '+path)
    for name,entry in list(lock['tools'].items())+[('geometry kit',lock['geometry_kit'])]:
        path=Path(entry['path'])
        if not path.is_file() or digest(path)!=entry['sha256']: errors.append('Pinned tool changed or missing: '+name)
    for ladder in manifest['ladders']:
        packet=read(project/ladder['packet'])
        if [r['asset_id'] for r in packet['assets']]!=ladder['assets']: errors.append('Packet scope: '+ladder['id'])
        for row in packet['assets']:
            if digest(project/'data/catalog/style_tokens.json')!=row['source']['tokens_sha256']: errors.append('Stale packet tokens: '+row['asset_id'])
            original=read(project/row['source']['file'])
            current=next((b for b in original['modules'] if b['id']==row['asset_id']),None)
            if value_hash(current)!=row['source']['brief_sha256']: errors.append('Stale brief: '+row['asset_id'])
            if value_hash(row['brief'])!=row['source']['brief_sha256']: errors.append('Rewritten packet: '+row['asset_id'])
    checked=subprocess.run([sys.executable,str(project/'tools/validate_specs.py')],capture_output=True,text=True)
    if checked.returncode: errors.append(checked.stdout+checked.stderr)
    return {'ready_for_pilot_workers':not errors,'errors':errors,'assets':sum(len(l['assets']) for l in manifest['ladders']),
            'model':manifest['model'],'effort':manifest['effort'],'delivery_gate':manifest['delivery_gate'],
            'animation':'not validated; separate gate','validation':checked.stdout.splitlines()[-1] if checked.stdout else checked.stderr}


def assess(asset, result, project):
    """Never turn a screenshot, incomplete report or stale source into a passing status."""
    stage=Path(result['staging']).expanduser().resolve()
    report=read(stage/'build-report.json'); issues=[]
    for name in [asset+'.glb',asset+'.blend',asset+'_metrics.json']:
        path=stage/name
        if not path.is_file() or digest(path)!=report.get(name,{}).get('sha256'): issues.append('Build artifact hash: '+name)
    source=report.get('provenance',{})
    if source.get('asset_id')!=asset: issues.append('Missing/wrong source provenance')
    issues.extend('Changed source: '+p for p in verify_sources(source,project))
    metrics=read(stage/(asset+'_metrics.json'))
    if metrics.get('provenance')!=source: issues.append('Metrics provenance differs from build report')
    source_check=read(stage/'source-check.json')
    if source_check.get('status')!='passed': issues.append('Editable source check failed')
    preview_path=Path(result['preview']).expanduser().resolve() if result.get('preview') else None
    preview=read(preview_path/'preview-report.json') if preview_path else {}
    if not preview.get('passed'): issues.append('Godot/ladder preview pending or failed')
    if preview.get('provenance',{}).get(asset)!=source: issues.append('Preview was not made from this build')
    # Complete preview bundle, including masks and runtime records, must still match its report.
    for name,expected in preview.get('captures_sha256',{}).items():
        path=preview_path/'captures'/name
        if not path.is_file() or digest(path)!=expected: issues.append('Preview capture changed: '+name)
    if preview and not preview.get('captures_sha256'): issues.append('Preview has no capture hashes')
    return stage,preview_path,metrics,preview,issues


def gallery(output, results, render=False, project=PROJECT):
    if output.exists(): raise ValueError('Gallery output must be a NEW directory')
    manifest=read(project/PILOT/'pilot.json'); allowed={a for l in manifest['ladders'] for a in l['assets']}
    entries={}
    for path in results:
        for asset,row in read(path).get('assets',{}).items():
            if asset not in allowed or asset in entries: raise ValueError('Unknown/duplicate result: '+asset)
            entries[asset]=row
    output.mkdir(parents=True); rows=[]; md=['# Three-ladder asset pilot','','Geometry review only. Animation is not validated.','']
    record={'schema':1,'rows':[],'accepted':False,'note':'Technical evidence never replaces visual approval.'}
    for ladder in manifest['ladders']:
        specs=read(project/ladder['candidate_file'])['candidates']; camera=row_camera(specs); cards=[]; md_cells=[]; row_record={'ladder':ladder['id'],'camera':camera,'assets':[]}
        for spec in specs:
            asset=spec['id']; status='Pending production'; image=''; links=[]; details=[]; issue=[]; asset_record={'id':asset,'motion':spec['motion']}
            if asset in entries:
                try:
                    stage,preview_path,metrics,preview,issue=assess(asset,entries[asset],project)
                    target=output/'artifacts'/asset;target.mkdir(parents=True)
                    for name in [asset+'.glb',asset+'.blend',asset+'_metrics.json','build-report.json','source-manifest.json','source-check.json']:
                        if (stage/name).is_file(): shutil.copy2(stage/name,target/name); links.append((name,str((target/name).relative_to(output))))
                    if preview_path:
                        preview_target=output/'previews'/value_hash(str(preview_path))[:12]
                        if not preview_target.exists():
                            preview_target.mkdir(parents=True);shutil.copy2(preview_path/'preview-report.json',preview_target/'preview-report.json')
                            if (preview_path/'captures').is_dir():shutil.copytree(preview_path/'captures',preview_target/'captures')
                        links.append(('Godot review',str((preview_target/'preview-report.json').relative_to(output))))
                    ledger=Path(entries[asset].get('ledger',stage/'usage.jsonl'))
                    usage=usage_summary(ledger,asset);write(target/'usage-summary.json',usage);links.append(('Usage',str((target/'usage-summary.json').relative_to(output))))
                    details.append('Tokens: %s input / %s output%s' % (usage['recorded_input_tokens'],usage['recorded_output_tokens'],'' if usage['agent_usage_complete'] else ' (incomplete/unknown)'))
                    runtime=(preview.get('runtime') or {}).get(asset,{})
                    details.append('Runtime: '+json.dumps(runtime,sort_keys=True))
                    if not runtime or not runtime.get('passed'): issue.append('Runtime measurement missing or failed')
                    if render:
                        lock=read(project/PILOT/'toolchain.json'); blender=lock['tools']['blender']
                        if digest(blender['path'])!=blender['sha256']: raise ValueError('Pinned Blender changed')
                        args=[blender['path'],'--background','--factory-startup','--python-exit-code','1','--python',str(project/'tools/blender/review_render.py'),'--','--project',str(project),'--glb',str(target/(asset+'.glb')),'--out',str(output/'images'),'--label',asset,'--views','iso','--ortho-scale',str(camera['ortho_scale']),'--target',','.join(map(str,camera['target'])),'--res','640x640']
                        env=dict(os.environ);env.pop('OPENAI_API_KEY',None)
                        with host_job('isometric gallery '+asset), (target/'isometric-render.log').open('w') as log:
                            subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,env=env,timeout=900,check=True)
                        image='images/'+asset+'-iso.png'
                        asset_record['render']={'glb_sha256':digest(target/(asset+'.glb')),'png_sha256':digest(output/image),'camera':camera,'blender':blender}
                    else: issue.append('Isometric render pending; run gallery --render')
                    status='Checks passed — visual review required' if not issue else 'Needs attention'
                    asset_record.update(usage_complete=usage['agent_usage_complete'],runtime=runtime)
                except (OSError,ValueError,KeyError,subprocess.SubprocessError) as exc:
                    status='Needs attention';issue.append(str(exc))
            asset_record.update(status=status,issues=issue);row_record['assets'].append(asset_record)
            escaped=html.escape(spec['name']);label='G%s · TL%s · %s×%s · %s' % (spec['grade'],spec['tech_level'],*spec['footprint'],spec['motion'])
            visual=f'<img src="{image}" alt="{escaped}, isometric rest pose">' if image else '<div class="placeholder">'+html.escape(status)+'</div>'
            anchors=' · '.join(f'<a href="{html.escape(url,quote=True)}">{html.escape(title)}</a>' for title,url in links)
            cards.append(f'<article>{visual}<h3>{escaped}</h3><p>{label}</p><strong>{html.escape(status)}</strong><p>{anchors}</p><details><summary>Evidence / issues</summary><pre>{html.escape(chr(10).join(issue+details) or "No production artifact yet.")}</pre></details></article>')
            md_cells.append(f'**{spec["name"]}**<br>{label}<br>{status}'+(f'<br>![Isometric]({image})' if image else '')+'<br>'+' · '.join(f'[{title}]({url})' for title,url in links))
        rows.append(f'<section><h2>{html.escape(ladder["name"])}</h2><p>Shared scale: {camera["ortho_scale"]:.2f} m per 640 px frame. Orthographic isometric; ground alignment is fixed across this row.</p><div class="row">'+''.join(cards)+'</div></section>')
        md.extend(['## '+ladder['name'],'','| '+' | '.join('G'+str(s['grade']) for s in specs)+' |','| '+' | '.join('---' for s in specs)+' |','| '+' | '.join(md_cells)+' |',''])
        record['rows'].append(row_record)
    document='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Three-ladder asset pilot</title><style>
body{font:15px system-ui;background:#151d24;color:#e4eaf0;margin:32px}h1{font-size:28px}h2{margin:40px 0 8px}p{color:#b8c7d3;line-height:1.5}.row{display:flex;gap:16px;overflow-x:auto;padding:8px 0 20px}article{flex:0 0 310px;background:#23313d;border:1px solid #415461;border-radius:10px;padding:14px}img,.placeholder{width:310px;height:310px;object-fit:contain;background:#1a252d}.placeholder{display:grid;place-items:center;color:#9bacb9}h3{font-size:17px;min-height:44px}a{color:#85c8ff}strong{font-size:14px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px monospace}summary{cursor:pointer}
</style><h1>Three-ladder asset pilot</h1><p>11 assets · Sol / Extra High · One ladder per row, grades left to right.<br>Geometry and articulation review. <strong>Working animation is not validated.</strong> Pending cards are intentionally empty; technical checks do not approve appearance.</p>'''+''.join(rows)+'</html>'
    (output/'index.html').write_text(document);(output/'index.md').write_text('\n'.join(md));write(output/'gallery-report.json',record)
    return record


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('packets');sub.add_parser('preflight')
    p=sub.add_parser('pin');p.add_argument('--blender',default='/Applications/Blender.app/Contents/MacOS/Blender');p.add_argument('--godot',default='/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot');p.add_argument('--kit',default='/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')
    g=sub.add_parser('gallery');g.add_argument('--output',type=Path,required=True);g.add_argument('--results',type=Path,action='append',default=[]);g.add_argument('--render',action='store_true')
    args=parser.parse_args(argv)
    try:
        if args.command=='packets': packets()
        elif args.command=='pin':pin(PROJECT,Path(args.blender),Path(args.godot),Path(args.kit))
        elif args.command=='preflight':
            report=preflight();print(json.dumps(report,indent=2));return 0 if report['ready_for_pilot_workers'] else 1
        else:gallery(args.output.resolve(),args.results,args.render);print(args.output.resolve()/'index.html')
        return 0
    except (ValueError,OSError,subprocess.SubprocessError) as exc:print('asset-pilot: '+str(exc),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
