import sys,os,time
from k import *;import tl
part,parts=int(sys.argv[1]),int(sys.argv[2]);only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3]!='-' else None;OUT=sys.argv[4] if len(sys.argv)>4 else 'fr';OUT=os.path.abspath(OUT);PCT=int(sys.argv[5]) if len(sys.argv)>5 else 75;SM=int(sys.argv[6]) if len(sys.argv)>6 else 28
os.makedirs(OUT,exist_ok=True);seen={};job=[]
for f in range(tl.TOT):
    k=tl.key(f)
    if k not in seen:seen[k]=f;job.append((f,0))
for f in tl.FL:
    g=seen[tl.key(f)]
    if (g,1) not in job:job.append((g,1))
job=[j for j in job if tl.shot(j[0])[0] not in('K','N')];job=[j for j in job if j[0]>=(tl.E20 if 'NEW' in os.environ else 0)]
if 'FLASH' in os.environ:job=[j for j in job if j[1]]
job=job[part::parts] if only is None else [(seen[tl.key(f)],0) for f in only][part::parts]
D=build();S=bpy.context.scene;h.setup(SM,PCT);S.render.threads_mode='FIXED';S.render.threads=2
wrecked=False
mics=[o for o in bpy.data.objects if o.name.startswith('mic')];vis=None;mz={m.name:tuple(m.location) for m in mics}
def allk(o):return [o]+[c for x in o.children for c in allk(x)]
for f,fl in job:
    p=f'{OUT}/{f:04d}_{fl}.png'
    if os.path.exists(p):continue
    s,P=tl.pose(f);a=time.time();G=s in('G','H','I')
    if G and not wrecked:wreck(D);wrecked=True
    for t,(r,hm) in D['c'].items():
        if G and t!='8:00':hm.rotation_euler.y=P[t][2] or (1.2 if t=='7:50' else 0);continue
        q=P[t];i=tl.T.index(t);x=(i-2.5)*.365;hide=False
        r.location=((0 if G else x),0,q[4]);r.rotation_euler=(q[0],q[5],q[1]);w=q[3]**-.5;r.scale=(w,w,q[3]);hm.rotation_euler.y=q[2]
        c=D['card'][t];c.location.x=0 if G else x
    D['ban'].hide_render=s not in('A','E','E2')
    for m in mics:
        w_=s in('A','E','E2');X,Y,Z=mz[m.name];X+={'B2':.36,'C':-.13,'F':.22}.get(s,0);m.location=(X,Y-(.085 if w_ else 0),Z-(.012 if w_ else 0))
        for o in allk(m):o.hide_render=G
    for i,l in enumerate(D['fl']):l.energy=[34,20,0][i]*fl
    aim(D,*tl.CAM[s]);S.render.filepath=p[:-4]+'.tmp.png';bpy.ops.render.render(write_still=True);os.rename(p[:-4]+'.tmp.png',p);print('F',f,fl,round(time.time()-a,1),flush=True)
