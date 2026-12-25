import numpy as np,sys
n=4;src=open('../w/snd.py').read().split("AL=ld(")[0];exec(src)
import mf,rt2 as rt
from rt2 import mp
T=rt.LEN/24;m=M(T+.01)
def ding(f,d=.10):
    k=int(R*.6);t=np.arange(k)/R;return sum(a*np.sin(6.2832*f*r*t+i)*np.exp(-t/(d*q)) for i,(r,a,q) in enumerate([(1,.6,1.6),(2.01,.8,1.2),(2.74,.5,1),(3.9,.4,.7),(5.4,.25,.5)]))*np.minimum(1,t/.0008)
def bell(a,b,f,g=.15):
    t=mp(a)
    while t<mp(b)-.01:m.add(ding(f,.16),t,g*(.8+.2*rng.random()));m.add(ding(f*1.19,.16),t+.021,g*.8);t+=.043
def clap(f,g=1):t=mp(f);m.add(thud(.12,120,.03) if n<0 else sosfilt(butter(2,900,'low',fs=R,output='sos'),rng.standard_normal(int(R*.12)))*np.exp(-np.arange(int(R*.12))/R/.022),t,.55*g);m.add(noise(.05,1500,6000,.008),t,.18*g)
def cloth(f,l,g=.25):
    k=int(R*l/24);t=np.linspace(0,1,k);m.add(sosfilt(butter(2,[500,4200],'band',fs=R,output='sos'),rng.standard_normal(k))*np.sin(np.pi*t)**2*(1+.5*np.sin(t*40)),mp(f),g*.5)
def wood(f,g=.4):
    k=int(R*.2);t=np.arange(k)/R;m.add((np.sin(6.2832*190*t)*np.exp(-t/.03)+.5*np.sin(6.2832*430*t)*np.exp(-t/.018))*np.minimum(1,t/.001),mp(f),g);m.add(ding(1500,.05),mp(f)+.004,.03*g/.4)
def tick(a,b,g=.05):
    t=mp(a);i=0
    while t<mp(b):m.add(noise(.02,2500+700*(i%2),7000,.003),t,g*4);t+=.5;i+=1
def bird(f):
    for i in range(3):m.add(sw(3300+300*(i%2),4300,.09),mp(f)+i*.16,.035)
def off(f):m.add(noise(.03,1200,5000,.004),mp(f),.5);m.add(noise(.03,800,4000,.004),mp(f)+.07,.35)
FQ=dict(zip(['7:40','7:50','8:00','8:03','8:05','8:10'],[760,900,820,1010,700,660]))
b=sosfilt(butter(2,[90,400],'band',fs=R,output='sos'),rng.standard_normal(len(m.b)));m.b+=b*.010
tick(0,226,.045)
for t,a,b_ in mf.RI:
    if a<900:bell(a,b_,FQ[t],.13)
    clap(mf.HIT[t],.9)
for f,l in((11,9),(26,11),(67,8),(80,9),(105,8),(118,9),(146,8),(168,8),(187,7),(207,13)):cloth(f,l,.22)
def snore(f):
    k=int(R*.8);t=np.arange(k)/R;m.add(sosfilt(butter(2,[90,520],'band',fs=R,output='sos'),np.sign(np.sin(6.2832*62*t+2*np.sin(6.2832*3*t))))*np.sin(np.pi*t/.8)**2,mp(f),.16)
snore(200);bird(230);bird(262)
def ping(f,f0,g):m.add(mar(f0,.35),mp(f),g)
ping(248,330,.30);ping(251,247,.30)
tick(278,376,.075);bell(288,mf.SH,820);clap(mf.SH,.9);cloth(296,9,.22);cloth(312,11,.22)
m.add(thud(70,.35),mp(mf.SNAP),.9);m.add(ding(1900,.2),mp(mf.SNAP),.12)
for i in range(9):
    f=406+i*(4 if i>3 else 5);m.add(thud(62,.09),mp(f),.42);m.add(thud(55,.07),mp(f)+.07,.25)
cloth(mf.JUMP-1,13,1.0);m.add(sw(300,900,.18),mp(mf.JUMP),.10);
for f in(449,454,459):m.add(thud(66,.10),mp(f),.55);m.add(thud(58,.08),mp(f)+.07,.35)
q=int(mp(462)*R);z=int(.012*R);m.b[q-z:q]*=np.linspace(1,0,z);m.b[q:]=0
ping(470,392,.30);ping(473,523.25,.32);ping(501,659.25,.26);ping(504,783.99,.26)

import json
from scipy.io import wavfile
rng2=np.random.default_rng(5);n_=int(R*.35);ir=rng2.standard_normal(n_)*np.exp(-np.arange(n_)/R/.075);ir=sosfilt(butter(2,[300,4500],'band',fs=R,output='sos'),ir);ir/=np.sqrt((ir**2).sum())
G={1:.30,2:.30,3:.30,4:.27,5:.25,6:.20,7:.44,8:.30,9:.36,10:.50,11:.36}
for k,s0 in rt.S.items():
    r_,v=wavfile.read(f'vo/{rt.V}{k:02d}.wav');assert r_==R,(r_,R);v=v.astype(float)
    v=v/np.sqrt(np.mean(v[np.abs(v)>.1*np.abs(v).max()]**2))*G[k]*.55
    wet=0 if k==11 else .16 if k!=10 else .10
    w=np.concatenate([v,np.zeros(n_)])+wet*np.append(np.convolve(v,ir),0.) if wet else v
    t0=mp(s0);i0=int(t0*R);j0=min(len(m.b),i0+len(w))
    env=np.ones(j0-i0+int(.2*R));env[:]=.6;e=env[:len(m.b)-i0];m.b[i0:i0+len(e)]*=e   # duck the rest under the voice
    m.b[i0:j0]+=w[:j0-i0]
fin(m,T,f'sm7{rt.V}.wav',-17)
