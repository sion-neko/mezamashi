import numpy as np,os,sys,subprocess,math
from PIL import Image,ImageFilter,ImageDraw
BAN={}
import tl
LB=tl.LT
from tl import F,V,DUR,TOT,G0
N=1080;FR=os.environ.get('FR','fr');seen={};[seen.setdefault(tl.key(f),f) for f in range(TOT)]
e=lambda k:F(V[k]+DUR[k])
TT=[('bow1',tl.O,F(V['bow']+2.6)),('bow2',F(V['bow']+2.6),tl.B0),('q1',F(V['q1']),tl.B2),('a1a',F(V['a1']),F(V['a1']+3.12)),('a1b',F(V['a1']+3.12),tl.C0),('a2a',F(V['a2']),tl.C1),('a25',F(V['a25']),tl.D0),
('a3a',F(V['a3']),F(V['a3']+2.7)),('a3b',F(V['a3']+2.7),tl.E0),('q2',F(V['q2']),tl.F0),('a4a',F(V['a4']),F(V['a4']+2.44)),('a4b',F(V['a4']+2.44),F(V['eh'])),('eh',F(V['eh']),F(V['eh']+1.1)),('la',F(V['last']),F(V['last']+LB)),('lb',F(V['last']+LB),F(V['nar'])-19)]
OV={k:np.asarray(Image.open(f'ov/{k}.png').convert('RGBA')).astype(np.float32)/255 for k in['tag']+[t[0] for t in TT]+['k','clk','n1','n2']}
CONT={'lb','bow2','a1b','a2b','a3b'}
def src(f,fl=0):
    im=Image.open(f'{FR}/{seen[tl.key(f)]:04d}_{fl}.png').convert('RGB');s=tl.shot(f)[0]
    if False:
        c='A' if s=='A' else 'E'
        if (c,fl) not in BAN:BAN[c,fl]=Image.open(f'fr/ban_{c}_{fl}.png').convert('RGB')
        b=BAN[c,fl].resize(im.size);m=Image.new('L',im.size,0);w=im.width;m.paste(255,(0,0,w,int(w*(.337 if c=='A' else .318))));im.paste(b,(0,0),m.filter(ImageFilter.GaussianBlur(w*.004)))
    return im
def reporter():
    o=Image.new('RGBA',(1080,1400));o.paste(Image.open('rep.png').convert('RGBA').resize((1080,1080),Image.LANCZOS),(0,0));o.paste(o.crop((0,1076,1080,1077)).resize((1080,324)),(0,1076));return o.filter(ImageFilter.GaussianBlur(1.6))
def xf(im,s,i,a):
    w=im.width;k=.4 if s in('A','E','E2','G') else 1;z=1.035+{'A':.0002,'B':.0006,'B2':.0007,'C':.0008,'C2':.0008,'D':.0006,'F':.0014,'G':.0006,'H':.0012,'I':.0008}.get(s,0)*(i-a);v=w/z
    dx=(math.sin(i*.071)+.5*math.sin(i*.173+1))*.0045*w*k;dy=(math.sin(i*.058+2)+.5*math.sin(i*.207))*.0045*w*k;c,d=w/2+dx,w/2+dy
    return im.resize((N,N),Image.LANCZOS,box=(c-v/2,d-v/2,c+v/2,d+v/2))
RP=None
def frame(i):
    global RP
    if i<tl.O:
        b=src(tl.O).resize((1080,1080)).filter(ImageFilter.GaussianBlur(14));z=1.12+.0016*i;w=1080/z;b=b.resize((1080,1080),Image.BICUBIC,box=(540-w/2,430-w*.43,540+w/2,430+w*.57))
        im=np.asarray(b).astype(np.float32)/255*np.array([.42,.34,.40],np.float32);yy,xx=np.mgrid[:1080,:1080];st=((xx+yy*.5+i*9)%360<150)&((yy<150)|(yy>940));im[st]=im[st]*.35+np.array([.72,.02,.08],np.float32)*.65
        def ly(im,o,s,cy):
            l=Image.fromarray((o*255).astype(np.uint8)).transform((1080,1080),Image.AFFINE,(1/s,0,540-540/s,0,1/s,cy-cy/s),Image.BICUBIC);l=np.asarray(l).astype(np.float32)/255;return im*(1-l[...,3:])+l[...,:3]*l[...,3:]
        im=ly(im,OV['n1'],1+.06*math.exp(-i/3)*math.cos(i*.8),400);u=i-tl.SLAM
        if u>=0:im=ly(im,OV['n2'],1+.9*math.exp(-u/1.3) if u<8 else 1,797)
        if 0<=u<8:im=np.roll(im,(int(14*math.exp(-u/3)*math.cos(u*2.2)),0),(0,1))
        return (np.clip(im,0,1)*255).astype(np.uint8)
    if tl.K0<=i<G0:
        im=np.asarray(Image.open(f'kc/k{(i-tl.K0)//2*2:02d}.png').convert('RGB').resize((1080,1080),Image.LANCZOS)).astype(np.float32)/255;g=im.mean(2,keepdims=True);return (np.clip((g+(im-g)*1.35)*1.10,0,1)*255).astype(np.uint8)
    s,a,b=tl.shot(i);im=np.asarray(src(i)).astype(np.float32)/255;q=[q for q in tl.FL if 0<=i-q<3 and tl.shot(q)==tl.shot(i)]
    if q:fl=[1,.45,.15][i-q[0]];im=im*(1-fl)+np.asarray(src(q[0],1)).astype(np.float32)/255*fl
    im=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8));im=np.asarray(xf(im,s,i,a)).astype(np.float32)/255*1.06
    im=im+np.random.default_rng(i).standard_normal((N//2,N//2)).repeat(2,0).repeat(2,1)[...,None]*.012
    r0,r1=(F(V['q1']),F(V['q1']+DUR['q1'])) if s=='B' else (F(V['q2']),F(V['q2']+DUR['q2'])) if s=='E' else (0,0)
    if r1:
        if RP is None:RP=reporter()
        k='q1' if s=='B' else 'q2';u=i-a;v_=tl.EN[k][i-r0] if 0<=i-r0<len(tl.EN[k]) else 0;up=1-(1-min(1,(u+3)/7))**3;dy=int(700*(1-up)-16*v_+(48 if s=='E' else 0));o=np.asarray(RP.transform((1080,1080),Image.AFFINE,(1,0,66 if s=='E' else 0,0,1,-dy),Image.BILINEAR)).astype(np.float32)/255;im=im*(1-o[...,3:])+o[...,:3]*o[...,3:]
    for n,x,y in ([('tag',0,G0)] if s not in('A','E','E2') else [('clk',0,G0)])+TT:
        if x<=i<y:
            o=OV[n];al=o[...,3:]*(1 if n in CONT or n in('tag','clk') or x==tl.O else min(1,(i-x+1)/3))
            if s=='I' and n not in('tag','clk'):al=al.copy();al[:838]=0   # the card already says 8:00
            im=im*(1-al)+o[...,:3]*al
    if i>=TOT-8:im=im*(1-(i-TOT+9)/8)
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='all':
        from multiprocessing import Pool
        p_=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{N}x{N}','-r','24','-i','-','-i','k.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for x in p.imap(frame,range(TOT),chunksize=4):p_.stdin.write(x.tobytes())
        p_.stdin.close();p_.wait()
    else:
        fs=[int(x) for x in sys.argv[1].split(',')];o=Image.new('RGB',(400*4,400*-(-len(fs)//4)))
        for j,i in enumerate(fs):o.paste(Image.fromarray(frame(i)).resize((400,400)),(j%4*400,j//4*400))
        o.save('p.png')
