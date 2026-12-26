"""Audit the game catalogue and write the blocking chains without modifying recipes."""
import csv
import json
import subprocess
import tempfile
from collections import defaultdict, deque
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/design'


def snapshot():
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/'graph.json'
        subprocess.run(['godot','--headless','--log-file',str(dest.with_suffix('.log')),
                        '--script','res://tools/production_graph.gd','--',str(dest)],cwd=ROOT,check=True)
        if not dest.exists(): raise RuntimeError("Godot did not export a catalogue. Check the script errors above.")
        return json.loads(dest.read_text())


def main(data):
    names={}
    grades=defaultdict(dict)
    requirements=defaultdict(list)
    kinds={}
    for g in data['grades']:
        k,n=g['good_id'],int(g['level'])
        token=f'{k}@{n}'
        grades[k][n]=token
        label=data['goods'][k]['name']
        title=g['name']
        detail=f' ({title})' if title not in (label,'Standard','Ungraded',f'G{n}','') else ''
        names[token]=f'{label} G{n}{detail}'
        kinds[token]='Good'
    def needs(node,terms):
        for t in terms:
            if t.get('optional'): continue
            lo,hi=t.get('min_grade',1),t.get('max_grade') or 999
            choices={v for n,v in grades[t['good']].items() if lo<=n<=hi}
            assert choices,(node,t)
            requirements[node].append(choices)
    hosts=defaultdict(set)
    producers=defaultdict(set)
    for site,b in data['sites'].items():
        key='site/'+site
        names[key]=b['name']
        kinds[key]='Building'
        needs(key,b['inputs'])
        for order in b['orders']: hosts[order].add(key)
        if site in data['repairs']:
            # Building one or repairing the derelict one: either satisfies every requirement.
            repair='repair/'+site
            names[repair]=f"{b['name']} repair ({data['repairs'][site]['site']})"
            kinds[repair]='Repair'
            needs(repair,data['repairs'][site]['inputs'])
            for choices in requirements[key]: choices.add(repair)
    for key,r in data['orders'].items():
        names[key]=r['name']
        kinds[key]='Recipe'
        requirements[key].append(hosts[key])
        spec=r['production']
        for edge in spec.get('line', []):
            requirements[key].append({'site/'+kind for kind in edge['kinds']})
        needs(key,r['consumes']+spec.get('installed',[]))
        if spec.get('catalyst'): needs(key,[spec['catalyst']])
        for t in r['produces']: producers[grades[t['good']][int(t['grade'])]].add(key)
    for node in names:
        if kinds[node]=='Good': requirements[node].append(producers[node])
    initial={k+'@1' for k in data['start']}
    salvage=set(data['salvage'])
    def solve(seeds):
        # Every requirement must have at least one reachable option.
        available=set(seeds)
        while True:
            new={k for k in names.keys()-available if all(choices & available for choices in requirements[k])}
            if not new: return available
            available.update(new)
    before=solve(initial)
    after=solve(initial|salvage)
    missing=names.keys()-after
    graph={k:[a for a in requirements[k] if not (a & after)] for k in missing}
    edges={k:sorted(set().union(*sets)) for k,sets in graph.items()}
    def cycle(start):
        queue=deque([(start,[start])])
        visited={start}
        while queue:
            node,path=queue.popleft()
            for v in edges[node]:
                if v==start: return path+[v]
                if v not in visited:
                    queue.append((v,path+[v]))
                    visited.add(v)
        return []
    loops={k:path for k in sorted(missing) if (path:=cycle(k))}
    def label(node): return names[node].replace('|','/')
    def step(node,via):
        if kinds[via]!='Good': return label(via)
        choices=min((a for a in graph[node] if via in a),key=len)
        if len(choices)==1: return label(via)
        levels=[int(k.split('@')[1]) for k in choices]
        return f"{label(via)} [accepts G{min(levels)}–G{max(levels)}]"
    def chain(path,include_start=True):
        parts=[label(path[0])] if path and include_start else []
        return ' → '.join(parts+[step(node,via) for node,via in zip(path,path[1:])])
    def counts(nodes):
        return ' · '.join(str(sum(kinds.get(k)==kind for k in nodes))+' '+unit for kind,unit in
                           [('Building','buildings'),('Good','goods grades'),('Recipe','recipes')])
    def causes(node):
        return ' AND '.join('('+' OR '.join(sorted(map(label,a)))+')' if a else 'No source' for a in graph[node])
    # Static design hints only. Runtime stock and unlocks are authoritative.
    warnings={}
    for k in sorted(missing):
        if kinds[k]=='Good': continue
        choices=next((a for a in graph[k] if a),set())
        if k in loops:
            via=loops[k][1]
            message='Circular dependency via '+step(k,via)
        elif choices:
            via=min(choices,key=lambda v:(len(label(v)),v))
            message='Downstream of a blocked route via '+step(k,via)
        else:
            message='No source in the catalogue'
        warnings[k]='Catalogue review · '+message
    (ROOT/'data/catalog/production_warnings.json').write_text(json.dumps(warnings,ensure_ascii=False,indent=2)+'\n')
    with (DOC/'production-dependencies.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['Type','Name','Status','Missing requirements','Example loop','ID'])
        for k in sorted(missing,key=lambda k:(kinds[k],label(k),k)):
            writer.writerow([kinds[k],label(k),'On a cycle' if k in loops else 'Downstream',causes(k),chain(loops.get(k,[])),k])
    doc=['# Production dependency review','',
         'The audit starts with the camp supplies, gathering, potential seeded cache goods and the G1 construction kit. It then adds the contents of the valley and neighbourhood ruins, wrecks, the substation lorry and map caches. Recovery orders still require their host and inputs. Each pass checks construction grades, equipment loans, all mandatory line stages, recipe inputs, catalyst retention and one-time installations. Higher grades satisfy minimums within the specified grade range. Goods of G2 and above can also use a building one grade lower, at half speed.','',
         'This is a best-case test of availability. It ignores quantities, walking access, ruin damage, power throughput and research timing. Each loop shows one possible route. Brackets show the accepted grades when the example uses one of several options. A good can have more than one blocked production path. The [full audit](production-dependencies.csv) lists the alternatives and all affected orders.','',
         'Build and recipe tooltips flag these paths. The warnings are static catalogue notes. They never disable an order or change its costs.','',
         '| Result | Affected entries |','|---|---|',
         f'| Blocked before map salvage | {counts(names.keys()-before)} |',
         f'| Still blocked with salvage | {counts(missing)} |',
         f'| On a circular path | {counts(loops)} |',
         f'| Blocked downstream | {counts(missing-loops.keys())} |','',
         '## What existing salvage can supply','']
    for k in ['roof_tiles@1','moving_parts@1','hydraulic_equipment@1','wire@1','tool@1','motor@1']:
        sources=data['salvage'].get(k,{})
        if sources:
            examples=sorted(sources.items(),key=lambda x:-x[1])[:3]
            doc.append('- **'+label(k)+'** — '+', '.join(f'{site} ({int(n)})' for site,n in examples))
    unlocked=sorted(label(k) for k in after-before if kinds.get(k)=='Building')
    doc+=['','With those potential sources, the following buildings have a route to all their requirements.','']
    doc.extend('- '+name for name in unlocked)
    hypothetical=len(doc)
    doc+=['','## Hypothetical salvage for review','',
          'Each row independently treats one more grade as available in sufficient quantity and repeats the same test. The totals overlap. No new salvage is placed in the game.','',
          '| Additional grade | More building types | More recipes | Example buildings |','|---|---:|---:|---|']
    scenarios=[]
    for seed in ('hydraulic_equipment@2','hydraulic_equipment@3','construction_equipment@2',
                 'construction_equipment@3','computers@3','tool@5','piping@4','industrial_robots@1'):
        if seed not in missing: continue
        gained=solve(after|{seed})-after
        added=sorted(label(k) for k in gained if kinds[k]=='Building')
        orders=sum(kinds[k]=='Recipe' for k in gained)
        examples=', '.join(added[:3]) or '—'
        scenarios.append((len(added),orders,label(seed),examples))
    for sites,orders,grade,examples in sorted(scenarios,reverse=True):
        doc.append(f'| {grade} | {sites} | {orders} | {examples} |')
    if not scenarios: del doc[hypothetical:]
    loops_from=len(doc)
    doc+=['','## Construction loops after salvage','','Each row follows an unmet requirement back to the same building. No salvage, grade or host edits are applied by this audit.','',
          '| Building | Example path |','|---|---|']
    for k in sorted(loops,key=label):
        if kinds[k]=='Building': doc.append(f'| {label(k)} | {chain(loops[k],False)} |')
    doc+=['','## Other blocked buildings','','| Building | Still needs |','|---|---|']
    for k in sorted(missing-loops.keys(),key=label):
        if kinds[k]=='Building': doc.append(f'| {label(k)} | {causes(k)} |')
    if not missing:
        doc[loops_from:]=['','## Blocked routes','','Nothing in the catalogue is blocked once map salvage is included.']
    (DOC/'production-dependencies.md').write_text('\n'.join(doc)+'\n')
    print(counts(missing), 'blocked, including',counts(loops),'on circular paths')


if __name__=='__main__':
    main(snapshot())
