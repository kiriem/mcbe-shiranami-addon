"""Atago-inspired refit — original Bedrock geometry. Design coordinates in blocks, bow at -Z."""
from math import atan2, degrees, hypot, sin, cos, pi
from random import Random
from PIL import Image, ImageDraw, ImageOps

SIZE = 1024
atlas = Image.new('RGBA', (SIZE, SIZE), '#778896')
PAD = 6
tiles = {}
rng = Random(201)
tx = ty = row = 0

def tile(key, color, w=32, h=32, grain=3, fade=0, paint=None):
    global tx, ty, row
    if tx+w+2*PAD > SIZE:
        ty += row
        tx = row = 0
    assert ty+h+2*PAD <= SIZE
    grain = min(grain, 2)
    im = Image.new('RGBA', (w,h), color)
    if color:
        base = im.getpixel((0,0))
        for x in range(w):
            run = rng.randint(-grain, grain)*0.45
            for y in range(h):
                v = round(run + rng.randint(-grain,grain) + fade*(.5-y/h))
                im.putpixel((x,y),tuple(max(0,min(255,c+v)) for c in base[:3])+(255,))
    d=ImageDraw.Draw(im)
    if paint: paint(d,w,h)
    # Extrude edge pixels to protect adjacent UVs from filtering.
    pad = ImageOps.expand(im,PAD)
    for y in range(-PAD,h+PAD):
        for x in range(-PAD,w+PAD):
            if x<0 or x>=w or y<0 or y>=h:
                pad.putpixel((x+PAD,y+PAD),im.getpixel((min(w-1,max(0,x)),min(h-1,max(0,y)))))
    atlas.paste(pad,(tx,ty))
    tiles[key]=[tx+PAD,ty+PAD,w,h]
    tx += w+2*PAD
    row=max(row,h+2*PAD)

for key,color in dict(boot='#25333f',red='#933a34',keel='#612c2b',hull='#8797a5',
    steel='#9fadb8',light='#bdc9d0',shadow='#637582',dark='#475867',deck='#556573',
    black='#27323c',white='#e3e7df',ivory='#d8dccc',gold='#f7ba49',orange='#e5622c',
    green='#53ffbd',ruby='#ff4545',blue='#275883',foam='#9edfed',rope='#424e56').items():
    tile(key,color,grain=3,fade=9 if key not in ['deck','white'] else 0)

def plate(d,w,h):
    for x in range(5,w,40):
        d.line((x,0,x,h),fill='#788993')
        d.line((x+1,0,x+1,h),fill='#98a6b0')
    for y in (3,h-6):
        d.line((0,y,w,y),fill='#738592')
    for x in range(13,w,27):
        d.rounded_rectangle((x,6,x+6,9),radius=1,fill='#394758',outline='#617480')
        for i in range(3):
            d.line((x+i,10,x+i,rng.randint(11,21)),fill='#808c94')
    d.line((0,h-1,w,h-1),fill='#526672',width=2)
    for y in range(h-18,h-2,3):
        d.line((6,y,9+(y%2)*4,y),fill='#d5d9d5')
    for x in (31,112):
        d.rounded_rectangle((x,5,x+11,10),radius=2,fill='#2a3b4a',outline='#adb8bd')
        d.line((x+2,7,x+9,7),fill='#172734')

def shell(d,w,h):
    # Continuous dark grey hull with restrained weld lines at the bow.
    for y in (3,h-6):
        d.line((0,y,w-1,y),fill='#526170')
    for x in (20,72,128):
        d.line((x,1,x,h-1),fill='#576775')
    for y in range(h-14,h-1,3):
        d.line((9,y,12+(y%2)*3,y),fill='#a2aeba')
def number(d,w,h):
    shell(d,w,h)
    for off,c in ((2,'#172432'),(0,'#d5dde3')):
        for i,x in enumerate((41,59,83)):
            x+=off
            if i==0:points=[(x+10,13),(x+14,10),(x+18,10),(x+8,35),(x+3,35),(x+11,15),(x+8,17)]
            else:points=[(x+6,10),(x+27,10),(x+25,14),(x+6,35),(x,35),(x+20,14),(x+4,14)]
            d.polygon([(u,v+off) for u,v in points],fill=c)
tile('plating','#8b9ba9',160,48,4,22,plate)
tile('number','#5c6c7b',160,48,3,17,number)
tile('shell','#5c6c7b',160,48,3,17,shell)
tile('stem','#596979',32,32,1,2)
def windows(d,w,h):
    for x in range(0,w,24):
        d.rectangle((x+1,1,x+22,h-2),fill='#192e40',outline='#cad6d8')
        d.rectangle((x+4,4,x+19,h-6),fill='#1c394b')
        d.polygon([(x+4,4),(x+19,4),(x+19,7),(x+4,12)],fill='#395563')
        d.line((x+5,5,x+18,5),fill='#739aa3')
        d.line((x+5,12,x+11,6),fill='#536d76')
        d.line((x+3,h-3,x+20,h-3),fill='#668da2')
for i in [2,3,5,7]:
    tile('glass'+str(i),'#425361',24*i,22,1,0,windows)

def vents(d,w,h):
    d.rectangle((0,0,w-1,h-1),outline='#b5c2cb',width=2)
    for y in range(5,h-2,6):
        d.line((3,y,w-4,y),fill='#798994',width=3)
    for x in range(15,w,16):
        d.line((x,2,x,h-3),fill='#9ba8b2',width=2)
tile('vent','#384958',64,40,2,4,vents)

def panel(d,w,h):
    def ring(p,c):
        a,b=p,p+round((w-2*p)*.26)
        d.polygon([(b,a),(w-1-b,a),(w-1-a,b),(w-1-a,h-1-b),
                   (w-1-b,h-1-a),(b,h-1-a),(a,h-1-b),(a,b)],fill=c)
    for i,c in [(2,'#7e8891'),(4,'#e3e3d8'),(7,'#bfbeb0'),(8,'#e2ddcb')]: ring(i,c)
    for y in range(12,86,3):
        for x in range(12,86,3):
            if abs(x-48)+abs(y-48)<52:
                d.point((x,y),fill='#bac4c3')
    for k in range(16):
        x,y=[round(42*f(k*pi/8)+47) for f in (cos,sin)]
        d.rectangle((x,y,x+1,y+1),fill='#657882')
tile('array','#9baab6',96,96,2,14,panel)

def hangar(d,w,h):
    d.rectangle((0,0,w-1,h-1),outline='#3f505c',width=5)
    for y in range(6,h-5,5):
        d.line((5,y,w-6,y),fill='#4f6272')
    for x in range(5,w-8,10):
        d.polygon([(x,1),(x+5,1),(x+2,4),(x-3,4)],fill='#ffc04a')
    for x in (30,45,60,75,90):
        d.rectangle((x,27,x+9,33),fill='#1f3c50',outline='#d7dbd5')
tile('hangar','#84939d',128,72,4,27,hangar)
def rail_texture(d,w,h):
    for y in [1,14]:
        d.line((0,y,w,y),fill='#bac8ce',width=4)
    for x in range(0,w,36):
        d.rectangle((x,0,x+3,h),fill='#acbbc5')
for n in range(1,10):
    tile('rail'+str(n),None,36*n,26,paint=rail_texture)

def door(d,w,h):
    d.rounded_rectangle((2,2,w-3,h-2),radius=4,outline='#445461',width=2)
    d.ellipse((9,9,w-10,21),fill='#153449',outline='#e7edeb',width=2)
    d.rectangle((19,31,25,33),fill='#34424b')
    d.rectangle((7,42,24,45),fill='#cf603b')
tile('door','#9aaeb9',32,60,3,16,door)
def hatch(d,w,h):
    for x in range(0,w,24):
        for y in range(0,h,24):
            d.rectangle((x+1,y+1,x+22,y+22),fill='#737f87',outline='#27394a',width=2)
            d.line((x+4,y+4,x+19,y+4),fill='#a6b6b9')
            d.rectangle((x+7,y+17,x+15,y+19),fill='#344451')
tile('hatch','#425362',144,96,3,0,hatch)
def pad(d,w,h):
    cx,cy=w//2,h//2
    cream='#f5ebd3'
    for x in range(16,w,16):
        d.line((x,0,x,h),fill='#465465')
        for y in range(16,h,16):
            d.ellipse((x-1,y-1,x+1,y+1),fill='#3f505e')
    d.rectangle((6,6,w-7,h-7),outline=cream,width=3)
    for i in [-1,1]:
        d.line((cx,cy+i*73,cx,cy+i*116),fill=cream,width=4)
        d.line((cx+i*74,cy,cx+i*88,cy),fill=cream,width=4)
        d.rectangle((cx+17*i-4,cy-30,cx+17*i+4,cy+30),fill=cream)
        for y in range(14,h-15,12):
            d.line((cx+i*80,y,cx+i*80,y+6),fill='#e9b452',width=2)
    d.rectangle((cx-17,cy-4,cx+17,cy+4),fill=cream)
    for r,c,t in [(70,cream,3),(59,'#ffbc41',5)]:
        d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=c,width=t)
tile('helideck','#4c5c69',192,256,6,0,pad)
def buoy(d,w,h):
    d.ellipse((0,0,w-1,h-1),fill='#f4692f',outline='#843821',width=1)
    for i in range(4):
        d.pieslice((0,0,w-1,h-1),i*90-12,i*90+12,fill='#fff6dc')
    d.ellipse((9,9,22,22),fill=(0,0,0,0))
tile('life',None,32,32,paint=buoy)
tile('flag','#f3f1e4',54,36,1,7,lambda d,w,h:d.ellipse((16,7,37,28),fill='#c12c46'))
tile('jack','#185476',48,28,2,5,lambda d,w,h:d.polygon([(0,0),(48,14),(0,28)],fill='#f8b749'))

bones=[]
def bone(name,pivot=(0,0,0),parent='ship'):
    global group
    group={'name':name,'pivot':vec(pivot),'cubes':[]}
    if parent: group['parent']=parent
    bones.append(group)
def vec(p):
    return [round(i*16,4) for i in p]
def box(x,y,z,w,h,l,mat,rot=(0,0,0),**faces):
    # Centered horizontally. Y is always the bottom.
    cube={'origin':vec([x-w/2,y,z-l/2]),'size':vec([w,h,l]),'uv':{}}
    if any(rot):
        cube.update(pivot=vec([x,y+h/2,z]),rotation=[round(r,5) for r in rot])
    for face in ['north','south','east','west','up','down']:
        key=faces.get(face,faces.get('sides') if face in ('east','west') else mat)
        if key is None and face not in faces: key=mat
        if not key: continue
        u,v,a,b=tiles[key]
        cube['uv'][face]={'uv':[u,v],'uv_size':[a,b]}
    group['cubes'].append(cube)
def strip(a,b,y,h,t,mat,flare=0,**faces):
    x,z=a; dx,dz=b[0]-x,b[1]-z
    box(x+dx/2,y,z+dz/2,t,h,hypot(dx,dz),mat,(0,degrees(atan2(dx,dz)),flare),**faces)
def beam(a,b,t,mat):
    x,y,z=a
    dx,dy,dz=b[0]-x,b[1]-y,b[2]-z
    assert dx*dz==0
    h=hypot(dx,dy,dz)
    box(x+dx/2,y+dy/2-h/2,z+dz/2,t,h,t,mat,
        (-degrees(atan2(dz,dy)) if dz else 0,0,degrees(atan2(dx,dy)) if dx else 0))
def roundbox(x,y,z,w,h,mat):
    # Adjacent slices keep the top one plane, without overlapping rotated caps.
    for dz,span,depth in [(0,1,.46),(-.365,.72,.27),(.365,.72,.27)]:
        box(x,y,z+dz*w,w*span,h,w*depth,mat)
def dome(x,y,z,w):
    box(x,y,z,w*.62,w*.115,w*.62,'shadow')
    for scale,dy,h in [(.89,.115,.17),(1,.285,.25),(.93,.535,.16),(.74,.695,.14),(.42,.835,.077)]:
        roundbox(x,y+w*dy,z,w*scale,w*h,'white')
def rail(a,b,y):
    n=min(9,max(1,round(hypot(a[0]-b[0],a[1]-b[1])/.68)))
    strip(a,b,y,.45,.023,'',sides='rail'+str(n))

bone('ship',parent=None)
group['locators']={'port':vec((2,.46,25.51)),'starboard':vec((-2,.46,25.51)),
                   'bow_left':vec((.95,.47,-12)),'bow_right':vec((-.95,.47,-12))}
# Hull centre is aft of the origin so the driver sits over the interaction box.
nodes=[(-14.6,.09),(-12.4,.78),(-7.2,1.97),(-3.1,2.55),(1,2.8),(7.2,2.86),
       (12.6,2.8),(18.5,2.68),(22.8,2.5),(25.4,2.32)]
for i,((a,wa),(b,wb)) in enumerate(zip(nodes,nodes[1:])):
    if i==0: continue
    length=b-a
    y=2.53 if i<5 else 2.29
    inset=.26 if i>0 else .04
    # Stepped internal volumes and continuous angled outer hull plates.
    count=max(1,round(abs(wb-wa)*6))
    for j in range(count):
        w=wa+(wb-wa)*(j+.5)/count
        z=a+length*(j+.5)/count
        box(0,-.88,z,max(.1,w*1.47),1.03,length/count,'red',down='keel')
        box(0,.15,z,max(.06,2*w-.21-2*inset),y-.28,length/count,'shadow')
        box(0,y-.13,z,max(.09,2*w-.18),.13,length/count,'deck')
    for s in (-1,1):
        def edge(inset):
            return ((s*(wa-inset),a),(s*(wb-inset),b))
        strip(*edge(.11+inset),.09,.55,.29,'boot')
        strip(*edge(.12+inset),-.44,.54,.3,'red')
        angle=degrees(atan2(inset,y-.64))*s
        strip(*edge(.12+inset/2),.614,y-.693,.35,'hull',flare=angle,sides='number' if i==1 else 'shell',up='deck')
        strip(*edge(.02),y,.054,.12,'light')
        rail(*edge(.014),y+.054)
for s in (-1,1):
    # The stem slopes back towards the waterline.
    for j in range(13):
        z=-13.42-j*.098
        x=.51+max(j-2,0)*.026
        strip((s*.053,z),(s*(x-.055),-12.387),.102+j*.187,.187,.17,
              'boot' if j<3 else 'stem')
    strip((s*.09,-14.59),(s*.78,-12.4),2.53,.054,.12,'light')
    rail((s*.09,-14.59),(s*.78,-12.4),2.584)
for i in range(7): box(0,2.43,-14.43+i*.313,.21+.195*i,.10,.314,'deck')
for z,w,y in [(25.43,4.62,2.29)]:
    box(0,.14,z,w-.49,.5,.09,'boot')
    for i in range(8):
        box(0,.64+i*.205,z,4.12+i*.066,.205,.09,'stem',up='deck')
    if z>0: rail((-2.31,z),(2.31,z),y)

bone('detail')
# Foredeck, mooring fittings and recessed hatch covers.
for s in (-1,1):
    strip((s*.24,-13.66),(s*.58,-11.35),2.535,.035,.09,'black')
    for z in (-12.3,-11.4):
        box(.52*s,2.55,z,.25,.16,.27,'shadow',up='black')
    for z in (-7,-4,18.8,24.6):
        x=(1.68 if z==-7 else 2.08)*s
        y=2.53 if z<0 else 2.29
        box(x,y,z,.28,.12,.54,'dark')
        for dz in (-.14,.14): box(x,y+.12,z+dz,.14,.17,.14,'black',up='shadow')
    strip((1.21*s,-8.5),(1.65*s,-4),2.525,.047,.067,'white')
box(0,2.53,-6.38,2.18,.105,2.95,'dark',up='hatch')
# Low foredeck silhouette and angled coamings. Static scenery only.
roundbox(0,2.53,-10,1.32,.13,'shadow')
box(0,2.66,-10,1.115,.225,1.114,'hull',up='steel')
for i in range(5):
    box(0,2.885+i*.128,-10+i*.024,1.077-i*.069,.128,1.079-i*.064,'steel',up='light')
box(0,3.162,-10.435,.313,.24,.223,'dark')
box(0,3.248,-11.064,.085,.082,1.235,'shadow',(3,0,0))
box(0,2.53,-14.16,.046,.83,.046,'light')
for s in (-1,1):
    for z in (-13.7,-12.15,-8.09):
        w=.294 if z<-13 else .653 if z<-12 else 1.61
        box(s*w,2.552,z,.134,.108,.251,'steel')
    # Dark recess, angular castings and stem fittings.
    strip((s*.438,-13.223),(s*.747,-12.428),1.723,.452,.125,'boot')
    strip((s*.477,-13.223),(s*.81,-12.428),1.894,.103,.139,'light')
    beam((s*.672,1.647,-12.871),(s*.672,2.085,-12.662),.091,'steel')
    box(s*.693,1.712,-12.832,.115,.081,.494,'steel',(-15,0,0))
    strip((s*.096,-14.652),(s*.246,-14.341),1.582,.156,.112,'steel')
box(0,1.609,-14.528,.44,.081,.574,'shadow',up='light')
box(0,1.611,-14.793,.563,.11,.075,'steel')
# Sloped front and side walls of the continuous deckhouse.
bone('bridge')
for i in range(7):
    y=2.53+i*.52
    w=2.348-i*.074
    z=-3.016+i*.072
    box(0,y,1.196,w*2-.224,.52,4.985,'steel')
    for j in range(6):
        half=.757+(w-.855)*(j+.5)/6
        step=(-1.2965-z)/6
        box(0,y,z+(j+.5)*step,2*half,.52,step,'steel')
# Enclose the stepped core with continuous raked facets.
for s in (-1,1):
    strip((s*2.079,-1.395),(s*2.079,3.789),2.519,3.699,.307,'steel',flare=-s*8.05)
    strip((s*.707,-2.872),(s*2.073,-1.434),2.524,3.686,.351,'steel',flare=-s*8.12)
    # Four inset pale octagons and low-contrast seams.
    strip((s*.861,-2.943),(s*2.129,-1.629),4.314,1.655,.101,'steel',flare=-s*8.12,sides='array')
    strip((s*2.196,1.547),(s*2.196,3.194),4.34,1.62,.092,'steel',flare=-s*8.05,sides='array')
    box(s*2.248,4.303,.71,.097,.764,.917,'steel',sides='vent')
    strip((s*2.431,-1.28),(s*2.431,3.31),2.55,.823,.098,'hull',flare=-s*7.7)
    box(s*2.46,2.56,-.518,.109,.727,.516,'steel',sides='door')
    box(s*2.432,2.55,2.15,.119,.78,1.147,'dark',sides='vent')
    box(s*2.414,3.369,.574,.369,.083,4.284,'light',up='deck')
    rail((s*2.57,-1.511),(s*2.57,2.718),3.452)
    box(s*2.597,3.51,-.89,.044,.37,.37,'',sides='life')
    for a in (-1.208,.056,1.276,2.519):
        beam((2.397*s,3.018,a),(2.55*s,3.364,a),.056,'shadow')
    strip((s*2.191,-.998),(s*2.191,.15),4.514,.574,.084,'hull',sides='vent')
box(0,2.531,-2.865,1.717,3.69,.36,'steel',(-8.08,0,0))
# Staggered forward terraces and rails.
for j,(w,z,y,h) in enumerate([(3.12,-3.39,2.53,.787),(2.49,-3.206,3.317,.641),(1.41,-3.014,3.958,.634)]):
    box(0,y,z,w,h,1.218,'steel',up='deck')
    box(0,y+h-.068,z,w+.118,.068,1.314,'light',up='deck')
    rail((-w/2,z-.639),(w/2,z-.639),y+h)
    for s in (-1,1):
        rail((s*w/2,z-.608),(s*w/2,z+.484),y+h)
        if j<2:
            for k in (-.29,.27):
                box(s*(w/2+.026),y+.086,z+k,.056,h*.566,.158,'shadow')
box(0,4.592,-3.32,.802,.285,.711,'shadow',north='glass2')
dome(0,4.877,-3.32,.632)
box(0,5.591,-2.941,1.053,.075,.827,'hull')
for s in (-1,1):dome(s*.266,5.666,-3.063,.356)
# Thin dark wheelhouse windows wrap around the wings.
box(0,6.146,-.146,4.259,.219,3.261,'steel',up='deck')
box(0,6.147,-2.114,2.659,.218,.675,'steel')
box(0,6.365,-.255,3.92,.357,3.069,'steel',sides='glass7')
box(0,6.365,-2.101,2.635,.357,.675,'steel',north='glass7')
box(0,6.722,-.148,4.21,.139,3.318,'light',up='deck')
box(0,6.722,-2.16,2.722,.139,.706,'light',up='deck')
for s in (-1,1):
    a,b=(s*1.272,-2.386),(s*1.932,-1.719)
    strip(a,b,6.365,.357,.138,'steel',sides='glass3')
    strip(a,b,6.179,.175,.315,'steel')
    strip(a,b,6.731,.09,.313,'light',up='deck')
    box(s*2.102,6.229,-.279,.474,.272,2.63,'steel',up='deck')
    box(s*2.335,6.389,-1.342,.079,.103,.257,'ruby' if s>0 else 'green')
    rail((s*2.287,-1.548),(s*2.287,1.011),6.501)
    rail((s*2.048,-1.781),(s*2.048,1.45),6.861)
    rail((s*1.31,-2.427),(s*2.048,-1.781),6.861)
    box(s*1.736,6.861,-1.431,.25,.324,.311,'hull',up='dark')
    box(s*1.736,7.185,-1.431,.312,.214,.341,'light',north='glass2')
rail((-1.29,-2.445),(1.29,-2.445),6.861)
for x in (-1.14,0,1.14):
    box(x,6.861,0,.54,.16,.54,'dark')
    box(x,7.021,.28,.56,.46,.12,'shadow')
    box(x,6.861,-.72,.62,.48,.28,'steel',south='glass2',up='black')

bone('mast')
# Broad tapered mast rising from the bridge, with several narrow galleries.
box(0,6.162,2.657,3.761,.965,2.249,'steel',up='deck')
for s in (-1,1):
    box(s*1.895,6.373,2.894,.108,.499,1.264,'steel',sides='vent')
    box(s*1.956,6.24,1.986,.119,.713,.387,'hull',sides='door')
    box(s*2.133,6.161,2.217,.511,.089,1.994,'light',up='deck')
    rail((s*2.353,1.263),(s*2.353,3.171),6.25)
box(0,6.861,1.533,2.562,.761,1.026,'hull',north='vent')
box(0,7.622,1.533,2.639,.094,1.109,'light',up='steel')
for i in range(10):
    box(0,7.127+i*.286,2.457,1.377-.079*i,.286,1.367-i*.065,'steel')
for s in (-1,1):
    box(s*.515,7.114,2.457,.178,2.916,.973,'steel',(0,0,-s*7.87))
    box(s*1.433,7.127,2.512,.481,.54,.563,'shadow')
    dome(s*1.433,7.667,2.512,.864)
    box(s*1.411,7.104,1.496,.652,.429,.605,'steel',sides='vent')
    box(s*1.725,7.29,1.507,.33,.354,.356,'hull',north='glass2')
    rail((s*1.836,1.609),(s*1.836,3.593),7.127)
    beam((s*.461,8.379,2.47),(s*1.135,8.971,2.47),.1,'shadow')
    beam((s*.344,9.622,2.47),(s*1.962,10.194,2.47),.085,'steel')
    beam((s*.27,10.779,2.47),(s*1.022,11.189,2.47),.072,'steel')
    for x,h,y in [(2.06,.61,10.23),(1.589,.49,10.23),(.981,.429,11.24),(.687,.619,11.24)]:
        box(x*s,y,2.469,.04,h,.04,'black')
        box(x*s,y+h,2.469,.061,.091,.061,'light')
    # Signal halyards.
    beam((s*1.912,7.203,2.414),(s*2.052,10.214,2.414),.025,'rope')
    beam((s*1.341,7.224,2.414),(s*1.541,10.214,2.414),.022,'rope')
    for k,c in enumerate(('ruby','white','blue','gold')):
        box(s*(1.47-.011*k),9.492-k*.204,2.534,.024,.152,.254,c)
    box(s*.917,11.254,2.47,.338,.321,.314,'hull',north='vent')
box(0,7.115,1.947,.928,2.926,.142,'steel',(-6.3,0,0))
box(0,8.343,1.706,.619,.417,.246,'hull',north='light')
box(0,9.802,2.46,.495,2.198,.517,'steel')
for y,w,d in [(8.967,2.318,.871),(9.81,1.947,1.09),(10.199,4.382,.368),(11.167,2.29,.757),(11.917,1.349,1.079)]:
    box(0,y,2.47,w,.105,d,'steel',up='deck')
    if 1.85<w<2.6:rail((-w/2,2.47+d/2),(w/2,2.47+d/2),y+.105)
box(0,10.542,1.968,1.069,.107,.882,'steel')
dome(0,10.649,1.797,.663)
box(0,12.022,2.47,.517,.491,.594,'hull',north='vent')
box(0,12.513,2.47,.148,1.298,.14,'shadow')
box(0,12.915,2.47,.742,.094,.172,'light')
box(0,13.586,2.47,.235,.174,.216,'steel')
box(0,13.761,2.47,.388,.083,.31,'black')
box(0,13.844,2.47,.09,.092,.089,'ruby')
box(0,8.954,1.477,.627,.114,1.13,'steel')
box(0,9.068,1.136,.263,.159,.27,'black')
bone('scanner',(0,9.227,1.136),'mast')
box(0,9.227,1.136,1.882,.144,.119,'white')
box(0,9.371,1.136,.284,.081,.139,'light')

bone('midships')
box(0,2.27,7.55,3.44,1.2,6.97,'steel',up='deck')
for z in (5.65,10.28):
    box(0,3.47,z,2.61,1.3,2.01,'steel')
    for s in (-1,1):
        box(s*1.454,3.47,z,.14,1.314,2.009,'steel',(0,0,-s*11.6))
        box(s*1.2,4.79,z+.113,.119,1.014,1.721,'steel',(0,0,-s*8.5))
        rail((s*1.414,z-.93),(s*1.414,z+1.018),4.881)
        box(s*1.375,4.771,z,.298,.11,2.104,'hull',up='deck')
    box(0,4.77,z,2.72,.11,2.14,'shadow')
    box(0,4.77,z+.14,2.14,1.09,1.68,'steel',(-12,0,0))
    box(0,5.73,z+.24,2.29,.38,1.87,'black',up='dark')
    for x in (-.55,.55):
        box(x,6.11,z+.28,.8,.16,1.36,'dark',up='black')
    for s in (-1,1):
        box(s*1.76,2.63,z,.15,.58,1.66,'hull',sides='vent')
        box(s*1.49,3.47,z,.09,2.21,.09,'light')
        rail((s*1.68,z-1.06),(s*1.68,z+1.06),3.47)
box(0,3.47,7.96,2.51,.16,1.92,'shadow',up='hatch')
for s in (-1,1):
    x=s*2.15
    for z in (6.61,8.802):
        box(s*2.069,3.47,z,.843,.078,.128,'steel')
        box(s*2.419,3.62,z,.038,.524,.042,'rope')
    box(s*2.064,4.101,7.703,.846,.117,2.388,'light',up='shadow')
    rail((s*2.44,6.573),(s*2.44,8.833),4.218)
    for z in (6.88,8.53):
        box(x,2.52,z,1.01,.14,.17,'shadow')
        beam((s*1.82,2.62,z),(s*2.48,3.75,z),.092,'light')
    box(x,2.71,7.69,.89,.39,2.47,'shadow',up='black')
    box(x,2.79,6.34,.58,.3,.39,'shadow')
    box(x,3.1,7.5,.58,.31,.99,'white',sides='glass3')
    for z in (4.66,5.23,10.61,11.18,11.75):
        box(x,2.53,z,.78,.4,.42,'white',sides='light')
        box(x,2.51,z,.12,.44,.44,'shadow')
    box(s*1.49,3.1,12.02,.13,3.9,.13,'shadow')
    box(s*1.49,6.99,12.02,.065,1.57,.065,'black')
bone('hangar')
box(0,2.29,14.45,3.87,2.06,5.15,'steel',up='deck',south='hangar')
for s in (-1,1):
    box(s*1.999,2.307,14.45,.183,2.015,5.151,'steel',(0,0,-s*7.2))
box(0,4.35,14.43,4.24,.14,5.34,'light',up='deck')
box(0,4.49,15.4,2.69,.12,1.68,'dark',up='hatch')
for s in (-1,1):
    box(s*2.19,2.32,16.38,.12,1.1,.59,'hull',sides='door')
    box(s*2.145,2.7,13.43,.12,.99,1.98,'shadow',sides='vent')
    box(s*2.139,3.19,15.36,.11,.46,.46,'',sides='life')
    rail((s*2.09,11.84),(s*2.09,17),4.49)
    box(s*1.54,4.49,13.63,.52,.52,.54,'hull')
    dome(s*1.54,5.01,13.63,.97)
    for z in (18.088,20.125,21.62,23.641):
        beam((s*2.308,1.26,z),(s*2.767,1.926,z),.076,'steel')
    for z in (17.52,19,21,23,24.87):
        box(s*2.27,2.306,z,.11,.052,.14,'gold')
box(0,4.49,12.92,1.49,1.1,1.84,'steel',sides='glass3',south='glass3')
box(0,5.59,12.92,1.63,.15,1.96,'light')
dome(0,5.74,12.97,1.12)
box(0,2.285,21.23,4.43,.066,7.78,'deck',up='helideck')
box(0,2.29,25.29,.065,1.86,.065,'light')
box(0,4.15,25.29,.097,.093,.097,'gold')
bone('ensign',(0,3.65,25.29))
box(0,3.36,25.82,.032,.71,1.06,'white',sides='flag')
bone('outfit')
for s in (-1,1):
    # Bow fairleads, capstans and mooring chain.
    for i in range(11):
        box((.246+i*.032)*s,2.557,-13.6+i*.204,.13 if i%2 else .06,.04 if i%2 else .09,.12,'shadow')
    for z in (-12.3,-11.4):
        roundbox(.52*s,2.71,z,.35,.058,'light')
    for z in (4.66,5.23,10.61,11.18,11.75):
        for off in (-.24,.24):
            box(2.15*s+off,2.515,z,.045,.437,.434,'dark')
    for z in (5.65,10.28):
        for k in range(3):
            box(s*1.548,3.716,z-.56+.56*k,.073,.74,.216,'shadow',(0,0,-s*11.6),sides='vent')
        box(s*.55,6.27,z+.28,.58,.094,1.08,'black',up='vent')
    for z in (19.25,22.61):
        box(2.60*s,1.895,z,.4,.105,2.49,'shadow',up='vent')
        rail((2.76*s,z-1.23),(2.76*s,z+1.23),2)
    box(1.883*s,2.39,17.051,.09,1.85,.08,'light')
    box(1.885*s,4.24,17.12,.28,.11,.135,'gold')
# Ladder to the hangar roof and a painted centreline on the apron.
for x in (1.59,1.82): box(x,2.31,17.098,.04,2.27,.04,'light')
for i in range(11): box(1.705,2.39+i*.199,17.12,.29,.032,.038,'light')
box(0,2.297,17.19,.086,.021,.32,'gold')


# Stretch the hull stations while retaining local seat spacing and deck heights.
# For yawed edges, stretch endpoints, then recompute heading and length.
for part in bones:
    part['pivot'][2]=round(part['pivot'][2]*1.12,4)
    for pos in part.get('locators',{}).values():pos[2]=round(pos[2]*1.12,4)
    for c in part['cubes']:
        length=c['size'][2]
        centre=(c['origin'][2]+length/2)*1.12
        if 'pivot' in c:c['pivot'][2]=round(centre,4)
        if 'rotation' in c and c['rotation'][1]:
            angle=c['rotation'][1]*pi/180
            c['rotation'][1]=round(degrees(atan2(sin(angle),1.12*cos(angle))),5)
            c['size'][2]=round(length*hypot(sin(angle),1.12*cos(angle)),4)
        else:c['size'][2]=round(length*1.12,4)
        c['origin'][2]=round(centre-c['size'][2]/2,4)
def geometry():
    return {'format_version':'1.12.0','minecraft:geometry':[{
        'description':{'identifier':'geometry.realship.shiranami','texture_width':SIZE,'texture_height':SIZE,
                       'visible_bounds_width':62,'visible_bounds_height':20,'visible_bounds_offset':[0,6,0]},
        'bones':bones}]}
