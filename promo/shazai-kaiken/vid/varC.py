import sys,math,subprocess,numpy as np,comp,tl
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFilter
from tl import F,V,G0,TOT
comp.TT=[t for t in comp.TT if t[0] not in('g2','g3')];n=F(V['nar']);e=F(V['end']);M=n-16   # match move starts
from end import LG,LC,LH,LS,BG
FULL=Image.open('icon_new.png').convert('RGB');S=.655;OX,OY=212,6;CX,CY=664*S+OX,722*S+OY;RR=226*S
_f=np.asarray(FULL);FA=Image.fromarray(np.dstack([_f,np.where(np.abs(_f.astype(int)-np.array(BG)).sum(2)>3,255,0).astype(np.uint8)]),'RGBA')
L=lambda k:Image.open(f'ov/{k}.png').convert('RGBA');NM,LN,L1=L('nameC'),L('lineC'),L('lineC1');lw=F(V['last'])
def put(im,l,dx=0,dy=0,rot=0,s=1):
    l=l.rotate(rot,Image.BICUBIC,center=(560,960)) if rot else l;w=int(1024*S);l=l.resize((w,w),Image.LANCZOS)
    if s!=1:c=Image.new('RGBA',(1080,1080));c.paste(l,(OX,OY));l=c.transform((1080,1080),Image.AFFINE,(1/s,0,CX-CX/s,0,1/s,CY-CY/s),Image.BICUBIC);im.paste(l,(0,0),l);return
    im.paste(l,(OX+int(dx),OY+int(dy)),l)
sm=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x)));C0=(540,528);R0=94
HC=comp.xf(Image.open('hi_clock.png').convert('RGBA'),'I',M-1,tl.I0);_a=np.asarray(HC).astype(np.float32);_a=np.dstack([_a[...,:3]*1.06,_a[...,3]]);HC=Image.fromarray(np.clip(_a,0,255).astype(np.uint8))
import json
_p=json.load(open('hi.json'));_z=1.035+.0008*(M-1-tl.I0);C0=(540+(_p[0]*1080-540)*_z,540+(_p[1]*1080-540)*_z);R0=_p[2]*_z
def frame(i):
    if i<M:return comp.frame(i)
    u=i-M
    if u<14:   # yellow opens up behind 8:00, then the clock settles to the icon's size and place
        im=Image.fromarray(comp.frame(M-1));p=sm((u-4)/9);z=1+(RR/R0-1)*p;cx=C0[0]+(CX-C0[0])*p;cy=C0[1]+(CY-C0[1])*p
        q=sm((u+1)/8);m=Image.new('L',(1080,1080),0);R=R0*.8+1150*q*q;ImageDraw.Draw(m).ellipse((C0[0]-R,C0[1]-R,C0[0]+R,C0[1]+R),fill=255);im.paste(BG,(0,0,1080,1080),m)
        hc=HC.transform((1080,1080),Image.AFFINE,(1/z,0,C0[0]-cx/z,0,1/z,C0[1]-cy/z),Image.BICUBIC);ha=np.asarray(hc.getchannel('A')).copy();ha[640:]=(ha[640:]*(np.asarray(m)[640:]/255.)).astype(np.uint8);im.paste(hc,(0,0),Image.fromarray(ha));return np.asarray(im)
    u-=14;im=Image.new('RGB',(1080,1080),BG);g=max(0,u-3);x=min(1,g/7);k=1-(1-x)**3;ov=26*math.sin(math.pi*min(1,g/11)) if g else 0;w=i-e
    talk=tl.EN['end'][w] if 0<=w<len(tl.EN['end']) else 0;rot=(3 if i%4<2 else -3)*(talk>.25)
    if x<1:   # clock alone, then the ghost pops up behind it
        put(im,LS)
        if g:put(im,LG,s=min(1,max(.35,k)))
        put(im,LC,s=1+.10*math.sin(math.pi*min(1,u/6)))
        if x>.6:put(im,LH)
    else:
        s=1+.05*math.sin(math.pi*min(1,(g-7)/6))+.035*talk;put(im,FA,rot=rot*.6+math.sin(i*.12)*.5,s=s) if talk>.02 or g<14 else put(im,FA,rot=math.sin(i*.12)*.5)
        if talk>.25:
            d=ImageDraw.Draw(im);bx,by=CX+150,CY-196   # little ring marks by the bell: the clock is the one talking
            for an in(-62,-36,-10):
                c_,s_=math.cos(math.radians(an)),math.sin(math.radians(an));d.line([(bx+c_*34,by+s_*34),(bx+c_*68,by+s_*68)],fill=(74,59,42),width=11)
    for l,t,z in((NM,n+2,TOT),(L1,e+F(.5),e+F(2.0)),(LN,e+F(2.0),TOT)):
        v=i-t
        if v>=0 and i<z:s=1+.12*math.exp(-v/2.2)*math.cos(v*.9);o=l.transform((1080,1080),Image.AFFINE,(1/s,0,540-540/s,0,1/s,860-860/s),Image.BICUBIC);im.paste(o,(0,0),o)
    return np.asarray(im)
if __name__=='__main__':
    if sys.argv[1]=='t':
        fs=[int(x) for x in sys.argv[2].split(',')];o=Image.new('RGB',(1800,1080));[o.paste(Image.fromarray(np.asarray(frame(f))).resize((360,360)),(j%5*360,j//5*360)) for j,f in enumerate(fs)];o.save('p.png');sys.exit()
    a=int(sys.argv[2]) if len(sys.argv)>2 else tl.K0;OUT=sys.argv[3] if len(sys.argv)>3 else 'end_C.mp4';p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','24','-i','-','-ss',str(a/24),'-i','k.wav','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
    with Pool(4) as q:
        for x in q.imap(frame,range(a,TOT),chunksize=4):p.stdin.write(np.ascontiguousarray(x).tobytes())
    p.stdin.close();p.wait()
