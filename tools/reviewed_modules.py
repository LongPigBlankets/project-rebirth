"""Verify registered GLBs in a review commit without changing the checkout."""
import csv
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / 'docs/design/reviewed-modules.csv'
REF = '7077474b022d1390b941ab3f3e4b227483cf5e7c'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def snapshot(ref, checkout):
    sha = git('rev-parse', '--verify', ref + '^{commit}').decode().strip()
    catalog = json.loads(git('show', sha + ':data/catalog/buildings.json'))
    menu = json.loads(git('show', sha + ':data/catalog/build_menu.json'))
    categories = {key: section['name'] for section in menu for key in section['buildings']}
    default = next((s['name'] for s in menu if s.get('include_remaining')), '')
    models = []
    for row in catalog:
        path = row.get('asset', '').removeprefix('res://')
        if not path.endswith('.glb'):
            continue
        key = row['id']
        group = categories.get(key, default) if row.get('placeable', True) else 'Host-mounted'
        models.append([key, row['name'], group, 'yes' if row.get('prototype') else 'no',
                       len(row.get('allowed_recipes', [])), path, sha])
    # The review series contains both ordinary Git blobs and LFS pointers.
    for *_, path, commit in models:
        data = git('show', f'{commit}:{path}')
        if data.startswith(b'version https://git-lfs.github.com/spec/v1'):
            pointer = dict(line.split(' ', 1) for line in data.decode().splitlines())
            data = (checkout / path).read_bytes()
            if ('sha256:' + hashlib.sha256(data).hexdigest() != pointer['oid']
                    or len(data) != int(pointer['size'])):
                raise ValueError(f'LFS content differs from {commit} for {path}')
        if struct.unpack('<4sII', data[:12]) != (b'glTF', 2, len(data)):
            raise ValueError(f'Invalid GLB header or length for {path}')
    with INDEX.open('w',encoding='utf-8',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(['id','name','placement','prototype','recipe_count','model','commit'])
        writer.writerows(sorted(models))
    print(f'{len(models)} direct GLB entries verified from {len(catalog)} building records')


if __name__=='__main__':
    snapshot(sys.argv[1] if len(sys.argv) > 1 else REF,
             Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT.parent / 'mine-module-pr-series')
