import sys,os,time
from man import *;import mf
part,parts,pct,spp=map(int,sys.argv[1:5]);OUT=DIRP+sys.argv[5];only=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None;os.makedirs(OUT,exist_ok=True)
D=scene2(K.T);S=D['S'];man(D,'x');h.setup(spp,pct);S.cycles.max_bounces=4;S.render.threads_mode='FIXED';S.render.threads=2
R,T0=D['R'],D['T0'];R0=R.location.copy();T00=T0.location.copy();HEM=bpy.data.objects['hem']
A,Bn=40,60;sf=[(j*A+i,j*A+(i+1)%A,(j+1)*A+(i+1)%A,(j+1)*A+i) for j in range(Bn-1) for i in range(A)];SL={};HD={}
for s in(-1,1):
    o=mesh('sl%d'%s,np.zeros((A*Bn,3)),sf,list(D['slv'].data.materials));o.data.polygons.foreach_set('material_index',[1 if i%5==0 else 0 for j in range(Bn-1) for i in range(A)]);o.modifiers.new('t','SOLIDIFY').thickness=.010;SL[s]=o
    q=bpy.data.objects.new('h%d'%s,D['hand'].data);bpy.context.collection.objects.link(q);q.scale=(.64*(1 if s>0 else -1),.64,.64);HD[s]=q
def sleeve(s,sh,w,hd,out):
    sh,w,hd=map(lambda v:np.array(v,float),(sh,w,hd));cu=w-hd*.010;L=np.linalg.norm(cu-sh);e=(sh+cu)/2+np.array([s*.16,-.10,.02 if out else -.04])*min(1,L)
    t=np.linspace(0,1,Bn);P=(1-t)[:,None]**3*sh+3*((1-t)**2*t)[:,None]*(sh+(e-sh)*.9)+3*((1-t)*t*t)[:,None]*(cu-hd*min(.22,L*.35))+(t**3)[:,None]*cu
    Tn=np.gradient(P,axis=0);Tn/=np.linalg.norm(Tn,axis=1)[:,None]+1e-9;X=np.zeros_like(P);x=np.cross(Tn[0],[.13,.31,.94])
    for i in range(Bn):x=x-Tn[i]*(x@Tn[i]);x/=np.linalg.norm(x);X[i]=x
    Y=np.cross(X,Tn);an=np.linspace(0,2*np.pi,A,endpoint=False);r=(.092-.034*t)[:,None]*(1+.045*np.sin(t*40)[:,None]*np.cos(an-.6)[None]+.03*np.sin(t*24+1)[:,None]*np.sin(2*an)[None]);r[-5:-2]*=1.07;r[-2]=.034;r[-1]=.022
    V=P[:,None]+r[...,None]*(np.cos(an)[None,:,None]*X[:,None]+np.sin(an)[None,:,None]*Y[:,None]);SL[s].data.vertices.foreach_set('co',V.ravel());SL[s].data.update()
seen={};job=[]
for f in range(mf.TOT):
    k=mf.key(f)
    if k not in seen:seen[k]=f;job.append(f)
if part==0:print('JOBS',len(job),flush=True)
job=only or job;job=job[part::parts]
for f in job:
    p=f'{OUT}/{f:04d}.png'
    if os.path.exists(p):continue
    a=time.time();q=mf.st(f);light(D,q['d']);D['fill'].energy*=2.1
    for t,(r,hm) in D['c'].items():
        c=q['c'].get(t)
        for o in r.children_recursive:o.hide_render=not c
        if c:r.location=(c[0],0,0);r.rotation_euler=(c[1],c[2],0);hm.rotation_euler.y=c[3]
    for k,L in D['G'].items():
        if k!='pup':[setattr(o,'hide_render',k!=q['face']) for o in L]
    for o in D['G']['pup']:o.rotation_euler.z=q['pup'][0]/.189
    up=Vector((0,-.10,.36))*q['rise'];hx=q['head'];R.location=R0+up+Vector((0,0,hx[3]));T0.location=T00+up+Vector((0,0,hx[3]*.5));R.rotation_euler=(-.13+hx[0]+.10*q['rise'],hx[2],hx[1]);HEM.location=(0,-.05*q['rise'],-.035*q['rise'])
    for s in(-1,1):
        sh=np.array(T0.location)+np.array([s*.265,.05,-.335]);ar=q['arm'][s];mh=D['mh'][s]
        for o in mh.children_recursive:o.hide_render=bool(ar)
        HD[s].hide_render=not ar
        if ar:
            pt,yaw,pit=ar;hd=np.array(Euler((pit,0,yaw)).to_matrix()@Vector((0,1,0)));w=np.array(pt)-hd*.185;HD[s].location=tuple(w);HD[s].rotation_euler=(pit,0,yaw);sleeve(s,sh,w,hd,True)
        else:
            mt=Euler(mh.rotation_euler).to_matrix();w=np.array(mh.location)+np.array(mt@Vector((s*.002,.118,-.004)));sleeve(s,sh,w,mt@Vector((0,-1,-.05)),False)
    aim(D,q['cam'][0],q['cam'][1],q['cam'][2],foc=2.45);D['cam'].data.dof.aperture_fstop=4.5
    S.render.filepath=p[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(p[:-4]+'.tmp.png',p);print('F',f,round(time.time()-a,1),flush=True)
