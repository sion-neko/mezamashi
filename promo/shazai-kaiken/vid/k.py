import bpy,math,sys,random
import hall as h
from hall import mat,box,look,S
from mathutils import Vector
from PIL import Image,ImageDraw,ImageFont
T=['7:40','7:50','8:00','8:03','8:05','8:10'];COL=[(.55,.12,.10),(.10,.26,.42),(.72,.50,.12),(.12,.34,.24),(.42,.36,.33),(.30,.14,.32)]
FT='num.ttf'
def face(t):
    n=1024;im=Image.new('RGB',(n,n),(244,239,226));d=ImageDraw.Draw(im);c=n/2;f=ImageFont.truetype(FT,120)
    for i in range(60):
        a=math.radians(i*6);r0=450 if i%5 else 430;d.line([(c+math.sin(a)*r0,c-math.cos(a)*r0),(c+math.sin(a)*478,c-math.cos(a)*478)],fill=(30,28,30),width=5 if i%5 else 13)
    for i in range(1,13):
        a=math.radians(i*30);d.text((c+math.sin(a)*352,c-math.cos(a)*352),str(i),font=f,fill=(28,26,30),anchor='mm')
    H,M=map(int,t.split(':'))
    for a,l,w in((H*30+M/2,225,36),(M*6,345,24)):
        a=math.radians(a);d.line([(c-math.sin(a)*50,c+math.cos(a)*50),(c+math.sin(a)*l,c-math.cos(a)*l)],fill=(20,18,22),width=w);d.ellipse([c+math.sin(a)*l-w/2,c-math.cos(a)*l-w/2,c+math.sin(a)*l+w/2,c-math.cos(a)*l+w/2],fill=(20,18,22))
    d.ellipse([c-34,c-34,c+34,c+34],fill=(20,18,22));p=f'./tex/f_{t.replace(":","")}.png';im.save(p);return p
def card(t):
    im=Image.new('RGB',(800,340),(250,250,248));ImageDraw.Draw(im).text((400,165),t,font=ImageFont.truetype(FT,250),fill=(20,20,24),anchor='mm');p=f'./tex/c_{t.replace(":","")}.png';im.save(p);return p
def imat(name,p,rough=.5):
    m=mat(name,(1,1,1),rough);n=m.node_tree;t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);n.links.new(t.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color']);return m
def quad(name,w,hh,m,parent,loc,rot=(0,0,0),disc=False):
    me=bpy.data.meshes.new(name)
    if disc:v=[(math.cos(i/64*2*math.pi)*w/2,0,math.sin(i/64*2*math.pi)*w/2) for i in range(64)];fs=[tuple(range(64))]
    else:v=[(-w/2,0,-hh/2),(w/2,0,-hh/2),(w/2,0,hh/2),(-w/2,0,hh/2)];fs=[(0,1,2,3)]
    me.from_pydata(v,[],fs);uv=me.uv_layers.new();[setattr(uv.data[l.index],'uv',(v[l.vertex_index][0]/w+.5,v[l.vertex_index][2]/hh+.5)) for l in me.loops]
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(m);o.parent=parent;o.location=loc;o.rotation_euler=rot;return o
def prim(op,m,parent,loc,rot=(0,0,0),scale=(1,1,1),smooth=True,**k):
    getattr(bpy.ops.mesh,'primitive_'+op+'_add')(**k);o=bpy.context.object;o.data.materials.append(m);o.parent=parent;o.location=loc;o.rotation_euler=rot;o.scale=scale
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    return o
def clock(t,x,col,chrome,dark):
    r=bpy.data.objects.new('clk'+t,None);bpy.context.collection.objects.link(r);r.location=(x,0,0);b=mat('b'+t,col,.28);z=.205
    P=math.pi/2
    c=prim('cylinder',b,r,(0,0,z),(P,0,0),vertices=96,radius=.155,depth=.11);c.modifiers.new('b','BEVEL').width=.02;c.modifiers['b'].segments=4;
    prim('torus',chrome,r,(0,-.056,z),(P,0,0),major_radius=.143,minor_radius=.0105,major_segments=96,minor_segments=16)
    quad('face',.278,.278,imat('f'+t,face(t),.35),r,(0,-.0575,z),disc=True)
    for s in(-1,1):
        a=s*.52;bx=math.sin(a)*.185;bz=z+math.cos(a)*.185
        e=prim('uv_sphere',chrome,r,(bx,0,bz),(0,a,0),(1,1,.72),segments=48,ring_count=24,radius=.066)
        me=e.data;import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.002],context='VERTS');bm.to_mesh(me);bm.free();e.modifiers.new('s','SOLIDIFY').thickness=.006
        prim('cylinder',dark,r,(math.sin(a)*.165,0,z+math.cos(a)*.165),(0,a,0),vertices=16,radius=.007,depth=.06)
        prim('uv_sphere',chrome,r,(math.sin(a)*.236,0,z+math.cos(a)*.236),segments=24,ring_count=12,radius=.0095)
        prim('cone',dark,r,(s*.095,0,.036),(0,s*-.42+math.pi,0),vertices=32,radius1=.019,radius2=.011,depth=.1)
    hm=bpy.data.objects.new('ham'+t,None);bpy.context.collection.objects.link(hm);hm.parent=r;hm.location=(0,0,z+.15)
    prim('cylinder',dark,hm,(0,0,.035),vertices=12,radius=.0045,depth=.07);prim('cylinder',chrome,hm,(0,0,.072),(0,P,0),vertices=24,radius=.013,depth=.036)
    return r,hm
def cloth(name,w,hh,y,z,m,amp,fr,seed=1):
    random.seed(seed);n=900;v=[];f=[];ph=[random.random()*6 for _ in range(4)]
    for i in range(n+1):
        x=-w/2+w*i/n;o=amp*(math.sin(x*fr+ph[0]+.8*math.sin(x*2.3+ph[1]))+.4*math.sin(x*fr*1.9+ph[2]))
        for j in(0,1):v.append((x,y+o*(1 if j==0 else .55),z+(0 if j==0 else hh)))
        if i<n:f.append((2*i,2*i+2,2*i+3,2*i+1))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
def build(ts=T,W=1080,H=1080):
    h.reset();global S;S=bpy.context.scene;h.S=S;h.W,h.H=W,H
    D={'c':{}};chrome=mat('chrome',(.82,.82,.84),.16,1);dark=mat('dark',(.05,.05,.055),.35,.6);white=mat('white',(.86,.87,.88),.85)
    cur=mat('cur',(.20,.27,.36),.85,noise=.08,scale=30);blk=mat('blk',(.02,.02,.022),.55)
    cloth('curtain',9,4,1.5,-1.2,cur,.045,17,3);box('floor',(0,0,-1.25),(9,8,.1),mat('fl',(.18,.15,.14),.7))
    box('top',(0,-.12,-.012),(2.75,.95,.024),white,.006);cloth('skirt',2.73,1.19,-.575,-1.2,white,.009,26,5)
    im=Image.new('RGB',(1800,560),(247,247,244));d=ImageDraw.Draw(im);d.text((900,170),'8時に起こせなかった件',font=ImageFont.truetype('jp.ttf',148),fill=(190,20,36),anchor='mm');d.text((900,385),'謝 罪 会 見',font=ImageFont.truetype('jp.ttf',210),fill=(24,24,28),anchor='mm');im.save('tex/ban2.png')
    D['ban']=quad('ban',1.98,.616,imat('ban','./tex/ban2.png',.85),None,(0,1.3,.83))
    n=len(ts);sp=.365
    for i,t in enumerate(ts):
        x=(i-(n-1)/2)*sp;D['c'][t]=clock(t,x,COL[T.index(t)],chrome,dark)
        e=bpy.data.objects.new('cd',None);bpy.context.collection.objects.link(e);e.location=(x,-.215,0);D.setdefault('card',{})[t]=e;cm=imat('cm'+t,card(t),.8);quad('card',.24,.102,cm,e,(0,0,.051),(-.28,0,0));quad('cardb',.24,.102,white,e,(0,.03,.051),(.28,0,0))
    random.seed(4)
    for i in range(7): # mic bundle
        x=(i-3)*.062+random.uniform(-.008,.008);y=-.535+random.random()*.03;z=.118+random.random()*.006;e=bpy.data.objects.new('mic',None);bpy.context.collection.objects.link(e);e.location=(x,y,z-.09);e.rotation_euler=(-1.45+random.uniform(-.03,.03),0,(i-3)*.07)
        prim('cylinder',blk,e,(0,0,-.05),vertices=24,radius=.0125,depth=.25);prim('uv_sphere',mat('ms%d'%i,(.05,.05,.055),.95,bump=.6,scale=300),e,(0,0,.1),scale=(1,1,1.25),segments=32,ring_count=16,radius=.023)
        q=box('cube',(0,0,.045),(.045,.045,.032),mat('mc%d'%i,[(.65,.05,.05),(.05,.2,.55),(.8,.8,.8),(.75,.5,.03),(.05,.4,.2),(.5,.5,.55),(.75,.25,.05)][i],.5),.004);q.parent=e
    def area(loc,to,e,sz,c=(1,1,1)):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return l
    area((-1.6,-2.6,2.7),(0,0,.1),75,1.1,(1,.96,.9));area((2.4,-1.6,2.6),(0,0,.1),38,1.6,(.88,.94,1));area((0,.6,3),(0,1.4,.3),22,2.4)
    D['fl']=[area((-.9,-3.6,.9),(0,0,.3),0,.12),area((.8,-3.4,.7),(0,0,.3),0,.12),area((.1,-3.7,1.3),(0,0,.3),0,.12)]
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.62,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(co);S.camera=co;c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.dof.use_dof=True;c.dof.aperture_fstop=4;D['cam']=co;return D
def aim(D,p,t,lens,foc=None):look(D['cam'],p,t,lens);D['cam'].data.dof.focus_distance=foc or (Vector(p)-Vector((t[0],-.05,t[2]))).length

def crack(t,at):
    p=f'tex/f_{t.replace(":","")}.png';im=Image.open(p).convert('RGB');d=ImageDraw.Draw(im);rg=random.Random(t);cx,cy=at
    for i in range(9):
        a=i*.698+rg.uniform(-.2,.2);x,y=cx,cy
        for q in range(7):
            nx=x+math.cos(a)*85;ny=y+math.sin(a)*85;d.line([(x,y),(nx,ny)],fill=(25,25,30),width=max(4,13-q*2))
            if q==2:d.line([(nx,ny),(nx+math.cos(a+1.1)*110,ny+math.sin(a+1.1)*110)],fill=(35,35,40),width=5)
            x,y=nx,ny;a+=rg.uniform(-.45,.45)
    d.polygon([(cx+rg.uniform(20,75)*math.cos(q),cy+rg.uniform(20,75)*math.sin(q)) for q in [i*.7 for i in range(9)]],fill=(22,22,26));o=f'./tex/x_{t.replace(":","")}.png';im.save(o);return o
def helix(m,loc,rot,n=6,rad=.026,ln=.16,th=.0035):
    c=bpy.data.curves.new('spr','CURVE');c.dimensions='3D';c.bevel_depth=th;c.bevel_resolution=3;sp=c.splines.new('POLY');K=n*18;sp.points.add(K-1)
    for i in range(K):a=i/18*2*math.pi;sp.points[i].co=(rad*math.cos(a),rad*math.sin(a),ln*i/K,1)
    c.materials.append(m);o=bpy.data.objects.new('spr',c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;return o
def gear(m,loc,rot,r=.05,n=12,th=.012):
    pr=[]
    for i in range(n):
        for da,rr in((0,r*.8),(.12,r),(.36,r),(.48,r*.8)):a=(i+da*1.0)/n*2*math.pi;pr.append((rr*math.cos(a),rr*math.sin(a)))
    k=len(pr);v=[(x,y,0) for x,y in pr]+[(x,y,th) for x,y in pr];me=bpy.data.meshes.new('gear');me.from_pydata(v,[],[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)])
    o=bpy.data.objects.new('gear',me);bpy.context.collection.objects.link(o);me.materials.append(m);o.location=loc;o.rotation_euler=rot
    prim('cylinder',bpy.data.materials['dark'],o,(0,0,th/2),vertices=20,radius=r*.2,depth=th*1.3);return o
def wreck(D):
    from mathutils import Euler
    ch=bpy.data.materials['chrome'];dk=bpy.data.materials['dark'];br=mat('brass',(.78,.52,.16),.28,1)
    def place(t,c,rot,off=(),cr=None):
        r,hm=D['c'][t];e=Euler(rot);q=e.to_matrix()@Vector((0,0,.205));r.rotation_euler=rot;r.location=Vector(c)-q;r.scale=(1,1,1)
        be=[o for o in r.children if o.type=='MESH' and any(x.type=='SOLIDIFY' for x in o.modifiers)];be.sort(key=lambda o:o.location.x)
        for i in off:
            for o in r.children:
                if o.type=='MESH' and (o is be[i] or (o.location.z>.33 and (o.location.x<0)==(i==0) and abs(o.location.x)>.05)):o.hide_render=True
        if cr:
            f=[o for o in r.children if o.name.startswith('face')][0];n=[x for x in f.data.materials[0].node_tree.nodes if x.type=='TEX_IMAGE'][0];n.image=bpy.data.images.load(crack(t,cr))
        return r,hm
    place('7:40',(-.70,.10,.165),(.12,-1.25,.25),(0,),(380,620));_,b=place('7:50',(-.43,-.27,.085),(-1.12,.1,.35),(1,),(600,400));b.rotation_euler=(0,1.2,0)
    place('8:03',(.42,.10,.17),(.15,2.75,-.2),(0,1),(640,600));place('8:05',(.72,-.31,.085),(-1.15,-.1,-.4),(0,),(420,430))
    r,_=place('8:10',(.80,.06,.165),(.05,1.15,-.35),(1,),(560,640));f=[o for o in r.children if o.name.startswith('face')][0];f.location=(.03,-.17,.23);f.rotation_euler=(.35,.25,.3);sp=helix(ch,(0,-.05,.205),(math.pi/2,0,0),5,.03,.12);sp.parent=r
    def bell(loc,rot):
        e=prim('uv_sphere',ch,None,loc,rot,(1,1,.72),segments=48,ring_count=24,radius=.066);import bmesh;bm=bmesh.new();bm.from_mesh(e.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.002],context='VERTS');bm.to_mesh(e.data);bm.free();e.modifiers.new('s','SOLIDIFY').thickness=.006
    bell((-.20,-.40,.004),(0,0,0));bell((.24,-.47,.05),(2.6,.3,0));bell((-.66,-.44,.045),(1.2,.3,.5));bell((.83,-.40,.004),(0,0,0));bell((.24,.18,.05),(2.0,0,.4))
    helix(ch,(-.27,-.20,.03),(1.35,.2,.6));helix(ch,(.30,-.24,.03),(1.45,0,-1.0),7,.02,.15);helix(ch,(-.62,-.10,.17),(-.4,-.5,0),6,.024,.17);helix(ch,(.42,.02,.30),(.3,.35,0),7,.024,.2)
    for x,y,rr,a in((-.12,-.50,.05,0),(.10,-.53,.034,0),(-.86,-.30,.055,0),(.66,-.50,.045,.5),(-.45,-.52,.03,1),(.95,-.22,.04,0),(.36,-.50,.026,.2)):gear(br,(x,y,.002),(0,0,a),rr,10+int(rr*80))
    gear(br,(-.27,.02,.045),(1.25,0,.5),.05,14);random.seed(9)
    for i in range(16):prim('cylinder',ch if i%2 else dk,None,(random.uniform(-.85,.95),random.uniform(-.56,-.36),.006),(math.pi/2,0,random.random()*6),vertices=10,radius=.0045,depth=.028)
    for t,(x,y,a,p) in {'7:40':(-.90,-.12,.5,-1.2),'7:50':(-.30,-.50,-.35,-1.25),'8:03':(.40,-.15,.08,-.08),'8:05':(.56,-.44,-.35,-1.25),'8:10':(.98,-.42,.35,-1.2)}.items():
        c=D['card'][t];c.location=(x,y,.012);c.rotation_euler=(p,0,a)
