src=open('mix.py').read();exec(src[:src.index('for t,L')].replace('kaiken/','final_v3/'))
bs=[ld('1_all_'+k) for k in('800','803','810')];M=max(map(len,bs));b=np.zeros(M+3000)
for x in bs: o=M-len(x); b[o:o+len(x)]+=x*.65   # end together
out=[np.zeros(R//3)];pos=R//3
for n,x,gap in[('全員',b,.7),('記者',ld('2_reporter'),.5),('8:00',ld('3_800'),.45),('8:03',ld('4_803'),.7),('8:10',ld('5_810'),.5),('記者',ld('6_reporter'),.9),('8:00',ld('7_800'),1.),('ナレーション',ld('8_narration'),.5)]:
    print(n,round(pos/R,2),round((pos+len(x))/R,2));out+=[x,np.zeros(int(gap*R))];pos+=len(x)+int(gap*R)
o=np.concatenate(out);p=abs(o).max();o*=min(1,.95/p) if p>.95 else 1
sf.write('../out/kaiken_v3.wav',o,R);print(len(o)/R,p)
