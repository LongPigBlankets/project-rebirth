"""Build the manufacturing review from measured Godot rates.

godot --headless --script tests/manufacturing_bays_test.gd -- --audit > /tmp/bays.log
python3 tools/review_manufacturing.py /tmp/bays.log
"""
import csv
import json
import os
import sys
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / 'data/catalog'
OUT = ROOT / 'docs/asset-workflow/reviews/industrial-cores/large/manufacturing'
MACHINES = {'assembly', 'machine_tool', 'press', 'drawing_extrusion', 'joining'}


def read(name):
    return json.loads((CAT / (name + '.json')).read_text())


def machine(host):
    return host.split('_g')[0]


def generate(log):
    result = log.read_text().splitlines()
    assert result[-1].endswith('failures 0') and 'Manufacturing bays' in result[-1]
    audit = json.loads(next(line.split(' ', 1)[1] for line in result if line.startswith('BONUS_AUDIT ')))
    prod = read('production')
    buildings = {b['id']: b['name'] for b in read('buildings')}
    names = {g['id']: g['name'] for g in read('goods') + prod['goods']}
    names.update(prod['names'])
    grades = {(g['good_id'], g['level']): g['name'] for g in prod['grades']}
    for core in ['manufacturing_core_g1', 'manufacturing_core_g2']:
        assert set(audit) == {r['id'] for r in prod['recipes'] if core in r['hosts']}

    def bill(edges):
        items = []
        for edge in edges:
            good = edge['good']
            level = edge.get('min_grade', edge.get('grade', 1))
            upper = edge.get('max_grade')
            grade = f'G{level}'
            if 'min_grade' in edge and upper is None and (good, level+1) in grades:
                grade += '+'
            elif upper and upper != level:
                grade += f'–G{upper}'
            title = grades.get((good, level))
            if title and title not in ('Standard', 'Ungraded', names[good], f'G{level}'):
                grade += f' ({title})'
            items.append(f"{edge['qty']:g} × {names[good]} {grade}")
        return ' · '.join(items)

    sections = {'core': 'Core recipes', 'related': 'Outside the core'}
    labels = {k: v for k, v in buildings.items() if any(k in choices for choices in audit.values())}
    labels.update(none='No specialist', primary='Primary machine', alternate='Alternative machine')
    rows = []
    for r in prod['recipes']:
        key = r['id']
        if key in audit:
            group = 'core'
            specialization = audit[key]
            assert len(specialization) <= 1
            tag = specialization[0] if specialization else 'none'
            speed = '1.5×' if specialization else '1×'
        elif any(machine(h) in MACHINES for h in r['hosts']):
            group = 'related'
            tag = 'primary' if machine(r['building_type']) in MACHINES else 'alternate'
            speed = '—'
        else:
            continue
        part = r['produces'][0]
        rows.append((group, tag, names[part['good']], part['grade'], r['name'], speed,
                     bill(r['consumes']), bill(r['produces']), r['production']['group'],
                     ' · '.join(buildings[h] for h in r['hosts'] if not h.startswith('manufacturing_core_')),
                     key, part['good']))
    rows.sort(key=lambda x: (x[0], x[2], x[3], x[4]))
    with (OUT/'recipe-bonuses.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['Scope', 'Attachment or machine role', 'Product', 'Grade', 'Recipe', 'Speed vs same core',
                         'Inputs', 'Outputs', 'Group', 'Other hosts', 'Recipe ID'])
        for group, tag, *data in rows:
            writer.writerow([sections[group], labels[tag], *data[:-1]])

    counts = Counter(row[1] for row in rows)
    tally = Counter(row[0] for row in rows)
    html = [HEADER, '<nav>']
    for group, name in sections.items():
        html.append(f'<button data-page="{group}">{name} <b>{tally[group]}</b></button>')
    html.append('</nav>')
    ranked = sorted((k for k in labels if k in buildings), key=lambda k: -counts[k])
    html.append('<section data-scope="core"><label><input id="plan" type="checkbox"> Compare a four-bay layout</label>')
    html.append('<span id="stats" aria-live="polite"></span><div id="layout" hidden><div class="bays">')
    for i, bay in enumerate(('Northwest', 'Northeast', 'Southwest', 'Southeast')):
        html.append(f'<label>{bay}<select class="bay"><option value="">Empty</option>')
        for j, tag in enumerate(ranked):
            selected = ' selected' if i == j else ''
            html.append(f'<option value="{tag}"{selected}>{escape(labels[tag])}</option>')
        html.append('</select></label>')
    html.append('''</div>
<div class="row"><button id="broad">Most recipes</button><button id="devices">Electronics &amp; power</button><button id="robots">Robotics &amp; electronics</button>
<select id="rate" aria-label="Filter by speed"><option value="">All speeds</option>
<option value="fast">Boosted only</option><option value="base">Base speed only</option></select></div>
<small>Each row names the specialist. Speed reflects the best bay in this layout. A duplicate workshop adds two job slots for the same recipes.</small>
</div></section><div class="filters">''')
    for group in sections:
        tags = [k for k in labels if any(r[:2] == (group, k) for r in rows)]
        html.append(f'<div data-scope="{group}"><button data-tag="all">All</button>')
        for tag in sorted(tags, key=lambda k: -counts[k]):
            html.append(f'<button data-tag="{tag}">{escape(labels[tag])} <b>{counts[tag]}</b></button>')
        html.append('</div>')
    html.append(SEARCH)
    icons = Path(os.path.relpath(ROOT/'assets/goods', OUT))
    for group, tag, name, level, title, speed, inputs, outputs, category, hosts, key, icon in rows:
        assert (OUT/icons/(icon+'.png')).is_file()
        html.append(f'''<details data-group="{group}" data-kind="{tag}" data-grade="{level}">
<summary><img alt="" loading="lazy" src="{icons}/{icon}.png"><strong>{escape(title)}</strong>
<span>{escape(labels[tag])}</span><b>{speed}</b></summary>
<div class="bill"><div>Inputs</div><div>{escape(inputs)}</div>
<div>Outputs</div><div>{escape(outputs)}</div>
<div>Group</div><div>{escape(category)}</div>
<div>Other hosts</div><div>{escape(hosts)}</div>
<div>Order ID</div><code>{escape(key)}</code></div></details>''')
    html.append(FOOTER)
    (OUT/'recipe-bonuses.html').write_text('\n'.join(html)+'\n')
    print(tally, counts)


HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Manufacturing · Project Rebirth</title>
<style>
*{box-sizing:border-box}body{margin:auto;background:#f5f2e9;color:#1c3438;max-width:1160px;padding:30px 4% 70px;font:16px/1.5 system-ui}
header,footer,.row,nav,.filters>div{display:flex;align-items:center;flex-wrap:wrap;gap:8px}header,footer{justify-content:space-between}
header{border-top:4px solid #1c3438;padding-top:14px;font-size:13px;letter-spacing:1.2px}a{color:#116258}
h1{font-size:clamp(30px,5vw,50px);letter-spacing:-.045em;line-height:1.1;margin:32px 0 10px}p{max-width:83ch;margin:8px 0 22px}
button,input,select{font:inherit;color:inherit;border:1px solid #b8c4be;border-radius:6px;padding:8px 12px;background:#fffdf7}
button,summary,select{cursor:pointer}button b{margin-left:6px}button:hover,summary:hover{background:#e1eee6}
button[aria-pressed=true]{background:#145d56;border-color:#145d56;color:white}nav button{font-weight:650}
.filters{margin:15px 0;font-size:14px}.filters>div{margin:12px 0}.row input{flex:1;min-width:165px}
[hidden]{display:none!important}details{background:#fffdf7;border-bottom:1px solid #d8ddd3}summary{display:grid;align-items:center;gap:14px;grid-template-columns:48px 1fr 26% 52px;padding:8px 16px;list-style:none}
summary::-webkit-details-marker{display:none}summary img{width:48px;height:48px;object-fit:contain}summary span{font-size:14px}
summary b{text-align:right;color:#116258}details[data-kind=none] summary b{color:#a24b20}
details[open] summary{background:#e1eee6}.bill{display:grid;grid-template-columns:95px 1fr;font-size:14px;gap:8px;padding:16px 24px;overflow-wrap:anywhere}
.bill div:nth-child(odd){font-weight:650}.hint{font-size:14px}.row{margin-bottom:14px}footer{font-size:13px;margin:18px 0}#count{font-weight:650}
@media(max-width:650px){summary{grid-template-columns:42px 1fr 40px;gap:5px 10px;font-size:14px;padding:10px}summary img{grid-row:1/3;width:42px;height:42px}summary span{grid-column:2}summary b{grid-column:3;grid-row:1/3}.bill{padding:12px;grid-template-columns:65px minmax(0,1fr)}}
section{margin-top:16px;padding:14px;background:#e1eee6;border-radius:8px}
section>label{font-weight:650}#stats{display:block;margin:4px 0 0 4px;font-size:14px}
.bays{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,215px),1fr));gap:10px;margin:14px 0}
.bays label{font-size:14px}.bay{display:block;width:100%;margin-top:4px;padding:8px}
details.base summary b{color:#a24b20}#layout small{display:block;max-width:80ch}
</style>
<header><strong>PROJECT REBIRTH &nbsp; / &nbsp; INDUSTRY</strong><a href="recipe-bonuses.csv" download>Download CSV ↓</a></header>
<h1>Manufacturing recipes</h1>
<p>Each core has two jobs and four bays. Each attachment adds two jobs. A matching job runs 50% faster in that attachment. Output per batch stays the same. G2 doubles both rates.</p>"""
SEARCH = """</div>
<p class="hint" data-scope="core">Speed is relative to the same core grade. At standard staffing, a one-hour order takes 40 minutes in a matching G1 bay and 20 minutes in G2. Robotics &amp; Automation (TL6) covers all three robot families and medical imaging. G1 robot repairs stay at repair sites.</p>
<p class="hint" data-scope="related">These recipes can run on a standalone press, drawing line, joining station, machine tool or assembly line. The machine may be the primary host or an alternative. None is selectable on a manufacturing core.</p>
<div class="row"><input type="search" id="q" placeholder="Search products, ingredients or machines" aria-label="Search recipes">
<select id="grade" aria-label="Output grade"><option value="">All output grades</option></select>
<button id="reset">Reset</button></div>
<footer><span id="count" aria-live="polite"></span><span>Select a row for inputs, outputs and hosts. G2+ accepts G2 or better.</span></footer>
<main>"""
FOOTER = """</main><footer>Verified in Godot on both core grades with equal crews and supplies. Speed excludes staffing and skill modifiers.</footer>
<script>
const all = s => [...document.querySelectorAll(s)], rows = all('details')
const plan = document.querySelector('#plan'), bays = all('.bay'), rate = document.querySelector('#rate')
const coreRows = rows.filter(r=>r.dataset.group==='core')
const types = [...bays[0].options].map(o=>o.value).filter(Boolean)
function loadBays(kinds){
  bays.forEach((b,i)=>b.value=kinds[i] || '')
  show()
}
document.querySelector('#broad').onclick=()=>loadBays(types)
document.querySelector('#devices').onclick=()=>loadBays(['electronics_assembly','power_electrics','forming_drawing','machining_fabrication'])
document.querySelector('#robots').onclick=()=>loadBays(['robotics_automation','electronics_assembly','mechanical_assembly','power_electrics'])
for(const field of [plan,...bays,rate]) field.onchange=show
const q = document.querySelector('#q'), grade = document.querySelector('#grade')
let page = 'core', tag = 'all'
for (const n of [...new Set(rows.map(r=>r.dataset.grade))].sort()) grade.add(new Option('G'+n,n))
const words = rows.map(r=>r.textContent.toLowerCase())
function show(){
  const fitted = bays.map(b=>b.value).filter(Boolean)
  const eligible = new Set(plan.checked ? fitted : types)
  const boosted = r=>eligible.has(r.dataset.kind)
  const jobs = 2+2*fitted.length
  const count = coreRows.filter(boosted).length
  document.querySelector('#layout').hidden=!plan.checked
  document.querySelector('#stats').textContent = plan.checked
    ? count+' of '+coreRows.length+' recipes can run at 1.5× · '+(coreRows.length-count)+' at base speed · '+jobs+' job slots'
    : count+' of '+coreRows.length+' recipes have a specialist across all '+types.length+' workshop types.'
  const terms=q.value.toLowerCase().trim().split(/\\s+/)
  all('[data-scope]').forEach(e=>e.hidden=e.dataset.scope!==page)
  all('[data-page]').forEach(e=>e.setAttribute('aria-pressed',e.dataset.page===page))
  all('[data-tag]').forEach(e=>e.setAttribute('aria-pressed',e.dataset.tag===tag))
  let n=0
  rows.forEach((r,i)=>{
    if(r.dataset.group==='core'){
      r.querySelector('summary b').textContent=boosted(r)?'1.5×':'1×'
      r.classList.toggle('base', !boosted(r))
    }
    r.hidden = r.dataset.group!==page || (tag!=='all' && r.dataset.kind!==tag) ||
      (page==='core' && plan.checked && rate.value && (rate.value==='fast')!==boosted(r)) ||
      (grade.value && r.dataset.grade!==grade.value) || !terms.every(t=>words[i].includes(t))
    if (!r.hidden) n++
  })
  document.querySelector('#count').textContent=n===0?'No matching recipes':n+' recipe'+(n===1?'':'s')
}
all('[data-page]').forEach(b=>b.onclick=()=>{page=b.dataset.page;tag='all';show()})
all('[data-tag]').forEach(b=>b.onclick=()=>{tag=b.dataset.tag;show()})
document.querySelector('#reset').onclick=()=>{tag='all';grade.value=q.value=rate.value='';rows.forEach(r=>r.open=false);plan.checked=false;loadBays(types)}
q.oninput=grade.onchange=show
show()
</script></html>"""

if __name__ == '__main__':
    generate(Path(sys.argv[1]))
