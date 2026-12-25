import math
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
T=['7:40','7:50','8:00','8:03','8:05','8:10'];CX=[(i-2.5)*.365 for i in range(6)];HID=(.12,-1.0,-.62)
def path(K,f):
    """K: (frame,(x,y,z),yaw,pitch) -> None when hidden"""
    if f<=K[0][0] or f>=K[-1][0]:return None
    for a,b in zip(K,K[1:]):
        if a[0]<=f<b[0]:
            q=(f-a[0])/(b[0]-a[0]);strike=len(b)>4;q=q**2.2 if strike else sm(q);m=lambda u,v:u+(v-u)*q
            p=[m(u,v) for u,v in zip(a[1],b[1])]
            if not strike and b[0]-a[0]>5:p[2]+=.12*math.sin(math.pi*q)*min(1,abs(a[1][0]-b[1][0])*3+.2*0)
            if a[1] is HID or b[1] is HID or a[1]==HID or b[1]==HID:p[1]-=.10*math.sin(math.pi*q)
            return tuple(p),m(a[2],b[2]),m(a[3],b[3])
H=lambda x:(x,-.06,.78);TOP=lambda x:(x,0,.505);SH=lambda x:(x,-.05,.075);Y=lambda x:.30-.30*x
def hov(f,x):return(f,H(x),Y(x),.55)
def hit(f,x):return(f,TOP(x),Y(x),-.08,1)
def hol(f,x):return(f,TOP(x),Y(x),-.08)
def pat(f,x):return(f,SH(x),Y(x),-.05,1)
def pah(f,x):return(f,SH(x),Y(x),-.05)
def hs(f,x):return(f,(x,-.08,.30),Y(x),.45)
def hid(f):return(f,HID,.2,.5)
def ringst(f,a,b,hitf=None):
    if a<=f<b:u=f-a;return (.03*math.sin(u*2.5),.05*(1 if u%2 else -1),.32*(1 if u%2 else -1))
    if hitf and 0<=f-hitf<6:u=f-hitf;return(-.07*math.exp(-u/2)*math.cos(u*1.6),0,0)
    return(0,0,0)
def base(ts,xs):return {t:[1,x,0,0,0,0,0] for t,x in zip(ts,xs)} # vis,x,y,z,rx,ry,ham
def br(f):return round(math.sin((f//4)*4*.11),2)
# ---------- film 1
R1=[(0,34),(60,80),(100,113),(126,131),(142,145),(999,999)];HT=[34,80,113,131,145,156]
K1=[hid(10),(21,(CX[1]+.1,-.12,.72),.2,.6),hov(29,CX[0]),hit(34,CX[0]),hol(41,CX[0]),hid(55)]
K1b=[hid(62),hov(76,CX[1]),hit(80,CX[1]),hol(85,CX[1]),(95,(.15,-.35,.15),.2,.35),(101,(.15,-.35,.17),.2,.4),hov(109,CX[2]),hit(113,CX[2]),hol(116,CX[2]),hov(122,CX[3]),(127,(CX[3],-.06,.82),Y(CX[3]),.62),hit(131,CX[3]),hol(134,CX[3]),hov(139,CX[4]),hit(145,CX[4]),hol(147,CX[4]),hov(152,CX[5]),hit(156,CX[5]),hol(163,CX[5]),hid(180)]
LX=-.86
K1c=[hid(250),hov(263,LX),hit(268,LX),hol(273,LX),hs(280,-.42),pat(284,-.42),pah(287,-.42),hs(292,.0),pat(296,.0),pah(299,.0),hs(306,.5),pat(310,.5),pah(314,.5),hs(322,-.1),pat(326,-.1),pah(341,-.1),hid(348)]
def day(u):return round(.3+.6*sm(u/9),2)
def f1(f):
    s=dict(c=base(T,CX),arm=None,d=0,lamp=0,sit=0,br=br(f),grip=False,wig=0)
    if f<186:
        s['d']=round(.05+.25*(f//12*12)/186,3);s['arm']=path(K1,f) or path(K1b,f)
        for t,(a,b),h in zip(T,R1,HT):s['c'][t][4:]=ringst(f,a,b,h)
    elif f<234:s['d']=1
    else:
        s['d']=day(f-347);s['c']=base(['8:00'],[LX]);s['c']['8:00'][4:]=ringst(f,246,268,268);s['arm']=path(K1c,f);s['sit']=sitk(f-347)
    return s
def sitk(u):return 0 if u<=0 else round(sm(u/6)*(1+.10*math.exp(-max(0,u-6)/3)*math.cos(max(0,u-6)*.9)) if u<18 else 1,3)
# ---------- film 2
R2=[(12,30),(46,60),(76,90),(102,111),(120,127),(135,141)]
def f2(f):
    s=dict(c=base(T,CX),arm=None,d=0,lamp=0,sit=0,br=br(f),grip=False,wig=0)
    if f<186:
        s['d']=round(.05+.25*(f//12*12)/186,3)
        for t,(a,b) in zip(T,R2):
            s['c'][t][4:]=ringst(f,a,b)
            if f>=b:s['c'][t][0]=1 if f<b+9 and (f-b)//2%2 else 0
            if b-3<=f<b+3:s['wig']=round(math.sin((f-b+3)*1.05),2)
    elif f<240:s['d']=1;s['c']={};s['sit']=sitk(f-206)
    else:s['d']=day(f-280);s['c']=base(['8:00'],[LX]);s['c']['8:00'][4:]=ringst(f,272,287);s['sit']=sitk(f-280)
    return s
# ---------- film 3
T3=['8:00','8:03','8:05','8:10','8:12','8:15','8:20'];X3=[(i-3)*.365 for i in range(7)];st=[2,42,76,102,122,138,152];du=[26,24,20,16,13,11,10]
def carry(f,a,n,x):
    """arm path + clock pos while placing; returns (arm,clockpos|None)"""
    K=[(a,HID,.2,.3),(a+n*.45,(x*.8+.05,-.45,.72),Y(x),.15),(a+n*.72,(x,-.02,.60),Y(x),-.02),(a+n*.85,(x,0,.525),Y(x),-.05),(a+n*.92,(x,0,.54),Y(x),-.05),(a+n*1.35,HID,.2,.4)]
    p=path(K,f);return p,(None if p is None or f>=a+n*.85 else (p[0][0],p[0][1],p[0][2]-.525))
OFF=184
def f3(f):
    s=dict(c={},arm=None,d=-1,lamp=1,sit=0,br=br(f),grip=True,wig=0)
    if f<204:
        for t,x,a,n in zip(T3,X3,st,du):
            p,q=carry(f,a,n,x)
            if p is not None and f>=a:s['arm']=p
            if f>=a+n*.85:s['c'][t]=[1,x,0,0,0,0,0]
            elif q:s['c'][t]=[1,q[0],q[1],q[2],0,0,0]
        if f>=OFF:s['lamp']=0
    elif f<256:s['d']=1;s['c']=base(T3,X3);s['sit']=sitk(f-228)
    elif f<348:
        u=f-256;p,q=carry(u,6,24,LX)
        if p:s['arm']=p
        if u>=6+24*.85:s['c']['8:00']=[1,LX,0,0,0,0,0]
        elif q:s['c']['8:00']=[1,*q,0,0,0]
        K=[(40,HID,.2,.3),(52,(.22,-.45,.62),.2,.15),(66,(.22,-.45,.62),.2,.15),(78,HID,.2,.3)]
        p=path(K,u)
        if p:s['arm']=p;s['c']['8:03']=[1,p[0][0],p[0][1],p[0][2]-.525,0,0,0]
        if u>=82:s['lamp']=0
    else:s['d']=day(f-364);s['lamp']=0;s['c']=base(['8:00'],[LX]);s['c']['8:00'][4:]=ringst(f,356,372);s['sit']=sitk(f-364)
    return s
FILM={1:(f1,380,T),2:(f2,320,T),3:(f3,396,T3)}
def rnd(o):
    if isinstance(o,(list,tuple)):return tuple(rnd(x) for x in o)
    if isinstance(o,dict):return tuple(sorted((k,rnd(v)) for k,v in o.items()))
    return round(o,3)+0. if isinstance(o,float) else o
def key(n,f):return repr(rnd(FILM[n][0](f)))
