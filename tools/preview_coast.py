"""Joint 2.9. Orthographic previews of the actual packaged aircraft and flight decks."""
from project import read_addon, release_path
from copy import deepcopy
from PIL import Image, ImageDraw
from inspection import load
from joint_gallery import render, font, out

rp=read_addon(release_path(True))['RP']
def parked(h,k,y,z):
    ship,t=load(rp,h)
    heli,u=load(rp,k)
    atlas=Image.new('RGBA',(t.width+u.width,max(t.height,u.height)))
    atlas.paste(t);atlas.paste(u,(t.width,0))
    g=deepcopy(ship)
    for bone in deepcopy(heli['minecraft:geometry'][0]['bones']):
        for c in bone['cubes']:
            for field in ['origin','pivot']:
                if field in c:
                    c[field][1]+=(.36+(y-.36)*1.3+.016)*16
                    c[field][2]+=z*20.8
            for face in c['uv'].values():face['uv'][0]+=t.width
        g['minecraft:geometry'][0]['bones'].append(bone)
    return g,atlas

canvas=Image.new('RGB',(1800,1434),'#0b2032')
dr=ImageDraw.Draw(canvas)
def label(x,y,s,n=29,ink='#f4f8fb',anchor='lt'):
    dr.text((x,y),s,font=font(n),fill=ink,anchor=anchor)
label(47,36,'PLH 35    あさづき   ×   MH225   スーパーピューマ',41)
label(1754,47,'SHIRANAMI    /    JOINT    2.9',27,'#88e3e2','rt')
g,t=parked('asazuki','mh225',2.38,21.45)
canvas.paste(render(g,t,1720,682,(1,.44,-.59),.93),(40,115))
canvas.paste(render(g,t,844,493,(-1,.68,.65),focus=(0,4.52,29.9,20.4)),(40,826))
g,t=parked('shiranami','sh60k',2.36,23.5)
canvas.paste(render(g,t,844,493,(1,.61,.52),focus=(0,4.57,32.5,20.6)),(916,826))
label(44,1356,'01    あさづき   /   MH225')
label(919,1356,'02    あたご   /   SH-60K')
canvas.save(out/'coast.jpg',quality=96)
