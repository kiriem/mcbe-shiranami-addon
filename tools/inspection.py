"""Archive-based model inspection. Orthographic views, not game screenshots."""
from PIL import Image, ImageDraw
import io
from pathlib import Path
from joint_models import SEA, AIR, ROAD
from project import IMAGES, extract, read_addon, release_path
from joint_gallery import font,render
import sys
types=[['shiranami','asahi','hayate','kuroshio']+SEA,['f22','p1','sh60k']+AIR,ROAD]
groups=['艦艇','航空機','車両']
def load(r,k):
    tex=r['entity/'+k+'.entity.json']['minecraft:client_entity']['description']['textures']['default']
    g=r['models/entity/'+k+'.geo.json']
    if k=='blue':
        geom=g['minecraft:geometry'][0]
        geom['bones']=[b for b in geom['bones'] if not b['name'].startswith('wing')]
    return g,Image.open(io.BytesIO(r[tex+'.png'])).convert('RGBA')
def sheet(r,i,out):
    ks=types[i]
    canvas=Image.new('RGB',(1656,124+len(ks)*310),'#0c1d2b')
    d=ImageDraw.Draw(canvas)
    titles=['正面','側面','上面','後方']
    for x,t in zip([68,441,1014,1380],titles):d.text((x,75),t,font=font(19),fill='#9bd1d8')
    d.text((33,19),'SHIRANAMI    /    '+groups[i]+'    •    MODEL REVIEW',font=font(28),fill='#fcfafa')
    for n,k in enumerate(ks):
        g,t=load(r,k)
        y=110+310*n
        d.rectangle((18,y,1638,y+297),fill='#bed1d8')
        d.text((29,y+6),k.upper(),font=font(19),fill='#184259')
        x=22
        for w,cam in [(285,(0,0,-1)),(622,(1,0,0)),(337,(0,1,-.0001)),(366,(-.93,.44,1))]:
            im=render(g,t,w,257,cam,margin=.94,sea=False,waterline=-6)
            canvas.paste(im,(x,y+34),im);x+=w
        print(k,flush=True)
    canvas.save(out/(['ships','aircraft','vehicles'][i]+'.jpg'),quality=94)
if __name__=='__main__':
    r=read_addon(release_path(True))['RP']
    out=IMAGES;out.mkdir(exist_ok=True,parents=True)
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else (2,1,0)):sheet(r,i,out)
