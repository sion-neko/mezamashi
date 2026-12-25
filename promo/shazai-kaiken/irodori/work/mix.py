import numpy as np,soundfile as sf,json
R=48000
def ld(n):
    a,r=sf.read(f'../out/kaiken/{n}.wav');assert r==R
    a=a if a.ndim==1 else a.mean(1)
    i=np.where(abs(a)>abs(a).max()*.02)[0];a=a[max(0,i[0]-1200):i[-1]+4800].copy()
    f=480;a[:f]*=np.linspace(0,1,f);a[-f:]*=np.linspace(1,0,f)
    v=a[abs(a)>abs(a).max()*.05];return a*.11/np.sqrt((v**2).mean())
for t,L in((1,'A'),(2,'B')):
    bs=[ld(f'bow{k}_t{t}') for k in('800','803','805','810')]
    off=[0,2400,4300,6700];b=np.zeros(max(len(x)+o for x,o in zip(bs,off)))
    for x,o in zip(bs,off): b[o:o+len(x)]+=x*.6
    out=[np.zeros(R//3)];pos=R//3;T=[]
    for n,x,gap in[('全員',b,.7),('記者1',ld(f'q1_t{t}'),.5),('8:00',ld(f'a1_t{t}'),.45),('8:03',ld(f'a2_t{t}'),.7),('8:10',ld(f'a3_t{t}'),.5),('記者2',ld(f'q2_t{t}'),.9),('8:00',ld(f'a4_t{t}'),1.0),('ナレーション',ld(f'nar_t{t}'),.5)]:
        T.append((n,round(pos/R,2),round((pos+len(x))/R,2)));out+=[x,np.zeros(int(gap*R))];pos+=len(x)+int(gap*R)
    o=np.concatenate(out);p=abs(o).max();o*=min(1,.95/p) if p>.95 else 1
    sf.write(f'../out/kaiken_{L}.wav',o,R);print(L,round(len(o)/R,2),round(p,2),T)
