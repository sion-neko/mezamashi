from bed import *
def ell(P,c,r):
    q=(P-np.array(c,float))/np.array(r,float);k=np.linalg.norm(q,axis=-1);g=np.linalg.norm(q/np.array(r,float),axis=-1)+1e-9;return k*(k-1)/g
def surf(sd,lo,hi,s,m,name,parent=None):
    ax=[np.arange(a,b,s) for a,b in zip(lo,hi)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);v,f,_,_=marching_cubes(sd(G),0,spacing=(s,)*3);o=mesh(name,v+np.array(lo),f,[m]);sb=o.modifiers.new('sm','SMOOTH');sb.iterations=3;sb.factor=.5;o.parent=parent;return o
def proj(sd,uv,off=0):
    uv=np.atleast_2d(np.array(uv,float));y=np.full(len(uv),-.8)
    for _ in range(90):y+=np.clip(sd(np.stack([uv[:,0],y,uv[:,1]],-1)),-.02,.05)*.8
    return np.stack([uv[:,0],y-off,uv[:,1]],-1)
def nrm(sd,p):
    e=.004;return np.array([sd(np.array([p+np.eye(3)[i]*e]))[0]-sd(np.array([p-np.eye(3)[i]*e]))[0] for i in range(3)])/(2*e)
def tube(pts,r,m,parent,name='tube',taper=True):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for i,(q,p) in enumerate(zip(s.points,pts)):q.co=(*p,1);t=i/(len(pts)-1);q.radius=(1-.55*abs(2*t-1)**3) if taper else 1
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(m);o.parent=parent;return o
def patch(sd,c,r,m,parent,th=.010,rot=0,off=0,name='patch'):
    """domed ellipse hugging the surface"""
    R=14;A=48;V=[];F=[]
    for i in range(R+1):
        for j in range(A):
            a=j/A*2*math.pi;k=i/R;x,z=r[0]*k*math.cos(a),r[1]*k*math.sin(a);V.append((c[0]+x*math.cos(rot)-z*math.sin(rot),c[1]+x*math.sin(rot)+z*math.cos(rot)))
    P=proj(sd,V);k=np.repeat(np.arange(R+1)/R,A);N0=nrm(sd,proj(sd,[c])[0]);N0/=np.linalg.norm(N0);P=P+N0*((th*np.sqrt(np.clip(1-k**2.6,0,1))-.002+off)[:,None])
    for i in range(R):
        for j in range(A):F.append((i*A+j,(i+1)*A+j,(i+1)*A+(j+1)%A,i*A+(j+1)%A))
    o=mesh(name,P,F,[m]);o.parent=parent;return o
def arc(c,w,h,n=17,rot=0):
    t=np.linspace(-1,1,n);x=t*w/2;z=h*(1-t*t);return np.stack([c[0]+x*math.cos(rot)-z*math.sin(rot),c[1]+x*math.sin(rot)+z*math.cos(rot)],-1)
# ---------------- bed that shows the face
def duv2(D,hw=.62,top=.135):
    nx,ny=230,200;gx,gy=np.meshgrid(np.linspace(-1.7,1.7,nx),np.linspace(-1.00,-3.3,ny));x,y=gx,gy
    def hz(x,y):
        e=np.clip((-1.0-y)/.9,0,1);b=top*np.exp(-(np.abs(x)/hw)**2.8)*(1+.10*np.sin(y*2.4+1.2)-.25*e);w=0
        for i,(f,a,p) in enumerate(WV):s=x*math.cos(a)*f+y*math.sin(a)*f+p+.7*np.sin(x*2.1+p)+.6*np.sin(y*1.7+a);w=w+(1-np.abs(np.sin(s)))**3*(.030/(1+.10*f))
        return -.62+b+w*.55
    v=np.stack([x,y,hz(x,y)],-1).reshape(-1,3);f=[(j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1) for j in range(ny-1) for i in range(nx-1)]
    dm=mat('duv2',(.20,.33,.52),.95,bump=.10,scale=70);o=mesh('duv2',v,f,[dm]);o.modifiers.new('t','SOLIDIFY').thickness=.04
    # turned-down white hem: a soft flattened roll following the edge
    A=36;xs=np.linspace(-1.45,1.45,180);V=[]
    for x0 in xs:
        z0=float(hz(np.array(x0),np.array(-1.06)))
        for j in range(A):
            a=j/A*2*math.pi;ry=.135+.012*math.sin(x0*9)+.008*math.sin(x0*23+1);rz=.050+.007*math.sin(x0*13+2);cy=-1.07;V.append((x0,cy+ry*math.cos(a),z0+.030+rz*math.sin(a)*(1+.12*math.sin(x0*31+a*2))))
    F=[(i*A+j,(i+1)*A+j,(i+1)*A+(j+1)%A,i*A+(j+1)%A) for i in range(len(xs)-1) for j in range(A)];mesh('hem',V,F,[mat('hem',(.84,.84,.82),.95,bump=.12,scale=60)])
    return lambda x:float(hz(np.array(x),np.array(-1.06)))+.08
def scene2(ts,xs=None):
    D=bset(ts,xs);D['duv'].hide_render=True
    for o in bpy.data.objects:
        if o.name.startswith(('Cube','pillow')) and o.type=='MESH':o.hide_render=True
    # upright pillow
    bpy.ops.mesh.primitive_cube_add(size=1);p=bpy.context.object;p.scale=(1.28,.30,.66);bpy.ops.object.transform_apply(location=False,scale=True);m=p.modifiers.new('s','SUBSURF');m.levels=m.render_levels=5;p.data.materials.append(mat('pil2',(.86,.85,.82),.95,bump=.18,scale=7));p.location=(.02,-.42,-.40);p.rotation_euler=(-.30,0,.02);[setattr(q,'use_smooth',True) for q in p.data.polygons]
    for o in list(bpy.data.objects):
        if o.name.startswith('Cube') and o is not p:o.hide_render=True
    D['hem']=duv2(D);return D
def root(loc,rx):
    r=bpy.data.objects.new('head',None);bpy.context.collection.objects.link(r);r.location=loc;r.rotation_euler=(rx,0,0);return r
# ---------------- ghost
def ghost(D,ex):
    R=root((0,-.80,-.265),-.16);w=mat('gho',(.90,.91,.95),.62,bump=.05,scale=90);b=w.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.35;b.inputs['Subsurface Radius'].default_value=(.05,.055,.07);b.inputs['Sheen Weight'].default_value=.25
    core=lambda P:smin(ell(P,(0,0,-.005),(.352,.30,.305)),ell(P,(0,.02,-.20),(.325,.28,.25)),.08)
    def sd(P):
        d=core(P);t=smin(cap(P,(-.03,.02,.25),(.035,.02,.385),.055,.062),cap(P,(.035,.02,.385),(.075,.02,.41),.062,.050),.03);d=smin(d,t,.035);t2=cap(P,(.07,.02,.27),(.165,.02,.325),.036,.043);return smin(d,t2,.03)
    surf(sd,(-.45,-.40,-.50),(.45,.40,.52),.0085,w,'ghost',R)
    ink=mat('ink',(.012,.013,.03),.22);pk=mat('chk',(.93,.50,.50),.8);wh=mat('hl',(1,1,1),.3,emit=.6);z0=.022
    if ex=='smug':
        for s in(-1,1):tube(proj(core,arc((s*.125,z0+.012),.098,-.030,rot=s*-.06),.002),.0115,ink,R)
        t=np.linspace(-1,1,21);tube(proj(core,np.stack([t*.055+.004,z0-.075-.032*(1-t*t)+.012*t],-1),.002),.0105,ink,R);cy=-.062
    else:
        for s in(-1,1):
            patch(core,(s*.128,z0+.028),(.050,.068),ink,R,.014);patch(core,(s*.128+.014,z0+.055),(.0155,.019),wh,R,.006,off=.013)
        patch(core,(0,z0-.095),(.026,.036),ink,R,.008);cy=-.050
    for s in(-1,1):patch(core,(s*.222,z0+cy),(.045,.032),pk,R,.004)
    for s in(-1,1):
        hx=s*.300;hh=D['hem'](hx);k=bpy.data.objects.new('mit',None);bpy.context.collection.objects.link(k);k.location=(hx,-1.03,hh+.022);k.rotation_euler=(.35,0,s*-.15)
        surf(lambda P:smin(ell(P,(0,0,0),(.072,.105,.055)),ell(P,(0,.12,-.05),(.06,.10,.05)),.04),(-.10,-.13,-.13),(.10,.26,.09),.006,w,'mitt',k)
    return R
# ---------------- man
def man(D,ex):
    R=root((0,-.80,-.185),-.13);sk=mat('skn',(.80,.52,.38),.52,bump=.03,scale=80);b=sk.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.22;b.inputs['Subsurface Radius'].default_value=(.05,.022,.012)
    hr=mat('hair',(.030,.022,.018),.50,bump=.35,scale=22);ink=mat('ink',(.015,.012,.012),.25);wh=mat('eyew',(.88,.88,.87),.18);lip=mat('mou',(.20,.035,.035),.5);pk=mat('chk',(.86,.42,.34),.7);jm=mat('jaw',(.60,.42,.33),.6)
    core=lambda P:smin(ell(P,(0,0,.035),(.205,.205,.195)),ell(P,(0,-.012,-.085),(.168,.172,.135)),.07)
    def sd(P):
        d=core(P);d=smin(d,ell(P,(0,-.215,-.030),(.027,.034,.030)),.018);d=smin(d,cap(P,(0,-.19,.02),(0,-.20,-.02),.014,.018),.02)
        for s in(-1,1):e=ell(P,(s*.212,.015,-.020),(.026,.040,.052));e=np.maximum(e,-ell(P,(s*.226,-.022,-.018),(.017,.022,.030)));d=smin(d,e,.012)
        return smin(d,cap(P,(0,.03,-.14),(0,.05,-.34),.085,.095),.03)
    surf(sd,(-.27,-.28,-.36),(.27,.26,.27),.0055,sk,'man',R)
    rg=np.random.default_rng(11);sp=[]
    for i in range(46):
        a=rg.uniform(-2.9,2.9);el=rg.uniform(.35,1.45);d=np.array([math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)]);
        if d[1]<-.45 and el<.75:continue
        p=np.array([0,.015,.045])+d*np.array([.195,.20,.195]);t=np.array([d[0]*.7+rg.uniform(-.5,.5),d[1]*.5+rg.uniform(-.3,.3),.45+rg.uniform(-.2,.6)]);t/=np.linalg.norm(t);sp.append((p,p+t*rg.uniform(.05,.095)))
    for x,z,l in((-.12,.27,.12),(.13,.25,.13),(.02,.29,.10)):sp.append((np.array([x*.8,.02,z*.8]),np.array([x*1.25,.03,z*.8+l])))
    for x in(-.135,-.075,-.015,.05,.11):sp.append((np.array([x,-.165,.165]),np.array([x*1.05+.028,-.212,.112+.018*math.sin(x*40)])))
    def hd(P):
        d=ell(P,(0,.028,.060),(.222,.222,.205));f=P[...,1]*-1-.02;cut=np.maximum(f,-(P[...,2]-(.128+.35*np.abs(P[...,0])**1.0*0-.9*np.clip(np.abs(P[...,0])-.13,0,1))));cut2=-(P[...,2]+.055);
        d=np.maximum(d,np.where(P[...,1]<.0,-(P[...,2]-(.130-1.9*np.clip(np.abs(P[...,0])-.150,0,.2))),cut2))
        for p,q in sp:d=smin(d,cap(P,p,q,.036,.006),.014)
        return d
    surf(hd,(-.34,-.30,-.12),(.34,.32,.42),.0065,hr,'hair',R)
    G={k:[] for k in('smug','flat','nng','sleep','wide')};brow=lambda s,y,w,h_,r,n:G[n].append(tube(proj(core,arc((s*.083,y),w,h_,rot=s*r),.003),.0125,hr,R))
    dr=mat('drl',(.70,.85,.95),.05)
    for s in(-1,1):
        for n in('smug','flat','sleep'):G[n].append(tube(proj(core,arc((s*.082,.002),.070,-.020,rot=s*-.10),.002),.0068,ink,R))
        G['nng'].append(tube(proj(core,arc((s*.082,.002),.074,.010,rot=s*.30),.002),.0072,ink,R));brow(s,.050,.078,.004,.34,'nng')
        brow(s,.068,.078,.016,-.16,'smug');brow(s,.060,.078,.012,-.10,'flat');brow(s,.066,.078,.012,-.20,'sleep')
        G['wide']+=[patch(core,(s*.080,.004),(.050,.056),wh,R,.016),tube(proj(core,arc((s*.080,.006),.104,.060),.004),.0045,ink,R)];pu=patch(core,(s*.080,.004),(.0125,.0135),ink,R,.004,off=.0155);G['wide'].append(pu);G.setdefault('pup',[]).append(pu);brow(s,.104,.080,.016,-.10,'wide')
        G['smug'].append(patch(core,(s*.128,-.052),(.030,.020),pk,R,.003))
    t=np.linspace(-1,1,25)
    G['smug']+=[tube(proj(core,np.stack([t*.066+.012,-.094-.020*(1-t*t)+.022*t+.008*np.clip(t,0,1)**2],-1),.002),.0066,lip,R),tube(proj(core,np.array([[.077,-.052],[.086,-.064],[.087,-.077]]),.001),.0036,lip,R)]
    G['flat'].append(tube(proj(core,np.stack([t*.032,-.104+0*t],-1),.002),.0060,lip,R))
    G['nng'].append(tube(proj(core,np.stack([t*.044,-.106+.007*np.sin(t*7)],-1),.002),.0062,lip,R))
    G['sleep']+=[patch(core,(.006,-.110),(.034,.025),lip,R,.004),tube(proj(core,np.array([[.036,-.116],[.041,-.128],[.043,-.142]]),.003),.0062,dr,R)]
    G['wide'].append(patch(core,(0,-.112),(.024,.030),lip,R,.004));D['G']=G;D['R']=R
    # pajama
    pj=mat('pj',(.80,.80,.76),.9,bump=.1,scale=60);n=pj.node_tree;tc=n.nodes.new('ShaderNodeTexCoord');wv=n.nodes.new('ShaderNodeTexWave');wv.bands_direction='X';wv.inputs['Scale'].default_value=5.2;cr=n.nodes.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT';cr.color_ramp.elements[0].color=(.80,.80,.76,1);cr.color_ramp.elements[1].position=.80;cr.color_ramp.elements[1].color=(.14,.23,.42,1);n.links.new(tc.outputs['Object'],wv.inputs['Vector']);n.links.new(wv.outputs['Fac'],cr.inputs['Fac']);n.links.new(cr.outputs['Color'],n.nodes['Principled BSDF'].inputs['Base Color'])
    T0=root((0,-.80,-.185),0)
    def tor(P):
        d=smin(ell(P,(0,.06,-.42),(.30,.17,.22)),cap(P,(-.24,.05,-.32),(.24,.05,-.32),.105,.105),.08)
        d=smin(d,cap(P,(0,.05,-.45),(0,.05,-1.05),.23,.23),.06)
        d=np.maximum(d,-cap(P,(0,-.02,-.10),(0,-.03,-.27),.125,.085))
        for s in(-1,1):d=np.minimum(d,cap(P,(s*.105,.02,-.195),(s*.045,-.105,-.285),.022,.026))
        return d
    surf(tor,(-.48,-.30,-1.10),(.48,.28,-.10),.0085,pj,'torso',T0)
    for s in(-1,1):
        hx=s*.315;hh=D['hem'](hx);k=bpy.data.objects.new('hnd',None);bpy.context.collection.objects.link(k);k.location=(hx,-1.05,hh+.012);k.rotation_euler=(.22,0,s*.12)
        def hnd(P):
            d=ell(P,(0,.075,.004),(.052,.062,.028))
            for i in range(4):
                x=(i-1.5)*.0265;L=[.052,.062,.058,.044][i if s<0 else 3-i];f=smin(cap(P,(x,.03,.012),(x*1.05,.03-L,.004),.0150,.0142),cap(P,(x*1.05,.03-L,.004),(x*1.05,.022-L,-.035),.0142,.0125),.004);d=smin(d,f,.007)
            return smin(d,cap(P,(s*-.045,.07,0),(s*-.070,.015,-.004),.017,.014),.012)
        surf(hnd,(-.11,-.09,-.07),(.11,.16,.06),.0036,sk,'mhand',k);D.setdefault('mh',{})[s]=k
    D['T0']=T0;return R
if __name__=='__main__':
    import time;who,ex,pct,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);a=time.time()
    D=scene2(K.T) if ex=='smug' else scene2(['8:00'],[CX[2]]);S=D['S'];(ghost if who=='ghost' else man)(D,ex);h.setup(spp,pct);S.cycles.max_bounces=5;S.render.threads_mode='FIXED';S.render.threads=2
    light(D,.35 if ex=='smug' else .55);D['fill'].energy*=1.5
    aim(D,(0,-3.35,.60),(0,-.5,-.10),63,foc=2.45);D['cam'].data.dof.aperture_fstop=4
    S.render.filepath=DIRP+f'try_{who}_{ex}.png';bpy.ops.render.render(write_still=True);print('T',time.time()-a)
