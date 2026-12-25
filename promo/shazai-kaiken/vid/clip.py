import varC,tl,sys,subprocess,numpy as np
from multiprocessing import Pool
a=tl.G0-24;b=tl.F(tl.V['nar']+tl.DUR['nar'])+4
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','24','-i','-','-ss',str(a/24),'-t',str((b-a)/24),'-i','k.wav','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
with Pool(2) as q:
    for f in q.imap(varC.frame,range(a,b),chunksize=4):p.stdin.write(np.ascontiguousarray(f).tobytes())
p.stdin.close();p.wait()
