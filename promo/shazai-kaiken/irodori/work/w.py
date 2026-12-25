import re,numpy as np
src=open('asr1.py').read();m=re.search(r"WhisperModel\([^)]*\)",src).group(0)
from faster_whisper import WhisperModel
M=eval(m)
for n in('news_2','news_3'):
    s,_=M.transcribe(np.fromfile(f'one_e/{n}.f32',np.float32),language='ja',word_timestamps=True)
    print(n,[(w.word,round(w.start,2),round(w.end,2)) for x in s for w in x.words])
