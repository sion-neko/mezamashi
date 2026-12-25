"""c8 の 9:12 と 8:00 の間に「その夜」を入れる"""
import os,sys,subprocess,numpy as np,mf
A_ST,A_TOT,A_KEY=mf.st,mf.TOT,mf.key
import c8,rt2 as rt
from PIL import Image
import mfn;NST=mf.st;mf.st,mf.TOT=A_ST,A_TOT
from films import rnd
N9=int(os.environ.get('N9',mfn.N));P=rt.OUT[278];K=50;Q=rt.OUT[500];LEN=rt.LEN+N9+K
OV={k:np.asarray(Image.open(f'ov9/{k}.png')).astype(np.float32)/255 for k in('n1','n2','n3')}
sn={};SRC=[]
for f in range(N9):
    k=repr(rnd(NST(min(f,mfn.N-1))));sn.setdefault(k,f);SRC.append(sn[k])
V1,E1,V2,E2=9,72,75,119;XF=8
def frame(i):
    if i<P:return c8.frame(i)
    if i>=P+N9:j=i-N9;return c8.frame(j if j<Q else max(Q,j-K))
    f=i-P;im=np.asarray(Image.open(f'nw/{SRC[f]:04d}.png').convert('RGB').resize((1080,1080),Image.LANCZOS)).astype(np.float32)/255
    im=np.clip(im**.72*1.25,0,1);im=im+np.random.default_rng(9000+f).standard_normal((540,540)).repeat(2,0).repeat(2,1)[...,None]*.011
    if f<XF:q=(f+1)/(XF+1);q=q*q*(3-2*q);im=im*q+c8.frame(P-1).astype(np.float32)/255*(1-q)
    for k,a,b in(('n1',3,999),('n2',V1,E1),('n3',V2,E2)):
        if a<=f<b:o=OV[k];al=o[...,3:]*min(1,(f-a+1)/2);im=im*(1-al)+o[...,:3]*al
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
def audio(voice,out):
    from scipy.io import wavfile;from scipy.signal import butter,sosfilt
    R,w=wavfile.read('sm7C.wav');w=w.astype(float);w=w/32768 if np.abs(w).max()>2 else w
    n=int(N9/24*R);rng=np.random.default_rng(3);q=int(P/24*R);z=int(.012*R)
    seg=sosfilt(butter(2,[90,400],'band',fs=R,output='sos'),rng.standard_normal(n));ref=w[:int(.15*R)] if w.ndim==1 else w[:int(.15*R)].mean(1)
    seg*=.004/np.sqrt(np.mean(seg**2))
    def add(x,t,g):
        i=int(t*R);m=min(len(x),n-i);seg[i:i+m]+=x[:m]*g
    def pop(f0):
        t=np.arange(int(.12*R))/R;return np.sin(6.2832*(f0*t+f0*1.1*t*t*3))*np.exp(-t/.03)*np.minimum(1,t/.002)
    for i,f in enumerate(sorted(mfn.GONE.values())):add(pop(520+70*i),f/24,.11)
    t=np.arange(int(.25*R))/R;sl=sosfilt(butter(2,[300,1600],'band',fs=R,output='sos'),rng.standard_normal(len(t)))*np.sin(np.pi*t/.25)**2;add(sl,mfn.SL0/24,.10)
    r2,v=wavfile.read(voice);v=v.astype(float);assert r2==R
    def rms(x):x=np.abs(x);x=x[x>.1*x.max()];return np.sqrt(np.mean(x**2))
    a=int(rt.mp(25)*R);tgt=rms((w if w.ndim==1 else w[:,0])[a:a+int(1.6*R)])*float(os.environ.get('VG','.95'))
    add(v/rms(v)*tgt,V1/24,1);v=wavfile.read('vo/C13.wav')[1].astype(float);add(v/rms(v)*tgt,V2/24,1);k=np.linspace(0,1,z);seg[:z]*=k;seg[-z:]*=k[::-1]
    a1,b1=w[:q].copy(),w[q:].copy();sh=(slice(None),None) if w.ndim==2 else slice(None);a1[-z:]*=k[::-1][sh];b1[:z]*=k[sh]
    if w.ndim==2:seg=np.repeat(seg[:,None],w.shape[1],1)
    q2=int((Q-P)/24*R);b1=np.concatenate([b1[:q2],np.zeros((int(K/24*R),)+b1.shape[1:]),b1[q2:]])
    # 480..500 のあたりの余韻はそのまま、アプリ名の声を重ねる
    v=wavfile.read('vo/C14.wav')[1].astype(float);v=v/rms(v)*tgt*1.0;i0=int((rt.OUT[477]-P)/24*R);b1[i0:i0+len(v)]+=v[:,None] if b1.ndim==2 else v
    o=np.concatenate([a1,seg,b1]);wavfile.write(out,R,(np.clip(o,-1,1)*32767).astype(np.int16))
if __name__=='__main__':
    if sys.argv[-2]=='tile':
        fs=[int(x) for x in sys.argv[-1].split(',')];o=Image.new('RGB',(330*5,330*-(-len(fs)//5)))
        for j,i in enumerate(fs):o.paste(Image.fromarray(frame(i)).resize((330,330)),(j%5*330,j//5*330))
        o.save('pm9.png');sys.exit()
    from multiprocessing import Pool
    audio(sys.argv[-2],'sm9.wav')
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','24','-i','-','-i','sm9.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[-1]],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for x in p.imap(frame,range(LEN),chunksize=4):e.stdin.write(x.tobytes())
    e.stdin.close();e.wait();print('P',P,'LEN',LEN)
