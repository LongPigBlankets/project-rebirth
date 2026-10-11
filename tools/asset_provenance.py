"""Asset-linked source manifests and append-only usage records. Unknown usage is never zero.

Reasoning tokens are a subset of output tokens; cached tokens are a subset of input tokens.
Events describe one provider request or one tool invocation, not parent totals including children.
"""
import ast
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import uuid


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def value_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def source_manifest(project, asset_id, kit=None, executable=None, builder=None):
    project=Path(project)
    sources={}; external_sources={}
    def add(path):
        if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ('.pyc','.pyo'):
            try: sources[path.relative_to(project).as_posix()]=digest(path)
            except ValueError: external_sources[str(path)]=digest(path)
    # Shared non-builder helpers stay conservative. Builder scripts enter only through
    # the selected builder's literal dependency closure (including exec/read_text chains).
    for path in (project/'tools/blender').glob('*.py'):
        if not path.name.endswith('_builder.py'): add(path)
    for folder,pattern in [('tools','asset*'),('scripts','*.gd'),('data/catalog','style_tokens.json'),('assets','*.png'),('assets','*.jpg'),('assets','*.webp')]:
        for path in (project/folder).rglob(pattern): add(path)
    for name in ('tools/validate_specs.py','tools/new_module_entry.py','tools/component_briefs.py'): add(project/name)
    if asset_id=='workshops':
        add(project/'data/catalog/workshop_attachment_contracts.json')
        add(project/'docs/asset-workflow/reviews/workshop-g2/scoped-contract.json')
    family=None; brief=None; candidate_hash=None
    for path in sorted((project/'tools/candidates').glob('*.json')):
        data=json.loads(path.read_text())
        for candidate in data['candidates']:
            if candidate['id']==asset_id:
                family=path; candidate_hash=value_hash(candidate); add(path)
                pending=[project/'tools/blender'/data['builder']]; seen=set()
                while pending:
                    dependency=pending.pop()
                    if dependency in seen: continue
                    seen.add(dependency)
                    if not dependency.is_file(): raise ValueError('Missing builder dependency: '+str(dependency))
                    add(dependency)
                    tree=ast.parse(dependency.read_text())
                    for node in ast.walk(tree):
                        if isinstance(node,ast.Constant) and isinstance(node.value,str) and node.value.endswith('.py'):
                            for base in (project/'tools/blender',project/'tools',project):
                                child=base/node.value
                                if child.is_file(): pending.append(child); break
                        if isinstance(node,(ast.Import,ast.ImportFrom)):
                            names=[n.name for n in node.names] if isinstance(node,ast.Import) else [node.module or '']
                            for name in names:
                                child=dependency.parent/(name.replace('.', '/')+'.py')
                                if child.is_file(): pending.append(child)
    # Legacy routes have no candidate JSON; their builder closure is still part
    # of the artifact's provenance, including literal exec/read_text dependencies.
    if builder and family is None:
        pending=[Path(builder)]; seen=set()
        while pending:
            dependency=pending.pop()
            if dependency in seen: continue
            seen.add(dependency)
            if not dependency.is_file(): raise ValueError('Missing builder dependency: '+str(dependency))
            add(dependency)
            for node in ast.walk(ast.parse(dependency.read_text())):
                if isinstance(node,ast.Constant) and isinstance(node.value,str) and node.value.endswith('.py'):
                    for base in (project/'tools/blender',project/'tools',project):
                        child=base/node.value
                        if child.is_file(): pending.append(child); break
                if isinstance(node,(ast.Import,ast.ImportFrom)):
                    names=[n.name for n in node.names] if isinstance(node,ast.Import) else [node.module or '']
                    for name in names:
                        child=dependency.parent/(name.replace('.', '/')+'.py')
                        if child.is_file(): pending.append(child)
        add(project/'data/catalog/buildings.json')
    for path in sorted((project/'docs/asset-workflow/batches/modules-2/briefs').glob('*.json')):
        for row in json.loads(path.read_text()).get('modules',[]):
            if row['id']==asset_id: brief={'file':path.relative_to(project).as_posix(),'file_sha256':digest(path),'scoped_sha256':value_hash(row)}
    result={'schema':1,'asset_id':asset_id,'sources':sources,'external_sources':external_sources,'candidate_family':family.relative_to(project).as_posix() if family else None,
            'candidate_sha256':candidate_hash,'brief':brief,'brief_status':'linked' if brief else 'no_batch_brief','external_kit':{'path':str(kit),'sha256':digest(kit)} if kit else None}
    if executable:
        version=subprocess.run([str(executable),'--version'],capture_output=True,text=True,timeout=30)
        if version.returncode: raise ValueError('Cannot determine tool version')
        result['tool']={'path':str(executable),'sha256':digest(executable),'version':version.stdout.splitlines()[0]}
    result['source_sha256']=value_hash(result)
    return result


def verify_sources(manifest, project):
    errors=[]
    for name,expected in manifest.get('sources',{}).items():
        path=Path(project)/name
        if not path.is_file() or digest(path)!=expected: errors.append(name)
    for name,expected in manifest.get('external_sources',{}).items():
        path=Path(name)
        if not path.is_file() or digest(path)!=expected: errors.append('external source: '+name)
    brief=manifest.get('brief')
    if brief:
        path=Path(project)/brief['file']
        if not path.is_file() or digest(path)!=brief['file_sha256']: errors.append(brief['file'])
    kit=manifest.get('external_kit')
    if kit and (not Path(kit['path']).is_file() or digest(kit['path'])!=kit['sha256']): errors.append('external geometry kit')
    return errors


def append_event(path,event):
    import fcntl
    event=dict(event)
    event.setdefault('event_id',str(uuid.uuid4()))
    event.setdefault('timestamp',datetime.datetime.now(datetime.timezone.utc).isoformat())
    for field in ('asset_id','run_id','stage','actor','attempt','outcome'):
        if not event.get(field): raise ValueError('Usage event needs '+field)
    if 'asset_ids' in event and (not isinstance(event['asset_ids'],list) or not event['asset_ids'] or any(not isinstance(v,str) or not v for v in event['asset_ids']) or len(set(event['asset_ids']))!=len(event['asset_ids'])): raise ValueError('asset_ids must be distinct nonempty strings')
    if event['actor'] not in ('agent','tool'): raise ValueError('actor must be agent or tool')
    if not isinstance(event['attempt'],int) or isinstance(event['attempt'],bool) or event['attempt']<1: raise ValueError('attempt must be a positive integer')
    if event['stage'] not in ('build','review','repair','retry','promote'): raise ValueError('Unknown usage stage')
    event.setdefault('agent_id',None); event.setdefault('parent_agent_id',None)
    event.setdefault('model',None); event.setdefault('effort',None)
    usage=event.setdefault('usage',None)
    if usage is not None:
        if not isinstance(usage,dict): raise ValueError('usage must be null or a token object')
        for field,value in usage.items():
            if field not in ('input_tokens','cached_input_tokens','output_tokens','reasoning_tokens') or not isinstance(value,int) or isinstance(value,bool) or value<0:
                raise ValueError('Invalid token count '+field)
        for subset,total in [('cached_input_tokens','input_tokens'),('reasoning_tokens','output_tokens')]:
            if subset in usage and (total not in usage or usage[subset]>usage[total]): raise ValueError(subset+' must be included in '+total)
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a+') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX)
        stream.seek(0)
        if any(json.loads(line)['event_id']==event['event_id'] for line in stream if line.strip()): raise ValueError('Duplicate event_id')
        stream.write(json.dumps(event,sort_keys=True,allow_nan=False)+'\n'); stream.flush(); os.fsync(stream.fileno())
    return event


def usage_summary(path,asset_id):
    rows=[json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()] if Path(path).is_file() else []
    rows=[r for r in rows if r['asset_id']==asset_id or asset_id in r.get('asset_ids',[])]
    agents=[r for r in rows if r['actor']=='agent']
    return {'events':rows,'agent_usage_complete':bool(agents) and all(r.get('usage') is not None and all(k in r['usage'] for k in ('input_tokens','output_tokens')) for r in agents),
            'recorded_input_tokens':sum((r.get('usage') or {}).get('input_tokens',0) for r in agents),
            'recorded_output_tokens':sum((r.get('usage') or {}).get('output_tokens',0) for r in agents),
            'note':'Recorded totals only; shared ladder requests appear on each linked asset, so do not sum asset totals. Deduplicate by event_id. Unknown calls and omitted agents cannot be inferred. Reasoning is included in output.'}
