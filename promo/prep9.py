import numpy as np,soundfile as sf,subprocess
def mk(src,out,tempo,gaps):
    import librosa
    y,r=sf.read(f'../tts/{src}.wav');y=y if y.ndim==1 else y[:,0];iv=librosa.effects.split(y.astype(np.float32),top_db=34,hop_length=240,frame_length=1024);p=int(.04*r);o=[]
    for i,(a,b) in enumerate(iv):
        if i and (a-iv[i-1][1])/r>gaps+.08:
            o.append(y[prev:iv[i-1][1]+p]);o.append(np.zeros(int(max(0,gaps*r-2*p))));prev=a-p
        elif not i:prev=max(0,a-p)
    o.append(y[prev:iv[-1][1]+p])
    x=[]
    for s in o:
        s=s.copy();m=int(.01*r)
        if len(s)>2*m:s[:m]*=np.linspace(0,1,m);s[-m:]*=np.linspace(1,0,m)
        x.append(s)
    sf.write('t.wav',np.concatenate(x),r);subprocess.run(['ffmpeg','-v','error','-y','-i','t.wav','-af',f'atempo={tempo}','-ar','48000','-ac','1','-c:a','pcm_s16le',out]);print(out,round(len(sf.read(out)[0])/48000,2))
mk('W1','vo/C12.wav',1.22,.12);mk('X1','vo/C13.wav',1.12,.14);mk('Y1','vo/C14.wav',1.08,.16)
