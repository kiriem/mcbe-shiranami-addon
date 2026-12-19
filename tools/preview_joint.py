"""Static cutaways and an on-deck lineup rendered from the actual archived UVs."""
from project import read_addon, release_path
from PIL import Image, ImageDraw
import io
from joint_gallery import render,font,out
from copy import deepcopy
d=read_addon(release_path(True))['RP']
def load(k):
    tex=d['entity/'+k+'.entity.json']['minecraft:client_entity']['description']['textures']['default']
    return deepcopy(d['models/entity/'+k+'.geo.json']),Image.open(io.BytesIO(d[tex+'.png'])).convert('RGBA')
def obj(g):return g['minecraft:geometry'][0]
def add(g,other,x,y,z,u):
    for bone in obj(other)['bones']:
        for c in bone.get('cubes',[]):
            for field in ('origin','pivot'):
                if field in c:c[field]=[round(a+16*b,4) for a,b in zip(c[field],(x,y,z))]
            for uv in c['uv'].values():uv['uv'][0]+=u
        obj(g)['bones'].append(bone)
canvas=Image.new('RGB',(1600,1290),'#0a1c2a')
dr=ImageDraw.Draw(canvas)
dr.text((45,33),'SHIRANAMI   /   IZUMO    183',font=font(38),fill='#eefafa')
dr.text((1550,40),'FLIGHT  DECK   +   HANGAR',font=font(22),anchor='rt',fill='#71d3d2')
for cut in (False,True):
    g,t=load('asahi')
    jet,p=load('f35b')
    atlas=Image.new('RGBA',(2048,1024))
    atlas.paste(t);atlas.paste(p,(1024,0))
    if cut:
        obj(g)['bones']=[b for b in obj(g)['bones'] if b['name'] in ['hangar','lift']]
        for n in obj(g)['bones']:
            if n['name']=='lift':
                for c in n['cubes']:c['origin'][1]-=68.64
            else:
                n['cubes']=[c for c in n['cubes'] if not (c['origin'][0]/16>7.67 or c['origin'][2]/16<12.48 and c['origin'][1]/16>1.31)]
    add(g,jet,4.485,1.39 if cut else 5.68,22.724,1024)
    if cut:
        pic=render(g,atlas,745,435,(1,.68,-.7),.93,sea=False,waterline=-4)
        canvas.paste(pic,(43,737),pic)
    else:
        pic=render(g,atlas,1520,581,(1,.66,-.661),.92,sea=True)
        canvas.paste(pic,(40,102))
room,tex=load('office')
obj(room)['bones'][0]['cubes']=[c for c in obj(room)['bones'][0]['cubes'] if c['origin'][0]/16<1.79 and c['origin'][1]/16<2.86 and c['origin'][2]/16<2.93]
pic=render(room,tex,745,435,(.658,.73,1),.914,sea=False,waterline=-4)
canvas.paste(pic,(807,737),pic)
for x,label in [(59,'01    格納庫と昇降機  /  断面'),(843,'02    艦内見学ルーム  /  断面')]:
    dr.text((x,1203),label,font=font(26),fill='#cfe5eb')
canvas.save(out/'izumo.jpg',quality=94)
