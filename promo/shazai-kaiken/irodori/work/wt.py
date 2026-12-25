import numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',compute_type='int8',cpu_threads=2)
for f in('one_h/news_2.f32',):
    s,_=m.transcribe(np.fromfile(f,'float32'),language='ja',word_timestamps=True);print(f,[(w.word,round(float(w.start),2),round(float(w.end),2)) for x in s for w in x.words])
