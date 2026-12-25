import sys
from k import *
D=build();S=bpy.context.scene;h.setup(10,40);S.render.threads_mode='FIXED';S.render.threads=2
for m in [o for o in bpy.data.objects if o.name.startswith('mic')]:
    for o in [m]+list(m.children_recursive):o.hide_render=True
D['ban'].hide_render=True
for l in D['fl']:l.energy=0
wreck(D);D['c']['8:00'][0].location=(0,0,0);D['card']['8:00'].location.x=0

for i,(p,t,l) in enumerate((((.30,-1.25,.37),(.39,0,.155),50),((0,-1.35,.34),(0,0,.165),50),((0,-2.45,.66),(0,0,.20),49))):
    aim(D,p,t,l);S.render.filepath=os.path.abspath(f'th{i}.png') if 0 else __import__('os').path.abspath(f'th{i}.png');bpy.ops.render.render(write_still=True)
