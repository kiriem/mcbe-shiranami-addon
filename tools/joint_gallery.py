from joint_models import *
import aviation
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from render import render
import sys
from project import CACHE, IMAGES as out
def font(n):
    candidates = list(Path('/System/Library/Fonts').glob('*角* W6.ttc'))
    candidates.append(Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'))
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError('Install Hiragino Sans W6 or fonts-noto-cjk.')
    return ImageFont.truetype(str(path), n)

def gallery(refresh=False):
    out.mkdir(exist_ok=True,parents=True)
    CACHE.mkdir(exist_ok=True,parents=True)
    im=Image.new('RGB',(2000,1964),'#0c1d2a')
    d=ImageDraw.Draw(im)
    d.text((39,34),'SHIRANAMI    /    JOINT     2.8',font=font(40),fill='#f3fafc')
    d.text((1946,46),'新規・改修モデル   •   18',font=font(24),anchor='rt',fill='#81e3dc')
    sheets,skin=aviation.build()
    for k in ('p1','sh60k','f22'):
        if k=='f22':
            with a.fresh_atlas():
                a.textures()
                a.raptor_paint()
                g,atlas=a.f22(),m.atlas
        else:
            g,atlas=sheets[k],skin
        render(g,atlas,730,480,(-.84,.57,-1.04),sea=False,waterline=-2).save(CACHE/(k+'.png'))
    with a.fresh_atlas():
        paint()
        for i,k in enumerate(NAMES):
            x,y=34+i%4*487,125+i//4*364
            path=CACHE/(k+'.png')
            if not path.exists() or k in sys.argv or refresh:
                g,t=(sheets[k],skin) if k in sheets else (model(k),m.atlas)
                img=render(g,t,944,560,(-1,.41,-.71) if k in SEA else (-.84,.67,-1.04),margin=.91,sea=k in SEA,waterline=.38 if k in SEA else -5)
                img.save(path)
                print(k,flush=True)
            pic=Image.open(path).convert('RGBA').resize((472,280),Image.Resampling.LANCZOS)
            canvas=Image.new('RGB',pic.size,'#d2e1e5')
            bg=ImageDraw.Draw(canvas)
            for j in range(280):
                bg.line((0,j,472,j),fill=(164+int(j*.208),194+int(j*.145),212+int(j*.094)))
            canvas.paste(pic,(0,0),pic)
            im.paste(canvas,(x,y))
            d.text((x+3,y+297),str(i+1).zfill(2),font=font(21),fill='#64d4cd')
            d.text((x+57,y+293),NAMES[k][0],font=font(24),fill='#f2f9fa')
    im.save(out/'gallery.jpg',quality=94)
if __name__=='__main__':gallery(refresh='--all' in sys.argv)
