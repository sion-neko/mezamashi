import math
T=['7:40','7:50','8:00','8:03','8:05','8:10'];FPS=24
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
SH={'A':(0,84),'B':(84,190),'C':(190,240),'D':(240,300),'E':(300,424)};TOT=424
CAM={'A':((0,-3.05,.66),(0,0,.07),46),'B':((-.10,-1.55,.40),(-.165,0,.135),50),'C':((.30,-1.55,.38),(.255,0,.135),50),'D':((.86,-1.5,.40),(.97,0,.135),50),'E':((0,-2.95,.54),(0,0,.085),45)}
B_ANS=136;E_ANS=344;E_TURN=378
def talk(u):u=u%8;return .035*math.sin(u/8*2*math.pi),(.18 if u%4<2 else -.18)
def pose(f):
    """returns shot, {clock:(pitch,yaw,hammer)}"""
    s=[k for k,(a,b) in SH.items() if a<=f<b][0];u=f-SH[s][0];P={t:[0,0,0] for t in T}
    if s=='A':
        d=dict(zip(T,(10,11,9,12,11,21)))
        for t in T:x=(u-d[t])/13;P[t][0]=.74*sm(x)+(.03*math.sin((u-d[t]-13)*.7)*math.exp(-(u-d[t]-13)/4) if x>1 and u-d[t]<27 else 0)
    if s=='B':
        v=f-B_ANS;P['8:00'][0]=-.05*sm((u-8)/6)*(1-sm(v/5))
        if v>=0:
            if v<40:a,h=talk(v);P['8:00'][0]+=a;P['8:00'][2]=h
            P['8:00'][1]=.55*sm((v-14)/7);P['8:03'][1]=-.0+(.0)
            P['8:03'][1]=-.4*sm((v-22)/5)*(1-sm((v-38)/6))
    if s=='C':
        P['8:00'][1]=.45
        if 4<=u<38:a,h=talk(u-4);P['8:03'][0]=a;P['8:03'][2]=h
        P['8:03'][1]=.55*sm((u-14)/7);P['8:05'][1]=.6*sm((u-28)/6)
    if s=='D':
        P['8:05'][1]=.5
        P['8:10'][1]=.62*sm((u-5)/7)-.62*sm((u-20)/6)
        if 22<=u<54:a,h=talk(u-22);P['8:10'][0]=a;P['8:10'][2]=h
    if s=='E':
        v=f-E_ANS
        if 0<=v<24:a,h=talk(v);P['8:00'][0]=a;P['8:00'][2]=h
        w=f-E_TURN
        for i,t in enumerate(T):
            if t!='8:00':P[t][1]=(1 if i<2 else -1)*(.95 if t in('7:50','8:03') else .8)*sm((w-[2,0,0,1,3,6][i])/6)
        if 20<=w<28:P['8:00'][2]=.18 if w%4<2 else -.18
    return s,{t:tuple(round(x,3)+0. for x in p) for t,p in P.items()}
FL={'A':[27,36,45,58,72],'E':[400,410,419]}
def key(f):s,p=pose(f);return s+repr(sorted(p.items()))
