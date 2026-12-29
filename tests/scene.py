"""Draws the synthetic desk scene used by the tests and the README screenshots. No real people or places."""
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H=1920,1080
def scene(bg,lampx,out,dark=1.0,cast=(1,1,1)):
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
    a=np.stack([(bg[i]*(1-0.35*y)*(1-0.15*abs(x-.5)))*np.ones((H,W)) for i in range(3)],-1)
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')); d=ImageDraw.Draw(im)
    d.rectangle([0,800,W,H],fill=(118,88,62))
    d.rounded_rectangle([620,470,1120,780],14,fill=(28,30,34)); d.rounded_rectangle([632,482,1108,768],8,fill=(92,122,150)); d.rectangle([840,780,900,804],fill=(60,60,64))
    glow=Image.new('RGB',(W,H)); g=ImageDraw.Draw(glow); g.ellipse([lampx-230,330,lampx+230,800],fill=(120,90,40)); glow=glow.filter(ImageFilter.GaussianBlur(80))
    im=Image.fromarray(np.clip(np.asarray(im).astype(int)+np.asarray(glow),0,255).astype('uint8')); d=ImageDraw.Draw(im)
    d.polygon([(lampx-70,560),(lampx+70,560),(lampx+40,450),(lampx-40,450)],fill=(240,205,140)); d.rectangle([lampx-5,560,lampx+5,790],fill=(40,40,40)); d.ellipse([lampx-50,780,lampx+50,806],fill=(40,40,40))
    n=np.random.default_rng(1).normal(0,3,(H,W,1)); a=(np.asarray(im)+n)*dark*np.array(cast)
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(out)
d=sys.argv[1]
scene((196,190,180),1420,d+'/s1.png'); scene((170,178,186),420,d+'/s2.png',dark=.55,cast=(1.12,1,.8)); scene((120,140,130),960,d+'/s3.png')
