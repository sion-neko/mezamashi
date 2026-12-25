"""timeline: alarm man"""
import math
from films import sm,T,CX,ringst,path,rnd
XS=dict(zip(T,CX));SX=-.55
RI=[('7:40',4,22),('7:50',64,76),('8:00',104,114),('8:03',148,155),('8:05',172,178),('8:10',999,999)];HIT=dict(zip(T,(22,76,114,155,178,196)))
N912=226;SOLO=278;SH=308;SNAP=378;JUMP=440;TOT=488
def yw(s,x):return (-1 if x*s>.27 else 1)*s*1.0
def rest(f,s):return(f,(s*.315,-1.12,-.36),-s*math.pi,.0)
def hov(f,s,x):return(f,(x,-.06,.68),yw(s,x),.45)
def hit(f,s,x):return(f,(x,.0,.478),yw(s,x),-.05,1)
def hol(f,s,x):return(f,(x,.0,.478),yw(s,x),-.05)
def one(s,x,h,a=11,b=14):return[rest(h-a,s),hov(h-3,s,x),hit(h,s,x),hol(h+4,s,x),rest(h+b,s)]
KL=[one(-1,XS['7:40'],22),one(-1,XS['7:50'],76,9,13),one(-1,XS['8:00'],114,9,13),one(-1,SX,SH,11,15)]
x3,x5,x8=XS['8:03'],XS['8:05'],XS['8:10']
KR=[[rest(146,1),hov(152,1,x3),hit(155,1,x3),hol(167,1,x3),hov(175,1,x5),hit(178,1,x5),hol(186,1,x5),hov(193,1,x8),hit(196,1,x8),hol(206,1,x8),rest(220,1)]]
def arms(f):
    o={}
    for s,L in((-1,KL),(1,KR)):
        o[s]=None
        for K in L:
            p=path(K,f)
            if p:o[s]=p
    return o
WIDE=((0,-3.35,.62),(0,-.5,-.062),53.);CLOSE=((0,-3.35,.40),(0,-.8,-.165),92.)
def lerp(a,b,q):return a+(b-a)*q
def cam(f):
    if f<SOLO:q=0
    elif f<SNAP:q=sm((f-336)/(SNAP-8-336))
    elif f<JUMP:q=1+.10*min(1,(f-SNAP)/3)
    else:q=0
    return tuple(tuple(lerp(a,b,q) for a,b in zip(U,V)) for U,V in zip(WIDE[:2],CLOSE[:2]))+(round(lerp(WIDE[2],CLOSE[2],q),2),)
def st(f):
    solo=f>=SOLO;br=round(.006*math.sin((f//3)*3*.10),4)
    s=dict(c={},arm=arms(f),face='flat',head=[0,0,0,br],pup=(0,0),rise=0,d=.2,cam=cam(f))
    if not solo:
        for (t,a,b) in RI:s['c'][t]=[XS[t]]+list(ringst(f,a,b,HIT[t]))
        ring=any(a<=f<b for _,a,b in RI);s['d']=round(.20+.18*(f//12*12)/226,3)
        if ring:s['face']='nng';s['head'][1]=.03*(1 if f%2 else -1)
        for t,z in zip(T,(64,104,148,172,186,0)):
            h=HIT[t]
            if h+3<=f<z:q=sm((f-h-3)/7);s['face']='smug';s['head'][2]=.09*q;s['head'][0]=-.03*q
        if 186<=f<N912:s['face']='sleep';s['head'][2]=.09+.07*sm((f-186)/14)
        if f>=N912:
            s['d']=1;s['face']='sleep' if f<N912+22 else 'wide';s['head'][2]=.16 if f<N912+22 else 0
    else:
        s['d']=.35;s['c']['8:00']=[SX]+list(ringst(f,SOLO+10,SH,SH))
        if SOLO+10<=f<SH:s['face']='nng';s['head'][1]=.03*(1 if f%2 else -1)
        if SH+3<=f<346:s['face']='smug'
        if SH+3<=f:q=sm((f-SH-3)/7)*(1-sm((f-352)/14));s['head'][2]=.09*q;s['head'][0]=-.03*q
        if f>=SNAP:
            s['face']='wide';u=f-SNAP;s['head'][3]=.022*math.exp(-u/2.5)*math.cos(u*1.1)
            if 404<=f<JUMP:v=f-404;s['pup']=(round(.009*math.sin(v*1.9),4),0);s['head'][1]=round(.012*math.sin(v*2.3),4)
        if f>=JUMP:
            u=f-JUMP;s['rise']=round(sm(u/5)*(1+.12*math.exp(-max(0,u-5)/3)*math.cos(max(0,u-5)*.9)) if u<22 else 1,3);s['d']=round(.35+.5*sm(u/12),2);s['head'][0]=.05
    return s
def key(f):return repr(rnd(st(f)))
