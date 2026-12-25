import sys,comp,varC,tl
from PIL import Image
# nearest available pose stands in while the real frames render
import os
fs=[int(x) for x in sys.argv[1].split(',')];w=int(sys.argv[2]) if len(sys.argv)>2 else 400
o=Image.new('RGB',(w*5,w*-(-len(fs)//5)))
for j,i in enumerate(fs):o.paste(Image.fromarray(varC.frame(i)).resize((w,w)),(j%5*w,j//5*w))
o.save('w.png')
