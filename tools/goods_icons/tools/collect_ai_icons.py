"""Collect the AI-generated goods icons into the repository, taking the latest version of each.

    python3 tools/goods_icons/tools/collect_ai_icons.py "<Icons folder>" art_source/goods_icons/ai [--dry-run]

The Icons folder is the working folder the icons are generated in. It holds:
  Goods icon spec.md               one table row per good, linking the image that currently stands for it
  WPA Drafts/<good_id>.png         the current version of each generated icon (superseded ones are
                                   moved to WPA Drafts/Previous versions/ and are not collected)
  WPA Drafts/ImageGen prompts.json the prompt, references, version and status of each generated icon
  WPA Style/                       the style references the set is judged against
  Transparent/                     older designs some goods still point at

For every good in the spec this copies the image its row links to as <good_id>.png, so "latest" is
decided by the spec and the drafts folder, not by this script. Icons present in WPA Drafts but
not yet linked from the spec are collected too. Writes manifest.json (one entry per good: name,
category, where the image came from, its version and status) and copies the prompt record and
the style references (the images directly in WPA Style/, not its sub-folders).
"""
import sys, re, json, shutil, time
from pathlib import Path

src = Path(sys.argv[1]); dest = Path(sys.argv[2]); dry = '--dry-run' in sys.argv
spec = (src / 'Goods icon spec.md').read_text()
records = {r['id']: r for r in json.loads((src / 'WPA Drafts' / 'ImageGen prompts.json').read_text())['icons']}

goods = []; category = None; active = False
for line in spec.splitlines():
    if line.startswith('## '):
        title = line[3:].strip()
        active = title in ('First batch', 'Catalogue queue')
        category = 'First batch' if title == 'First batch' else None
        continue
    if line.startswith('### ') and active:
        category = None if line[4:].strip() == 'Recipe equations' else line[4:].strip()
        continue
    if not (active and category and line.startswith('|')):
        continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    found = re.search(r'`([a-z0-9_]+)`', line)
    if not found or set(cells[0]) <= set('- '):
        continue
    good = found.group(1); name = re.sub(r'\s*·.*', '', cells[0]).strip(); art = cells[-1]
    link = None if '**Generate.**' in art else re.search(r'\[([^\]]+)\]\(<([^>]+\.png)>\)(?:\s*\(([^)]+)\))?', art)
    goods.append({'id': good, 'name': name, 'category': category,
                  'link_text': link.group(1) if link else None, 'link': link.group(2) if link else None, 'link_note': link.group(3) if link else None})

manifest = []; seen = set()
for g in goods:
    if g['id'] in seen:
        continue
    seen.add(g['id'])
    entry = {'id': g['id'], 'name': g['name'], 'category': g['category'], 'file': None, 'source': None, 'kind': 'none', 'version': None, 'status': 'no art'}
    draft = src / 'WPA Drafts' / (g['id'] + '.png'); linked = src / g['link'] if g['link'] else None
    chosen = draft if draft.exists() else linked if linked and linked.exists() else None
    if chosen:
        rec = records.get(g['id'], {})
        if chosen == draft:
            entry.update(kind='generated', version=rec.get('version'), status=rec.get('status') or 'draft')
        else:
            entry.update(kind='older design' if g['link'].startswith('Transparent/') else 'style reference',
                         status=g['link_note'] or ('reused style reference' if g['link'].startswith('WPA Style/') else 'older design'))
        entry.update(file=g['id'] + '.png', source=str(chosen.relative_to(src)), modified=time.strftime('%Y-%m-%d %H:%M', time.localtime(chosen.stat().st_mtime)))
        if not dry:
            dest.mkdir(parents=True, exist_ok=True); shutil.copy2(chosen, dest / entry['file'])
    manifest.append(entry)
for draft in sorted((src / 'WPA Drafts').glob('*.png')):          # generated, not yet in the spec's tables
    if draft.stem not in seen:
        rec = records.get(draft.stem, {})
        manifest.append({'id': draft.stem, 'name': rec.get('name', draft.stem), 'category': 'Not in the spec tables', 'file': draft.name, 'source': str(draft.relative_to(src)),
                         'kind': 'generated', 'version': rec.get('version'), 'status': rec.get('status') or 'draft',
                         'modified': time.strftime('%Y-%m-%d %H:%M', time.localtime(draft.stat().st_mtime))})
        if not dry:
            shutil.copy2(draft, dest / draft.name)
if not dry:
    (dest / 'manifest.json').write_text(json.dumps({'collected': time.strftime('%Y-%m-%d %H:%M'), 'goods': manifest}, indent=1))
    shutil.copy2(src / 'WPA Drafts' / 'ImageGen prompts.json', dest / 'imagegen_prompts.json')
    refs = dest / 'style_references'; refs.mkdir(exist_ok=True)
    for p in sorted((src / 'WPA Style').glob('*.png')):          # the references themselves; not the sub-folders of
        shutil.copy2(p, refs / p.name)                           # full-size rejected originals and material photographs
from collections import Counter
print('goods', len(manifest), dict(Counter(e['kind'] for e in manifest)), dict(Counter(str(e['status']) for e in manifest)))
print('no art:', ', '.join(e['id'] for e in manifest if e['kind'] == 'none'))
print('not generated yet (older design or style reference):', ', '.join('%s<-%s' % (e['id'], e['source']) for e in manifest if e['kind'] in ('older design', 'style reference')))
