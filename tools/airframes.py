"""Original Bedrock models for Realship Aviation. Local forward is -Z."""
from math import sin,cos,radians,atan2,degrees,hypot,pi
from contextlib import contextmanager
from random import Random
from PIL import Image
import model as m
from scale import resize
from model import tile, box, strip, beam, bone, roundbox
from fleet import lettering

@contextmanager
def fresh_atlas():
    # Never change the textures, coordinates or RNG of an existing ship.
    keys=('tx','ty','row','rng','tiles','atlas','bones','group')
    saved={k:getattr(m,k) for k in keys}
    try:
        m.tx=m.ty=m.row=0
        m.rng=Random(601)
        m.tiles={}
        m.atlas=Image.new('RGBA',(1024,1024),'#bac9d1')
        yield
    finally:
        for k,v in saved.items():setattr(m,k,v)

def cockpit(d,w,h):
    dark='#112636'
    d.rectangle((0,0,w-1,h-1),fill=dark,outline='#536779',width=2)
    d.polygon([(4,4),(w-5,4),(w-5,h*.32),(4,h*.68)],fill='#345d76')
    d.polygon([(4,4),(w*.52,4),(4,h*.43)],fill='#52899c')
    d.line((5,5,w-6,5),fill='#a4ccd6',width=2)
    d.line((7,h*.53,w*.48,7),fill='#679aae',width=2)
    d.line((5,h-5,w-6,h-5),fill='#294355',width=2)
def clear_pane(d,w,h):
    # Alpha-test cutout, including on devices that draw both sides of a pane.
    d.rectangle((0,0,w-1,h-1),outline='#243d50',width=3)
    d.rectangle((3,3,w-4,h-4),outline='#88afc3',width=1)
    d.line((5,12,12,5),fill='#afcfda',width=2)
    d.line((10,12,17,5),fill='#719aad',width=1)
def seal(d,w,h):
    d.ellipse((1,1,w-2,h-2),fill='#f3f4ed')
    d.ellipse((5,5,w-6,h-6),fill='#bf1933')
def panel(d,w,h):
    for y in (0,h-2):
        d.line((0,y,w,y),fill='#95a6b1')
        for x in range(5,w,9):d.point((x,y+1),fill='#708493')
    for x in range(14,w,40):d.line((x,0,x,h),fill='#acb9c4')
def vent(d,w,h):
    for y in range(3,h,5):d.line((2,y,w-3,y),fill='#607284',width=2)
def fan(d,w,h):
    for i in range(16):
        a=i*pi/8
        d.line((32,32,32+31*sin(a),32+31*cos(a)),fill='#4d5d66',width=3)
    d.ellipse((21,21,43,43),fill='#73818b',outline='#152836',width=2)
    d.ellipse((27,27,37,37),fill='#ced5d2')
def hatch(d,w,h):
    d.rounded_rectangle((2,2,w-3,h-3),7,outline='#5d7386',width=2)
    d.rounded_rectangle((10,10,w-11,h*.45),4,fill='#233749',outline='#e6eeee',width=3)
    d.line((w-16,h*.58,w-8,h*.58),fill='#ba4d3e',width=3)
    d.line((9,h-9,w-10,h-9),fill='#f5ad43',width=2)
def wheel(d,w,h):
    d.ellipse((5,5,w-6,h-6),fill='#727e82',outline='#0a111a',width=2)
    d.ellipse((10,10,w-11,h-11),fill='#ced6d6',outline='#344452')
    for i in range(6):
        a=i*pi/3
        x,y=15+7*cos(a),15+7*sin(a)
        d.ellipse((x,y,x+2,y+2),fill='#35444b')
def textures():
    for k,c in {'skin':'#bccbd5','cloud':'#dae4e7','belly':'#a5b4be','rear':'#96a9b6',
            'light':'#c9d3dc','white':'#eef1ec','haze':'#889eae','nose':'#586e7e','iron':'#435465',
            'edge':'#788f9f','tire':'#202932','charcoal':'#343e4b','glass':'#132c40',
            'orange':'#e86329','ruby':'#f03639','green':'#1cd2a0','gold':'#f5c24d'}.items():
        tile(k,c,24,24,1,4)
    tile('wind','#162d3c',58,42,0,0,cockpit)
    tile('clear_pane',None,80,64,0,0,clear_pane)
    tile('window','#162d3c',36,36,0,0,cockpit)
    tile('hull','#bdcbd5',160,52,2,9,panel)
    tile('fan','#141e28',64,64,0,0,fan)
    tile('vent','#293c48',48,30,1,3,vent)
    tile('door','#bdcbd5',44,76,1,7,hatch)
    tile('wheel','#202932',32,32,1,0,wheel)
    for base,tone in (('skin','#bdcbd5'),('cloud','#dae4e7')):
        tile('flag_'+base,tone,60,60,1,1,seal)
        tile('jmsdf_'+base,tone,188,44,1,4,lettering('海上自衛隊',34,True,'#2b4050'))
    for label,num,shade in [('pserial','5507','#bdcbd5'),('pcode','07','#bdcbd5'),
                            ('hserial','8421','#a5b4be'),('hcode','21','#dae4e7')]:
        tile(label,shade,98 if 'serial' in label else 54,40,1,3,lettering(num,32,False,'#253847'))

def band(x,y,z,w,h,l,material,**faces):
    # Rounded cross-section with a broad planar centre for side markings.
    for frac,offset,height in ((1,0,.51),(.854,.335,.16),(.854,-.335,.16),(.56,.4575,.085),(.56,-.4575,.085)):
        box(x,y+offset*h-height*h/2,z,w*frac,h*height,l,material,**(faces if offset==0 else {}))

def axle(x,z,d,width=.169):
    # Tires, hubs, and dark tread. Lowest point is at Y=0.
    box(x,d*.16,z,width,d*.68,d,'tire',sides='wheel')
    for a in (.08,.92):box(x,d*(a-.08),z,width-.007,d*.16,d*.62,'tire')
def pilot_seats(y,spacing):
    for s in (-1,1):
        x=spacing*s
        box(x,y-.19,0,.55,.19,.599,'iron')
        box(x,y,.281,.55,.845,.096,'charcoal')
        box(x,y+.825,.281,.343,.236,.128,'iron')
        box(x,y+.017,-.573,.164,.37,.086,'tire')
        box(x,y+.367,-.562,.344,.07,.083,'iron')
def start():
    m.bones=[]
    bone('airframe',parent=None)
    bone('cockpit_shell',parent='airframe')
def finish(key,w):
    geo=m.geometry()
    geo['minecraft:geometry'][0]['description'].update(identifier='geometry.realship.'+key,visible_bounds_width=w,
        visible_bounds_height=13,visible_bounds_offset=[0,3,0])
    return geo
def edge_line(x1,z1,x2,z2,y,h,depth,paint):
    dx,dz=x2-x1,z2-z1
    box((x1+x2)/2,y,(z1+z2)/2,hypot(dx,dz),h,depth,paint,(0,-degrees(atan2(dz,dx)),0))
def wing(s,a,b,front1,front2,rear1,rear2,y,h,n):
    # Sweep the leading and trailing edges continuously over stepped infill.
    for j in range(n):
        t=(j+.5)/n
        lo=front1+(front2-front1)*t
        hi=rear1+(rear2-rear1)*t
        box(s*(a+(b-a)*t),y,(lo+hi)/2,(b-a)/n,h,hi-lo,'skin',down='belly')
    for f,g,tone in [(front1,front2,'haze'),(rear1,rear2,'edge')]:
        edge_line(a*s,f,b*s,g,y+.009,h-.018,.239,tone)
    edge_line(a*s,rear1-.27,b*s,rear2-.27,y+h+.001,.014,.039,'edge')
def jet(s,x,z):
    x*=s
    # Individual nacelles, shaded circular faces, intake rings and pylons.
    box(x,1.315,z+.46,.304,.501,1.663,'edge',(-9,0,0))
    for dz,w,length,mat in [(0,.947,1.19,'cloud'),(-.642,.966,.105,'edge'),(.723,.814,.264,'belly'),
                             (.991,.615,.272,'iron'),(1.169,.41,.085,'tire')]:
        band(x,1.164,z+dz,w,w,length,mat)
    for i in range(12):
        a=30*i
        box(x+.417*sin(radians(a)),1.164+.417*cos(radians(a))-.046,z-.716,.238,.092,.136,'belly',(0,0,a))
    box(x,.822,z-.704,.684,.684,.033,'tire',north='fan')
    box(x,1.079,z-.779,.169,.169,.114,'edge')
    box(x,1.228,z+1.218,.191,.11,.26,'charcoal')
    box(x+.47*s,1.015,z-.278,.043,.229,.44,'iron',sides='vent')
    for i in (-1,1):box(x+i*.123,1.474,z+.537,.055,.248,1.2,'belly')
def p1():
    start()
    # Cabin width is slightly enlarged for side-by-side Minecraft players.
    for z,w,h,l,y,c in [(-3.547,.359,.31,.16,1.925,'nose'),(-3.39,.75,.58,.16,1.94,'nose'),
                         (-3.205,1.012,.816,.21,1.957,'nose'),(-2.97,1.31,1.052,.26,1.975,'nose'),
                         (-2.705,1.553,1.231,.27,1.994,'nose'),(-2.405,1.746,1.35,.33,2.003,'skin'),
                         (-2.065,1.94,1.471,.35,2.014,'skin'),(-1.679,2.123,1.606,.422,2.035,'skin')]:
        band(0,y,z,w,h,l,c)
    # Keep the whole foreground separate from the cabin behind the pilot.
    band(0,1.75,-.377,2.33,1.39,2.187,'skin')
    box(0,2.104,-1.36,2.106,.551,.269,'skin')
    box(0,3.368,-.101,1.775,.175,1.67,'cloud')
    box(0,3.265,-.237,2.018,.141,1.82,'skin')
    box(0,3.14,-1.159,1.469,.154,.256,'skin',(-31,0,0))
    pilot_seats(1.769,.466)
    for s in (-1,1):
        # The front is open from inside, with clear centre sight lines.
        box(s*.366,2.536,-1.474,.721,.629,.049,'',(-31,0,0),north='clear_pane')
        strip((s*.705,-1.37),(s*1.105,-.696),2.434,.727,.076,'iron',sides='clear_pane')
        box(s*1.115,2.352,-.003,.091,.77,1.31,'skin',sides='clear_pane')
        box(s*1.045,3.087,-.056,.207,.205,1.496,'skin')
        box(s*1.123,2.375,.622,.119,.811,.108,'cloud')
        box(s*1.163,2.357,.045,.069,.786,.076,'skin')
        box(s*1.17,1.834,-.197,.061,.36,.54,'skin',sides='pcode')
        box(s*.776,2.433,-1.193,.1,.216,.462,'skin')
    beam((0,2.526,-1.685),(0,3.139,-1.272),.047,'haze')
    bone('cabin',parent='airframe')
    band(0,2.263,5.473,2.39,2.454,9.52,'skin',sides='hull')
    for j in range(12):
        t=(j+.5)/12
        band(0,2.263+t*.676,10.233+(j+.5)*.416,2.39-2.023*t**1.48,2.454-2.082*t,.416,'skin')
    box(0,2.843,15.716,.171,.173,1.092,'rear')
    box(0,2.886,16.471,.081,.09,.429,'edge')
    for s in (-1,1):
        x=1.204*s
        box(x,1.662,1.154,.054,1.247,.58,'skin',sides='door')
        box(x,2.092,2.084,.061,.828,.828,'skin',sides='flag_skin')
        box(x,2.165,3.969,.053,.594,2.804,'skin',sides='jmsdf_skin')
        for z in (5.906,7.14,8.856,9.73):
            box(x,2.368,z,.073,.403,.422,'edge',sides='window')
            box(x,2.283,z,.086,.068,.398,'haze')
        box(s*1.196,1.59,9.04,.057,.072,1.021,'white')
        box(s*1.163,2.063,10.541,.062,.67,.54,'skin',sides='door')
        for z in (1.74,3.034,4.968,8.578):
            box(s*.891,1.264,z,.152,.128,.219,'edge')
    # Crown fairing, beacon and dorsal aerials.
    box(0,3.489,2.51,.635,.141,1.542,'cloud')
    box(0,3.63,2.528,.421,.093,1.133,'skin')
    box(0,3.491,6.226,.148,.112,.145,'ruby')
    for z in (1.015,4.382,7.317,9.332):
        box(0,3.478,z,.059,.255,.193,'edge',(-18,0,0))
    box(0,.843,2.788,.706,.215,1.27,'belly')
    box(0,.726,2.783,.416,.145,.703,'iron')
    bone('planes',parent='airframe')
    for s in (-1,1):
        wing(s,.84,4.145,3.355,4.682,7.594,7.819,1.617,.282,10)
        wing(s,4.145,9.613,4.682,7.109,7.819,8.263,1.677,.172,20)
        box(s*9.627,1.678,7.675,.171,.18,1.274,'edge')
        box(s*9.649,1.695,7.156,.181,.156,.238,'ruby' if s>0 else 'green')
        box(s*7.61,1.852,7.068,1.083,.022,1.084,'skin',up='flag_skin')
        for x,z in [(2.599,3.309),(5.587,4.488)]:jet(s,x,z)
        for x,z in [(2.412,7.689),(4.056,7.872),(6.504,8.039),(7.718,8.159)]:
            box(x*s,1.542,z,.14,.184,.717,'belly')
        wing(s,.178,3.883,11.617,13.669,14.412,14.563,2.913,.175,14)
        box(3.878*s,2.921,14.136,.099,.164,.982,'edge')
    bone('fin',parent='airframe')
    for j in range(14):
        f=j/14
        front=10.26+2.77*f
        end=14.34+.253*f
        box(0,3.102+j*.248,(front+end)/2,.394-.151*f,.248,end-front,'skin')
    beam((0,3.12,10.201),(0,6.589,12.992),.146,'haze')
    box(0,6.569,13.806,.282,.131,1.753,'edge')
    box(0,6.7,13.411,.221,.075,.238,'ruby')
    for s in (-1,1):
        box(s*.167,5.135,13.523,.049,.494,1.308,'skin',sides='pserial')
        box(s*.142,6.118,13.79,.047,.106,.987,'iron')
    bone('gear',(0,1.617,4.237),'airframe')
    for s in (-1,1):
        x=s*1.572
        box(x,.461,6.268,.14,1.213,.149,'iron')
        beam((x,.508,6.268),(x,1.656,5.71),.09,'belly')
        box(x,.71,6.271,.246,.482,.222,'belly')
        box(x,.287,6.268,.159,.164,.979,'edge')
        for z in (5.971,6.562):
            for d in (-.138,.138):axle(x+d,z,.548)
        axle(.118*s,-.413,.462)
    box(0,.198,-.413,.099,.958,.103,'iron')
    beam((0,.414,-.413),(0,1.139,.118),.077,'edge')
    box(0,.549,-.423,.168,.266,.167,'light')
    return finish('p1',38)

# P-1 spans 20.3125 blocks from nose to tail. Both aircraft share its length scale.
AIR_SCALE=20.3125/38
MAIN_RADIUS=8.2*AIR_SCALE
TAIL_RADIUS=1.7*AIR_SCALE
# At full sweep, overall length = main radius + hub spacing + tail radius.
HUB_GAP=19.8*AIR_SCALE-MAIN_RADIUS-TAIL_RADIUS
HELI_Z=HUB_GAP/(8.934-1.366)
HELI_X,HELI_Y=.593,.575
HELI_SEAT=(.318,.497)

def sh60k():
    start()
    # A low, rounded nose, upper windshield brow and open cockpit interior.
    for z,w,h,l,y in [(-2.308,.613,.372,.215,1.239),(-2.049,1.114,.637,.303,1.291),
                       (-1.751,1.478,.855,.293,1.328),(-1.45,1.761,1.019,.31,1.334),
                       (-1.154,1.926,1.195,.284,1.274)]:
        band(0,y,z,w,h,l,'cloud')
    band(0,.786,-.237,2.134,.576,1.551,'cloud')
    box(0,.755,-.855,1.77,.41,.393,'cloud')
    box(0,1.17,-.901,1.687,.548,.416,'iron',up='charcoal')
    box(0,2.594,-.122,1.83,.172,1.68,'cloud')
    box(0,2.765,-.029,1.404,.135,1.294,'belly')
    box(0,2.56,-.929,1.794,.107,.164,'iron')
    box(0,.6,-1.789,1.197,.269,.832,'belly')
    band(0,.642,-1.474,1.359,.45,.791,'belly')
    box(0,1.042,-2.401,.416,.257,.184,'nose',north='window')
    box(0,1.479,-2.14,.632,.185,.157,'iron',north='wind')
    # Seats fit below the roof. Front panes have just their exterior faces.
    pilot_seats(HELI_SEAT[1]/HELI_Y,HELI_SEAT[0]/HELI_X)
    for s in (-1,1):
        box(s*.403,1.734,-1.151,.784,.994,.043,'',(-29,0,0),north='clear_pane')
        beam((s*.811,1.782,-1.417),(s*.811,2.627,-.903),.068,'iron')
        strip((s*.798,-1.351),(s*1.045,-.72),1.745,.856,.056,'iron',sides='clear_pane')
        box(s*.966,1.226,-.922,.131,.513,.475,'charcoal',sides='window')
        box(s*1.011,.89,-.113,.102,.837,1.26,'cloud')
        box(s*1.023,1.726,-.133,.079,.867,1.191,'iron',sides='clear_pane')
        box(s*1.058,1.713,.139,.072,.914,.059,'iron')
        box(s*1.041,1.171,.485,.101,1.46,.095,'belly')
        box(s*1.083,1.417,.262,.069,.076,.176,'iron')
        box(s*1.075,1.058,-.122,.069,.42,.612,'cloud',sides='hcode')
        box(s*.837,2.593,-.043,.374,.146,1.226,'glass',up='wind')
        box(s*.956,2.536,-.082,.175,.106,1.463,'cloud')
        box(s*.561,1.586,-1.736,.176,.133,.191,'white')
        box(s*.54,1.749,-1.623,.078,.083,.627,'iron')
        box(s*.487,1.27,-2.078,.112,.105,.153,'iron',north='window')
    beam((0,1.788,-1.418),(0,2.612,-.917),.065,'iron')
    box(0,2.75,.054,.228,.133,.179,'ruby')
    bone('cabin',parent='airframe')
    band(0,1.652,1.797,2.142,2.148,2.544,'cloud')
    for i in range(6):
        z=3.071+i*.223
        band(0,1.68+i*.088,z+.1115,2.107-i*.23,2.061-i*.203,.223,'cloud')
    for s in (-1,1):
        x=s*1.092
        # Sliding cabin doors, rails, footsteps and side windows.
        box(x,1.01,1.676,.067,1.462,1.982,'belly')
        box(s*1.137,1.06,1.676,.043,1.358,1.885,'cloud')
        box(s*1.164,1.663,1.578,.049,.645,1.134,'iron',sides='wind')
        box(s*1.193,1.662,1.839,.037,.646,.041,'haze')
        box(s*1.176,1.411,.941,.048,.065,.221,'iron')
        box(s*1.16,1.039,1.872,.058,.326,1.578,'cloud',sides='jmsdf_cloud')
        for y in (.947,2.467):box(s*1.119,y,1.963,.109,.059,2.751,'edge')
        box(s*1.082,1.46,2.943,.101,.599,.599*HELI_Y/HELI_Z,'cloud',sides='flag_cloud')
        box(s*1.093,2.078,2.93,.086,.264,.391,'iron',sides='vent')
        for z in (1.112,2.267):
            box(s*1.167,.813,z,.419,.065,.069,'iron')
        box(s*1.338,.788,1.691,.108,.093,1.316,'edge')
        box(s*.892,2.444,1.797,.411,.207,2.214,'iron')
        band(s*.82,2.863,1.837,.814,.742,2.439,'belly',sides='vent')
        band(s*.82,2.901,.548,.776,.695,.181,'edge')
        box(s*.82,2.655,.432,.519,.492,.073,'charcoal',north='vent')
        band(s*.82,2.906,3.13,.624,.521,.423,'iron')
        box(s*.82,2.748,3.364,.402,.343,.093,'tire',south='vent')
        box(s*1.197,2.759,1.986,.147,.228,.812,'haze',sides='vent')
        box(s*1.171,2.966,1.134,.105,.186,.309,'ruby' if s>0 else 'green')
        box(s*.885,1.02,3.082,.34,.302,.649,'edge')
        beam((s*1.209,1.018,.383),(s*1.209,1.018,-.511),.049,'iron')
        box(s*1.098,1.006,-.422,.224,.062,.062,'edge')
    box(1.145,2.563,1.387,.324,.232,.733,'white',sides='vent')
    box(1.356,2.33,1.174,.102,.382,.103,'iron')
    box(1.356,2.194,1.174,.151,.138,.166,'gold')
    box(0,2.725,1.648,1.16,.502,1.8,'cloud')
    box(0,3.227,1.359,.814,.194,.986,'haze')
    box(0,2.709,2.969,.104,.321,.171,'edge',(-12,0,0))
    # Rising tapered tail boom, tailplane and fin.
    bone('boom',parent='airframe')
    for i in range(12):
        t=(i+.5)/12
        band(0,2.149+.55*t,4.34+t*4.312,.891-.56*t,.894-.575*t,4.312/12,'belly')
    for s in (-1,1):
        strip((s*.427,4.725),(s*.364,5.698),2.124,.316,.058,'belly',sides='hserial')
        wing(s,.063,1.742,7.173,7.626,8.294,8.351,2.326,.128,5)
        box(s*1.727,2.326,8,.094,.131,.777,'gold')
    for i in range(8):
        box(0,2.55+i*.194,8.222+.107*i,.322-i*.014,.194,1.073-.053*i,'belly')
    box(0,4.102,9.012,.238,.12,.666,'charcoal')
    box(0,4.224,9.057,.142,.087,.173,'ruby')
    box(0,2.624,7.703,.422,.469,.117,'edge')
    beam((0,1.848,6.824),(0,2.426,7.811),.066,'iron')
    # Three contact points.
    bone('gear',parent='airframe')
    for s in (-1,1):
        beam((s*.839,1.092,.541),(s*1.433,.303,.541),.129,'iron')
        beam((s*1.433,.331,.541),(s*1.433,.862,1.043),.079,'edge')
        box(s*1.201,.862,.782,.592,.194,.755,'belly')
    box(0,.184,3.828,.127,1.339,.133,'iron')
    beam((0,.286,3.828),(0,1.153,3.222),.093,'edge')
    # Resize only the fuselage. Both moving discs use circular, independent geometry.
    resize(m.bones,(HELI_X,HELI_Y,HELI_Z))
    for s in (-1,1):
        axle(s*1.488*HELI_X,.541*HELI_Z,.63*HELI_Y,.128)
        axle(s*.101*HELI_X,3.828*HELI_Z,.411*HELI_Y,.098)
    main_z=1.366*HELI_Z
    tail_z=main_z+HUB_GAP
    tail_y=5.4*AIR_SCALE-TAIL_RADIUS
    plane=2.303
    bone('transmission',parent='airframe')
    roundbox(0,3.421*HELI_Y,main_z,.41,.083,'iron')
    box(0,2.033,main_z,.112,.281,.112,'edge')
    roundbox(0,2.162,main_z,.327,.042,'belly')
    for s in (-1,1):
        beam((s*.161,2.017,main_z),(s*.064,2.287,main_z),.034,'iron')
        beam((0,2.031,main_z+s*.165),(0,2.258,main_z+s*.092),.031,'edge')
    bone('rotor',(0,plane,main_z),'airframe')
    roundbox(0,plane-.041,main_z,.322,.089,'charcoal')
    for i in range(4):
        deg=15+90*i
        angle=radians(deg)
        def blade(inner,outer,width,h,mat,dy=0):
            r=(inner+outer)/2
            box(sin(angle)*r,plane+dy-h/2,main_z+cos(angle)*r,
                width,h,outer-inner,mat,(0,deg,0))
        blade(.093,.515,.065,.058,'edge')
        blade(.207,.325,.124,.072,'iron')
        blade(.426,.623,.095,.046,'belly')
        blade(.576,MAIN_RADIUS-.263,.166,.034,'charcoal')
        blade(.664,.753,.171,.041,'white')
        blade(MAIN_RADIUS-.384,MAIN_RADIUS-.287,.17,.041,'gold')
        # Short swept, tapered outer ends, rounded to the disc envelope.
        for j in range(4):
            off=.014+.024*j
            r=MAIN_RADIUS-.234+j*.065
            w=.161-.017*j
            box(sin(angle)*r-cos(angle)*off,plane-.019-.006*j,
                main_z+cos(angle)*r+sin(angle)*off,w,.034,.071,'tire',(0,deg,0))
    roundbox(0,plane+.044,main_z,.211,.053,'haze')
    box(0,plane+.097,main_z,.071,.019,.071,'ruby')
    bone('tailhub',parent='airframe')
    box(0,tail_y-.052,tail_z,.426,.104,.127,'iron')
    box(0,tail_y-.099,tail_z,.217,.195,.217,'edge')
    bone('tailrotor',(-.225,tail_y,tail_z),'airframe')
    for i in range(4):
        deg=12+90*i
        for a,b,mat in [(.036,TAIL_RADIUS-.206,'charcoal'),
                        (TAIL_RADIUS-.206,TAIL_RADIUS-.132,'white'),
                        (TAIL_RADIUS-.132,TAIL_RADIUS-.0014,'ruby')]:
            r=(a+b)/2
            box(-.225,tail_y+r*cos(radians(deg))-(b-a)/2,tail_z-r*sin(radians(deg)),
                .035,b-a,.098,mat,(deg,0,0))
    box(-.247,tail_y-.072,tail_z,.096,.144,.14,'edge')
    return finish('sh60k',17)

# Single-seat arcade aircraft. Keep all foreground geometry on the same
# switchable bone as the clear panes to preserve the pilot's view.
JET_SEAT=1.18

def raptor_paint():
    for name,tone in [('fog','#a8b4be'),('slate','#717f90'),('mist','#919fae'),
                      ('ash','#84919f'),('lead','#536271'),('nickel','#c4ccd0'),
                      ('rim','#454c54'),('bronze','#855228')]:
        tile(name,tone,32,32,1,5)
    def tint(d,w,h):
        for y in range(h):
            f=y/h
            d.line((0,y,w,y),fill=(int(241-168*f),int(192-145*f),int(106-74*f)))
        d.polygon([(4,3),(w*.72,3),(w*.52,8),(4,12)],fill='#ffe8a5')
        d.line((0,h-3,w,h-3),fill='#392d2a',width=3)
    tile('amber','#c98040',72,42,0,0,tint)
    def star(d,w,h):
        d.rectangle((1,14,66,26),fill='#495864')
        d.ellipse((16,2,51,37),fill='#495864')
        for x in (3,50): d.rectangle((x,16,x+14,24),fill='#c2cdd3')
        d.polygon([(34+sin(i*pi/5)*r,20-cos(i*pi/5)*r) for i,r in enumerate([15,6]*5)],fill='#c2cdd3')
    tile('insignia','#919fae',68,40,0,0,star)
    tile('code22','#919fae',72,44,0,0,lettering('FF',40,False,'#364551'))
    tile('serial22','#919fae',90,24,0,0,lettering('04  022',21,False,'#364551'))
    def panel22(d,w,h):
        d.line((1,1,w-2,1,w-2,h-2),fill='#627080',width=2)
        d.line((0,3,w,3),fill='#a6b2bc')
        d.line((12,h-1,12,h-10,22,h-20,22,0),fill='#6e7986',width=2)
        for x in range(5,w-1,9):d.point((x,5),fill='#49515c')
    tile('panel22','#84919f',128,46,1,6,panel22)

def f22():
    start()
    # Chined nose and faceted, low-slung fuselage.
    stations=[(-2.4,.038,.98,1.04),(-1.31,.409,.80,1.32),(-.64,.545,.70,1.43),
              (.48,.642,.634,1.465),(1.91,.86,.585,1.492),(4.81,.86,.60,1.35),
              (6.48,.773,.74,1.221),(6.93,.42,.86,1.167)]
    for idx,((a,x,lo,hi),(b,u,bot,top)) in enumerate(zip(stations,stations[1:])):
        if idx==3:bone('spine',parent='airframe')
        n=(10,5,5,6,8,5,3)[idx]
        for i in range(n):
            f=(i+.5)/n
            z=a+(b-a)*f
            w=x+(u-x)*f
            y=lo+(bot-lo)*f
            h=hi+(top-hi)*f-y
            c='fog' if idx==0 else 'mist' if idx<3 else 'ash'
            for st,height,width in [(0,.17,.61),(.17,.29,.84),(.46,.22,1),(.68,.19,.82),(.87,.13,.57)]:
                box(0,y+h*st,z,w*2*width,h*height,(b-a)/n,c,down='slate')
        for side in (-1,1):
            strip((x*side,a),(u*side,b),1.035 if idx else .998,.056,.057,'nickel' if idx==0 else 'fog')
    # Canopy with reflective amber side glazing and open forward panes.
    m.group=m.bones[1]  # Continue the close-view cockpit shell.
    box(0,1.388,.74,.71,.246,.48,'slate')
    box(0,1.503,.627,.56,.354,.412,'mist',(-30,0,0))
    box(0,1.532,.334,.49,.322,.18,'charcoal')
    box(0,1.845,.275,.328,.151,.188,'tire')
    box(0,1.985,.164,.55,.098,.81,'amber')
    box(0,1.871,.646,.54,.096,.497,'bronze',(-32,0,0))
    for s in (-1,1):
        box(.342*s,1.437,.085,.093,.553,1.025,'bronze',(0,0,-s*12),sides='amber')
        box(.393*s,1.383,.062,.066,.089,1.136,'lead')
        box(.357*s,1.448,.555,.055,.533,.081,'lead',(-22,0,-s*12))
        box(.564*s,1.034,.725,.078,.206,.365,'mist',sides='insignia')
    for s in (-1,1):
        box(.156*s,1.379,-.495,.309,.814,.036,'',(-43,0,0),north='clear_pane')
        box(s*.337,1.427,-.487,.062,.18,.561,'bronze',(0,0,-s*12),sides='amber')
        box(s*.319,1.607,-.418,.056,.191,.317,'bronze',(0,0,-s*12),sides='amber')
        beam((s*.312,1.45,-.81),(s*.312,2.015,-.207),.048,'bronze')
    box(0,1.414,-.62,.525,.118,.361,'charcoal')
    bone('shoulders',parent='airframe')
    for s in (-1,1):
        x=s*.785
        box(x,.705,2.726,.629,.552,4.564,'slate',sides='panel22')
        box(x,.731,.421,.551,.438,.052,'charcoal',(-19,0,s*11),north='vent')
        box(x,.66,.489,.618,.074,.27,'mist')
        box(s*1.067,.723,.453,.065,.571,.241,'fog',(-20,0,11*s))
        box(x,1.22,2.381,.69,.136,4.39,'ash',up='panel22')
        strip((.45*s,-.741),(1.125*s,.301),1.179,.092,.156,'fog')
        for i in range(10):
            t=(i+.5)/10
            box(s*(.47+t*.594),1.172,.213-(1-t)*.494,.0594,.082,.267+(1-t)*.988,'mist')
        box(s*.517,1.305,3.13,.551,.131,3.328,'slate')
        box(s*.514,1.434,2.973,.36,.054,2.853,'ash')
        box(s*.58,1.346,1.147,.289,.023,.323,'vent')
        box(s*.522,1.349,5.065,.496,.087,1.07,'ash',(-5,0,0))
        box(s*.527,1.277,5.923,.49,.061,.729,'slate',(-6,0,0))
        box(s*.493,.789,6.616,.817,.419,.82,'lead',sides='panel22')
        box(s*.498,.859,7.043,.683,.272,.134,'tire')
        for j in range(7):
            for sign in (-1,1):
                box(s*.494+(j-3)*.105,.978+sign*.173,7.036,.101,.059,.433,
                    'rim' if j%2 else 'iron',(-sign*8,0,0))
    bone('wings',parent='airframe')
    def foil(s,a,b,front,tip,rear,end,y,h,n):
        for j in range(n):
            f=(j+.5)/n
            x=s*(a+(b-a)*f)
            head=front+(tip-front)*f
            back=rear+(end-rear)*f
            box(x,y,(head+back)/2,(b-a)/n,h,back-head,'mist',down='fog')
            if n>20 and j<n-4:
                span=(back-head)*(.61+.093*cos(j*.41))
                box(x,y+h,(head+back)/2-.094,(b-a)/n,.008,span,'slate' if j<11 else 'ash')
        for l,r in [(front,tip),(rear,end)]:
            edge_line(s*a,l,s*b,r,y-.006,h+.021,.124,'fog')
        edge_line(s*a,rear-.217,s*b,end-.217,y+h+.014,.011,.024,'lead')
    for s in (-1,1):
        foil(s,.885,3.63,.934,3.896,5.987,4.65,1.089,.116,36)
        box(s*3.619,1.083,4.269,.069,.136,.795,'fog')
        box(s*3.644,1.124,3.973,.049,.092,.172,'ruby' if s>0 else 'green')
        edge_line(s*1.443,1.711,s*3.347,3.779,1.215,.018,.035,'lead')
        for x,z in [(1.86,5.369),(2.859,4.871)]:
            box(s*x,1.202,z,.03,.028,.37,'lead')
        if s<0:box(s*2.429,1.219,3.695,.68,.014,.401,'mist',up='insignia')
        foil(s,.743,2.489,4.847,6.79,7.672,7.142,1.012,.098,20)
    bone('fins',parent='airframe')
    for s in (-1,1):
        strip((s*.787,3.396),(s*1.205,6.206),1.219,.119,.206,'ash')
        for j in range(16):
            t=(j+.5)/16
            f=4.105+1.501*t
            r=6.328+.086*t
            box(s*(.914+.649*t),1.235+j*.091,(f+r)/2,.102,.101,r-f,
                'lead' if j==15 else 'mist',(0,0,24*s))
        box(s*1.459,2.046,5.787,.031,.452,.674,'mist',(0,0,24*s),sides='code22')
        box(s*1.297,1.823,5.732,.032,.151,.686,'mist',(0,0,24*s),sides='serial22')
        box(s*1.567,2.674,6.013,.115,.056,.896,'fog')
        box(s*1.567,2.728,6.295,.069,.041,.138,'white')
    bone('gear',(0,.798,2.2),'airframe')
    for x,z,d in [(0,-.414,.343),(-.838,3.346,.443),(.838,3.346,.443)]:
        axle(x,z,d,.153)
        box(x,d*.493,z,.089,.625,.089,'iron')
        box(x,.449,z,.138,.25,.119,'nickel')
        beam((x,.264,z),(x,.701,z+.316),.049,'fog')
        box(x+(.144 if x>=0 else -.144),.393,z,.044,.347,.342,'mist')
    return finish('f22',21)
