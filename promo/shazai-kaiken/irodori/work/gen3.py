import sys,glob,time,os
sys.path.insert(0,'../repo')
from irodori_tts.inference_runtime import InferenceRuntime,RuntimeKey,SamplingRequest,save_wav
ck=glob.glob('/root/.cache/huggingface/hub/models--Aratako--Irodori-TTS-v5-Small/snapshots/*/model.safetensors')[0]
rt=InferenceRuntime.from_key(RuntimeKey(checkpoint=ck,model_device='cpu'))
O='../out/retake/'
def g(name,text,seed,style,vc=None,ref=None):
    p=f'{O}{name}_t{seed}.wav'
    if os.path.exists(p): return p
    t=time.time()
    kw=dict(text=text,seed=seed,style_caption=style)
    if ref: kw['ref_wav']=ref
    else: kw['voice_caption']=vc
    r=rt.synthesize(SamplingRequest(**kw),log_fn=None)
    save_wav(p,r.audio,r.sample_rate); print(p,round(time.time()-t),'s',flush=True); return p

V={'800':'アニメの中年男性キャラクターの声。低く太い、芝居がかった渋い響きで、少ししゃがれている。',
'803':'アニメの元気な少年キャラクターの声。高めで明るく、少し鼻にかかった響き。',
'810':'アニメの気弱な小さなキャラクターの声。とても高く細い、かわいらしい響き。',
'rep':'アニメの勝ち気な若い女性キャラクターの声。高めで張りがあり、よく通る明るい響き。',
'nar':'アニメの明るい女の子のキャラクターの声。高く澄んだ、かわいらしい響き。'}

for s in (11,12,13):
    g('q2','[indignant, accusatory]再発防止策は！？',s,'アニメの芝居。怒って勢いよく詰め寄る。抑揚が大きい。',ref='../out/anime/q1_t1.wav')
