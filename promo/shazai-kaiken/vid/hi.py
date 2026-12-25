from k import *;import tl,os
D=build();S=bpy.context.scene;h.setup(40,100);S.render.threads_mode='FIXED';S.render.threads=4;wreck(D)
for m in [o for o in bpy.data.objects if o.name.startswith('mic')]:
    for o in [m]+list(m.children_recursive):o.hide_render=True
D['ban'].hide_render=True
for l in D['fl']:l.energy=0
q=tl.pose(tl.F(tl.V['nar'])-17)[1]['8:00'];r,hm=D['c']['8:00'];r.location=(0,0,q[4]);r.rotation_euler=(q[0],q[5],q[1])
D['card']['8:00'].location.x=0
aim(D,*tl.CAM['I'])
def go(p):S.render.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view as wv
import json
bpy.context.view_layer.update();pt=wv(S,D['cam'],Vector((0,-.07,.205)));pg=(Vector((0,-2.45,.66))-Vector((0,-.07,.205))).length;pi_=(Vector(tl.CAM['I'][0])-Vector((0,-.07,.205))).length
json.dump([pt.x,1-pt.y,94/1.04*pg/pi_*50/49],open('hi.json','w'))
keep={r}|set(r.children_recursive)
for o in bpy.data.objects:
    if o.type in('MESH','CURVE') and o not in keep:o.visible_camera=False
S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';go('hi_clock.png')
