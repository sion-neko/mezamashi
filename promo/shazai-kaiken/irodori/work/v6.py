import sys,glob,time,os
sys.path.insert(0,'../repo')
from irodori_tts.inference_runtime import InferenceRuntime,RuntimeKey,SamplingRequest,save_wav
ck=glob.glob('/root/.cache/huggingface/hub/models--Aratako--Irodori-TTS-v5-Small/snapshots/*/model.safetensors')[0]
rt=InferenceRuntime.from_key(RuntimeKey(checkpoint=ck,model_device='cpu'))
O='../out/v6/'
def g(name,text,seed,style,vc=None,ref=None):
    p=f'{O}{name}_t{seed}.wav'
    if os.path.exists(p): return p
    t=time.time()
    kw=dict(text=text,seed=seed,style_caption=style)
    if ref: kw['ref_wav']=ref
    else: kw['voice_caption']=vc
    r=rt.synthesize(SamplingRequest(**kw),log_fn=None)
    save_wav(p,r.audio,r.sample_rate); print(p,round(time.time()-t),'s',flush=True); return p


def g(name,text,seed=2,style=None,vc=None,ref=None):
    p=f'{O}{name}.wav';kw=dict(text=text,seed=seed)
    if style: kw['style_caption']=style
    if vc: kw['voice_caption']=vc
    if ref: kw['ref_wav']=ref
    r=rt.synthesize(SamplingRequest(**kw),log_fn=None);save_wav(p,r.audio,r.sample_rate);print(p,flush=True);return p


N='../out/final_v3/8_narration.wav'
for s in (2,3):
    g(f'news_{s}','速報です！目覚まし時計が、謝罪会見！',s,ref=N)
    g(f'g805_{s}','いや、8時10分が……。',s,vc='アニメの小さなマスコットキャラクターの声。高めで、のんびりした丸い響き。とぼけた話し方。',style='アニメの芝居。急に話を振られて、困りながら隣に押し付ける。')
g('g805_4','[flustered]いや、8時10分が……。',4,vc='アニメの気弱な小動物キャラクターの声。高くて、少し鼻にかかったかわいい響き。')
print('DONE')
