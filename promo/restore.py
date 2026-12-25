"""書き出し済みの絵を jpg から png に戻す"""
import glob,os
from PIL import Image
for a,b in(('frames_jpg','mm'),('nw_jpg','nw')):
    os.makedirs(b,exist_ok=True)
    for p in glob.glob(a+'/*.jpg'):Image.open(p).save(f'{b}/{os.path.basename(p)[:-4]}.png')
