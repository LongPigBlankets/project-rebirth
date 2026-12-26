"""Run from the project root with blender -b --factory-startup --python-exit-code 1 --python <this file> -- OUT car."""
from pathlib import Path

builder = Path(__file__).resolve().with_name('car.py')
pipeline = Path('tools/goods_icons/render.py').resolve()
context = {'__file__': str(pipeline), '__name__': 'car_preview'}
exec(compile(pipeline.read_text(), str(pipeline), 'exec'), context)
exec(compile(builder.read_text(), str(builder), 'exec'), context)
# Use the same passes and camera validation as the goods renderer.
context['__name__'] = '__main__'
body = pipeline.read_text().split("if __name__ == '__main__':")[-1]
exec(compile("if True:" + body, str(pipeline), 'exec'), context)
