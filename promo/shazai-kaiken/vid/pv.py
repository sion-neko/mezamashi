from PIL import Image
b=Image.open('../vid6/fr/0223_0.png').convert('RGB').resize((1080,1080));r=Image.open('rep_t.png').resize((1080,1080));b.paste(r,(0,0),r);b.resize((800,800)).save('w.png')
