import sys
from k import *
import os
D=build();S=bpy.context.scene;h.setup(int(sys.argv[2]),int(sys.argv[1]));S.render.threads_mode='FIXED';S.render.threads=2
keep=set(bpy.data.objects)
hair=mat('hair',(.060,.036,.030),.42,noise=.4,bump=1.0,scale=26);skin=mat('skin',(.72,.44,.31),.55);suit=mat('suit',(.115,.125,.145),.85,noise=.2,bump=.25,scale=90);shirt=mat('shirt',(.85,.87,.9),.7);foam=mat('foam',(.02,.02,.022),1,bump=.8,scale=120);blk=mat('blk',(.03,.03,.035),.35);flag=mat('flag',(.10,.45,.75),.45)
R=bpy.data.objects.new('rep',None);bpy.context.collection.objects.link(R)
U=lambda m,l,s,r=(0,0,0):prim('uv_sphere',m,R,l,r,s,segments=64,ring_count=32,radius=1)
U(skin,(0,.012,-.02),(.090,.10,.114));U(hair,(0,-.014,.016),(.104,.112,.112));U(hair,(0,-.035,-.040),(.096,.080,.062))
for i in range(150):   # short perm
    z=1-2*(i+.5)/150;q=i*2.39996;w=math.sqrt(1-z*z);x,y=w*math.cos(q),w*math.sin(q)
    if z<-.62 or (y>.35 and z<.45) or (y>.05 and z<-.05):continue
    U(hair,(x*.108,-.016+y*.114,.012+z*.112),(random.uniform(.021,.028),)*3)
gl=mat('gl',(.10,.03,.04),.3)
for x in(-1,1):U(mat('pearl',(.95,.93,.88),.2),(x*.112,.004,-.070),(.011,.011,.011));prim('cylinder',gl,R,(x*.104,.045,-.008),(math.pi/2,0,0),vertices=12,radius=.004,depth=.09)
for x in(-1,1):U(skin,(x*.096,.0,-.03),(.017,.028,.034),(0,0,x*.3))
prim('cylinder',skin,R,(0,.0,-.14),vertices=48,radius=.054,depth=.12);prim('torus',shirt,R,(0,.0,-.172),(.12,0,0),major_radius=.062,minor_radius=.017);U(suit,(0,.0,-.235),(.140,.092,.060))
U(suit,(0,0,-.78),(.25,.14,.36));U(suit,(0,0,-.46),(.245,.135,.25))
for x in(-1,1):U(suit,(x*.172,0,-.305),(.080,.085,.080))
def tube(m,a,b,r1,r2):
    a,b=Vector(a),Vector(b);d=b-a;e=prim('cone',m,R,(a+b)/2,(0,0,0),vertices=40,radius1=r1,radius2=r2,depth=d.length);e.rotation_euler=d.to_track_quat('Z','Y').to_euler()
el=(.315,.01,-.415);hd=(.345,.10,-.20);tube(suit,(.180,0,-.315),el,.074,.058);U(suit,el,(.057,.057,.057));tube(suit,el,(.338,.09,-.245),.055,.040);tube(shirt,(.336,.087,-.250),(.341,.094,-.228),.036,.036);U(skin,hd,(.034,.032,.038))
for i in range(4):U(skin,(.352+.004*i,.085,-.222+.017*i),(.028,.012,.010),(0,.2,.3))
tube(blk,(.335,.085,-.25),(.385,.16,-.055),.012,.016);prim('cube',flag,R,(.379,.15,-.082),(.35,.22,.2),(.027,.027,.024),False,size=2);U(foam,(.392,.17,-.028),(.036,.036,.042))
for o in keep:
    if o.type in('MESH','CURVE'):o.hide_render=True
def fuse(m,vox,it):
    ob=[o for o in R.children if o.data.materials[0]==m];bpy.ops.object.select_all(action='DESELECT')
    for o in ob:o.select_set(True)
    bpy.context.view_layer.objects.active=ob[0];bpy.ops.object.join();o=bpy.context.object
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.parent=R
    a=o.modifiers.new('r','REMESH');a.mode='VOXEL';a.voxel_size=vox;a.use_smooth_shade=True;b=o.modifiers.new('s','SMOOTH');b.iterations=it;b.factor=.5
fuse(suit,.006,45);fuse(hair,.004,4)
def band(a,b,t0,t1,r0,r1):   # press armband wrapped round the upper arm, lettering towards us
    im=Image.new('RGB',(900,520),(250,205,20));d=ImageDraw.Draw(im);d.rectangle((0,0,900,34),fill=(20,20,20));d.rectangle((0,486,900,520),fill=(20,20,20));d.text((520,252),'報道',font=ImageFont.truetype('jp.ttf',270),fill=(15,15,15),anchor='mm');im.save('tex/band.png')
    a,b=Vector(a),Vector(b);ax=(b-a).normalized();fr=Vector((0,-1,0));fr=(fr-ax*fr.dot(ax)).normalized();sd=ax.cross(fr)
    if sd.x<0:sd=-sd
    N=40;v=[];uv=[]
    for i in range(N+1):
        q=math.radians(-80+160*i/N)
        for j,(t,r) in enumerate(((t0,r0),(t1,r1))):v.append(a+(b-a)*t+(fr*math.cos(q)+sd*math.sin(q))*r);uv.append((i/N,1-j))
    me=bpy.data.meshes.new('band');me.from_pydata(v,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)]);l=me.uv_layers.new()
    for k in me.loops:l.data[k.index].uv=uv[k.vertex_index]
    o=bpy.data.objects.new('band',me);bpy.context.collection.objects.link(o);me.materials.append(imat('band',os.path.abspath('tex/band.png'),.6));o.parent=R
band((.180,0,-.315),el,.10,.72,.083,.074)
R.location=(-.315,-1.10,.455);R.rotation_euler=(0,0,-.10);R.scale=(.70,)*3
def area(l,t,sz,e,c):
    d=bpy.data.lights.new('a','AREA');d.size=sz;d.energy=e;d.color=c;o=bpy.data.objects.new('a',d);bpy.context.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
area((-1.3,-.4,1.3),(-.36,-1.1,.4),.5,14,(.85,.93,1));area((.6,-.3,1.2),(-.3,-1.1,.35),.5,10,(1,.95,.88))
aim(D,(-.06,-1.95,.44),(-.12,0,.13),50);D['cam'].data.dof.use_dof=False;S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';S.render.filepath=os.path.abspath(sys.argv[3]);bpy.ops.render.render(write_still=True)
