# layers of the new icon: ghost, clock, arms, shadow
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy import ndimage as nd
A=np.asarray(Image.open('icon_new.png').convert('RGB')).astype(int);BG=tuple(int(x) for x in A[5,5]);yy,xx=np.mgrid[:1024,:1024]
d=np.abs(A-np.array(BG)).sum(2);r,b=A[...,0],A[...,2];yel=(r-b>120)&(d>24)&(yy>395)
face=(xx-664)**2/192**2+(yy-722)**2/192**2<1
c=yel|face|((A.max(2)<110)&(yy>420));l,n=nd.label(nd.binary_closing(c,iterations=2));clock=l==np.bincount(l[l>0]).argmax();clock=nd.binary_fill_holes(clock)
shadow=(yy>880)&(d>4)&~clock;l,n=nd.label((d>10)&~clock&~shadow);ghost=nd.binary_fill_holes(nd.binary_closing(l==np.bincount(l[l>0]).argmax(),iterations=2))&~clock
def grow(m,into,k):   # extend a layer underneath its neighbour so that small moves never open a gap
    core=nd.binary_erosion(m,iterations=3);dist,(iy,ix)=nd.distance_transform_edt(~core,return_indices=True);a=A.copy();new=into&(dist<k)
    a[~core]=A[iy[~core],ix[~core]];keep=m&~nd.binary_dilation(into,iterations=3);a[keep]=A[keep];return m|new,a
def lay(m,a,s=.8):
    o=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA');o.putalpha(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)));return o
gm,ga=grow(ghost,clock,60)
p=Image.new('L',(1024,1024),0);D=ImageDraw.Draw(p);D.polygon([(385,400),(470,385),(560,415),(600,470),(560,520),(470,500),(400,480)],fill=255);D.polygon([(612,370),(690,330),(800,330),(800,425),(720,450),(700,490),(625,480)],fill=255)
arm=ghost&(np.asarray(p)>0)&(A.min(2)>198);arm=nd.binary_opening(arm,iterations=2);
_o=lay(clock,A);LC=Image.new('RGBA',(1024,1024));_d=ImageDraw.Draw(LC)   # the parts the arms hide: button and the top of the left bell
_b=Image.new('RGBA',(1024,1024));ImageDraw.Draw(_b).rounded_rectangle((562,446,650,488),20,fill=(246,206,22,255));_b=_b.rotate(7,Image.BICUBIC,center=(606,467));LC.alpha_composite(_b)
_b=Image.new('RGBA',(1024,1024));ImageDraw.Draw(_b).ellipse((395,466,540,600),fill=(250,214,30,255));LC.alpha_composite(_b);LC.alpha_composite(_o)
LG,LH,LS=lay(gm,ga),lay(arm,A,.6),lay(shadow,A,2)
if __name__=='__main__':
    o=Image.new('RGB',(2048,1024),(90,130,200))
    for j,L in enumerate((LG,LC,LH)):o.paste(L.resize((680,680)),(j*683,0),L.resize((680,680)))
    o.save('w.png');im=Image.new('RGB',(1024,1024),BG)
    for L in(LS,LG,LC,LH):im.paste(L,(0,0),L)
    print('recomposed vs icon: mean',np.abs(np.asarray(im).astype(int)-A).mean().round(2),'px off>60',int((np.abs(np.asarray(im).astype(int)-A).sum(2)>60).sum()))
