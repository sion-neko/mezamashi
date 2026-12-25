import numpy as np,soundfile as sf
R=48000;V='../irodori/out/final_v3/'
def ld(n):
    a,r=sf.read((V+n if '/' not in n else V+'../'+n)+'.wav');a=a if a.ndim==1 else a.mean(1)
    i=np.where(abs(a)>abs(a).max()*.02)[0];a=a[max(0,i[0]-1200):i[-1]+4800].copy()
    f=480;a[:f]*=np.linspace(0,1,f);a[-f:]*=np.linspace(1,0,f);v=a[abs(a)>abs(a).max()*.05];return a*.11/np.sqrt((v**2).mean())
BOW=(('800',2),('803',3),('810',2));SOLO='v5/solo_2';import os;LAST=os.environ.get('LAST','v9/juubun_2')
def bow():   # 8:00 says "8時に起こせず" alone and clearly, then everyone comes in on the apology
    on={'800':3.08,'803':1.83,'810':1.92};b=np.zeros(int(7*R));hx=cut(ld('v8/hachi_2'),.34,.88);b[:len(hx)]+=hx;L=0;g=1440
    for k,s in BOW:
        x=ld(f'v5/bow{k}_{s}')[int((on[k]-.05)*R):].copy();x[:g]*=np.linspace(0,1,g);i=int((2.58-.05)*R);b[i:i+len(x)]+=x*.65;L=max(L,i+len(x))
    return b[:L]
def cut(x,c1,c2):
    c1,c2=int(c1*R),int(c2*R);f=480;l=x[:c1].copy();r=x[c2:].copy();l[-f:]*=np.linspace(1,0,f);r[:f]*=np.linspace(0,1,f);return np.r_[l,r]
def head(x,c):
    x=x[:int(c*R)].copy();f=1920;x[-f:]*=np.linspace(1,0,f);return x
NEWS='v7/news_2';G805='v6/g805_2'
def solo():
    x=ld(SOLO);c1,c2=int(.40*R),int(.75*R);f=480;l=x[:c1].copy();r=x[c2:].copy();l[-f:]*=np.linspace(1,0,f);r[:f]*=np.linspace(0,1,f);return np.r_[l,r]
def clips():return dict(bow=bow(),q1=ld('2_reporter')*1.2,news=cut(ld(NEWS),.80,.94),a1=cut(ld('3_800'),2.75,2.75+8/24),a2=head(ld('4_803'),2.42),a25=ld(G805),a3=ld('5_810'),q2=ld('6_reporter')*1.2,a4=solo(),nar=ld('8_narration'),eh=ld('v4/eh803'),scream=ld('v4/scream803'),end=cut(cut(ld('v4/end_3'),2.2,2.5),.30,.75),last=ld(LAST))
def env(a,fps=24):
    n=R//fps;k=-(-len(a)//n);a=np.pad(a,(0,k*n-len(a)));e=np.sqrt((a.reshape(k,n)**2).mean(1));return np.clip(e/np.percentile(e,92),0,1)
def _lt():
    e=env(ld(LAST),48);q=[i for i in range(12,len(e)) if e[i]>.12 and max(e[i-10:i])<.10];return q[0]/48-.05
LT=_lt()
if __name__=='__main__':
    print('LT',LT)
    for k,a in clips().items():
        e=env(a,48);q=e<.08;s=[];i=0
        while i<len(q):
            if q[i]:
                j=i
                while j<len(q) and q[j]:j+=1
                if j-i>=5:s.append((round(i/48,2),round(j/48,2)))
                i=j
            else:i+=1
        print(k,round(len(a)/R,2),'silences',s)
