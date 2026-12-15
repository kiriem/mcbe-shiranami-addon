"""Fictional oceanographic display room inside the existing Atago game mesh."""
from copy import deepcopy
from math import sin,cos,pi
from random import Random
import io
from PIL import Image,ImageFont
import model as m
from model import bone,box,tile
import airframes as a
from joint_gallery import font

def display(d,w,h):
    rng=Random(177)
    for i in range(0,w,24):d.line((i,0,i,h),fill='#14516b')
    for j in range(0,h,24):d.line((0,j,w,j),fill='#14516b')
    for x,y,r in ((45,66,58),(123,141,24),(224,84,28),(307,163,49),(376,72,32),(174,53,10)):
        path=[]
        for i in range(30):
            u=pi*i/15;rr=r*(.96+.18*sin(u*4)+rng.random()*.21)
            path.append((rr*cos(u),rr*.76*sin(u)))
        for f,c in [(1.72,'#104763'),(1.38,'#0d6073'),(1.11,'#3499a5'),(1,'#78d4bc'),(.86,'#2e8e81'),(.57,'#236965')]:
            d.polygon([(x+int(dx*f),y+int(dy*f)) for dx,dy in path],fill=c)
    for i in range(16,370,10):
        d.line((i,194,i,191 if i%4 else 187),fill='#aadada')
    d.rectangle((0,0,383,21),fill='#0e273d')
    d.text((9,2),'SHIRANAMI    /    ISLANDS',font=font(12),fill='#87fff6')
    d.text((334,2),'177',font=font(13),fill='#ffc967')
    d.rectangle((0,0,w-1,h-1),outline='#498698',width=3)
    d.polygon([(188,94),(195,116),(186,112),(175,117)],fill='#ffcf65')
def data(n):
    def draw(d,w,h):
        d.rectangle((2,2,w-3,h-3),outline='#4795ac',width=2)
        d.text((9,6),['TIDE','WIND','SKY','DEPTH'][n],font=font(13),fill='#aceafa')
        d.rectangle((119,8,128,15),fill='#ffb95b')
        for i in range(12,131,12):d.line((i,28,i,82),fill='#1a424d')
        for y in (28,45,62,79):d.line((10,y,130,y),fill='#1a424d')
        if n%2:
            for j in range(14):
                x=11+8*j
                d.rectangle((x,56+int(16*cos(j*.68+n)),x+5,78),fill='#68e6de' if j!=8 else '#f7bd6c')
        else:
            for t in range(2):
                d.line([(x,55+int(13*sin(x*.08+t+n)+8*cos(x*.14))) for x in range(9,131)],fill=['#69d5ff','#75ffbb'][t],width=2)
        for x in range(12,123,21):d.rectangle((x,88,x+12,92),fill='#46798f')
    return draw
def keys(d,w,h):
    for j in range(4):
        for i in range(12):
            x=4+i*9;y=4+j*9
            d.rectangle((x,y,x+6,y+5),fill=('#fe9f56' if j==1 else '#55daca') if i>9 else '#70869b')
def paint():
    for k,c in [('frame','#0e1924'),('base','#202e40'),('trim','#536476'),('sea','#114960'),('ice','#a2f4fa'),('gold','#ffb24e'),('mint','#3df8ce'),('seat','#20516a'),('rail','#8d9fac')]:
        tile(k,c,24,24,1,6)
    tile('map','#082c48',384,204,0,0,display)
    for i in range(4):tile('screen'+str(i),'#0a2030',140,100,0,0,data(i))
    tile('keys','#15222e',116,42,0,0,keys)
    def deck(d,w,h):
        for i in range(0,w,32):d.line((i,0,i,h),fill='#142033',width=2)
        for j in range(0,h,32):d.line((0,j,w,j),fill='#142033',width=2)
        for x in (73,150):
            d.line((x,0,x,h-1),fill='#eea652',width=2)
            for j in range(3,h-10,31):d.line((x+4,j,x+4,j+11),fill='#bcd7d9',width=2)
    tile('floor','#374758',224,320,2,2,deck)
    tile('cic','#132335',212,36,0,0,lambda d,w,h:d.text((12,2),'C I C    /    1 7 7',fill='#bff6ff',font=font(22)))
    tile('vent','#152537',96,42,1,1,lambda d,w,h:[d.line((4,y,w-4,y),fill='#546375',width=2) for y in range(4,h,6)])
def room():
    m.bones=[]
    bone('cic',parent='ship')
    box(0,-.059,0,3.705,.059,5.328,'base',up='floor')
    box(0,0,-2.609,3.691,3.048,.089,'base',south='vent')
    box(0,.377,-2.491,3.591,2.373,.159,'frame')
    box(0,.794,-2.39,3.328,1.719,.082,'trim',south='map')
    box(0,2.569,-2.386,1.481,.207,.086,'base',south='cic')
    box(0,.058,-2.201,2.727,.588,.551,'trim',south='vent')
    box(0,.652,-2.169,2.893,.082,.616,'frame',up='keys')
    for s in (-1,1):
        box(s*1.811,0,0,.099,3.063,5.252,'base')
        box(s*1.456,.029,.189,.545,.739,4.061,'trim',sides='vent')
        box(s*1.379,.762,.189,.739,.099,4.155,'frame')
        box(s*1.605,1.756,.233,.265,.272,4.103,'trim',sides='vent')
        box(s*1.417,2.603,.095,.695,.446,5.194,'trim',sides='vent')
        box(s*1.067,2.865,.095,.083,.081,5.12,'ice')
        box(s*1.154,.082,.199,.087,.065,4.065,'mint')
        for j in range(4):
            z=-1.309+j*1.011
            box(s*1.567,.864,z,.263,.872,.981,'frame',(0,0,s*9))
            box(s*1.413,.972,z,.064,.674,.893,'frame',(0,0,s*9),sides='screen'+str((j+int(s))%4))
            box(s*1.225,.861,z,.368,.046,.723,'base',up='keys')
            box(s*1.407,1.674,z,.135,.045,.091,'mint' if j else 'gold')
            box(s*1.691,2.087,z,.161,.423,.907,'base',sides='vent')
            box(s*1.685,2.373,z,.186,.045,.45,'rail')
        for z in (-.866,1.171):
            x=s*.875
            box(x,.01,z,.461,.079,.461,'frame')
            box(x,.089,z,.131,.406,.119,'rail')
            box(x,.478,z,.459,.134,.524,'seat')
            box(x-s*.217,.612,z,.128,.502,.501,'seat',(0,0,-s*9))
            box(x-s*.285,1.115,z,.133,.179,.361,'frame')
            for t in (-1,1):
                box(x,.55,z+t*.28,.071,.195,.064,'trim')
                box(x,.742,z+t*.28,.322,.061,.081,'frame')
    bone('cic_ceiling',parent='cic')
    box(0,3.008,0,3.676,.063,5.332,'base')
    for j in range(5):
        z=-2.196+j*1.045
        box(0,2.923,z,2.199,.089,.153,'trim')
        box(0,2.901,z,1.289,.038,.118,'ice')
    box(0,0,2.593,3.673,3.008,.126,'trim')
    box(0,0,2.479,1.274,2.416,.123,'frame')
    box(0,.06,2.386,1.074,2.244,.114,'trim')
    box(0,1.395,2.318,.665,.456,.056,'sea')
    box(0,2.473,2.474,1.127,.171,.131,'mint')
    box(.323,.944,2.285,.244,.08,.134,'rail')
    bone('cic_light',(0,1.2,16.21),'cic')
    for s in (-1,1):
        for i in range(4):box(s*1.284,.883,-1.728+i*1.011,.111,.045,.07,'gold')
    return m.bones
def cut(rp):
    g=rp['models/entity/shiranami.geo.json']['minecraft:geometry'][0]
    d=rp['entity/shiranami.entity.json']['minecraft:client_entity']['description']
    parts={b['name']:b for b in g['bones']}
    # Split the original solid infill into a shell. Preserve each exterior surface.
    def hollow(cs,c):
        cs.remove(c)
        lo=[v/16 for v in c['origin']];hi=[v+t/16 for v,t in zip(lo,c['size'])]
        def piece(a,b):
            if min(y-x for x,y in zip(a,b))<=1e-4:return
            obj=deepcopy(c);obj.update(origin=m.vec(a),size=m.vec([y-x for x,y in zip(a,b)]))
            cs.append(obj)
        for i,left,right in [(2,13.531,18.882),(1,1.12,4.28),(0,-1.862,1.862)]:
            if lo[i]<left:
                end=hi.copy();end[i]=left;piece(lo,end);lo[i]=left
            if hi[i]>right:
                start=lo.copy();start[i]=right;piece(start,hi);hi[i]=right
    for key,indices in [('ship',[94,93,81,80]),('hangar',[0])]:
        cs=parts[key]['cubes']
        for i in indices:
            c=cs[i]
            assert c['size'][0]>57 and 'rotation' not in c
            hollow(cs,c)
    with a.fresh_atlas():
        paint()
        walls=room()
        tex=Image.new('RGBA',(2048,1024))
        tex.paste(Image.open(io.BytesIO(rp[d['textures']['default']+'.png'])),(0,0))
        tex.paste(m.atlas,(1024,0))
        buf=io.BytesIO();tex.save(buf,format='PNG')
        d['textures']['default']='textures/entity/realship/atago_room21'
        rp[d['textures']['default']+'.png']=buf.getvalue()
        for part in walls:
            for c in part['cubes']:
                for field in ('origin','pivot'):
                    if field in c:
                        c[field][1]+=19.2;c[field][2]+=259.36
                for uv in c['uv'].values():uv['uv'][0]+=1024
        g['bones']+=walls
    g['description']['texture_width']=2048
    g['description']['identifier']=d['geometry']['default']='geometry.realship.shiranami.cic21'
    anim=rp['animations/shiranami.animation.json']['animations']['animation.realship.sailing']
    anim['bones']['cic_light']={'position':[0,'math.sin(query.life_time * 156.0) * 0.58',0]}
