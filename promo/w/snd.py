import numpy as np,sys,json,subprocess
from scipy.signal import butter,sosfilt
R=48000;rng=np.random.default_rng(3)
def ld(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
class M:
    def __init__(s,T):s.b=np.zeros(int(T*R)+R)
    def add(s,a,t,g=1):
        i=int(t*R);n=min(len(a),len(s.b)-i)
        if n>0:s.b[i:i+n]+=a[:n]*g
def env(n,a=.004,d=.2):t=np.arange(n)/R;return np.minimum(1,t/a)*np.exp(-t/d)
def mar(f,d=.28):n=int(R*1.2);t=np.arange(n)/R;return (np.sin(6.2832*f*t)+.28*np.sin(6.2832*4*f*t)*np.exp(-t/.05)+.1*np.sin(6.2832*9.2*f*t)*np.exp(-t/.02))*env(n,.002,d)
def bl(f):n=int(R*.07);t=np.arange(n)/R;return np.sign(np.sin(6.2832*f*(1+.6*t)*t))*.35*env(n,.004,.025)+np.sin(6.2832*f*t)*.6*env(n,.004,.03)
def noise(d,lo,hi,dec):n=int(R*d);return sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),rng.standard_normal(n))*env(n,.001,dec)
def thud(f=90,d=.12):n=int(R*.4);t=np.arange(n)/R;return np.sin(6.2832*(f*t+30*.03*(1-np.exp(-t/.03))))*env(n,.002,d)
def slap():return np.concatenate([noise(.2,700,5000,.025)*1.5])+np.pad(thud(120,.05),(0,0))[:int(R*.2)]
def sw(f0,f1,d):n=int(R*d);t=np.arange(n)/R;f=f0*(f1/f0)**(t/d);return np.sin(6.2832*np.cumsum(f)/R)*np.sin(np.pi*t/d)
def hz(m):return 440*2**((m-69)/12)
def loop(m,a,b,bpm,chords,mel,g):
    q=60/bpm/2;i=0;t=a
    while t<b:
        c=chords[(i//8)%len(chords)]
        if i%4==0:m.add(mar(hz(c[0]-12),.35),t,g*1.0)
        if i%4==2:
            for n in c[1:]:m.add(mar(hz(n),.12),t,g*.4)
        k=mel[i%len(mel)]
        if k:m.add(mar(hz(k),.2),t,g*.62)
        t+=q;i+=1
def chord(m,ns,t,g,d=1.2):
    for i,n in enumerate(ns):m.add(mar(hz(n),d),t+i*.05,g)
def fin(m,T,out,lufs=-15):
    b=m.b[:int(T*R)];b[-int(.6*R):]*=np.linspace(1,0,int(.6*R))**1.3
    import tempfile;p='t.f32';b.astype(np.float32).tofile(p)
    e=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(R),'-ac','1','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    I=float(e.split('I:')[-1].split('LUFS')[0]);g=10**((lufs-I)/20);b=b*g;b=np.where(np.abs(b)>.6,np.sign(b)*(.6+.28*np.tanh((np.abs(b)-.6)/.28)),b)
    b.astype(np.float32).tofile(p);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','1','-i',p,'-ac','2',out]);print(out,T,'gain',round(g,2),'peak',abs(b).max())
AL=ld('/home/user/sion-neko/mezamashi/assets/sounds/mixkit-uplifting-flute-notification-2317.wav');AL/=abs(AL).max()
def talk(m,s,t,f,g=.3):
    k=0
    for c in s:
        if c not in ' \n…、？！!?ー'and k%2==0:m.add(bl(f*rng.uniform(.93,1.08)),t+.03+k/26,g)
        k+=1
C=[[60,64,67],[57,60,64],[65,69,72],[67,71,74]]
MEL=[76,0,72,74,0,72,67,0,72,0,69,72,0,69,64,0,69,0,72,77,0,76,72,0,74,0,71,74,79,0,74,0]
def ghost():
    B=[(3.2,2.9),(6.1,2.7),(8.8,3.2),(12,2.6),(14.6,2.6),(17.2,3.7)];T9=20.9;T1=24.3;TE=32.9;T=36.1;m=M(T)
    loop(m,.1,17.2+1.3,126,C,MEL,.17)
    for i in range(6):m.add(mar(hz([72,74,76,77,79,84][i]),.15),.35+i*.17,.35)
    L=['朝ですよーまあ、次もいるし','次の8:00さんが本番なんで','本番です…保険の人、いますよね？','後ろにあと2人いまーす','最後の人におまかせしまーす','じゃあ次の人…'];F=[520,610,430,680,580,480]
    for i,(s,e) in enumerate(B):
        if i<5:m.add(AL[:int(.6*R)]*np.linspace(1,0,int(.6*R)),s+.3,.22)
        talk(m,L[i],s+.34,F[i]);h=s+e-.42+.13;m.add(slap(),h,.75);m.add(sw(700,180,.28),h+.05,.22);m.add(sw(250,520,.2),s,.12)
    talk(m,'えっ、俺が最後！？',17.2+1.5,640,.4);m.add(sw(400,900,.18),17.2+1.45,.3)
    bird=ld('../v/dl/0222.mp3');bird/=abs(bird).max();w=bird[R*4:R*4+int(3.6*R)].copy();w[:R//3]*=np.linspace(0,1,R//3);w[-R//2:]*=np.linspace(1,0,R//2);m.add(w,T9-.1,.4)
    m.add(mar(hz(55),.6),T9+.1,.5);talk(m,'あ',T9+1.75,420,.5)
    t=T1
    for i in range(4):m.add(noise(.03,2000,6000,.006),t+.2+i*.5,.25)
    U=T1+2;talk(m,'次の人は…',U+.15,430);m.add(sw(400,900,.18),U+1.1,.3);talk(m,'俺しかいない！',U+1.15,470,.42)
    v=U+2.75;m.add(thud(70,.2),v,.8);m.add(AL,v+.1,.95);m.add(AL,v+.28,.45)
    talk(m,'起きてーーー！！'*2,v+.1,760,.4)
    for k in range(11):m.add(thud(85,.06),v+.3+k*.196,.45)
    m.add(sw(300,1300,.3),U+4.05,.45);m.add(noise(.5,300,3000,.15),U+4.05,.5)
    chord(m,[72,76,79,84],U+4.35,.5);loop(m,U+4.9,TE,126,C,MEL,.2);chord(m,[60,67,72,76,79,84],TE,.42,1.5);chord(m,[84,88],TE+.5,.2,1.2);fin(m,T,'g.wav')
def ex():
    A=[2.6];[A.append(A[-1]+d) for d in(2.1,2.3,3.4,2.3,2.3,1.1)];TW=A[6];T9=TW+2.1;T1=T9+2.3;TD=T1+1.9;TE=TD+4;T=TE+3.2;m=M(T)
    n=lambda k:hz(k)
    for t in np.arange(.2,TW,.46):m.add(mar(n(48 if int(t/.46)%4 else 43),.2),t,.28);m.add(noise(.03,4000,9000,.008),t+.23,.12)
    def step(t,g=.5):m.add(thud(110,.03),t,g*.7);m.add(noise(.05,900,3500,.012),t,g*.5)
    def opn(t,k=0,g=.4):m.add(mar(n(76+k),.3),t,g);m.add(mar(n(81+k),.4),t+.09,g)
    def shut(t):m.add(thud(75,.12),t,.8);m.add(noise(.12,200,1500,.03),t,.6)
    TH=['まだ早い','次が8:00だし','ここで出る！','8:05でもいいか','8:10もあるし']
    for i in range(6):
        opn(A[i]-.1)
        for k in range(3 if i<5 else 5):step(A[i]+.06+k*.22)
        shut(A[i+1]-(.2 if i==5 else .15))
        if i<5:talk(m,TH[i],A[i]+(.45 if i==2 else .62),470,.25)
    for d in(1.05,1.25,1.8):step(A[2]+d)
    talk(m,'…あと3分いける',A[2]+1.7,470,.25)
    for k in(.05,.25):step(TW+k)
    m.add(sw(300,60,1.0),TW,.35);talk(m,'あれ、もうない',TW+.95,380,.25);m.add(mar(n(43),.9),T9+.35,.6);m.add(mar(n(49),.9),T9+.35,.35)
    for k in range(3):m.add(noise(.03,2000,6000,.006),T1+.3+k*.46,.25)
    opn(T1+1.6,0,.6);m.add(AL,T1+1.6,.55)
    for k in range(4):step(TD+.03+k*.14,.8)
    m.add(sw(300,1500,.35),TD+.05,.3);m.add(thud(60,.3),TD+.47,.9);chord(m,[60,67,72,76,79],TD+.47,.4,1.5);chord(m,[72,76,79,84],TD+1.35,.5,1)
    loop(m,TD+2.0,TE,126,C,MEL,.18);chord(m,[60,67,72,76,79,84],TE,.42,1.5);chord(m,[84,88],TE+.5,.2,1.2);fin(m,T,'e.wav')
ghost();ex()
