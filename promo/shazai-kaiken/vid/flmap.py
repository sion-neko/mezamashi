import json,os,subprocess
code="import tl,json;s={};[s.setdefault(tl.key(f),f) for f in range(tl.TOT)];print('J'+json.dumps([s[tl.key(f)] for f in tl.FL]))"
g=lambda d:json.loads([l for l in subprocess.run([os.path.abspath('../vid/ve/bin/python'),'-c',code],cwd=d,env={**os.environ,'LAST':'v9/juubun_2'},capture_output=True,text=True).stdout.split('\n') if l.startswith('J')][0][1:])
import tl
a=g('../vid8_A');b=g('.')
o={f:k for k,f in zip([],[])}
for x,y in zip(a,b):
    if not os.path.exists(f'fr/{y:04d}_1.png'):os.link(f'../vid8_A/fr/{x:04d}_1.png',f'fr/{y:04d}_1.png')
print('flash frames',list(zip(a,b)))
