"""Render matching angles for the 2.7 and 2.8 aircraft, straight from both packs."""
import argparse

from PIL import Image, ImageDraw

from inspection import load
from joint_gallery import font
from project import IMAGES, read_addon, release_path
from render import render


def compare(previous, current, filename, keys, title):
    canvas=Image.new('RGB',(1920,148+len(keys)*506),'#081e31')
    draw=ImageDraw.Draw(canvas)
    draw.text((32,24),title,font=font(39),fill='#f3fafc')
    draw.text((1886,30),'SHIRANAMI   /   AVIATION',anchor='rt',font=font(27),fill='#99e6e2')
    for i,label in enumerate(['2.7    改修前','2.8    改修後']):
        draw.text((35+942*i,89),label,font=font(26),fill=['#adbdcb','#68dbd7'][i])
    for row,(k,name) in enumerate(keys):
        y=136+row*506
        for col,rp in enumerate([previous,current]):
            scene=Image.new('RGB',(916,420),'#315575')
            bg=ImageDraw.Draw(scene)
            for j in range(420):
                bg.line((0,j,915,j),fill=(36+j//11,67+j//9,98+j//8))
            plane=render(*load(rp,k),1832,840,(1,.396,-.94),sea=False,waterline=-1,margin=.918)
            plane=plane.resize(scene.size,Image.Resampling.LANCZOS)
            scene.paste(plane,mask=plane)
            canvas.paste(scene,(31+col*942,y))
        draw.text((35,y+437),name,font=font(28),fill='#f1fbff')
    canvas.save(IMAGES/filename,quality=93,subsampling=0)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous',help='Path to Realship-Joint-v2.7.1.mcaddon')
    old=read_addon(parser.parse_args().previous)['RP']
    new=read_addon(release_path(True))['RP']
    compare(old,new,'aviation-comparison.jpg',[('c2','C-2   輸送機'),('p1','P-1   哨戒機')],'固定翼機　 /　機首・胴体・主翼')
    compare(old,new,'rotor-comparison.jpg',[('sh60k','SH-60K'),('mh225','MH225   スーパーピューマ'),
            ('ch47','CH-47   チヌーク'),('v22','V-22   オスプレイ')],'ヘリコプター・ティルトローター')
