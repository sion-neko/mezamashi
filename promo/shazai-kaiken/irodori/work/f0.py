import glob,numpy as np,soundfile as sf,torch,torchaudio
for d in('kaiken','anime'):
  for f in sorted(glob.glob(f'../out/{d}/*.wav')):
    a,r=sf.read(f);a=a if a.ndim==1 else a.mean(1)
    a=a[::3];r//=3;n=640;F=[]
    for i in range(0,len(a)-2*n,320):
      x=a[i:i+2*n];
      if np.sqrt((x**2).mean())<.03: continue
      c=np.correlate(x,x,'full')[2*n-1:];lo,hi=r//600,r//70;k=lo+c[lo:hi].argmax()
      if c[k]>.5*c[0]:F.append(r/k)
    F=np.array(F);print(d,f.split('/')[-1],'median Hz',round(np.median(F)),'spread(semitones)',round(12*np.log2(np.percentile(F,90)/np.percentile(F,10)),1))
