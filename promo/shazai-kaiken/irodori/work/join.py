import re
src=open('mix.py').read();exec(src[:src.index('for t,L')].replace('kaiken/','cmp/'))
for k,n in(('E','serifu_dake'),('F','engi_shiji'),('G','zenbu_shitei')):
    o=np.concatenate([np.zeros(9600),ld(k+'1'),np.zeros(28800),ld(k+'2'),np.zeros(14400)]);p=abs(o).max();o*=min(1,.95/p)
    sf.write(f'../out/{k}_{n}.wav',o,R);print(k,len(o)/R)
