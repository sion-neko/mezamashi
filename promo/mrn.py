import mfn
s=open('mr.py').read();a='seen={};job=[]';assert s.count(a)==1
exec(s.replace(a,"G_=D['G'];w_,f_=G_['wide'],G_['flat'];G_['awake']=w_[0:3]+w_[4:7]+[f_[1],f_[3],f_[4]]\n"+a))
