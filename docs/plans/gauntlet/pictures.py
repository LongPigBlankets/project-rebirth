"""Pictures of a finished set for the owner: the front and the rear of every grade, and one sheet with the mockups beside them.
python3 docs/plans/gauntlet/pictures.py contactor 1:22/6 2:24/7 3:28/9 4:31/10          (grade:width of the view/height it aims at, in metres)
Run it through careful.py, from the repository's root."""
import os, shutil, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
name, *views = sys.argv[1:]; HERE = Path(__file__).resolve().parent; OUT = HERE/name; WORK = Path(os.environ['MODULE_WORK'])/'rebirth-module/photo'; stem = f'owner_{name}'
grades = [(g, *v.split('/')) for g, v in (x.split(':') for x in views)]; shots = [f'assets/buildings/{name}_plant/{name}_g{g}.glb@{turn}/36/{fit}/0/{aim}/0' for g, fit, aim in grades for turn in (30, 210)]
subprocess.run([sys.executable, '.claude/skills/project-rebirth-module-blender/scripts/module.py', 'photo', '--out', str(WORK.parent/f'{stem}.jpg'), '--columns', '2', *shots], check=True, stdin=subprocess.DEVNULL)
font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n); W, H, BAR = 1200, 960, 56; title = name.replace('_', ' ').title()
def fitted(path):
    im = Image.open(path).convert('RGB'); k = min(W/im.width, H/im.height); im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS); page = Image.new('RGB', (W, H), im.getpixel((3, 3))); page.paste(im, ((W-im.width)//2, (H-im.height)//2)); return page
sheet = Image.new('RGB', (W*3+40, (H+BAR)*len(grades)), (24, 25, 31)); pen = ImageDraw.Draw(sheet)
for row, (g, *_) in enumerate(grades):
    for i, side in enumerate(('front', 'rear')): shutil.copyfile(WORK/f'{stem}_{row*2+i}.jpg', OUT/f'{side}_g{g}.jpg')
    mock = HERE.parent/f"{name.replace('_', '-')}-g{g}-mockup.jpg"
    for col, (what, path) in enumerate((('mockup', mock), ('model, front', OUT/f'front_g{g}.jpg'), ('model, rear', OUT/f'rear_g{g}.jpg'))):
        x, y = col*(W+20), row*(H+BAR); pen.text((x+16, y+12), f'{title} G{g} · {what}', font=font(30), fill='white'); path.exists() and sheet.paste(fitted(path), (x, y+BAR))
sheet.save(OUT/'review.jpg', quality=88); print('SAVED', OUT/'review.jpg', sheet.size)
