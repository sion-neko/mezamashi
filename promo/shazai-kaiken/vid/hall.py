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
def setup(samples,pct=100):
    S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=5;c.diffuse_bounces=3;c.glossy_bounces=3;c.volume_bounces=0;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.volume_step_rate=2
    S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=pct;S.render.use_persistent_data=True
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.render.image_settings.file_format='PNG'
    S.view_layers[0].use_pass_mist=True;S.world.mist_settings.start=3;S.world.mist_settings.depth=26;S.world.mist_settings.falloff='LINEAR'
def look(cam,p,t,lens,roll=0):
    cam.location=p;q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y');cam.rotation_euler=q.to_euler();cam.rotation_euler.rotate_axis('Z',roll);cam.data.lens=lens
