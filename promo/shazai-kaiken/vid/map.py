import subprocess,sys,json,os
code="import tl,json;s={};[s.setdefault(tl.key(f),f) for f in range(tl.TOT)];print('J'+json.dumps(s))"
g=lambda d:json.loads([l for l in subprocess.run([os.path.abspath('../vid/ve/bin/python'),'-c',code],cwd=d,env={**os.environ,**({'LAST':'v9/juubun_2'} if d!='.' else {})},capture_output=True,text=True).stdout.split('\n') if l.startswith('J')][0][1:])
os.makedirs('fr',exist_ok=True);o,n=g('../vid8_A'),g('.');c=0
strip=lambda k:k
for k,f in n.items():
    if k in o and k.split('[')[0] not in('ZZ',):
        s=f'../vid8_A/fr/{o[k]:04d}_0.png'
        if os.path.exists(s) and not os.path.exists(f'fr/{f:04d}_0.png'):os.link(s,f'fr/{f:04d}_0.png');c+=1
import tl;from tl import F,V
M=F(V['nar'])-16;need=sorted({n[tl.key(f)] for f in range(M) if tl.shot(f)[0] not in('K','N') and not os.path.exists(f'fr/{n[tl.key(f)]:04d}_0.png')})
import collections;print('reused',c,'need',len(need),collections.Counter(tl.shot(f)[0] for f in need),'+flash',len(tl.FL));open('need.txt','w').write(','.join(map(str,need)))
