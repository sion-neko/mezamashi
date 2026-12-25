import sys,glob,time,os
sys.path.insert(0,'../repo')
from irodori_tts.inference_runtime import InferenceRuntime,RuntimeKey,SamplingRequest,save_wav
ck=glob.glob('/root/.cache/huggingface/hub/models--Aratako--Irodori-TTS-v5-Small/snapshots/*/model.safetensors')[0]
rt=InferenceRuntime.from_key(RuntimeKey(checkpoint=ck,model_device='cpu'))
O='../out/v5/'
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


E1='../out/cmp/E1.wav';D='../out/anime/';X='は、8時に起こせず……申し訳ございませんでしたぁ！';Y='8時に起こせず……申し訳ございませんでしたぁ！';S='アニメの芝居。大げさに、力いっぱい謝る。'
for s in (2,3):
    g(f'bow800_{s}',X,s,ref=E1)
    g(f'bow803_{s}','[apologetic, tearful]'+Y,s,style=S,ref=D+'a2_t2.wav')
    g(f'bow810_{s}','[apologetic, tearful]'+Y,s,style=S,ref=D+'a3_t2.wav')
print('DONE')
