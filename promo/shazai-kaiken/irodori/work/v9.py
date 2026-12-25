import sys,glob,time,os
sys.path.insert(0,'../repo')
from irodori_tts.inference_runtime import InferenceRuntime,RuntimeKey,SamplingRequest,save_wav
ck=glob.glob('/root/.cache/huggingface/hub/models--Aratako--Irodori-TTS-v5-Small/snapshots/*/model.safetensors')[0]
rt=InferenceRuntime.from_key(RuntimeKey(checkpoint=ck,model_device='cpu'))
O='../out/v9/'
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


E1='../out/cmp/E1.wav';Q='アニメの芝居。急に静かになって、低く小さな声で念を押す。少し怖い。'
import threading
P=[('juubun','ひとりで……十分ですよね？',Q),('shitsumon','ほかに……ご質問は？',Q),('boushi','さ、再発防止……できましたぁ！','アニメの芝居。おどおどしながらも、にこにこと明るく嬉しそうに報告する。')]
for s in (2,3):
    for n,t,q in P:g(f'{n}_{s}',t,s,ref=E1,style=q)
print('DONE')
