import sys,glob,time,os
sys.path.insert(0,'../repo')
from irodori_tts.inference_runtime import InferenceRuntime,RuntimeKey,SamplingRequest,save_wav
ck=glob.glob('/root/.cache/huggingface/hub/models--Aratako--Irodori-TTS-v5-Small/snapshots/*/model.safetensors')[0]
rt=InferenceRuntime.from_key(RuntimeKey(checkpoint=ck,model_device='cpu'))
O='../out/kaiken/'
V={'800':'低めの音域を持つ中年男性の声。響きは重厚で落ち着きがあり、かすかな掠れが混じっている。',
'803':'中くらいの高さの若い男性の声。明るめの響きで、なめらかでクリアな質感。',
'805':'落ち着いた中音域の大人の女性の声。澄んだ響きで、なめらかな質感。',
'810':'やや高めの若い男性の声。細く軽い響きで、少し息が混じっている。',
'rep1':'中高音の大人の女性の声。芯のある明瞭な響きで、クリアな質感。',
'rep2':'中音域の成人男性の声。張りのある響きで、はっきりとした質感。',
'nar':'落ち着いた中低音の大人の男性の声。温かみのある響きで、なめらかな質感。'}
S='記者会見で謝罪している。真面目に、申し訳なさそうに、一語ずつはっきりと話す。'
R='記者会見で質問する記者。真剣に、少し詰め寄るように、はっきりと話す。'
def g(name,text,seed,style,vc=None,ref=None):
    p=f'{O}{name}_t{seed}.wav'
    if os.path.exists(p): return p
    t=time.time()
    kw=dict(text=text,seed=seed,style_caption=style)
    if ref: kw['ref_wav']=ref
    else: kw['voice_caption']=vc
    r=rt.synthesize(SamplingRequest(**kw),log_fn=None)
    save_wav(p,r.audio,r.sample_rate); print(p,round(time.time()-t),'s',flush=True); return p
for s in (1,2):
    a1=g('a1','[apologetic and earnest]8時3分が、いると思っていました。',s,S,V['800'])
    a2=g('a2','[apologetic, hesitant]8時5分が、いると思っていました。',s,S,V['803'])
    a3=g('a3','[flustered, hesitant]自分が最後とは、聞いておらず……。',s,S,V['810'])
    g('q1','[serious, stern]なぜ、本気で鳴らなかったんですか。',s,R,V['rep1'])
    g('q2','[serious, stern]再発防止策は？',s,R,V['rep2'])
    g('a4','[solemn, resolute]1台に、します。',s,S,ref=a1)
    B='[solemn, apologetic]誠に、申し訳ございません。'
    for k,ref in (('800',a1),('803',a2),('810',a3)): g('bow'+k,B,s,S,ref=ref)
    g('bow805',B,s,S,V['805'])
    g('nar','[calm, measured narration]1つしか設定できない、目覚まし時計。',s,'落ち着いたCMのナレーション。一定のペースで、明瞭に語る。',V['nar'])
print('DONE',flush=True)
