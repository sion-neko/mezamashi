from k import *
import numpy as np,k as K,os
from skimage.measure import marching_cubes
DIRP='/tmp/claude-0/s/876616603735/scratchpad/k/'
def cap(P,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def handmesh(bend,name):
    p=DIRP+f'hand_{name}.npz'
    if os.path.exists(p):q=np.load(p);return q['v'],q['f']
    s=.0055;xs=np.arange(-.27,.2,s);ys=np.arange(-.12,.52,s);zs=np.arange(-.3,.13,s);G=np.stack(np.meshgrid(xs,ys,zs,indexing='ij'),-1)
    kn=[(-.084,.205,.012),(-.028,.225,.02),(.028,.218,.016),(.08,.192,.004)];L=[.185,.208,.192,.15];R=[.031,.032,.031,.027]
    palm=cap(G,(0,-.12,0),(0,.02,0),.052,.055)
    for i,q in enumerate(kn):palm=smin(palm,cap(G,((i-1.5)*.026,.02,0),q,.046,.037),.035)
    fing=None
    for i,q in enumerate(kn):
        a=np.array(q);an=0;d=None;fan=(i-1.5)*.07
        for j,fr in enumerate((.45,.31,.24)):
            an+=bend[j];st=L[i]*fr;b=a+st*np.array([math.sin(fan)*math.cos(an),math.cos(fan)*math.cos(an),-math.sin(an)]);r0=R[i]*(1-.09*j);c=cap(G,a,b,r0,r0*.91);d=c if d is None else smin(d,c,.006);a=b
        palm=smin(palm,d,.02) if fing is None else palm;fing=d if fing is None else np.minimum(fing,d)
        allf=fing
    d=smin(palm,allf,.016)
    t=smin(cap(G,(-.055,.03,-.012),(-.135,.115,-.035),.043,.034),smin(cap(G,(-.135,.115,-.035),(-.165,.185,-.06),.033,.028),cap(G,(-.165,.185,-.06),(-.165,.235,-.085),.028,.023),.008),.012)
    d=smin(d,t,.03);v,f,_,_=marching_cubes(d,0,spacing=(s,)*3);v+=np.array([xs[0],ys[0],zs[0]]);np.savez(p,v=v,f=f);return v,f
def mesh(name,v,f,ms):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in q) for q in f]);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for m in ms:me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));return o
rngn=np.random.default_rng(5);WV=[(rngn.uniform(1.5,7),rngn.uniform(0,6.28),rngn.uniform(0,6.28)) for _ in range(16)]
NX,NY=230,300;GX,GY=np.meshgrid(np.linspace(-1.9,1.9,NX),np.linspace(-.60,-3.9,NY))
def duvet(br=0,sit=0,wig=0):
    x=GX+wig*.03*np.sin(GY*3);y=GY
    body=.40*np.exp(-(np.abs(x-.05)/.50)**2.6)*np.clip(1-((-y-2.0)/2.2)**4,0,1)*(1+.10*np.sin(y*2.1+.6))
    knee=.10*np.exp(-((x-.16)/.22)**2-((y+2.5)/.4)**2)
    z=-.62+body*(1+.045*br)+knee
    w=0
    for i,(f,a,p) in enumerate(WV):s=x*math.cos(a)*f+y*math.sin(a)*f+p+.7*np.sin(x*2.1+p)+.6*np.sin(y*1.7+a);w=w+(1-np.abs(np.sin(s)))**3*(.030/(1+.10*f))
    z=z+w*.62
    edge=np.clip((-.60-y)/.12,0,1);z=z-.10*(1-np.sqrt(1-(1-edge)**2+1e-9))
    z=np.where(np.abs(x)>1.25,z-((np.abs(x)-1.25)**1.5)*1.6,z)
    yy=y.copy();xx=GX.copy()
    if sit>0:
        cx,cy=.05,-1.15;r=np.sqrt(((x-cx)/.44)**2+((y-cy)/.42)**2);th=np.arctan2(y-cy,x-cx);rh=np.sqrt(((x-cx)/.215)**2+((y-cy)/.23)**2);rs=(np.abs((x-cx)/.47)**3+np.abs((y-cy)/.36)**3)**(1/3);prof=.56*(np.clip(1-rs**3,0,1)**.42*.86+.14*np.exp(-(rs/1.15)**4))+.35*(np.clip(1-rh**2.6,0,1)**.5*.88+.12*np.exp(-(rh/1.3)**2));fold=.02*np.sin(th*7+1)*np.clip(r-.3,0,.6)
        z=z+sit*(1.06*prof+fold*prof*2)
        pull=np.exp(-(r/1.9)**2)*.18*sit;xx=xx+(cx-xx)*pull*np.clip(r-1,0,1)
    return np.stack([xx,yy,z],-1).reshape(-1,3)
def bset(ts,xs=None,W=1080,H=1080,night=False):
    h.reset();S=bpy.context.scene;h.S=S;K.S=S;h.W,h.H=W,H;D={'c':{},'S':S}
    chrome=mat('chrome',(.82,.82,.84),.16,1);dark=mat('dark',(.05,.05,.055),.35,.6);wood=mat('wood',(.34,.19,.10),.45,noise=.25,bump=.08,scale=6)
    wood.node_tree.nodes['Noise Texture'].inputs['Scale'].default_value=3
    box('wall',(0,.42,.6),(7,.1,5),mat('wall',(.74,.68,.60),.9,noise=.03,bump=.12,scale=9))
    box('shelf',(0,.05,-.03),(2.75,.62,.06),wood,.012);box('head',(0,-.20,-.60),(2.75,.09,1.15),wood,.015)
    box('matt',(0,-2.3,-.85),(2.9,3.6,.42),mat('sheet',(.80,.80,.78),.9),.08)
    # pillow
    bpy.ops.mesh.primitive_cube_add(size=1,location=(.02,-.56,-.52));p=bpy.context.object;p.scale=(1.25,.52,.26);bpy.ops.object.transform_apply(location=False,scale=True);m=p.modifiers.new('s','SUBSURF');m.levels=m.render_levels=4;p.data.materials.append(mat('pil',(.86,.85,.82),.95,bump=.25,scale=5));[setattr(q,'use_smooth',True) for q in p.data.polygons];p.rotation_euler=(.35,0,.03)
    n=len(ts);xs=xs or [(i-(n-1)/2)*.365 for i in range(n)]
    pal=K.COL+[(.55,.30,.12),(.2,.4,.45),(.5,.2,.25),(.3,.3,.32),(.2,.3,.15),(.6,.55,.45),(.15,.15,.3)]
    for i,(t,x) in enumerate(zip(ts,xs)):D['c'][t]=clock(t,x,pal[K.T.index(t) if t in K.T else (6+i)%len(pal)],chrome,dark)
    v=duvet();f=[(j*NX+i,(j+1)*NX+i,(j+1)*NX+i+1,j*NX+i+1) for j in range(NY-1) for i in range(NX-1)]
    dm=mat('duv',(.30,.42,.60),.92,bump=.15,scale=60);D['duv']=mesh('duvet',v,f,[dm]);D['duv'].modifiers.new('t','SOLIDIFY').thickness=.05
    # hand + sleeve
    sk=mat('skin',(.80,.50,.36),.48,bump=.05,scale=70);b=sk.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.18;b.inputs['Subsurface Radius'].default_value=(.06,.025,.012)
    hv,hf=handmesh((.12,.28,.22),'flat');D['hand']=mesh('hand',hv,hf,[sk]);hv2,hf2=handmesh((.45,.62,.45),'grip');D['grip']=mesh('grip',hv2,hf2,[sk])
    A,Bn=40,60;sf=[(j*A+i,j*A+(i+1)%A,(j+1)*A+(i+1)%A,(j+1)*A+i) for j in range(Bn-1) for i in range(A)];s1=mat('sl1',(.80,.80,.76),.9,bump=.1,scale=60);s2=mat('sl2',(.16,.24,.42),.9,bump=.1,scale=60)
    D['slv']=mesh('slv',np.zeros((A*Bn,3)),sf,[s1,s2]);D['slv'].data.polygons.foreach_set('material_index',[1 if i%5==0 else 0 for j in range(Bn-1) for i in range(A)]);D['slv'].modifiers.new('t','SOLIDIFY').thickness=.012
    def area(loc,to,e,sz,c=(1,1,1)):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return l
    D['key']=area((-3.2,-1.3,1.7),(.2,-.3,0),90,1.0);D['fill']=area((2.5,-3.2,2.6),(0,-.6,-.1),16,2.2,(.75,.85,1))
    su=bpy.data.lights.new('sun','SUN');so=bpy.data.objects.new('sun',su);bpy.context.collection.objects.link(so);so.rotation_euler=(Vector((.75,.62,-.62))).to_track_quat('-Z','Y').to_euler();su.angle=.02;D['sun']=su
    for zz in(0,):# window frame gobo
        for (gx,gz,gw,gh) in((0,0,.05,1.5),(0,0,1.3,.05),(-.95,0,.6,4),(.95,0,.6,4),(0,1.25,2.6,1),(0,-1.35,2.6,1.2)):
            o=box('gobo',(-3.4,-2.35+gx,2.35+gz),(.03,gw,gh),dark);o.visible_camera=False;o.visible_glossy=False;o.visible_diffuse=False
    l=bpy.data.lights.new('lamp','POINT');l.shadow_soft_size=.12;l.color=(1,.66,.34);o=bpy.data.objects.new('lamp',l);bpy.context.collection.objects.link(o);o.location=(1.55,-.35,.95);D['lamp']=l
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;D['world']=w.node_tree.nodes['Background']
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);S.camera=co;c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.dof.use_dof=True;c.dof.aperture_fstop=5.6;D['cam']=co
    light(D,.2);arm(D,None);return D
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def light(D,d,lamp=0): # d: -1 night, 0 dawn, 1 full morning
    q=max(0,d);nt=max(0,-d)
    D['key'].energy=(26+66*q)*(1-nt)+5*nt;D['key'].color=mix(mix((.62,.74,1),(1,.93,.82),q),(.35,.5,1),nt);D['fill'].energy=(7+16*q)*(1-nt)+4.5*nt
    D['sun'].energy=(4.6*max(0,q-.35)/.65)*(1-nt);D['sun'].color=(1,.80,.52)
    D['world'].inputs[0].default_value=(*mix(mix((.35,.45,.7),(.8,.82,.85),q),(.08,.12,.3),nt),1);D['world'].inputs[1].default_value=(.22+.33*q)*(1-nt)+.10*nt;D['lamp'].energy=lamp*30
def setduvet(D,**k):
    v=duvet(**k);D['duv'].data.vertices.foreach_set('co',v.ravel());D['duv'].data.update()
def arm(D,w,pitch=-.0,yaw=None,grip=False,roll=0,sx=None):
    """w wrist position or None to hide; hand points from elbow direction"""
    vis=w is not None
    for k in('hand','grip','slv'):D[k].hide_render=True
    if not vis:return
    w=np.array(w,float);ox=.42*w[0];q=abs(ox);q=q if q<.12 else .12+.12*math.tanh((q-.12)/.12);s=np.array([.05+math.copysign(q,ox) if sx is None else sx,-.98,-.42-.5*max(0,q-.12)]);L1,L2=.86,.84;d=w-s;L=np.linalg.norm(d);L1=L2=.56*L;Lc=L;a=(L1*L1-L2*L2+Lc*Lc)/(2*Lc);hh=math.sqrt(max(0,L1*L1-a*a));u=d/L
    pole=np.array([.95,-.35,-.15]);pole=pole-u*(pole@u);pole/=np.linalg.norm(pole);e=s+u*(a*L/Lc)+pole*hh
    if yaw is None:yaw=-math.atan2(w[0]-e[0],max(.25,w[1]-e[1]))*.8
    O=D['grip' if grip else 'hand'];O.hide_render=False;D['slv'].hide_render=False;O.location=tuple(w);O.scale=(1.12,1.12,1.12);O.rotation_euler=(pitch,roll,yaw)
    from mathutils import Euler
    hd=np.array(Euler((pitch,roll,yaw)).to_matrix()@Vector((0,1,0)));cu=w-hd*.02
    A,Bn=40,60;t=np.linspace(0,1,Bn);P=(1-t)[:,None]**3*s+3*((1-t)**2*t)[:,None]*(s+(e-s)*1.0)+3*((1-t)*t*t)[:,None]*(e+(cu-e)*.35)+(t**3)[:,None]*cu
    Tn=np.gradient(P,axis=0);Tn/=np.linalg.norm(Tn,axis=1)[:,None];up=np.array([0,0,1.]);X=np.cross(Tn,up);X/=np.linalg.norm(X,axis=1)[:,None]+1e-9;Y=np.cross(X,Tn);an=np.linspace(0,2*np.pi,A,endpoint=False)
    r=(.118-.040*t)[:,None]*(1+.045*np.sin(t*46)[:,None]*np.cos(an-.6)[None]+.03*np.sin(t*27+1)[:,None]*np.sin(2*an)[None]);r[-3:]*=1.05
    V=P[:,None]+r[...,None]*(np.cos(an)[None,:,None]*X[:,None]+np.sin(an)[None,:,None]*Y[:,None]);D['slv'].data.vertices.foreach_set('co',V.ravel());D['slv'].data.update()
def shot(D,p,t,lens):aim(D,p,t,lens,foc=abs(p[1])-.05)
CX=[(i-2.5)*.365 for i in range(6)]
TOPZ=.485

from mathutils import Euler
def reach(D,p,yaw,pitch,grip=False):
    hd=np.array(Euler((pitch,0,yaw)).to_matrix()@Vector((0,1,0)));arm(D,np.array(p)-hd*(.30 if not grip else .27),pitch=pitch,yaw=yaw,grip=grip)
