import sys
from k import *
import os
PART,PARTS,OUT,PCT,SM=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);FR=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else range(0,62,2)
h.reset();S=bpy.context.scene;h.S=S;h.W=h.H=1080;S.world=S.world or bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.80,1,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.75
random.seed(4);g1=mat('g1',(.30,.62,.16),.95,noise=.18,bump=.5,scale=16);g2=mat('g2',(.42,.72,.24),.95,noise=.15,bump=.4,scale=14);sky=mat('sky',(.36,.68,.95),.95);wh=mat('wh',(.95,.95,.95),.95,bump=.35,scale=9);wood=mat('wood',(.42,.23,.10),.6,noise=.25,scale=6);br=mat('brass',(.78,.52,.16),.28,1);mat('dark',(.03,.03,.03),.5);sun=mat('sun',(1,.70,.12),.7)
box('sky',(0,3.2,1),(14,.1,9),sky)
U=lambda m,l,s:prim('uv_sphere',m,None,l,(0,0,0),s,segments=96,ring_count=48,radius=1)
U(g2,(-1.7,1.9,-1.05),(2.3,1,1.55));U(g2,(1.9,2.1,-1.15),(2.4,1,1.75));U(g1,(0,.35,-2.02),(4.2,1.9,2.05))
def ground(x,y):
    q=1-(x/4.2)**2-((y-.35)/1.9)**2;return -2.02+2.05*math.sqrt(max(0,q))
sw=[]   # things that hang or stand and swing when hit
def piv(l,k,ph):
    e=bpy.data.objects.new('pv',None);bpy.context.collection.objects.link(e);e.location=l;sw.append((e,k,ph));return e
st=mat('str',(.85,.85,.85),.8)
for x,z,s in((-1.25,1.42,1),(1.28,1.62,.85),(.25,1.88,.6)):
    p=piv((x,1.5,3.4),.05,x)
    for i in range(7):prim('uv_sphere',wh,p,((i-3)*.13*s,random.uniform(-.05,.05),z-3.4+random.uniform(-.03,.09)*s+(.09*s if 1<i<5 else 0)),(0,0,0),(1,1,.9),segments=32,ring_count=16,radius=(.13+.07*math.sin((i+.5)/7*math.pi))*s)
    for q in(-.2,.2):prim('cylinder',st,p,(q*s,0,(z-3.4)/2+.05),vertices=8,radius=.004,depth=3.4-z)
p=piv((-.45,1.75,3.4),.04,2);prim('cylinder',sun,p,(0,0,1.86-3.4),(math.pi/2,0,0),vertices=64,radius=.2,depth=.06);prim('cylinder',st,p,(0,0,-.65),vertices=8,radius=.004,depth=1.3)
fc=[mat('f%d'%i,c,.8) for i,c in enumerate(((.95,.30,.38),(1,.82,.2),(.95,.95,.97),(.70,.45,.90)))];yl=mat('yl',(1,.72,.1),.8);stm=mat('stm',(.16,.42,.10),.8)
for i in range(64):
    x=random.uniform(-1.75,1.75);y=random.uniform(-1.05,.75)
    if abs(x)<.62 and y<.2 and y>-.55 or x>.30 and -1.02<y<-.42:continue
    H=random.uniform(.10,.19);p=piv((x,y,ground(x,y)-.02),.45,i);prim('cylinder',stm,p,(0,0,H/2),vertices=8,radius=.007,depth=H);c=fc[i%4]
    e=bpy.data.objects.new('hd',None);bpy.context.collection.objects.link(e);e.parent=p;e.location=(0,0,H);e.rotation_euler=(.9,random.uniform(-.3,.3),0)
    for q in range(5):prim('uv_sphere',c,e,(.034*math.cos(q*1.2566),.034*math.sin(q*1.2566),0),(0,0,0),(1,1,.45),segments=16,ring_count=8,radius=.026)
    prim('uv_sphere',yl,e,(0,0,.008),segments=16,ring_count=8,radius=.018)
lf=mat('lf',(.16,.46,.15),.9,noise=.2,bump=.5,scale=10)
for x,y,s in((-1.55,.9,1),(1.5,1.0,1.15),(1.95,.7,.8),(-2.0,.6,.8)):
    p=piv((x,y,ground(x,y)-.05),.10,x*3);prim('cylinder',wood,p,(0,0,.12*s),vertices=12,radius=.035*s,depth=.3*s)
    for q,(a,b) in enumerate(((.24,.42),(.19,.62),(.12,.79))):prim('uv_sphere',lf,p,(0,0,b*s),(0,0,0),(1,1,.85),segments=32,ring_count=16,radius=a*s*1.1)
G=ground(0,-.25);sg=bpy.data.objects.new('sign',None);bpy.context.collection.objects.link(sg);sg.location=(0,-.25,G-.05)
for x in(-.38,.38):box('post',(x,.03,.36),(.06,.06,.86),wood,.01,None).parent=sg
b=box('bd',(0,0,.62),(1.42,.05,.73),wood,.02);b.parent=sg;q=quad('txt',1.38,.69,imat('txt',os.path.abspath('tex/sign.png'),.7),sg,(0,-.031,.62))
gr=bpy.data.objects.new('ge',None);bpy.context.collection.objects.link(gr);gear(br,(0,0,-.02),(0,0,0),.15,14,.04).parent=gr
def area(l,t,sz,e,c):
    d=bpy.data.lights.new('a','AREA');d.size=sz;d.energy=e;d.color=c;o=bpy.data.objects.new('a',d);bpy.context.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
area((-2.6,-3.2,4.2),(0,0,0),1.6,230,(1,.93,.82));area((3,-3,2),(0,0,.3),4,60,(.85,.92,1))
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(cam);S.camera=cam;h.setup(SM,PCT);S.render.threads_mode='FIXED';S.render.threads=2
for e,k,ph in sw[:4]:
    for o in e.children_recursive:o.visible_shadow=False
HIT=[4,15,24,31,39];TILT=[.045,-.05,.10,.055,.24]
os.makedirs(OUT,exist_ok=True)
for f in list(FR)[PART::PARTS]:
    pth=os.path.abspath(f'{OUT}/k{f:02d}.png')
    if os.path.exists(pth):continue
    A=sum((.7+.12*i)*math.exp(-(f-t)/4.5)*math.cos((f-t)*1.9) for i,t in enumerate(HIT) if f>=t);E=sum(math.exp(-(f-t)/5) for t in HIT if f>=t)
    for e,k,ph in sw:e.rotation_euler=(0,k*(E*math.sin(f*1.1+ph)*.9+.10*math.sin(f*.15+ph)),0)
    til=0
    for i,t in enumerate(HIT):
        if f>=t:til=TILT[i]+(TILT[i]-(TILT[i-1] if i else 0))*-1*math.exp(-(f-t)/2.5)*math.cos((f-t)*1.2)
    sg.rotation_euler=(-.05*A*.5,til,0);sg.location.z=G-.05+max(0,.05*A)
    u=max(0,min(1,(f-16)/20));e=1-(1-u)**1.7;gx=1.55-.85*e;w=max(0,min(1,(f-39)/7));w=w*w;fl=(w-.10*math.exp(-(f-46)/3)*abs(math.sin((f-46)*.9)) if f>46 else w)
    gz=ground(gx,-.72);gr.location=(gx,-.72-.10*fl,gz+.15*(1-fl)+.035+.05*E*(f<39));gr.rotation_euler=((math.pi/2-.12)*(1-fl)+.16*fl,0,0);gr.rotation_euler.rotate_axis('Z',(1.55-gx)/.15)
    for o in gr.children:o.hide_render=f<16
    h.look(cam,(.05*A*.6,-4.3,.95+.05*A),(.03*A,0,.60+.035*A),54,.012*A);S.render.filepath=pth;bpy.ops.render.render(write_still=True);print('F',f,flush=True)
