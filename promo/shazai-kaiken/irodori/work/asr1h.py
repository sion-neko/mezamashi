import glob,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',compute_type='int8',cpu_threads=4)
for f in sorted(glob.glob('one_h/*.f32')):
    s,i=m.transcribe(np.fromfile(f,'float32'),language='ja',beam_size=5)
    print(f.split('/')[-1],round(i.duration,2),''.join(x.text for x in s),flush=True)
