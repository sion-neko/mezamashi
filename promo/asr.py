import librosa
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
for v in 'AB':
    y,r=librosa.load(f'sm7{v}.wav',sr=16000);s,_=m.transcribe(y,language='ja',beam_size=5)
    for x in s:print(v,round(x.start,1),round(x.end,1),x.text)
