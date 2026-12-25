import bpy,math,sys,random,os
from mathutils import Vector
W,H,FPS=720,1280,24
S=bpy.context.scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,rough=.5,metal=0,emit=0,noise=0,bump=0,scale=4):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
    b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    if noise or bump:
        c=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=9;t.inputs['Roughness'].default_value=.65
        l.new(c.outputs['Object'],t.inputs['Vector'])
        if noise:
            r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72
            r.color_ramp.elements[0].color=(*[x*(1-noise) for x in col],1);r.color_ramp.elements[1].color=(*[min(1,x*(1+noise)) for x in col],1)
            l.new(t.outputs['Fac'],r.inputs['Fac']);l.new(r.outputs['Color'],b.inputs['Base Color'])
            q=n.new('ShaderNodeMapRange');q.inputs['To Min'].default_value=max(.05,rough-.18);q.inputs['To Max'].default_value=min(1,rough+.18);l.new(t.outputs['Fac'],q.inputs['Value']);l.new(q.outputs['Result'],b.inputs['Roughness'])
        if bump:
            u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.03;l.new(t.outputs['Fac'],u.inputs['Height']);l.new(u.outputs['Normal'],b.inputs['Normal'])
    return m
def box(name,loc,dim,m,bev=.0,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
    if parent:o.parent=parent;o.matrix_parent_inverse=parent.matrix_world.inverted()
    return o
def text(s,loc,rot,size,m,parent=None):
    c=bpy.data.curves.new(s,'FONT');c.body=s;c.font=FONT;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.006
    o=bpy.data.objects.new('t'+s,c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;c.materials.append(m)
    if parent:
        bpy.context.view_layer.update();o.parent=parent;o.matrix_parent_inverse=parent.matrix_world.inverted()
    return o
ROOM=5.2
HW,HH,GAP,N=1.45,4.3,2.7,8       # half width, height, pair spacing, pairs
def py(i): return -2.3-GAP*i
def build(vol=0):
    global S,FONT
    reset();S=bpy.context.scene;FONT=bpy.data.fonts.load(os.path.abspath('num.ttf'))
    wall=mat('wall',(.17,.19,.21),.75,noise=.45,bump=.35,scale=2.2)
    floor=mat('floor',(.055,.06,.068),.24,noise=.5,bump=.1,scale=1.6)
    steel=mat('steel',(.15,.17,.19),.42,.8,noise=.35,bump=.08,scale=5)
    dark=mat('dark',(.03,.033,.038),.5,.5)
    edge=mat('edge',(.09,.1,.11),.4,.85)
    L=py(N-1)-14
    box('floor',(0,L/2,-.1),(2*HW+2,-L+2,.2),floor);box('ceil',(0,L/2,HH+.1),(2*HW+2,-L+2,.2),wall)
    # walls with doorways
    dw,dh=1.25,2.65
    for s in(-1,1):
        x=s*(HW+.15);prev=0.3
        for i in range(N):
            a=py(i)+dw/2;b=py(i)-dw/2
            box('w',(x,(prev+a)/2,HH/2),(.3,prev-a,HH),wall);box('w',(x,py(i),(HH+dh)/2),(.3,dw,HH-dh),wall);prev=b
        box('w',(x,(prev+L)/2,HH/2),(.3,prev-L,HH),wall)
        box('skirt',(s*(HW-.01),L/2,.0),(.03,-L,.2),dark)
        for k,z in enumerate((HH-.25,HH-.5)):
            bpy.ops.mesh.primitive_cylinder_add(radius=.07-.02*k,depth=-L,location=(s*(HW-.14-.02*k),L/2,z),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(edge)
        # pillars between doors
        for i in range(N+1):box('pil',(s*(HW-.05),py(i)+GAP/2,HH/2),(.12,.22,HH),wall,.015)
    for i in range(N+1):box('beam',(0,py(i)+GAP/2,HH-.1),(2*HW,.22,.22),wall,.015)
    # end wall and the 7:00 door
    ew=1.5;eh=3.0
    box('e',(-(ew/2+HW)/2-.2,.15,HH/2),(HW-ew/2+.4,.3,HH),wall);box('e',((ew/2+HW)/2+.2,.15,HH/2),(HW-ew/2+.4,.3,HH),wall);box('e',(0,.15,(HH+eh)/2),(ew,.3,HH-eh),wall)
    for x in(-1,1):box('fr',(x*(ew/2+.06),-.03,eh/2),(.12,.12,eh+.12),edge,.015)
    box('fr',(0,-.03,eh+.06),(ew+.24,.12,.12),edge,.015)
    D={'doors':[]}
    lamp=bpy.data.objects.new('h',None);bpy.context.collection.objects.link(lamp);lamp.location=(-ew/2,.05,0);bpy.context.view_layer.update()
    box('final',(0,.05,eh/2),(ew-.01,.09,eh-.01),steel,.012,lamp)
    for z in(.75,2.15):box('pan',(0,-.005,z),(ew-.4,.03,1.05),steel,.02,lamp)
    box('hd',(ew/2-.16,-.07,1.42),(.045,.06,.34),mat('brass',(.75,.5,.2),.25,1),.015,lamp)
    D['final']=lamp
    # signs
    k=0
    for i in range(N):
        for s in(-1,1):
            mm=5*(k+1);t='%d:%02d'%(7+mm//60,mm%60);k+=1
            y=py(i)
            em=mat('room%d'%k,(1,.5,.16),emit=ROOM)
            r=box('room',(s*(HW+1.15),y,dh/2),(.02,2.6,dh+1.4),em)
            gn=em.node_tree.nodes;gl=em.node_tree.links;gc=gn.new('ShaderNodeTexCoord');gm=gn.new('ShaderNodeVectorMath');gm.operation='MULTIPLY';gm.inputs[1].default_value=(0,.62,.42);gv=gn.new('ShaderNodeVectorMath');gv.operation='LENGTH';gr=gn.new('ShaderNodeValToRGB')
            ge=gr.color_ramp.elements;ge[0].color=(1,.62,.26,1);ge[1].color=(.42,.13,.025,1);ge[0].position=.08;ge[1].position=.8
            gl.new(gc.outputs['Object'],gm.inputs[0]);gl.new(gm.outputs[0],gv.inputs[0]);gl.new(gv.outputs['Value'],gr.inputs['Fac']);gl.new(gr.outputs['Color'],gn['Principled BSDF'].inputs['Emission Color'])
            wl=mat('in%d'%k,(.35,.2,.1),.8)
            for dy in(-1,1):box('in',(s*(HW+.75),y+dy*(dw/2+.05),dh/2),(.9,.06,dh+.1),wl)
            box('in',(s*(HW+.75),y,dh+.04),(.9,dw+.1,.06),wl)
            jb=mat('jamb',(.3,.2,.12),.7)
            for dy in(-1,1):box('fr',(s*(HW-.015),y+dy*(dw/2+.05),dh/2),(.09,.1,dh+.1),edge,.012)
            box('rail',(s*(HW-.09),y-.45,dh+.08),(.1,dw*2+.35,.12),edge,.012)
            root=bpy.data.objects.new('d',None);bpy.context.collection.objects.link(root);root.location=(s*(HW-.09),y-dw-.06,0);bpy.context.view_layer.update()
            box('door',(s*(HW-.09),y-dw-.06,dh/2),(.09,dw+.1,dh),steel,.012,root)
            for z in(.5,1.33,2.15):box('rib',(s*(HW-.15),y-dw-.06,z),(.04,dw-.1,.1),edge,.012,root)
            sm=mat('sign%d'%k,(1,.6,.22),emit=5)
            sy=y+dw/2+.12
            box('sb',(s*(HW-.42),sy,dh+.62),(.74,.1,.42),dark,.02)
            text(t,(s*(HW-.42),sy-.056,dh+.615),(math.pi/2,0,0),.36,sm)
            D['doors'].append(dict(root=root,open=root.location.y,shut=y,room=em,sign=sm,s=s,y=y,t=t))
    fm=mat('final_sign',(1,.86,.62),emit=8)
    box('sb',(0,-.06,eh+.55),(1.25,.12,.62),dark,.025);text('7:00',(0,-.125,eh+.545),(math.pi/2,0,0),.56,fm);D['fsign']=fm
    # sunrise behind final door
    sun=mat('sun',(1,.5,.2),emit=0);box('sky',(0,6,2.5),(12,.05,12),sun);D['sun']=sun
    nn=sun.node_tree.nodes;tc=nn.new('ShaderNodeTexCoord');sp=nn.new('ShaderNodeSeparateXYZ');cr=nn.new('ShaderNodeValToRGB');mr=nn.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=-2.5;mr.inputs['From Max'].default_value=2.5
    e=cr.color_ramp.elements;e[0].color=(1,.5,.12,1);e[1].color=(.75,.16,.09,1);x=e.new(.45);x.color=(1,.3,.045,1)
    k=sun.node_tree.links;k.new(tc.outputs['Object'],sp.inputs[0]);k.new(sp.outputs['Z'],mr.inputs['Value']);k.new(mr.outputs['Result'],cr.inputs['Fac']);k.new(cr.outputs['Color'],nn['Principled BSDF'].inputs['Emission Color'])
    sl=bpy.data.lights.new('sl','AREA');sl.size=1.3;sl.size_y=2.8;sl.shape='RECTANGLE';sl.color=(1,.4,.12);so=bpy.data.objects.new('sl',sl);bpy.context.collection.objects.link(so);so.location=(0,1.2,1.7);so.rotation_euler=(-math.pi/2,0,0);sl.energy=0;D['sl']=sl
    fl=bpy.data.lights.new('fl','SPOT');fl.energy=60;fl.color=(1,.85,.62);fl.spot_size=1.15;fl.spot_blend=.8;fl.shadow_soft_size=.15;fo=bpy.data.objects.new('fl',fl);bpy.context.collection.objects.link(fo);fo.location=(0,-1.25,HH-.3);fo.rotation_euler=(math.radians(22),0,0);D['fl']=fl
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.03,.06,.14,1)
    if vol:
        vm=bpy.data.materials.new('vol');vm.use_nodes=True;n=vm.node_tree.nodes;n.clear();o=n.new('ShaderNodeOutputMaterial');v=n.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=vol;v.inputs['Anisotropy'].default_value=.35;vm.node_tree.links.new(v.outputs[0],o.inputs['Volume'])
        b=box('fog',(0,L/2,HH/2),(2*HW+1.2,-L+1,HH+.1),vm);b.display_type='WIRE'
    D['cool']=[]
    for i in range(N+1):
        q=bpy.data.lights.new('cool','AREA');q.shape='RECTANGLE';q.size=.5;q.size_y=1.1;q.color=(.22,.42,1);q.energy=16
        o=bpy.data.objects.new('cool',q);bpy.context.collection.objects.link(o);o.location=(0,py(i),HH-.24);D['cool'].append(q)
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);S.camera=co;c.sensor_fit='VERTICAL';c.sensor_height=36;D['cam']=co
    return D
def setup(samples,pct=100):
    S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5;c.diffuse_bounces=3;c.glossy_bounces=3;c.volume_bounces=0;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.volume_step_rate=2
    S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=pct;S.render.use_persistent_data=True
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.render.image_settings.file_format='PNG'
    S.view_layers[0].use_pass_mist=True;S.world.mist_settings.start=3;S.world.mist_settings.depth=26;S.world.mist_settings.falloff='LINEAR'
def look(cam,p,t,lens,roll=0):
    cam.location=p;q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y');cam.rotation_euler=q.to_euler();cam.rotation_euler.rotate_axis('Z',roll);cam.data.lens=lens
def em(m,v):m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
def door(d,k,sign=None):
    d['root'].location.y=d['open']+(d['shut']-d['open'])*k;em(d['room'],ROOM if k<.999 else 0);em(d['sign'],(5*(1-k)) if sign is None else sign)
