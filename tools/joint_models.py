"""New, original transport / flight / marine models for the combined edition."""
from math import sin,cos,radians,hypot,atan2,degrees,pi
import model as m
import refit, mh225, asazuki, shipyard
from model import tile,box as b,bone,beam,strip,roundbox
import airframes as a
from fleet import lettering

SEA=['mogami','osumi','lcac','shirase']
AIR=['f35b','f15j','c2','v22','ch47','blue']
ROAD=['hmv','truck','tug','tanker','medic','amphib']
NAMES=dict(zip(SEA+AIR+ROAD,[
    ('もがみ型 もがみ','Mogami'),('おおすみ型 おおすみ','Osumi'),('LCAC ホバークラフト','LCAC Hovercraft'),('砕氷艦 しらせ','Shirase'),
    ('F-35B','F-35B'),('F-15J','F-15J'),('C-2 輸送機','C-2 Transport'),('V-22 オスプレイ','V-22 Osprey'),
    ('CH-47 チヌーク','CH-47 Chinook'),('ブルーインパルス T-4','Blue Impulse T-4'),
    ('高機動車','Utility 4x4'),('大型輸送トラック','Cargo Truck'),('航空機牽引車','Airport Tractor'),
    ('航空燃料給油車','Airport Tanker'),('野外救急車','Field Ambulance'),('水陸両用車','Amphibious Rover')]))
# Seat elevation, camera, width and height of the central interaction volume.
SPECS=dict(zip(SEA+AIR+ROAD,[
    (6.04,32,4.55,2.29),(6.93,43,5,3.09),(2.67,14,3.2,1.08),(6.52,34,5.2,2.83),
    (1,12,1.55,1.8),(1.15,15,1.6,2.2),(1.59,27,2.6,3.15),(.89,17,2.1,2.22),(.98,17,1.85,2.14),(.89,11,1.41,1.7),
    (.82,6,1.83,1.85),(1.06,8,2.1,2.55),(.61,6,1.61,1.2),(1.06,8,2.1,2.55),(.91,7,2,2.21),(.96,7,2.07,1.85)]))

# Preserve the order of the original 16 equipment recipes and gallery tiles.
SEA.append('asazuki')
AIR.append('mh225')
NAMES.update(asazuki=('巡視船 あさづき PLH35','JCG Asazuki PLH 35'),
             mh225=('海上保安庁 MH225 スーパーピューマ','JCG MH225 Super Puma'))
SPECS.update(asazuki=(5.132,37,4.22,2.33),mh225=(.514,13,1.496,1.88))

def paint():
    a.textures()
    a.raptor_paint()
    refit.paint()
    for k,c in dict(olive='#53604b',forest='#35453a',leaf='#737b59',sand='#b7a774',aqua='#0080a4',
            navy='#153b74',blue='#145eb3',police='#304965',rescue='#f06b29',lemon='#ffd348',
            pearl='#e8eced',rust='#ac4138',rubber='#191f22',tar='#3e4c55',ocean='#284154').items():
        tile(k,c,24,24,1,6)
    def grille(d,w,h):
        for y in range(3,h,4):d.line((2,y,w-3,y),fill='#171e23',width=2)
        for x in range(4,w,12):d.line((x,1,x,h-2),fill='#7c877b',width=2)
    tile('grille','#424e4e',64,32,2,4,grille)
    def mark(d,w,h):
        d.ellipse((1,1,46,46),fill='#f6f9ed')
        d.line((24,10,24,38),fill='#13a2ae',width=9)
        d.line((10,24,38,24),fill='#13a2ae',width=9)
    tile('aid','#53604b',48,48,1,2,mark)
    def lines(d,w,h):
        for y in range(8,h,13):d.line((0,y,w,y),fill='#333f45',width=2)
        for x in (5,w-6):d.line((x,0,x,h),fill='#ffbe3c',width=4)
    tile('floor','#52616b',80,116,1,4,lines)
    shipyard.paint()
    def gauge(d,w,h):
        d.rectangle((0,0,w-1,h-1),fill='#162e36',outline='#94aeb5',width=3)
        for i in range(5,75,8):d.line((i,5,i,53),fill='#235654')
        for i in range(5,54,8):d.line((4,i,76,i),fill='#235654')
        d.line((6,24,22,25,28,17,36,26,40,32,46,24,74,24),fill='#64e6c1',width=2)
        for i in range(7,74,9):d.rectangle((i,42,i+5,48),fill='#dfa646' if i<22 else '#6abbd4')
    tile('gauge','#202c34',80,58,1,0,gauge)
    for k,label,color,ink in [('mogami','1','#96a9b6','#fafefe'),('osumi','4001','#96a9b6','#ffffff'),
        ('shirase','5003','#f06b29','#ffffff'),('lcac','2101','#8d9ba7','#142430'),
        ('shipname','しらせ','#e8eced','#192a40'),('fuel','FUEL','#53604b','#ffeaa6'),
        ('rescueid','救 急','#53604b','#ffffff'),('tugid','T  06','#ffd348','#192932'),
        ('blueid','1','#145eb3','#ffffff'),('bluetext','Blue Impulse','#e8eced','#145eb3'),
        ('c2id','C-2','#bccbd5','#253e59'),('f15id','812','#bccbd5','#283845'),
        ('f35id','035','#717f90','#c7d4dc'),('tail47','47','#53604b','#f5df99')]:
        tile(k,color,112 if len(label)>4 else 64,32,1,0,lettering(label,24,any(ord(c)>128 for c in label),ink))

    mh225.paint()
    asazuki.paint()

def section(x,y,z,w,h,l,mat,**faces):
    a.band(x,y,z,w,h,l,mat,**faces)

def rim(x,y,z,r,axis='x'):
    for k in range(12):
        t=pi*k/6
        if axis=='x':b(x,y+r*cos(t)-.044,z+r*sin(t),.18,.088,.54*r,'rubber',(-30*k,0,0))
        else:b(x+r*sin(t),y+r*cos(t)-.052,z,.539*r,.104,.23,'iron',(0,0,30*k))

def road(k):
    big=k in ('truck','tanker')
    tug=k=='tug'
    if k=='amphib':return refit.amphib()
    medic=k=='medic'
    w=2.19 if big else 1.81 if tug else 1.98
    rear=4.88 if big else 1.77 if tug else 3.02 if medic else 2.14
    front=-1.36 if big else -1.52 if tug else -2.07
    mat='lemon' if tug else 'olive'
    r=.435 if big else .295 if tug else .38
    axles=[-.68,2.97,4.08] if big else [-.98,rear-.708]
    b(0,.378,(rear+front)/2,w-.3,.253,rear-front,'charcoal')
    for z in axles:
        b(0,r-.104,z,w-.12,.208,.204,'tire')
        for s in (-1,1):
            x=s*(w/2-.04)
            rim(x,r,z,r-.044)
            b(x,r*.46,z,.31,r*1.08,r*1.57,'rubber',sides='wheel')
            b(x,r*.21,z,.30,r*1.58,.97*r,'rubber')
            b(x+s*.145,r*.63,z,.041,r*.74,r*.74,'iron',sides='hub')
            b(x,r*2+.016,z,.462,.096,r*2.58,mat)
            for sign in (-1,1):b(x,1.95*r-.15,z+sign*r*1.197,.415,.192,.112,mat,(-sign*26,0,0))
    b(0,r+.19,(rear+front)/2,w-.17,.292,rear-front,mat)
    y=SPECS[k][0]
    b(0,y-.102,.047,w-.102,.406,1.557,mat)
    if not big:
        b(0,y-.057,(front-.698)/2,w-.162,.282,-front-.67,mat,(6,0,0),north='grille')
        b(0,y+.19,-1.226,.779,.055,.685,'forest' if not tug else 'iron',(6,0,0),up='grille')
    else:
        b(0,.754,-1.012,w-.048,.608,.712,mat,north='grille')
        b(.881,1.089,.851,.153,1.912,.16,'charcoal')
        b(.881,2.988,.784,.159,.135,.224,'rubber')
    if not tug:
        b(0,y+.292,-.81 if not big else -1.253,w-.166,.637,.099,'iron',(-12,0,0),north='wind')
        b(0,y+.886,-.113 if not big else -.286,w+.027,.135,1.73 if not big else 2.066,mat)
        b(0,y+.838,-.94 if not big else -1.27,w+.019,.071,.3,'forest')
        b(0,y+.289,.662,w-.164,.653,.144,mat,south='wind')
        if not big and not medic:
            b(0,y+1.021,.014,.746,.08,.64,'forest')
        for s in (-1,1):
            x=s*(w*.5-.061)
            b(x,y+.26,-.045,.108,.649,1.422,mat,sides='window')
            b(x,y-.126,.016,.165,.443,1.539,mat)
            b(x+s*.089,y+.158,.514,.033,.062,.226,'charcoal')
            b(x+s*.133,y+.624,-.61,.351,.05,.045,'iron')
            b(x+s*.301,y+.528,-.61,.094,.239,.169,'tire',south='light')
            b(x+s*.06,y-.264,.241,.31,.072,1.026,'iron')
    else:
        b(0,y,.521,.816,.747,.164,'charcoal')
        b(0,y+.13,-.472,.188,.447,.139,'iron')
        b(0,y+.548,-.472,.442,.066,.276,'rubber')
        b(0,.69,1.358,1.749,.409,.822,'lemon',south='tugid')
        b(.748,1,1.45,.082,.599,.083,'iron')
        b(.748,1.599,1.45,.166,.182,.166,'orange')
        b(0,.456,1.946,.247,.182,.458,'iron')
    for s in (-1,1):
        b(s*w*.331,y-.038,front-.047,.31,.172,.102,'white')
        b(s*w*.411,y-.049,front-.052,.091,.148,.112,'orange')
        b(s*w*.361,.629,rear,.227,.152,.11,'ruby')
    b(0,.443,front-.101,w,.159,.192,'charcoal')
    b(0,.431,rear+.063,w,.149,.182,'charcoal')
    if big:
        b(0,.969,2.876,2.171,.183,4.04,'forest',up='floor')
        if k=='truck':
            for s in (-1,1):
                b(s*1.026,1.152,2.89,.094,.548,3.99,'olive')
                for z in (1.09,2.02,2.98,3.93,4.696):b(s*1.082,1.122,z,.052,.61,.078,'forest')
            b(0,1.166,4.831,2.027,.533,.089,'olive')
            b(0,1.701,2.526,2.011,.91,3.068,'leaf',(0,0,0),south='forest')
            b(0,2.608,2.526,1.73,.229,3.068,'leaf')
            for z in (1.125,2.06,3.032,3.921):b(0,1.718,z,2.041,1.132,.048,'forest')
        else:
            section(0,2.016,2.786,2,1.731,3.743,'olive')
            for z in (1.248,2.763,4.268):section(0,2.016,z,2.058,1.778,.101,'forest')
            for s in (-1,1):
                b(s*1.011,1.769,2.117,.032,.464,.951,'olive',sides='fuel')
                b(s*.929,1.296,4.698,.141,1.101,.189,'iron')
            for j in range(6):b(.591,1.212+j*.261,4.806,.572,.053,.123,'light')
            roundbox(0,2.868,2.763,.598,.117,'charcoal')
    elif medic:
        b(0,.903,1.861,2.057,1.418,2.312,'olive',south='wind')
        b(0,2.321,1.861,2.127,.112,2.413,'leaf')
        for s in (-1,1):
            b(s*1.039,1.341,1.553,.04,.7,.7,'olive',sides='aid')
            b(s*1.038,1.417,2.482,.039,.386,.848,'olive',sides='rescueid')
            b(s*.48,1.937,-.339,.416,.14,.172,'ruby')
        b(0,.954,3.053,.067,1.349,.1,'forest')
    elif not tug:
        b(0,y+.106,1.46,w-.149,.106,1.402,'forest')
        for s in (-1,1):
            b(s*.862,y+.149,1.511,.151,.485,1.419,mat)
            b(s*.612,y+.244,1.52,.349,.212,1.209,'sand')
        b(0,y+.244,2.115,1.76,.357,.159,mat)
        b(.769,y+.442,1.919,.034,1.649,.03,'iron')
        b(0,y+.252,2.283,.677,.672,.268,'tire',south='wheel')

    refit.road(k,w,y,r,front,rear,axles)

def wings(s,x1,x2,lead,end,back,tip,y,mat,n=18):
    for j in range(n):
        f=(j+.5)/n
        a1=lead+f*(end-lead); a2=back+f*(tip-back)
        b(s*(x1+f*(x2-x1)),y,(a1+a2)/2,(x2-x1)/n,.125,a2-a1,mat)
    for p,q in [(lead,end),(back,tip)]:
        a.edge_line(s*x1,p,s*x2,q,y-.008,.137,.11,'edge' if mat!='pearl' else 'blue')
    a.edge_line(s*x1,back-.154,s*x2,tip-.154,y+.131,.012,.037,'iron')
    b(s*x2,y+.012,end+.126,.117,.11,.204,'ruby' if s>0 else 'green')

def jet(k):
    demo=k=='blue'; f35=k=='f35b'
    base='pearl' if demo else 'slate' if f35 else 'skin'
    trim='blue' if demo else 'ash' if f35 else 'rear'
    front=-1.619 if demo else -2.072
    rear=5.65 if demo else 6.252 if f35 else 8.162
    y=SPECS[k][0]
    w=.918 if demo else 1.436 if f35 else 1.347
    for i in range(12):
        t=(i+.5)/12
        d=w*(.069+.931*t**.71)
        section(0,y-.091,front+(i+.5)*(-front-.418)/12,d,d*.665,(-front-.418)/12,
                'iron' if i<6 and not demo else base)
    refit.faired_jet(k,y,w,rear,base,trim)
    for s in (-1,1):
        if f35:wings(s,.689,2.917,1.036,3.589,4.944,4.272,y+.11,base,24)
        elif demo:wings(s,.514,2.733,1.305,2.567,3.574,3.377,y,base)
        else:wings(s,.773,3.532,1.321,4.518,5.982,5.181,y+.131,base,26)
        wings(s,.373,1.678 if demo else 2.099,rear-2.021,rear-.581,rear+.374,rear-.036,y+.089,trim,13)
        if not f35:
            b(s*(2.02 if demo else 2.62),y+(.135 if demo else .266),3.01 if demo else 4.448,.548,.019,.549,'skin',up='flag_skin')
        if not demo:
            for i in range(11):
                f=(i+.5)/11
                lead=rear-2.367+f*1.342
                b(s*(.731+f*(.738 if f35 else .082)),y+.275+i*.129,(lead+rear-.17)/2,.137,.145,rear-.17-lead,trim,(0,0,s*(27 if f35 else 3)))
            b(s*(1.209 if f35 else .866),y+.848,rear-.823,.044,.346,.689,trim,(0,0,s*(27 if f35 else 3)),sides='f35id' if f35 else 'f15id')
        if not f35:
            section(s*(.312 if demo else .478),y-.059,rear+.143,.498 if demo else .738,.572 if demo else .668,.496,'iron',south='tire')
    if f35:
        section(0,y-.051,rear+.267,.986,.846,.565,'iron',south='tire')
        b(0,y+.431,1.451,.826,.239,.982,base,up='vent')
        b(0,y+.649,1.578,.844,.058,.728,trim,up='panel22')
    if demo:
        for j in range(10):b(0,y+.282+j*.139,4.314+j*.075,.154,.139,2.193-j*.136,'blue')
        b(0,y+1.021,4.996,.17,.575,.655,'blue',sides='blueid')
    bone('gear',(0,.68,1.4),'base')
    for x,z in [(0,-.518),(-.679,rear*.551),(.679,rear*.551)]:
        a.axle(x,z,.366)
        b(x,.193,z,.087,y-.367,.108,'iron')
        b(x,.347,z,.152,.103,.155,'light')
        b(x+(.12 if x>0 else -.12),.302,z,.046,.281,.382,base)
        beam((x,.228,z),(x,y-.169,z+.322),.06,'rear')

def rotor(name,x,y,z,parent,r,n):
    bone(name,(x,y,z),parent)
    b(x,y-.17,z,.316,.316,.316,'iron')
    for i in range(n):
        t=2*pi*i/n+(pi/3 if name=="aft" else 0)
        for lo,hi,mat in [(.08,.23,'iron'),(.23,.944,'tire'),(.944,1,'gold')]:
            strip((x+r*lo*cos(t),z+r*lo*sin(t)),(x+r*hi*cos(t),z+r*hi*sin(t)),y,.048,.198,mat)

def large_air(k):
    heavy=k=='c2'; tandem=k=='ch47'
    mat='skin' if heavy else 'olive' if tandem else 'mist'
    accent='rear' if heavy else 'forest' if tandem else 'slate'
    w,h,z=(3.4,3.56,10.5) if heavy else (2.04,2.07,6.77)
    y=h/2+.47
    section(0,y,.11,w,h,2.32,mat)
    refit.cabin_shape(k,w,h,z,mat,accent,y)
    if heavy:
        for j in range(12):
            f=(j+.5)/12
            section(0,h+.21+.91*f,z+f*5.16,w*(1-.855*f),1.327-.948*f,.43,mat)
            b(0,h+.456+j*.309,z+1.123+j*.243,.233,.309,3.613-j*.163,accent)
        b(0,6.07,z+3.798,.25,.681,1.274,mat,sides='c2id')
        for s in (-1,1):
            wings(s,1.22,11.12,2.16,7.16,6.822,8.477,h+.243,mat,36)
            wings(s,.03,4.554,z+3.258,z+5.029,z+5.567,z+6.22,h+4.026,mat)
            x=s*4.326
            b(x,2.428,4.158,.272,1.445,1.732,accent,(-16,0,0))
            for p,d,l,t in [(2.412,1.655,.203,'iron'),(3.529,1.606,2.028,mat),(4.782,1.153,.489,'iron')]:
                section(x,2.079,p,d,d,l,t,north='fan',south='tire')
            b(s*7.35,h+.377,6.679,1.086,.019,1.086,mat,up='flag_skin')
    elif tandem:
        for j in range(9):b(0,2.5+.147*j,6.013+j*.06,1.247-.08*j,.147,1.665-.071*j,mat)
        for s in (-1,1):
            section(s*.834,2.641,5.412,.67,.71,1.778,accent,north='fan',south='tire')
            for j in range(5):b(s*1.031,1.867,1.718+j*.92,.037,.331,.452,accent,(21,0,0))
            b(s*.55,2.612,6.108,.18,.336,.598,mat,sides='tail47')
        b(0,2.45,0,.775,.427,1.19,accent)
        b(0,2.81,0,.209,.487,.228,'iron')
    else:
        for s in (-1,1):
            wings(s,.718,4.936,2.32,2.61,4.049,3.534,2.42,mat)
            wings(s,0,2.43,6.433,6.72,7.606,7.751,2.209,mat)
            for j in range(8):b(s*2.427,1.523+.25*j,6.962+j*.071,.157,.25,1.389-j*.093,accent)
        b(0,2.05,6.928,1.012,.445,1.036,mat)
    bone('ramp',(0,.54,z),'base')
    b(0,.54,z,w-.336,h-.203,.134,accent,north='floor',south='rollup')
    b(0,.534,z+.077,w-.319,.146,.056,'iron',south='hazard')
    for side in (-1,1):
        b(side*(w*.5-.158),.54,z,.122,h-.203,.196,mat)
    if tandem:
        rotor('front',0,3.338,.089,'base',4.941,3)
        rotor('aft',0,4.018,6.42,'base',4.941,3)
    elif not heavy:
        for s,n in [(-1,'left'),(1,'right')]:
            x=s*4.93
            bone('tilt_'+n,(x,2.52,3.025),'base')
            b(x,1.477,3.025,.746,2.482,.91,accent,down='vent',up='fan')
            b(x,1.894,3.025,.821,1.632,.716,mat)
            b(x,3.93,3.025,.23,.619,.231,'iron')
            b(x,2.092,2.566,.499,1.528,.099,'rear',north='vent')
            b(x,1.333,3.027,.611,.197,.721,'iron',down='fan')
            b(x,3.927,3.022,.612,.206,.599,'mist')
            b(x,4.101,3.024,.434,.208,.425,'iron')
            b(x+s*.392,2.672,3.056,.077,.441,.492,'mist',sides='flag_skin')
            rotor('rotor_'+n,x,4.58,3.025,'tilt_'+n,3.346,3)

STATIONS={'mogami':[(-13,.13),(-9,1.83),(-4,2.6),(7,2.68),(21,2.17)],
'osumi':[(-18,.27),(-13,3.25),(-8,4.08),(12,4.15),(32,3.86)],
'shirase':[(-12,.478),(-9,2.81),(-4,3.66),(15,3.67),(24,3.12)],
'lcac':[(-5,3.17),(6,3.17)]}

def cabin(x,y,z,w,h,l,mat):
    b(x,y,z,w,h-.63,l,mat)
    b(x,y+h-.63,z,w+.235,.499,l+.186,'iron')
    for s in (-1,1):
        for j in range(7):
            b(x+w*s*(j-3)/7,y+h-.599,z+s*(l/2+.11),w/7-.038,.413,.067,'wind')
            b(x+s*(w/2+.128),y+h-.599,z+l*(j-3)/7,.069,.413,l/7-.04,'wind')
        b(x+s*w*.491,y+h-.103,z,.152,.196,.173,'ruby' if s>0 else 'green')
    b(x,y+h-.131,z,w+.382,.131,l+.386,mat,up='tar')

def ship(k):
    hover=k=='lcac'; ice=k=='shirase'; transport=k=='osumi'
    if not hover:return shipyard.ship(k,STATIONS[k],SPECS[k][3])
    h=SPECS[k][3];mat='hull';body='slate'
    if hover:
        shipyard.cushion()
        for j in range(24):
            b(0,-.26,-5+(j+.5)*11/24,6.974,.992,.447,'rubber')
            for s in (-1,1):b(s*3.521,-.117,-5+(j+.5)*11/24,.309,.671,.443,'tire')
        b(0,.62,.5,6.412,.46,11,'slate',up='floor')
        for s in (-1,1):
            x=s*2.401
            cabin(x,h,-2.153,1.346,1.78,3.718,mat)
            b(x,h,.961,1.877,1.254,2.496,mat,up='vent',sides='grille')
            shipyard.duct(x)
            b(x,1.118,2.945,.874,1.18,.78,body)
            b(x,2.093,3.665,.439,.437,.817,'iron')
            b(x,1.144,5.034,.168,2.045,1.156,body,sides=k)
            b(x,2.807,-1.395,.088,1.216,.097,'iron')
            b(s*2.39,h+.043,-2.54,1.463,1.014,2.67,'plate21',sides='door')
            b(s*2.43,h+.09,-3.922,1.45,.168,.108,'gold',north='hazard')
            b(s*2.438,h+.338,-4.019,1.203,.375,.213,'iron',north='grille')
            b(s*2.401,1.024,4.942,.343,.221,1.617,'iron')
            for t in (-1,1):
                b(s*2.401+t*.916,1.042,3.682,.116,.857,.326,'rear')
                b(s*2.401+t*.672,1.074,4.834,.097,1.671,.733,'rear',(0,t*11,0))
                b(s*2.401+t*.545,2.857,-1.757,.167,.173,.271,'light')
            refit.rail((s*3.13,-3.953),(s*3.13,.885),h+.06,.79)
            b(s*1.487,h+.037,.29,.076,.146,10.14,'lemon')
        b(0,h+.012,-4.475,3.05,.109,1.038,'iron',up='hazard')
        for s,n in [(-1,'left'),(1,'right')]:
            x=s*2.401
            bone('fan_'+n,(x,2.315,3.678),'base')
            for j in range(3):b(x,1.158,3.643,.196,2.314,.157,'charcoal',(0,0,j*60))
        bone('ramp',(0,h,6),'base')
        b(0,h,6,3.051,1.882,.146,'iron',south='floor')
        return
def model(k):
    m.bones=[]
    bone('base',parent=None)
    (asazuki.model if k=="asazuki" else mh225.model if k=="mh225" else ship if k in SEA else road if k in ROAD else jet if k in ('blue','f35b','f15j') else large_air)(k)
    import finish27
    m.group=m.bones[0]
    if k in AIR:finish27.aircraft(k)
    if k in ROAD:finish27.road(k)
    if k=='blue':
        from copy import deepcopy
        for s in (-1,1):
            name='wing'+str(s+1)
            copy=deepcopy(m.bones[0]);copy['name']=name;copy['parent']='base'
            copy['pivot']=m.vec((s*7,0,5))
            for c in copy['cubes']:
                for field in ['pivot','origin']:
                    if field in c:c[field][0]+=s*112;c[field][2]+=80
            m.bones.append(copy)
    result=a.finish(k,{'asazuki':62,'mogami':52,'shirase':56,'osumi':72,'c2':43,'blue':32}.get(k,29))
    result['minecraft:geometry'][0]['description']['visible_bounds_height']=35
    return result

if __name__=='__main__':
    with a.fresh_atlas():
        paint()
        for k in NAMES:
            model(k)
            print(k,sum(len(u['cubes']) for u in m.bones),min(min(c['size']) for u in m.bones for c in u['cubes']))
