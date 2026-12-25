import math,numpy as np
from voice import clips,env,LT
T=['7:40','7:50','8:00','8:03','8:05','8:10'];FPS=24
C=clips();EN={k:env(v) for k,v in C.items()};DUR={k:len(v)/48000 for k,v in C.items()}
F=lambda s:int(round(s*24))
# ---- voice starts (sec)
O=2*round(F(.15+DUR['news']+.1)/2);o=O/24;V={'news':.15};V['bow']=o+.5;B0=O+F(5.95)
V['q1']=B0/24+.25;B2=F(V['q1']+DUR['q1']+.45);V['a1']=B2/24+.2;C0=F(V['a1']+DUR['a1']+.25)
V['a2']=C0/24+.25;C1=F(V['a2']+DUR['a2']+.12);V['a25']=C1/24+.2;D0=F(V['a25']+DUR['a25']+.15);V['a3']=D0/24+.75;E0=F(V['a3']+DUR['a3']+.35)
V['q2']=E0/24+.25;F0=F(V['q2']+DUR['q2']+.45);V['a4']=F0/24+.5;E20=F(V['a4']+DUR['a4']+.1)
V['eh']=E20/24+.35;K0=F(V['eh']+DUR['eh']+1.35);V['scream']=K0/24+.10;G0=K0+F(2.6);V['last']=G0/24+1.4;V['nar']=V['last']+DUR['last']+1.0;V['end']=V['nar']+DUR['nar']+.3;TOT=F(V['end']+DUR['end']+1.3)
H0=G0+2*round((F(V['last'])-6-G0)/2);I0=H0;import os;TURN=I0+2*round((F(V['last']+LT)-7-I0)/2);BACK=I0+2*round((F(V['last']+DUR['last'])+2-I0)/2);SLAM=F(1.95);SH=[('N',0,O),('A',O,B0),('B',B0,B2),('B2',B2,C0),('C',C0,C1),('C2',C1,D0),('D',D0,E0),('E',E0,F0),('F',F0,E20),('E2',E20,K0),('K',K0,G0),('G',G0,H0),('I',I0,TOT)]
CAM={'H':((.30,-1.25,.37),(.39,0,.155),50),'I':((.10,-1.35,.34),(.10,0,.165),50),'N':((0,-3.05,.66),(0,0,.07),46),'C2':((.62,-1.5,.36),(.62,0,.15),50),'A':((0,-3.05,.66),(0,0,.07),46),'B':((-.06,-1.95,.44),(-.12,0,.13),50),'B2':((-.20,-1.45,.36),(-.10,0,.15),50),'C':((.32,-1.5,.36),(.27,0,.15),50),'D':((.90,-1.45,.38),(.95,0,.15),50),
 'E':((0,-2.95,.54),(0,0,.085),45),'F':((-.18,-1.18,.21),(-.1825,0,.165),50),'E2':((0,-2.95,.54),(0,0,.085),45),'K':((0,-2.95,.54),(0,0,.085),45),'G':((0,-2.45,.66),(0,0,.20),49)}
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
SPK={'a1':'8:00','a2':'8:03','a25':'8:05','a3':'8:10','a4':'8:00'}
def hopp(u,h=.05,n=7):return h*math.sin(math.pi*u/n) if 0<=u<=n else 0
def shot(f):return [s for s in SH if s[1]<=f<s[2]][0]
def pose(f):
    """animated on twos: {clock:[pitch,yaw,hammer,stretch,hop,roll]}"""
    s,a,_=shot(f);f=a+(f-a)//2*2;P={t:[0,0,0,1,0,0] for t in T}
    if s in('K','N'):return s,P
    if s in('G','H','I'):
        if s=='I':   # glances at what is left of 8:03, then turns to us
            q=sm((f-TURN+2)/14);r=sm((f-BACK+2)/8);P['8:00'][1]=round(.80*(1-q),3);P['8:00'][0]=round(.20*(q-r),3)
            u=f-F(V['last']);n=len(EN['last'])
            if 0<=u<n and q in(0,1) and r==0:P['8:00'][3]=1+.05*round(max(EN['last'][u:u+2])*3)/3
        if s=='G' and 12<=f-a<24:P['8:10'][2]=.35 if (f-a)%4<2 else -.35
        return s,P
    if s=='A':
        b=F(V['bow'])+8;d=dict(zip(T,(1,3,0,2,4,10)))
        for t in T:
            u=f-b-d[t];x=u/13;P[t][0]=.74*sm(x)+(.04*math.sin((u-13)*.7)*math.exp(-(u-13)/5) if x>1 and u<30 else 0)
            v=(f-F(V['bow']+2.69-.3))  # deeper on "moushiwake"
            P[t][0]+=.14*sm((v-d[t]*.5)/6)
    for k,t in SPK.items():
        u=f-F(V[k])
        if 0<=u<len(EN[k]) and s in('B2','C','C2','D','F'):
            e=max(EN[k][u:u+2]);e=round(e*3)/3
            P[t][3]=1+.10*e-.02;P[t][0]+=-.10*e;P[t][2]=(.2 if u%4<2 else -.2) if e>.3 else 0
            if k in('a1','a25','a3'):P[t][5]+=(.035 if u%4<2 else -.035)*(1 if e>.3 else .4)
    y=lambda t,v:P[t].__setitem__(1,P[t][1]+v)
    if s=='B':
        u=f-F(V['q1']+DUR['q1']-.12)   # everyone holds still while the reporter speaks, then flinches
        P['8:00'][4]=hopp(u);P['8:00'][0]=-.12*sm(u/4);P['8:03'][0]=-.06*sm((u-2)/4);P['7:50'][0]=-.06*sm((u-2)/4)
        for t,w in(('7:50',.35),('8:03',-.35)):y(t,w*sm((u-5)/6))
    if s=='B2':
        u=f-F(V['a1']);k=F(1.2);j=F(3.48)-8
        y('8:00',.62*sm((u-k)/7)-.40*sm((u-j)/6));y('8:03',-.35+.35*sm((u-k)/5))
        P['8:03'][4]=hopp(u-k-7,.06);P['8:03'][0]=-.12*sm((u-k-7)/4);P['8:00'][0]+=.28*sm((u-j-F(1.2))/9)
        y('7:50',.35)
    if s=='C':
        u=f-F(V['a2']);k=F(.95)
        y('8:00',.5);P['8:03'][4]=hopp(u,.05);y('8:03',.62*sm((u-k)/6));y('8:05',-.4*sm(u/6)+.4*sm((u-k-3)/5))
        P['8:05'][4]=hopp(u-k-8,.06);P['8:05'][0]=-.12*sm((u-k-8)/4)
    if s=='C2':
        u=f-F(V['a25']);k=F(.45);y('8:03',.62);y('8:05',-.35+.97*sm((u-k)/6));y('8:10',-.35*sm(u/6)+.35*sm((u-k-3)/5));P['8:10'][4]=hopp(u-k-10,.06)
    if s=='D':
        g=f-a;u=f-F(V['a3']);y('8:05',.6);y('8:10',.65*sm((g-1)/5)-.65*sm((g-13)/5))
        if u>=0:P['8:10'][3]-=.08*sm((u-F(1.9))/20);P['8:10'][0]+=.25*sm((u-F(2.7))/14)
    if s=='E':
        u=f-F(V['q2']+DUR['q2']-.1)
        for i,t in enumerate(T):P[t][4]=hopp(u-[2,1,0,1,2,4][i],.045);P[t][0]=-.1*sm((u-2)/5)
    if s=='F':
        u=f-F(V['a4']);j=F(2.48);P['8:00'][0]+=.22*(1-sm((u-j+3)/5));P['8:00'][5]*=0
        P['8:00'][4]=hopp(u-j,.05,8)
    if s=='E2':
        u=f-a
        for i,t in enumerate(T):
            if t!='8:00':y(t,(1 if i<2 else -1)*(.95 if t in('7:50','8:03') else .8)*sm((u-[5,3,0,4,6,13][i])/6))
        for i,t in enumerate(T):
            if t!='8:00':P[t][4]=hopp(u-9-i*.01-[2,1,0,1,2,3][i],.05)
        z=f-(K0-14);y('8:00',.75*sm(z/6));P['8:00'][0]+=.16*sm((z-4)/5)
    return s,P
FL=[O+F(x) for x in(.7,1.2,1.85,2.75,3.65,4.75)]+[E20+4,E20+16,E20+30]
def key(f):
    s,P=pose(f);return s+repr([(t,[round(x,3)+0. for x in v]) for t,v in P.items()])
if __name__=='__main__':
    print('TOT',TOT,round(TOT/24,2),{k:round(v,2) for k,v in V.items()});import collections
    seen={};[seen.setdefault(key(f),f) for f in range(TOT)];print('unique',len(seen),collections.Counter(shot(f)[0] for f in seen.values()));print(SH)
