import json,subprocess,numpy as np,librosa,soundfile as sf,shutil
src={1:('Q3',1.0,.14),2:('U3',1.0,.12),3:('N03_2',1.0,.1),4:('A05_1',1.25,.1),5:('A01_1',1.1,'first'),7:('N07_2',1.08,.13)}
D=json.load(open('vo_A.json'))
for k in(8,9,10,11):shutil.copy(f'vo/A{k:02d}.wav',f'vo/C{k:02d}.wav')
for k,(n,t,g) in src.items():
    y,r=sf.read(f'../tts/{n}.wav');y=y if y.ndim==1 else y[:,0];iv=librosa.effects.split(y.astype(np.float32),top_db=34,hop_length=240,frame_length=1024);p=int(.03*r)
    if g=='first':iv=iv[:1];g=0
    o=[]
    for i,(a,b) in enumerate(iv):
        s=y[max(0,a-p):b+p].copy();m=int(.012*r);s[:m]*=np.linspace(0,1,m);s[-m:]*=np.linspace(1,0,m);o.append(s)
        if i<len(iv)-1:o.append(np.zeros(max(0,int(min(g,(iv[i+1][0]-b)/r)*r)-2*p)))
    sf.write('t.wav',np.concatenate(o),r);f=f'vo/C{k:02d}.wav';subprocess.run(['ffmpeg','-v','error','-y','-i','t.wav','-af',f'atempo={t}','-ar','48000','-ac','1',f]);D[str(k)]=len(sf.read(f)[0])/48000
json.dump(D,open('vo_C.json','w'));print({k:round(v,2) for k,v in D.items()})
