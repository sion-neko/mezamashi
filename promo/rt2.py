"""stretch the still moments so each spoken line fits"""
import json,os
V=os.environ.get('VO','A')
SRC=560
S={1:25,2:79,3:117,4:158,5:181,7:249,8:319,9:379,10:409,11:503}
LIM={1:63,2:103,3:145,4:171,5:198,7:276,8:356,9:406,10:459}      # line must be over by this source frame
B={1:(42,60),2:(91,101),3:(129,145),4:(160,166),5:(182,185),7:(256,272),8:(322,334),9:(386,402),10:(454,461)}  # steady part to bounce in
D=json.load(open(f'vo_{V}.json'))   # seconds per line
D={int(k):v for k,v in D.items()}
add={k:max(0,round(D[k]*24-(LIM[k]-S[k]))) for k in LIM}
DROP=set(range(0,2))|set(range(222,226))|set(range(230,240))|set(range(280,285))
if 117+D[3]*24<136:DROP|=set(range(138,146))
seq=[];
for f in range(SRC):
    if f in DROP:continue
    seq.append(f)
    for k,(a,b) in B.items():
        if f==b and add[k]:
            n=b-a;w=[b-1-(i%(2*n)) if i%(2*n)<n else a+1+(i%(2*n)-n) for i in range(add[k])]
            # end the bounce where the next source frame follows on
            seq+=w
OUT={}
for i,f in enumerate(seq):OUT.setdefault(f,i)
last={f:i for i,f in enumerate(seq)}
def mp(f):
    """source frame -> seconds in the film"""
    import math
    g=max(0,min(int(math.floor(f)),SRC-1));q=f-g
    while g in DROP:g+=1;q=0
    return (OUT[g]+q)/24
LEN=len(seq)
