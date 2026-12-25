import numpy as np,os,sys,subprocess,glob,math
from PIL import Image
import mf,rt2 as rt
N=1080;DIR=os.environ.get('FR','mm');fn,TOT=mf.st,mf.TOT;CUT=462;HOLD=560-TOT;sys.argv.insert(1,'')
seen={}
for f in range(TOT):seen.setdefault(mf.key(f),f)
OV={os.path.basename(p)[:-4]:np.asarray(Image.open(p)).astype(np.float32)/255 for p in glob.glob('ov8/*.png')}
E=[('c740',0,62),('c750',62,102),('c800',102,146),('c803',146,170),('c805',170,190),('c810',190,226),('c912',226,278),('c800',280,346),('c800',440,9999),('l1',280,336),
('t1',25,64),('t2',79,104),('t3',117,148),('t4',158,172),('t5',180,190),('t6',198,226),('t7',250,276),('t8',318,352),('t9',378,408),('t10',408,CUT)]
def frame(o_):
    i=rt.seq[o_]
    if i>=CUT:
        im=np.full((N,N,3),(.035,.04,.055),np.float32)
        for k,a,l in(('e1',470,5),('e2',501,7)):
            if i>=a:o=OV[k];al=o[...,3:]*min(1,(i-a+1)/l);im=im*(1-al)+o[...,:3]*al
        return (np.clip(im,0,1)*255+.5).astype(np.uint8)
    f=min(i,TOT-1);g=seen[mf.key(f)];p=f'{DIR}/{g:04d}.png'
    if not os.path.exists(p):
        if 'ALLOW' not in os.environ:raise SystemExit('missing '+p)
        p=min(glob.glob(DIR+'/[0-9][0-9][0-9][0-9].png'),key=lambda q:abs(int(os.path.basename(q)[:4])-g))
    g_=0;im=np.asarray(Image.open(p).convert('RGB').resize((N,N),Image.LANCZOS)).astype(np.float32)/255
    s=fn(f)
    if s['d']<0:im=im**.80*1.12
    else:q=max(0,min(1,(.9-s['d'])/.5));im=im**(1-.17*q)*(1+.12*q)
    im=im+np.random.default_rng(o_).standard_normal((N//2,N//2)).repeat(2,0).repeat(2,1)[...,None]*.011
    for k,a,b in E:
        if a<=i<b:o=OV[k];al=o[...,3:]*min(1,(i-a+1)/2);im=im*(1-al)+o[...,:3]*al
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[2]=='all':
        from multiprocessing import Pool
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{N}x{N}','-r','24','-i','-','-i',f'sm7{rt.V}.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[3]],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for x in p.imap(frame,range(rt.LEN),chunksize=4):e.stdin.write(x.tobytes())
        e.stdin.close();e.wait()
    else:
        fs=[int(x) for x in sys.argv[2].split(',')];c=6;o=Image.new('RGB',(330*c,330*-(-len(fs)//c)))
        for j,i in enumerate(fs):o.paste(Image.fromarray(frame(i)).resize((330,330)),(j%c*330,j//c*330))
        o.save('pm8.png')
