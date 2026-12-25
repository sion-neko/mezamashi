import sys,glob,time,os
sys.path.insert(0,'../repo')
from irodori_tts.inference_runtime import InferenceRuntime,RuntimeKey,SamplingRequest,save_wav
ck=glob.glob('/root/.cache/huggingface/hub/models--Aratako--Irodori-TTS-v5-Small/snapshots/*/model.safetensors')[0]
rt=InferenceRuntime.from_key(RuntimeKey(checkpoint=ck,model_device='cpu'))
O='../out/cmp/'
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
A='は、8時3分が……いると思ってましたぁ！';B='い、1台に……します！'
TA='[flustered, tearful]は、8時3分が……[pleading]いると思ってましたぁ！';TB='[nervous, hesitant]い、1台に……[resolute]します！'
a=g('E1',A);g('E2',B,ref=a)
a=g('F1',TA);g('F2',TB,ref=a)
V='アニメの真面目な少年マスコットキャラクターの声。高めで明るく、丸みのあるかわいらしい響き。'
S='アニメの芝居。慌てて、泣きそうになりながら必死に言い訳する。'
a=g('G1',TA,vc=V,style=S);g('G2',TB,ref=a,style='アニメの芝居。おどおどしながら、最後だけ思い切って宣言する。')
print('DONE')
