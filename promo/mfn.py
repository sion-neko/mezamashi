"""その夜: 次があるから寝ちゃう → 1個だけにする"""
import mf,math
from films import sm
N=122;GONE=dict(zip(['8:10','8:05','8:03','7:40','7:50'],(81,85,89,93,97)));SL0,SL1=101,108;CLOSE=114
def st(f):
    s=dict(c={},arm={-1:None,1:None},face='awake' if f<CLOSE else 'flat',head=[0,0,0,0],pup=(0,0),rise=0,d=-.55,cam=mf.cam(0))
    if 22<=f<40:s['pup']=(-.022,0)
    elif 40<=f<58:s['pup']=(.022,0)
    for t,x in mf.XS.items():
        g=GONE.get(t,999)
        if f>=g:continue
        r=0
        if t=='8:00':
            q=sm((f-SL0)/(SL1-SL0));x=x+(mf.SX-x)*q;r=-.10*math.sin(math.pi*max(0,min(1,(f-SL0)/(SL1-SL0))))
        s['c'][t]=[x,0,round(r,3),0]
    return s
mf.st=st;mf.TOT=N
