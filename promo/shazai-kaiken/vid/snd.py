import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
import tl;from tl import V,C,TOT,F,G0,E20
R=48000;T=TOT/24;rng=np.random.default_rng(5);n=int(T*R)+R;vo=np.zeros(n);fx=np.zeros(n)
def add(b,x,t,g=1):
    i=int(t*R);x=x[:max(0,n-i)];b[i:i+len(x)]+=x*g
def noise(d,lo,hi,tau):
    k=int(d*R);return sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),rng.standard_normal(k))*np.exp(-np.arange(k)/R/tau)
def ding(f,d=.1,l=.9):
    t=np.arange(int(R*l))/R;return sum(a*np.sin(6.2832*f*r*t+i)*np.exp(-t/(d*q)) for i,(r,a,q) in enumerate([(1,.6,1.6),(2.01,.8,1.2),(2.74,.5,1),(3.9,.4,.7),(5.4,.25,.5)]))*np.minimum(1,t/.0008)
def shut(t,g):add(fx,noise(.03,2500,9000,.004),t,g);add(fx,noise(.04,1500,7000,.006),t+.055,g*.7)
for k,x in C.items():add(vo,x,V[k],.7 if k=='scream' else 1)
rm=noise(.35,300,5000,.08);rm/=np.sqrt((rm**2).sum());dry=vo.copy();g=int((G0/24)*R);dry[int(tl.K0/24*R):g]=0;dry[int((V['nar']-.3)*R):]=0   # small room for the hall only
vo=vo+fftconvolve(dry,rm)[:n]*.16
b=sosfilt(butter(2,[120,700],'band',fs=R,output='sos'),rng.standard_normal(n));g=int(tl.K0/24*R);b[g:]*=np.exp(-np.arange(n-g)/R/.15);b[:tl.O*2000]*=.15;fx+=b*.012
for q in tl.FL:shut(q/24,.45)
for a,b_,c,lo,hi in((tl.o+.4,tl.B0/24,24,.06,.2),(tl.B0/24+.2,E20/24,22,.02,.06),(E20/24,tl.K0/24-.1,16,.06,.2)):
    for _ in range(c):shut(rng.uniform(a,b_),rng.uniform(lo,hi))
for f,p in((V['a1']+1.5,1010),(V['a2']+1.3,900),(V['q1']+tl.DUR['q1']-.1,820),(V['q2']+tl.DUR['q2']-.1,760),(V['a25']+.9,1100)):add(fx,ding(p,.05),f,.045)  # startled hop
for i in range(5):add(fx,noise(.09,500,2500,.03),E20/24+.25+i*.07,.2)
def thud(g,t,f=75):
    x=np.arange(int(.35*R))/R;add(fx,np.sin(6.2832*(f*x+18*(1-np.exp(-x/.03))*.05))*np.exp(-x/.09)+.0,t,g)
k=tl.K0/24   # behind the card: whacks, bells flying, gears falling, then silence
for j,t in enumerate((.18,.62,1.0,1.30,1.62)):
    thud(.42,k+t,70+j*9);add(fx,noise(.22,300,4200,.05),k+t,.55);add(fx,ding(620+j*135,.16,1.2),k+t+.01,.10);add(fx,noise(.12,3000,10000,.02),k+t+.05,.3)
for i in range(16):add(fx,ding(rng.uniform(1500,3600),.03,.3),k+1.7+rng.exponential(.28),rng.uniform(.01,.03))
for i,q in enumerate((17,19,21,24,27,30,34)):add(fx,ding(1500+90*(i%3),.02,.2),k+q/24,.022)   # the gear trundles past, then falls flat
add(fx,ding(1250,.09,.8),k+46/24,.07);add(fx,ding(1330,.05,.4),k+50/24,.03)
s=G0/24
for i in range(5):add(fx,ding(2300,.03,.3),s+.35+(1-.62**i)*.9,.03*.7**i)     # one last bolt rolling
for i in range(4):add(fx,noise(.03,1500,6000,.008),s+.55+i*.09,.05)
def pl(m,t,g):
    f=440*2**((m-69)/12);x=np.arange(int(1.6*R))/R;add(fx,(np.sin(6.2832*f*x)+.35*np.sin(12.5664*f*x)*np.exp(-x/.12))*np.exp(-x/.42)*np.minimum(1,x/.004),t,g)
PT=2.0;M=(F(V['nar'])-16)/24;w=noise(.6,300,3500,9);w*=np.sin(np.linspace(0,np.pi,len(w)))**2;add(fx,w,M,.22)
def pop(t,g):
    x=np.arange(int(.12*R))/R;add(fx,np.sin(6.2832*(380*x+2600*x*x))*np.exp(-x/.035)*np.minimum(1,x/.002),t,g)
pop(M+14/24,.10);pop(M+18/24,.16);pop(V['end']+.5,.08);pop(V['end']+PT,.11)
s=V['nar']-.1;L=int((V['end']+tl.DUR['end']-.1-s)/.25)
for i in range(L):
    ch=[(60,67,72,76),(57,64,69,72),(65,69,72,77),(67,71,74,79)][(i//4)%4];pl(ch[i%4],s+i*.25,.026)
for m in(60,67,72,76,84):pl(m,s+L*.25,.03)
for i,q in enumerate((79,79,79,84)):
    f=440*2**((q-69)/12);x=np.arange(int(.5*R))/R;add(fx,sum(np.sin(6.2832*f*h*x)/h**1.4 for h in(1,2,3,5))*np.exp(-x/(.07 if i<3 else .22))*np.minimum(1,x/.002),.0+i*.11,.10)
thud(.35,.33,60);thud(.4,tl.SLAM/24,58);add(fx,noise(.3,200,3000,.07),tl.SLAM/24,.35)
w=noise(.35,400,6000,9);w*=np.sin(np.linspace(0,np.pi,len(w)))**2;add(fx,w,tl.o-.2,.22)
m=vo+fx;m=m[:int(T*R)];f=int(.4*R);m[-f:]*=np.linspace(1,0,f);m*=min(1.6,.89/abs(m).max());print('sec',len(m)/R,'peak',abs(m).max(),'voice rms',np.sqrt((vo[abs(vo)>.01]**2).mean()),'fx rms',np.sqrt((fx**2).mean()));sf.write('k_raw.wav',m,R)
