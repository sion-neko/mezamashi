from end import *
o=Image.new('RGB',(2100,700))
for j,rot in enumerate((0,2.5,-2.5)):
    im=Image.new('RGB',(1024,1024),BG);R=lambda L:L.rotate(rot,Image.BICUBIC,center=(660,720))
    for L in(LS,LG,R(LC),LH):im.paste(L,(0,0),L)
    o.paste(im.resize((700,700)),(j*700,0))
o.save('w.png')
