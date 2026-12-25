import sys,glob,time,os
sys.path.insert(0,'../repo')
from irodori_tts.inference_runtime import InferenceRuntime,RuntimeKey,SamplingRequest,save_wav
ck=glob.glob('/root/.cache/huggingface/hub/models--Aratako--Irodori-TTS-v5-Small/snapshots/*/model.safetensors')[0]
rt=InferenceRuntime.from_key(RuntimeKey(checkpoint=ck,model_device='cpu'))
O='../out/anime/'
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
for s in (1,2):
    a1=g('a1','[dejected, trembling]8時3分が……[pause][tearful]いると思っていましたぁ！',s,'アニメの芝居。大げさに落ち込み、泣きそうになりながら言い訳する。',V['800'])
    a2=g('a2','[flustered, panicked]えっ、[pleading]8時5分がいると思っていました！',s,'アニメの芝居。急に責任を振られて慌て、早口で言い訳する。',V['803'])
    a3=g('a3','[nervous, hesitant]じ、自分が最後とは……[trembling]聞いておらず……。',s,'アニメの芝居。おどおどして、だんだん声が小さくなる。',V['810'])
    q1=g('q1','[indignant, accusatory]なぜ、本気で鳴らなかったんですか！？',s,'アニメの芝居。怒って勢いよく詰め寄る。抑揚が大きい。',V['rep'])
    g('q2','[stern, accusatory]再発防止策は！？',s,'アニメの芝居。鋭く、たたみかけるように問い詰める。',ref=q1)
    g('a4','[sharp inhale][solemn, resolute]1台に、[pause]します！',s,'アニメの芝居。覚悟を決めて、堂々と宣言する。',ref=a1)
    for k,ref in (('800',a1),('803',a2),('810',a3)): g('bow'+k,'[apologetic, tearful]誠に、申し訳ございませんでしたぁ！',s,'アニメの芝居。大げさに、力いっぱい謝る。',ref=ref)
    g('nar','[cheerful, bright]1つしか設定できない、目覚まし時計！',s,'アニメの番組の紹介。明るく元気に、弾むように話す。',V['nar'])
print('DONE',flush=True)
